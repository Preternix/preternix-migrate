#!/usr/bin/env python3
"""preternix-migrate (Python): scan, estimate and preview changes to Apify Actor references.

    python3 preternix_migrate.py scan <dir> [--json]
    python3 preternix_migrate.py estimate [<dir>] [--actor owner/name]... [--monthly-rows N] [--plan business]
    python3 preternix_migrate.py migrate <dir> [--dry-run | --apply] [--no-backup] [--json]
    python3 preternix_migrate.py list [--json]

Standard library only, Python 3.8+. Same commands, flags and output as bin/preternix-migrate.mjs. Runs offline on
the bundled price snapshot (data/live-snapshot.json): nothing is sent anywhere.
"""
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def _read_json(*parts):
    with open(os.path.join(HERE, *parts), encoding="utf-8") as fh:
        return json.load(fh)


CATALOG = _read_json("data", "catalog.json")
SNAPSHOT = _read_json("data", "live-snapshot.json")
PAIRS = _read_json("compat", "pairs.json")
VERSION = _read_json("package.json")["version"]
ENTERPRISE = "enterprise@preternix.com"

PLANS = {
    "free": ("FREE", "Free"),
    "starter": ("BRONZE", "Starter"),
    "scale": ("SILVER", "Scale"),
    "business": ("GOLD", "Business"),
}
_PLAN_ALIASES = {"bronze": "starter", "silver": "scale", "gold": "business"}

RIVALS = CATALOG["rivals"]
_BY_SLUG = {r["rival"]: r for r in RIVALS}
_BY_ID = {r["rivalId"]: r for r in RIVALS}
OURS = {slug: a["id"] for slug, a in SNAPSHOT["actors"].items() if slug.startswith("deepmine/")}
OURS_BY_ID = {v: k for k, v in OURS.items()}


class MigrateError(Exception):
    pass


def plan_of(name):
    """Resolve an Apify plan name or tier to the matching price column."""
    key = str(name if name is not None else "").strip().lower()
    key = _PLAN_ALIASES.get(key, key)
    if key not in PLANS:
        raise MigrateError('Unknown plan "%s". Use free, starter, scale or business.' % name)
    tier, label = PLANS[key]
    return {"key": key, "tier": tier, "name": label}


def find_rival(ref):
    """Look up a supported source Actor by Store reference or ID."""
    if not isinstance(ref, str):
        return None
    key = re.sub(r"^https?://(www\.|console\.)?apify\.com/", "", ref.strip(), flags=re.I)
    key = re.sub(r"^(actors|acts)/", "", key, flags=re.I)
    key = re.sub(r"[?#].*$", "", key).rstrip("/")
    if key in _BY_ID:
        return _BY_ID[key]
    return _BY_SLUG.get(key.replace("~", "/", 1).lower())


def pair_of(rival):
    return PAIRS["pairs"][rival["pair"]]


def rival_input_props(rival):
    return SNAPSHOT["actors"][rival["rival"]]["input"]["props"]


# --------------------------------------------------------------------------------------------------- money


def to_nano(text):
    m = re.fullmatch(r"(\d+)(?:\.(\d{1,9}))?", str(text).strip())
    if not m:
        raise MigrateError("Not a plain decimal price: %s" % text)
    return int(m.group(1)) * 1_000_000_000 + int((m.group(2) or "").ljust(9, "0"))


def event_nano(slug, event, tier):
    ev = SNAPSHOT["actors"][slug]["pricing"]["events"].get(event)
    if ev is None:
        raise MigrateError("%s has no %s event" % (slug, event))
    return to_nano(ev["usd"][tier])


def event_title(slug, event):
    return SNAPSHOT["actors"][slug]["pricing"]["events"][event]["title"]


def nano_to_cents(nano):
    return (nano + 5_000_000) // 10_000_000


def _group(digits):
    return re.sub(r"\B(?=(\d{3})+(?!\d))", ",", digits)


def fmt_int(n):
    s = str(n)
    return "-" + _group(s[1:]) if s.startswith("-") else _group(s)


