#!/usr/bin/env python3
"""Fill the generated sections of README.md from the bundled data, so the docs never drift from the CLI.

    python3 tools/readme_tables.py          rewrite the sections between <!-- BEGIN x --> and <!-- END x -->
    python3 tools/readme_tables.py --check  fail if README.md is out of date
"""
import os
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import preternix_migrate as pm  # noqa: E402

README = ROOT / "README.md"


def per1k(slug, event, tier, rows_per_unit=1):
    return pm.fmt_nano(pm.event_nano(slug, event, tier) * 1000 // rows_per_unit)


def supported():
    out = ["| Platform | Actor you use now | Preternix drop-in | Preternix Actor ID | Now, Free / Business | Preternix, Free / Business |",
           "|---|---|---|---|---:|---:|"]
    for r in pm.RIVALS:
        n = r["rivalRowsPerUnit"]
        now = "%s / %s" % (per1k(r["rival"], r["rivalPrimaryEvent"], "FREE", n), per1k(r["rival"], r["rivalPrimaryEvent"], "GOLD", n))
        ours = "%s / %s" % (per1k(r["target"], "apify-default-dataset-item", "FREE"),
                            per1k(r["target"], "apify-default-dataset-item", "GOLD"))
        out.append("| %s | `%s` | [`%s`](https://apify.com/%s) | `%s` | %s | **%s** |"
                   % (r["platform"], r["rival"], r["target"], r["target"], r["targetId"], now, ours))
    return "\n".join(out)


def addons():
    out = ["| Actor you use now | Add-on events counted in like-for-like mode | Extra per 1,000, Free / Business | On Preternix |",
           "|---|---|---:|---|"]
    for r in pm.RIVALS:
        for a in r["addons"]:
            if not a["likeForLike"]:
                continue
            out.append("| `%s` | %s (`%s`) | %s / %s | %s |" % (
                r["rival"], pm.event_title(r["rival"], a["event"]), a["event"],
                per1k(r["rival"], a["event"], "FREE"), per1k(r["rival"], a["event"], "GOLD"), a["preternix"]))
    return "\n".join(out)


def example():
    args = ["estimate", "--actor", "compass/crawler-google-places", "--actor", "clockworks/tiktok-scraper",
            "--actor", "curious_coder/linkedin-jobs-scraper", "--monthly-rows", "100000", "--plan", "business"]
    code, out, _ = pm.run(args)
    assert code == 0
    return "```text\n$ preternix-migrate %s\n%s```" % (" ".join(args), out)


SECTIONS = {"SUPPORTED": supported, "ADDONS": addons, "EXAMPLE_ESTIMATE": example}


def render(text):
    for name, fn in SECTIONS.items():
        pattern = re.compile(r"(<!-- BEGIN %s -->\n).*?(\n<!-- END %s -->)" % (name, name), re.S)
        if not pattern.search(text):
            raise SystemExit("README.md: markers for %s not found" % name)
        text = pattern.sub(lambda m: m.group(1) + fn() + m.group(2), text, count=1)
    return text


if __name__ == "__main__":
    current = README.read_text(encoding="utf-8")
    fresh = render(current)
    if "--check" in sys.argv:
        if fresh != current:
            raise SystemExit("README.md is out of date: run python3 tools/readme_tables.py")
        print("README.md tables are up to date")
    else:
        README.write_text(fresh, encoding="utf-8")
        print("README.md tables written")