def fmt_cents(cents):
    a = abs(cents)
    return "%s$%s.%02d" % ("-" if cents < 0 else "", _group(str(a // 100)), a % 100)


def cents_text(cents):
    a = abs(cents)
    return "%s%d.%02d" % ("-" if cents < 0 else "", a // 100, a % 100)


def fmt_nano(nano):
    whole, frac = divmod(nano, 1_000_000_000)
    frac = str(frac).rjust(9, "0").rstrip("0")
    if len(frac) < 2:
        frac = frac.ljust(2, "0")
    return "$%s.%s" % (_group(str(whole)), frac)


def ratio_text(num, den):
    if den <= 0:
        return None
    tenths = (num * 10 * 2 + den) // (2 * den)
    return "%d.%d" % (tenths // 10, tenths % 10)


# ---------------------------------------------------------------------------------------------------- scan

SKIP_DIRS = {"node_modules", ".git", ".hg", ".svn", "__pycache__", ".venv", "venv", ".tox", ".mypy_cache",
             ".pytest_cache", ".ruff_cache"}
COMPAT_FILES = {"preternix_compat.mjs", "preternix_compat.py"}
MAX_BYTES = 5 * 1024 * 1024
_KINDS = {
    ".js": "javascript", ".mjs": "javascript", ".cjs": "javascript", ".jsx": "javascript",
    ".ts": "typescript", ".tsx": "typescript", ".mts": "typescript", ".cts": "typescript",
    ".py": "python", ".ipynb": "notebook", ".json": "json", ".jsonc": "json",
    ".yaml": "yaml", ".yml": "yaml", ".toml": "toml", ".ini": "config", ".cfg": "config", ".conf": "config",
    ".env": "env", ".sh": "shell", ".bash": "shell", ".zsh": "shell",
}


def file_kind(name):
    # Backups and half-written files from a migrate run are never scanned or rewritten.
    if name.endswith(".bak") or name.endswith(".preternix-tmp"):
        return None
    if name == ".env" or name.startswith(".env."):
        return "env"
    return _KINDS.get(os.path.splitext(name)[1].lower())


def json_kind(text):
    try:
        doc = json.loads(text)
    except ValueError:
        return "json"
    if isinstance(doc, dict):
        if isinstance(doc.get("nodes"), list) and isinstance(doc.get("connections"), dict):
            return "n8n"
        if isinstance(doc.get("flow"), list) and isinstance(doc.get("metadata"), dict):
            return "make"
    return "json"


def _esc(s):
    return re.sub(r"([.*+?^${}()|\[\]\\/-])", r"\\\1", s)


def _slug_alternatives():
    slugs = [r["rival"] for r in RIVALS] + list(OURS.keys())
    slugs.sort(key=lambda s: (-len(s), s))
    out = []
    for s in slugs:
        owner, name = s.split("/")
        out.append("%s[/~]%s" % (_esc(owner), _esc(name)))
    return out


_BEFORE = r"(?:(?<![A-Za-z0-9_.@/~-])|(?<=apify\.com/)|(?<=acts/)|(?<=actors/))"
_AFTER = r"(?![A-Za-z0-9_-]|\.[A-Za-z0-9])"
SLUG_SOURCE = "%s(?:%s|deepmine[/~][A-Za-z0-9][A-Za-z0-9-]*)%s" % (_BEFORE, "|".join(_slug_alternatives()), _AFTER)
ID_SOURCE = r"(?<![A-Za-z0-9])(?:%s)(?![A-Za-z0-9])" % "|".join(sorted([r["rivalId"] for r in RIVALS] + list(OURS.values())))
_SLUG_RE = re.compile(SLUG_SOURCE, re.I)
_ID_RE = re.compile(ID_SOURCE)


def context_of(line, start):
    before = line[:start]
    if re.search(r"acts/$", before, re.I):
        return "rest"
    if re.search(r"console\.apify\.com/(actors/)?$", before, re.I) or re.search(r"actors/$", before, re.I):
        return "console"
    if re.search(r"mcp\.apify\.com", line, re.I):
        return "mcp"
    if re.search(r"apify\.com/$", before, re.I) and not re.search(r"(api|console)\.apify\.com/$", before, re.I):
        return "store-url"
    return "code"


def _reference_at(text):
    if "/" not in text and "~" not in text:
        rival = find_rival(text)
        if rival:
            return {"status": "supported", "form": "id", "entry": rival}
        return {"status": "preternix-id", "form": "id", "ours": OURS_BY_ID.get(text)}
    form = "tilde" if "~" in text else "slug"
    rival = find_rival(text)
    if rival:
        return {"status": "supported", "form": form, "entry": rival}
    slug = text.replace("~", "/", 1).lower()
    if slug in OURS:
        return {"status": "preternix-slug", "form": form, "ours": slug}
    return {"status": "preternix-unknown", "form": form, "ours": slug}


def parse_value(raw):
    v = raw.lstrip()
    if re.match(r"(true|True)(?![A-Za-z0-9_])", v):
        return {"kind": "bool", "value": True}
    if re.match(r"(false|False)(?![A-Za-z0-9_])", v):
        return {"kind": "bool", "value": False}
    if re.match(r"(null|None|undefined)(?![A-Za-z0-9_])", v):
        return {"kind": "null", "value": None}
    m = re.match(r"-?\d+(\.\d+)?(?![A-Za-z0-9_.])", v)
    if m:
        num = float(m.group(0)) if m.group(1) else int(m.group(0))
        if isinstance(num, float) and num.is_integer():
            num = int(num)
        return {"kind": "number", "value": num}
    m = re.match(r"\\?([\"'`])((?:(?!\\?\1).)*)\\?\1", v)
    if m:
        return {"kind": "string", "value": m.group(2)}
    if re.match(r"\[\s*\]", v):
        return {"kind": "list", "value": []}
    if v.startswith("["):
        return {"kind": "list", "value": None}
    if re.match(r"\{\s*\}", v):
        return {"kind": "object", "value": {}}
    if v.startswith("{"):
        return {"kind": "object", "value": None}
    return {"kind": "expression", "value": None}


def is_on(parsed, when="truthy", values=()):
    kind, value = parsed["kind"], parsed["value"]
    if kind == "bool":
        return value
    if kind == "null":
        return False
    if kind == "number":
        return value != 0 and (when != "notIn" or value not in values)
    if kind == "string":
        return value.strip() != "" and (when != "notIn" or value not in values)
    if kind in ("list", "object"):
        return value is None
    return None


def option_statuses(rival):
    pair = pair_of(rival)
    out = {}
    for key in pair["input"].get("shared") or []:
        out[key] = {"status": "ok"}
    for rule in pair["input"].get("rules") or []:
        frm = rule.get("from")
        if not frm or frm in out:
            continue
        if "drop" in rule:
            out[frm] = {"status": "left-out", "reason": rule["drop"]}
        elif "pass" in rule:
            out[frm] = {"status": "note", "reason": rule["pass"]}
        elif rule["to"] != frm and not rule.get("map") and not rule.get("transform"):
            out[frm] = {"status": "rename", "to": rule["to"], "reason": "Write %s instead of %s." % (rule["to"], frm)}
        else:
            out[frm] = {"status": "convert", "to": rule["to"],
                        "reason": "Becomes %s%s; toPreternixInput() converts it." % (
                            rule["to"], " with new values" if rule.get("map") else "")}
    for key in rival_input_props(rival):
        if key not in out:
            out[key] = {"status": "convert", "reason": "toPreternixInput() in preternix_compat converts this field."}
    return out


def _option_regex(keys):
    alt = "|".join(_esc(k) for k in sorted(keys, key=lambda k: (-len(k), k)))
    return re.compile(r"(?<![A-Za-z0-9_$])\\?[\"']?(%s)\\?[\"']?\s*(?::|=(?!=))([\s\S]*)$" % alt)


def _col(line, index):
    return index + 1


def list_files(root):
    files = []

    def walk(d):
        for name in sorted(os.listdir(d)):
            full = os.path.join(d, name)
            if os.path.islink(full):
                continue
            if os.path.isdir(full):
                if name not in SKIP_DIRS:
                    walk(full)
                continue
            if not os.path.isfile(full) or os.path.getsize(full) > MAX_BYTES:
                continue
            if name in COMPAT_FILES or not file_kind(name):
                continue
            files.append(full)

    walk(root)
    out = [(f, os.path.relpath(f, root).replace(os.sep, "/")) for f in files]
    out.sort(key=lambda x: x[1].encode("utf-16-be"))
    return out


def read_text(full):
    with open(full, "rb") as fh:
        data = fh.read()
    if b"\x00" in data[:8192]:
        return None
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return None


def scan_text(text, name, rel=None):
    """Extract references and input options, with one-based line and column numbers."""
    rel = rel or name
    kind = file_kind(name) or "text"
    if kind == "json":
        kind = json_kind(text)
    refs = []
    lines = text.split("\n")
    for i, line in enumerate(lines):
        for rx in (_SLUG_RE, _ID_RE):
            for m in rx.finditer(line):
                ref = _reference_at(m.group(0))
                entry = ref.get("entry")
                ours = ref.get("ours")
                refs.append({
                    "file": rel, "line": i + 1, "column": _col(line, m.start()), "text": m.group(0), "kind": kind,
                    "context": context_of(line, m.start()), "form": ref["form"], "status": ref["status"],
                    "actor": entry["rival"] if entry else None,
                    "target": entry["target"] if entry else (ours if ours in OURS else None),
                    "targetId": entry["targetId"] if entry else OURS.get(ours),
                })
    refs.sort(key=lambda r: (r["line"], r["column"]))

    options = []
    rivals = sorted({r["actor"] for r in refs if r["status"] == "supported"})
    for slug in rivals:
        rival = find_rival(slug)
        statuses = option_statuses(rival)
        rx = _option_regex(statuses.keys())
        for i, raw in enumerate(lines):
            line = raw[:-1] if raw.endswith("\r") else raw
            pos = 0
            while pos <= len(line):
                m = rx.search(line, pos)
                if not m:
                    break
                key = m.group(1)
                parsed = parse_value(m.group(2))
                entry = {"file": rel, "line": i + 1, "column": _col(line, m.start()), "actor": slug, "option": key,
                         "value": None if parsed["kind"] == "expression" else parsed["value"],
                         "valueKind": parsed["kind"]}
                entry.update(statuses[key])
                options.append(entry)
                pos = m.start(2)
    options.sort(key=lambda o: (o["line"], o["column"], o["actor"]))
    return {"kind": kind, "refs": refs, "options": options}


def scan_project(root):
    """Scan recognized project files without changing them. Paths are relative to root."""
    result = {"root": root, "filesScanned": 0, "files": [], "references": [], "options": []}
    for full, rel in list_files(root):
        text = read_text(full)
        if text is None:
            continue
        result["filesScanned"] += 1
        out = scan_text(text, os.path.basename(full), rel)
        if out["refs"]:
            result["files"].append({"file": rel, "kind": out["kind"], "references": len(out["refs"])})
        result["references"].extend(out["refs"])
        result["options"].extend(out["options"])
    return result


def summarize(scan):
    """Count references and distinct files per supported source Actor."""
    rivals = {}
    for r in scan["references"]:
        if r["status"] != "supported":
            continue
        x = rivals.setdefault(r["actor"], {"actor": r["actor"], "target": r["target"], "targetId": r["targetId"],
                                           "references": 0, "files": set()})
        x["references"] += 1
        x["files"].add(r["file"])
    out = []
    for key in sorted(rivals):
        x = dict(rivals[key])
        x["files"] = len(x["files"])
        out.append(x)
    return out


# ------------------------------------------------------------------------------------------------ estimate

ADDON_MODES = ("like-for-like", "none", "auto")


def _addon_units(rival, mode, detected, explicit):
    units = {}
    for a in rival["addons"]:
        k = 0
        if mode == "like-for-like":
            k = a["likeForLike"]
        elif mode == "auto":
            if a["always"]:
                k = 1
            else:
                on = [t for t in a["triggers"]
                      if any(is_on(p, t["when"], t.get("values") or []) is True for p in detected.get(t["option"], []))]
                k = len(on) if a["count"] == "each" else (1 if on else 0)
        elif mode == "list":
            k = 1 if a["event"] in explicit else 0
        units[a["event"]] = k
    return units


def detected_options(scan):
    out = {}
    for o in scan["options"]:
        out.setdefault(o["actor"], {}).setdefault(o["option"], []).append({"kind": o["valueKind"], "value": o["value"]})
    return out


def _line(label, units, unit_label, price, per1k, count=None):
    count = count or 1
    return {"label": label, "units": units, "unitLabel": unit_label, "count": count, "priceNano": price,
            "per1k": per1k, "cents": nano_to_cents(price * units * count)}


def estimate_one(rival, rows, plan, mode, runs, detected, explicit):
    tier = plan["tier"]
    slug = rival["rival"]
    lines = []
    notes = []
    per_unit = rival["rivalRowsPerUnit"]
    units_billed = -(-rows // per_unit) if per_unit > 1 else rows
    base = event_nano(slug, rival["rivalPrimaryEvent"], tier)
    entry = {"type": "base", "event": rival["rivalPrimaryEvent"]}
    entry.update(_line(event_title(slug, rival["rivalPrimaryEvent"]), units_billed, rival["rivalUnit"], base, True))
    lines.append(entry)
    if per_unit > 1:
        notes.append("%s bills per %s; %s rows counted as %s pages of about %d results."
                     % (slug, rival["rivalUnit"], fmt_int(rows), fmt_int(units_billed), per_unit))
    units = _addon_units(rival, mode, detected, explicit)
    for a in rival["addons"]:
        k = units[a["event"]]
        if not k:
            continue
        if a["paidPlansOnly"] and tier == "FREE":
            notes.append("%s is for paid Apify plans only, so it is left out on Free." % event_title(slug, a["event"]))
            continue
        price = event_nano(slug, a["event"], tier)
        entry = {"type": "addon", "event": a["event"], "preternix": a["preternix"]}
        entry.update(_line(event_title(slug, a["event"]), rows, rival["noun"], price, True, k))
        lines.append(entry)
    for s in rival["startEvents"]:
        if not runs:
            continue
        price = event_nano(slug, s["event"], tier)
        label = event_title(slug, s["event"])
        if s["perGb"]:
            price = (price * rival["rivalMemoryMbytes"] * 2 + 1024) // 2048
            label = "%s (%s MB default memory)" % (label, fmt_int(rival["rivalMemoryMbytes"]))
        entry = {"type": "start", "event": s["event"]}
        entry.update(_line(label, runs, "run", price, False))
        lines.append(entry)
    ours = event_nano(rival["target"], "apify-default-dataset-item", tier)
    our_line = {"type": "preternix", "event": "apify-default-dataset-item"}
    our_line.update(_line(event_title(rival["target"], "apify-default-dataset-item"), rows, rival["noun"], ours, True))
    base_cents = sum(l["cents"] for l in lines if l["type"] != "addon")
    rival_cents = sum(l["cents"] for l in lines)
    if rival["rivalPlatformUsageExtra"]:
        notes.append("%s also bills Apify platform usage to you on top of these events; that usage is not included here." % slug)
    for ev in rival["targetOptionalEvents"]:
        notes.append("%s has one optional charge: %s at %s per 1,000, only when you turn it on."
                     % (rival["target"], event_title(rival["target"], ev), fmt_nano(event_nano(rival["target"], ev, tier) * 1000)))
    other = [{"event": o["event"], "title": event_title(slug, o["event"]), "per": o["per"],
              "per1kNano": event_nano(slug, o["event"], tier) * 1000, "preternix": o["preternix"]}
             for o in rival["otherCharges"]]
    return {"rival": slug, "rivalId": rival["rivalId"], "target": rival["target"], "targetId": rival["targetId"],
            "platform": rival["platform"], "rows": rows, "lines": lines, "preternixLine": our_line,
            "rivalCents": rival_cents, "ourCents": our_line["cents"], "baseCents": base_cents,
            "otherCharges": other, "notes": notes}


def _whole(value, flag):
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise MigrateError("%s must be a whole number of 0 or more." % flag)
    return value


def estimate(rivals=None, monthly_rows=100000, plan="business", addons=None, runs_per_month=30, scan=None):
    """Estimate monthly charges from the bundled snapshot. Monetary totals are integer cents."""
    plan = plan_of(plan)
    rows = _whole(monthly_rows, "--monthly-rows")
    runs = _whole(runs_per_month, "--runs-per-month")
    if rivals:
        chosen = []
        for ref in rivals:
            r = find_rival(ref)
            if not r:
                raise MigrateError('"%s" is not a supported Actor. Run "preternix-migrate list" to see all %d.'
                                   % (ref, len(RIVALS)))
            if r not in chosen:
                chosen.append(r)
    elif scan is not None:
        found = {r["actor"] for r in scan["references"] if r["status"] == "supported"}
        chosen = [r for r in RIVALS if r["rival"] in found]
    else:
        chosen = list(RIVALS)
    mode = addons if addons is not None else ("auto" if scan is not None else "like-for-like")
    explicit = []
    if mode not in ADDON_MODES:
        explicit = [s.strip() for s in str(mode).split(",") if s.strip()]
        known = {a["event"] for r in RIVALS for a in r["addons"]}
        unknown = [e for e in explicit if e not in known]
        if not explicit or unknown:
            raise MigrateError("Unknown add-on %s. Use like-for-like, none, auto or event names such as filter-applied."
                               % (", ".join(unknown) or mode))
        mode = "list"
    if mode == "auto" and scan is None:
        raise MigrateError("--addons auto reads the options in your project: pass a folder to scan.")
    detected = detected_options(scan) if scan is not None else {}
    items = [estimate_one(r, rows, plan, mode, runs, detected.get(r["rival"], {}), explicit) for r in chosen]
    t_rival = sum(i["rivalCents"] for i in items)
    t_ours = sum(i["ourCents"] for i in items)
    t_base = sum(i["baseCents"] for i in items)
    return {"pricesCheckedAt": SNAPSHOT["fetchedAt"], "plan": plan["name"], "tier": plan["tier"],
            "monthlyRows": rows, "runsPerMonth": runs, "addons": ",".join(explicit) if mode == "list" else mode,
            "items": items,
            "totals": {"rival": t_rival, "ours": t_ours, "base": t_base, "save": t_rival - t_ours,
                       "baseSave": t_base - t_ours}}


def _nano_text(nano):
    return fmt_nano(nano)[1:].replace(",", "")


def estimate_json(result):
    """Return a JSON-compatible report with USD amounts formatted as decimal strings."""
    t = result["totals"]
    actors = []
    for i in result["items"]:
        cur_lines = []
        for l in i["lines"]:
            d = {"type": l["type"], "event": l["event"], "title": l["label"], "units": l["units"], "per": l["unitLabel"],
                 "count": l["count"], "unitPriceUsd": _nano_text(l["priceNano"]), "usd": cents_text(l["cents"])}
            if l.get("preternix"):
                d["preternix"] = l["preternix"]
            cur_lines.append(d)
        pl = i["preternixLine"]
        save = i["rivalCents"] - i["ourCents"]
        actors.append({
            "platform": i["platform"],
            "current": {"actor": i["rival"], "actorId": i["rivalId"]},
            "preternix": {"actor": i["target"], "actorId": i["targetId"]},
            "monthlyRows": i["rows"],
            "currentBill": {"lines": cur_lines, "monthlyUsd": cents_text(i["rivalCents"]),
                            "baseOnlyMonthlyUsd": cents_text(i["baseCents"])},
            "preternixBill": {"lines": [{"type": "row", "event": pl["event"], "title": pl["label"], "units": pl["units"],
                                         "per": pl["unitLabel"], "unitPriceUsd": _nano_text(pl["priceNano"]),
                                         "usd": cents_text(pl["cents"])}],
                              "monthlyUsd": cents_text(i["ourCents"])},
            "savings": {"monthlyUsd": cents_text(save), "annualUsd": cents_text(save * 12),
                        "percent": ratio_text(save * 100, i["rivalCents"]) if i["rivalCents"] > 0 else None,
                        "timesLower": ratio_text(i["rivalCents"], i["ourCents"]),
                        "baseOnlyMonthlyUsd": cents_text(i["baseCents"] - i["ourCents"])},
            "otherChargesNotCounted": [{"event": o["event"], "title": o["title"], "per": o["per"],
                                        "per1kUsd": _nano_text(o["per1kNano"]), "preternix": o["preternix"]}
                                       for o in i["otherCharges"]],
            "notes": i["notes"],
        })
    return {
        "tool": "preternix-migrate", "pricesCheckedAt": result["pricesCheckedAt"], "plan": result["plan"],
        "apifyTier": result["tier"], "monthlyRowsPerActor": result["monthlyRows"],
        "runsPerMonth": result["runsPerMonth"], "addons": result["addons"], "actors": actors,
        "totals": {"currentMonthlyUsd": cents_text(t["rival"]), "preternixMonthlyUsd": cents_text(t["ours"]),
                   "monthlySavingsUsd": cents_text(t["save"]), "annualSavingsUsd": cents_text(t["save"] * 12),
                   "baseOnlyMonthlySavingsUsd": cents_text(t["baseSave"])},
        "contact": ENTERPRISE,
    }


def _pad(s, n):
    return s if len(s) >= n else s + " " * (n - len(s))


def _lpad(s, n):
    return s if len(s) >= n else " " * (n - len(s)) + s


def _line_text(l, noun):
    per = ("%s per 1,000" % fmt_nano(l["priceNano"] * 1000)) if l["per1k"] else ("%s each" % fmt_nano(l["priceNano"]))

    def plural(u):
        return "" if u == 1 else "s"

    if l["count"] > 1:
        qty = "%s %s%s x %d" % (fmt_int(l["units"]), noun, plural(l["units"]), l["count"])
    else:
        qty = "%s %s%s" % (fmt_int(l["units"]), l["unitLabel"], plural(l["units"]))
    return "   %s %s %s" % (_pad(l["label"], 44), _pad("%s at %s" % (qty, per), 44), _lpad(fmt_cents(l["cents"]), 12))


def estimate_text(result):
    """Format an estimate as a line-by-line bill comparison."""
    out = []
    when = re.sub(r":\d\dZ$", " UTC", result["pricesCheckedAt"].replace("T", " "))
    out.append("Preternix switch estimate")
    out.append("Plan: %s | %s rows per Actor per month | %s runs per month | add-ons: %s"
               % (result["plan"], fmt_int(result["monthlyRows"]), fmt_int(result["runsPerMonth"]), result["addons"]))
    out.append("Prices: live Apify Store list prices read %s" % when)
    out.append("")
    for n, i in enumerate(result["items"]):
        noun = find_rival(i["rival"])["noun"]
        out.append("%d. %s -> %s (Actor ID %s)" % (n + 1, i["rival"], i["target"], i["targetId"]))
        for l in i["lines"]:
            out.append(_line_text(l, noun))
        out.append("   %s %s" % (_pad("Current monthly bill", 89), _lpad(fmt_cents(i["rivalCents"]), 12)))
        pl = dict(i["preternixLine"])
        pl["label"] = "Preternix: %s" % pl["label"]
        out.append(_line_text(pl, noun))
        save = i["rivalCents"] - i["ourCents"]
        pct = ratio_text(save * 100, i["rivalCents"]) if i["rivalCents"] > 0 else None
        times = ratio_text(i["rivalCents"], i["ourCents"])
        if save > 0:
            out.append("   You save %s a month and %s a year (%s%% less%s)."
                       % (fmt_cents(save), fmt_cents(save * 12), pct, (", %sx lower" % times) if times else ""))
        elif save == 0:
            out.append("   Same monthly bill.")
        else:
            out.append("   Preternix costs %s more a month here." % fmt_cents(-save))
        if result["addons"] != "none" and i["baseCents"] != i["rivalCents"]:
            out.append("   Base price only, no add-ons: you save %s a month." % fmt_cents(i["baseCents"] - i["ourCents"]))
        if i["otherCharges"]:
            out.append("   Not counted (billed per use): %s. See --json for each one."
                       % ", ".join(o["event"] for o in i["otherCharges"]))
        for note in i["notes"]:
            out.append("   Note: %s" % note)
        out.append("")
    t = result["totals"]
    count = len(result["items"])
    out.append("Total for %d Actor%s: current %s a month, Preternix %s a month."
               % (count, "" if count == 1 else "s", fmt_cents(t["rival"]), fmt_cents(t["ours"])))
    if t["save"] >= 0:
        out.append("You save %s a month and %s a year." % (fmt_cents(t["save"]), fmt_cents(t["save"] * 12)))
    else:
        out.append("Preternix costs %s more a month for this mix." % fmt_cents(-t["save"]))
    if result["addons"] != "none":
        out.append("Base prices only, no add-ons: you save %s a month." % fmt_cents(t["baseSave"]))
    if result["tier"] == "FREE":
        out.append("Free plan: Apify includes $5 of usage credit a month. Each Actor's Store page lists its Free plan limits.")
    out.append("High volume or custom terms: %s" % ENTERPRISE)
    return "\n".join(out) + "\n"


# ------------------------------------------------------------------------------------------------- migrate

COMPAT_DIR = os.path.join(HERE, "compat")
_PY_KINDS = {"python", "notebook"}
_JS_KINDS = {"javascript", "typescript"}


def replacement_for(ref, id_style="id"):
    """Return an ID or Store name for a reference, or None to leave it unchanged."""
    slug_form = ref["context"] in ("store-url", "mcp")
    if ref["status"] == "supported":
        if slug_form or id_style == "slug":
            sep = "~" if ref["form"] == "tilde" and not slug_form else "/"
            return ref["target"].replace("/", sep, 1)
        return ref["targetId"]
    if ref["status"] == "preternix-slug" and not slug_form and id_style == "id":
        return ref["targetId"]
    return None


def rewrite_text(text, name, rel=None, id_style="id"):
    """Return edited text and a change list without writing a file."""
    rel = rel or name
    scanned = scan_text(text, name, rel)
    lines = text.split("\n")
    edits = []
    by_line = {}
    for ref in scanned["refs"]:
        to = replacement_for(ref, id_style)
        if to is None or to == ref["text"]:
            continue
        by_line.setdefault(ref["line"], []).append((ref, to))
    for line_no, items in by_line.items():
        before = lines[line_no - 1]
        chars = list(before)
        line_edits = []
        for ref, to in sorted(items, key=lambda x: -x[0]["column"]):
            start = ref["column"] - 1
            chars[start:start + len(ref["text"])] = list(to)
            line_edits.append({"file": rel, "line": line_no, "column": ref["column"], "from": ref["text"], "to": to,
                               "actor": ref["actor"], "status": ref["status"], "context": ref["context"]})
        after = "".join(chars)
        lines[line_no - 1] = after
        for e in line_edits:
            e["before"] = before
            e["after"] = after
            edits.append(e)
    edits.sort(key=lambda e: (e["line"], e["column"]))
    return {"kind": scanned["kind"], "text": "\n".join(lines), "edits": edits, "refs": scanned["refs"],
            "options": scanned["options"]}


def _compat_languages(found, choice):
    if choice == "none":
        return []
    if choice == "js":
        return ["mjs"]
    if choice == "py":
        return ["py"]
    if choice == "both":
        return ["mjs", "py"]
    langs = []
    if any(k in _JS_KINDS for k in found):
        langs.append("mjs")
    if any(k in _PY_KINDS for k in found):
        langs.append("py")
    return langs or ["mjs", "py"]


def _write_atomic(path, text):
    tmp = os.path.join(os.path.dirname(path), ".%s.preternix-tmp" % os.path.basename(path))
    with open(tmp, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    if os.path.exists(path):
        shutil.copymode(path, tmp)
    os.replace(tmp, path)


def _read_utf8(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return fh.read()


def migrate_project(root, apply=False, backup=True, id_style="id", compat="auto", compat_dir=None, force_compat=False):
    """Preview project edits. Only apply=True writes files and backup defaults to True."""
    if id_style not in ("id", "slug"):
        raise MigrateError("--id-style must be id or slug.")
    result = {"mode": "apply" if apply else "dry-run", "idStyle": id_style, "files": [], "options": [],
              "compat": [], "backups": [], "unknownPreternix": []}
    kinds_with_rivals = []
    for full, rel in list_files(root):
        text = read_text(full)
        if text is None:
            continue
        out = rewrite_text(text, os.path.basename(full), rel, id_style)
        result["options"].extend(o for o in out["options"] if o["status"] != "ok")
        for r in out["refs"]:
            if r["status"] == "preternix-unknown":
                result["unknownPreternix"].append({"file": rel, "line": r["line"], "text": r["text"]})
        if any(r["status"] == "supported" for r in out["refs"]):
            kinds_with_rivals.append(out["kind"])
        if not out["edits"]:
            continue
        result["files"].append({"file": rel, "kind": out["kind"], "edits": out["edits"]})
        if apply:
            bak = full + ".bak"
            if backup and not os.path.exists(bak):
                shutil.copy2(full, bak)
                result["backups"].append(rel + ".bak")
            _write_atomic(full, out["text"])
    dest_dir = compat_dir or root
    langs = _compat_languages(kinds_with_rivals, compat)
    if not kinds_with_rivals and compat == "auto":
        # Already migrated: no references left, so only look after the compat files that are already there.
        langs = [ext for ext in ("mjs", "py") if os.path.exists(os.path.join(dest_dir, "preternix_compat.%s" % ext))]
    for ext in langs:
        name = "preternix_compat.%s" % ext
        source = _read_utf8(os.path.join(COMPAT_DIR, name))
        dest = os.path.join(dest_dir, name)
        if not os.path.exists(dest):
            action = "create"
        elif _read_utf8(dest) == source:
            action = "unchanged"
        else:
            action = "replace" if force_compat else "kept-yours"
        if apply and action in ("create", "replace"):
            _write_atomic(dest, source)
        result["compat"].append({"file": name, "action": action})
    edits = [e for f in result["files"] for e in f["edits"]]
    result["summary"] = {
        "filesChanged": len(result["files"]),
        "referencesRewritten": len(edits),
        "actorsRewritten": sorted({e["actor"] for e in edits if e["actor"]}),
        "optionsNeedingEdits": sum(1 for o in result["options"] if o["status"] == "rename"),
        "optionsConverted": sum(1 for o in result["options"] if o["status"] == "convert"),
        "optionsLeftOut": sum(1 for o in result["options"] if o["status"] == "left-out"),
    }
    return result


def migrate_text(result):
    """Format proposed or applied edits, input warnings and backup paths."""
    out = []
    applied = result["mode"] == "apply"
    verb = "Changed" if applied else "Would change"
    out.append("Preternix migrate: applied" if applied else
               "Preternix migrate: dry run (no files written; add --apply to write)")
    out.append("Actor references become %s; Store page links and MCP tool lists keep owner/name."
               % ("immutable Actor IDs" if result["idStyle"] == "id" else "deepmine/<name> slugs"))
    out.append("")
    if not result["files"]:
        out.append("Nothing to rewrite: no supported Actor references left.")
    for f in result["files"]:
        out.append("%s (%s)" % (f["file"], f["kind"]))
        for e in f["edits"]:
            who = e["actor"] if e["actor"] else "deepmine slug"
            out.append("  line %d: %s -> %s  [%s, %s]" % (e["line"], e["from"], e["to"], who, e["context"]))
    flagged = [o for o in result["options"] if o["status"] != "ok"]
    tags = {"rename": "RENAME", "convert": "CONVERT", "left-out": "LEFT OUT", "note": "NOTE"}
    if flagged:
        out.append("")
        out.append("Input options to check (files are not edited for these):")
        for o in flagged:
            out.append("  %s:%d %s (%s) %s: %s" % (o["file"], o["line"], o["option"], o["actor"], tags[o["status"]],
                                                  o["reason"]))
    if result["unknownPreternix"]:
        out.append("")
        out.append("deepmine/ references with no Actor ID on file (look the ID up in Apify Console):")
        for u in result["unknownPreternix"]:
            out.append("  %s:%d %s" % (u["file"], u["line"], u["text"]))
    if result["compat"]:
        out.append("")
        for c in result["compat"]:
            what = {"create": "written" if applied else "would be written", "unchanged": "already up to date",
                    "replace": "replaced" if applied else "would be replaced",
                    "kept-yours": "exists with your edits, kept (use --force-compat to replace)"}[c["action"]]
            out.append("Output-column normalizer %s: %s." % (c["file"], what))
    if result["backups"]:
        n = len(result["backups"])
        out.append("Backups: %d .bak file%s next to the originals." % (n, "" if n == 1 else "s"))
    s = result["summary"]
    out.append("")
    out.append("%s %d reference%s in %d file%s. Options: %d to rename, %d converted by toPreternixInput(), %d left out (reason shown)."
               % (verb, s["referencesRewritten"], "" if s["referencesRewritten"] == 1 else "s", s["filesChanged"],
                  "" if s["filesChanged"] == 1 else "s", s["optionsNeedingEdits"], s["optionsConverted"],
                  s["optionsLeftOut"]))
    return "\n".join(out) + "\n"


# ----------------------------------------------------------------------------------------------------- cli

HELP = """preternix-migrate %s: scan, estimate and preview changes to Apify Actor references.

Usage:
  preternix-migrate scan <dir> [--json]
  preternix-migrate estimate [<dir>] [--actor <owner/name>]... [--monthly-rows N] [--plan free|starter|scale|business]
                    [--addons like-for-like|none|auto|<event,event>] [--runs-per-month N] [--json]
  preternix-migrate migrate <dir> [--dry-run | --apply] [--no-backup] [--id-style id|slug]
                    [--compat auto|js|py|both|none] [--compat-dir <dir>] [--force-compat] [--check] [--json]
  preternix-migrate list [--json]

scan      Find supported Actor references (owner/name, owner~name, URLs and Actor IDs) with file:line.
estimate  Compare bundled Apify Store prices for your Actors and Preternix, including add-ons and
          start fees. Defaults: 100,000 rows per Actor, Business plan, 30 runs, like-for-like add-ons
          (auto when you pass a folder: the add-ons your code turns on).
migrate   Dry run by default. --apply rewrites references to immutable Preternix Actor IDs (a .bak copy of
          each changed file is kept unless --no-backup) and writes the preternix_compat output-column
          normalizer. --check exits with code 1 when changes are pending.
list      Every supported Actor with its Preternix drop-in, Actor IDs and snapshot prices.

Nothing is sent anywhere: every command runs offline on the bundled price snapshot.
High volume or custom terms: %s
""" % (VERSION, ENTERPRISE)

_BOOL_FLAGS = {"--json", "--dry-run", "--apply", "--no-backup", "--force-compat", "--check", "--help", "-h", "--version"}
_VALUE_FLAGS = {"--actor", "--monthly-rows", "--plan", "--addons", "--runs-per-month", "--id-style", "--compat",
                "--compat-dir"}


def parse_args(argv):
    """Validate flags before scanning or writing the project."""
    args = {"_": [], "actor": []}
    i = 0
    while i < len(argv):
        a = argv[i]
        inline = None
        if a.startswith("--") and "=" in a:
            a, inline = a.split("=", 1)
        if a in _BOOL_FLAGS:
            if inline is not None:
                raise MigrateError("%s does not take a value. Omit the flag to leave it off." % a)
            args[a.lstrip("-")] = True
        elif a in _VALUE_FLAGS:
            if inline is None:
                i += 1
                v = argv[i] if i < len(argv) else None
                if v is None or v.startswith("--"):
                    raise MigrateError("%s needs a value." % a)
            else:
                v = inline
            if not v.strip():
                raise MigrateError("%s needs a value." % a)
            if a == "--actor":
                args["actor"].append(v)
            else:
                args[a[2:]] = v
        elif a.startswith("-") and a != "-":
            raise MigrateError("Unknown option %s. Run preternix-migrate --help." % a)
        else:
            args["_"].append(a)
        i += 1
    if len(args["_"]) > 2:
        raise MigrateError("Pass one project folder. Quote paths that contain spaces.")
    if args.get("apply") and args.get("check"):
        raise MigrateError("Remove --apply to check changes without writing files.")
    return args


def _whole_number(text, flag):
    t = re.sub(r"[_,]", "", str(text))
    if not re.fullmatch(r"\d+", t):
        raise MigrateError("%s must be a whole number, for example 100000." % flag)
    return int(t)


def _dir_arg(args, required):
    if len(args["_"]) < 2:
        if required:
            raise MigrateError("%s needs a folder, for example: preternix-migrate %s ." % (args["_"][0], args["_"][0]))
        return None
    d = args["_"][1]
    if not os.path.exists(d):
        raise MigrateError("Folder not found: %s" % d)
    if not os.path.isdir(d):
        raise MigrateError("Not a folder: %s" % d)
    return os.path.abspath(d)


def _json(obj):
    return json.dumps(obj, indent=2, ensure_ascii=False) + "\n"


def scan_json(scan):
    keys = ("file", "line", "column", "text", "kind", "context", "form", "status", "actor", "target", "targetId")
    return {"tool": "preternix-migrate", "filesScanned": scan["filesScanned"], "actors": summarize(scan),
            "references": [{k: r[k] for k in keys} for r in scan["references"]], "options": scan["options"]}


def scan_text_report(scan):
    out = []
    rivals = [r for r in scan["references"] if r["status"] == "supported"]
    ours = [r for r in scan["references"] if r["status"] != "supported"]
    n_actors = len(summarize(scan))
    out.append("Scanned %d file%s: %d reference%s to %d supported Actor%s."
               % (scan["filesScanned"], "" if scan["filesScanned"] == 1 else "s", len(rivals),
                  "" if len(rivals) == 1 else "s", n_actors, "" if n_actors == 1 else "s"))
    out.append("")
    for r in scan["references"]:
        if r["status"] == "supported":
            who = "%s -> %s (%s)" % (r["actor"], r["target"], r["targetId"])
        elif r["status"] == "preternix-slug":
            who = "Preternix slug, rename-proof ID is %s" % r["targetId"]
        elif r["status"] == "preternix-id":
            who = "Preternix Actor ID, already rename-proof"
        else:
            who = "deepmine/ Actor with no ID on file"
        out.append("%s:%d:%d  %s  [%s, %s]  %s" % (r["file"], r["line"], r["column"], r["text"], r["kind"],
                                                   r["context"], who))
    if ours and not rivals:
        out.append("")
    flagged = [o for o in scan["options"] if o["status"] != "ok"]
    if flagged:
        out.append("")
        out.append("Input options that change on Preternix:")
        for o in flagged:
            out.append("  %s:%d %s (%s) %s: %s" % (o["file"], o["line"], o["option"], o["actor"], o["status"],
                                                  o["reason"]))
    out.append("")
    out.append("Next: preternix-migrate estimate <dir> to price the switch, then preternix-migrate migrate <dir> for a dry run."
               if rivals else "No supported Actor references found.")
    return "\n".join(out) + "\n"


def list_rows():
    rows = []
    for r in RIVALS:
        per_unit = r["rivalRowsPerUnit"]
        rows.append({
            "platform": r["platform"], "current": r["rival"], "currentId": r["rivalId"],
            "preternix": r["target"], "preternixId": r["targetId"],
            "currentPer1k": {"free": fmt_nano(event_nano(r["rival"], r["rivalPrimaryEvent"], "FREE") * 1000 // per_unit),
                             "business": fmt_nano(event_nano(r["rival"], r["rivalPrimaryEvent"], "GOLD") * 1000 // per_unit)},
            "preternixPer1k": {"free": fmt_nano(event_nano(r["target"], "apify-default-dataset-item", "FREE") * 1000),
                               "business": fmt_nano(event_nano(r["target"], "apify-default-dataset-item", "GOLD") * 1000)},
            "per": r["noun"],
        })
    return rows


def list_text():
    out = ["%d supported Actors. Base price per 1,000 rows, Free / Business, read %s:"
           % (len(RIVALS), SNAPSHOT["fetchedAt"][:10]), ""]
    for r in list_rows():
        out.append("%s: %s (%s) -> %s (%s)" % (r["platform"], r["current"], r["currentId"], r["preternix"],
                                               r["preternixId"]))
        out.append("  now %s / %s, Preternix %s / %s per 1,000 %ss"
                   % (r["currentPer1k"]["free"], r["currentPer1k"]["business"], r["preternixPer1k"]["free"],
                      r["preternixPer1k"]["business"], r["per"]))
    out.append("")
    out.append("Add-ons are priced by preternix-migrate estimate.")
    return "\n".join(out) + "\n"


def run(argv):
    """Run the CLI. Returns (code, stdout, stderr)."""
    try:
        args = parse_args(argv)
    except MigrateError as e:
        return 2, "", "%s\n" % e
    if args.get("version"):
        return 0, "%s\n" % VERSION, ""
    cmd = args["_"][0] if args["_"] else None
    if not cmd or args.get("help") or args.get("h"):
        return (0 if (cmd or args.get("help") or args.get("h")) else 2), HELP, ""
    try:
        if cmd == "scan":
            scan = scan_project(_dir_arg(args, True))
            return 0, _json(scan_json(scan)) if args.get("json") else scan_text_report(scan), ""
        if cmd == "estimate":
            d = _dir_arg(args, False)
            scan = scan_project(d) if d else None
            if scan is not None and not args["actor"] and not any(r["status"] == "supported" for r in scan["references"]):
                if args.get("json"):
                    return 0, _json({"tool": "preternix-migrate", "actors": [], "note": "No supported Actor references found."}), ""
                return 0, "No supported Actor references found, so there is nothing to price.\n", ""
            result = estimate(
                rivals=args["actor"],
                monthly_rows=100000 if "monthly-rows" not in args else _whole_number(args["monthly-rows"], "--monthly-rows"),
                plan=args.get("plan", "business"),
                addons=args.get("addons"),
                runs_per_month=30 if "runs-per-month" not in args else _whole_number(args["runs-per-month"], "--runs-per-month"),
                scan=scan,
            )
            return 0, _json(estimate_json(result)) if args.get("json") else estimate_text(result), ""
        if cmd == "migrate":
            if args.get("apply") and args.get("dry-run"):
                raise MigrateError("Pick one: --dry-run or --apply.")
            compat = args.get("compat", "auto")
            if compat not in ("auto", "js", "py", "both", "none"):
                raise MigrateError("--compat must be auto, js, py, both or none.")
            result = migrate_project(
                _dir_arg(args, True), apply=args.get("apply") is True, backup=not args.get("no-backup"),
                id_style=args.get("id-style", "id"), compat=compat,
                compat_dir=os.path.abspath(args["compat-dir"]) if args.get("compat-dir") else None,
                force_compat=args.get("force-compat") is True)
            pending = result["mode"] == "dry-run" and (
                bool(result["files"]) or any(c["action"] in ("create", "replace") for c in result["compat"]))
            body = _json(dict({"tool": "preternix-migrate"}, **result)) if args.get("json") else migrate_text(result)
            return (1 if args.get("check") and pending else 0), body, ""
        if cmd == "list":
            if args.get("json"):
                return 0, _json({"tool": "preternix-migrate", "pricesCheckedAt": SNAPSHOT["fetchedAt"],
                                 "actors": list_rows()}), ""
            return 0, list_text(), ""
        return 2, "", 'Unknown command "%s". Run preternix-migrate --help.\n' % cmd
    except MigrateError as e:
        return 1, "", "%s\n" % e


def main(argv=None):
    code, out, err = run(sys.argv[1:] if argv is None else argv)
    if out:
        sys.stdout.write(out)
    if err:
        sys.stderr.write(err)
    return code


if __name__ == "__main__":
    sys.exit(main())
