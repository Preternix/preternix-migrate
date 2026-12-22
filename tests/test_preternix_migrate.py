"""python3 -m unittest discover -s tests -p 'test_*.py'   (standard library only)"""
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLE = os.path.join(ROOT, "tests", "fixtures", "sample-project")
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "compat"))

import preternix_migrate as pm  # noqa: E402
import preternix_compat as pc  # noqa: E402

REQUIRED = [
    "compass/crawler-google-places", "compass/google-maps-reviews-scraper", "lukaskrivka/google-maps-with-contact-details",
    "apify/instagram-scraper", "apify/instagram-reel-scraper", "apify/instagram-profile-scraper", "clockworks/tiktok-scraper",
    "xmolodtsov/tiktok-search-scraper", "clockworks/tiktok-comments-scraper", "streamers/youtube-scraper",
    "pintostudio/youtube-transcript-scraper", "curious_coder/linkedin-jobs-scraper", "valig/linkedin-jobs-scraper",
    "trudax/reddit-scraper-lite", "automation-lab/reddit-scraper", "junglee/amazon-crawler", "apify/facebook-posts-scraper",
    "apify/facebook-comments-scraper", "curious_coder/facebook-ads-library-scraper", "apify/google-search-scraper",
]

EXPECTED_REFS = [
    ".env:2:12 apify/google-search-scraper supported code",
    ".env:3:37 apify/instagram-scraper supported mcp",
    ".env:3:61 deepmine/reddit-scraper preternix-slug mcp",
    "config/actors.yaml:2:10 junglee/Amazon-crawler supported code",
    "config/actors.yaml:5:10 pintostudio/youtube-transcript-scraper supported code",
    "config/actors.yaml:8:10 deepmine/some-future-actor preternix-unknown code",
    "jobs/pipeline.py:7:17 trudax~reddit-scraper-lite supported code",
    "jobs/pipeline.py:11:25 curious_coder/linkedin-jobs-scraper supported code",
    "make/blueprint.json:10:21 GdWCkxBtKWOsKjdch supported code",
    "make/blueprint.json:21:21 XtaWFhbtfxyzqrFmd supported code",
    "notebooks/analysis.ipynb:11:27 apify/instagram-profile-scraper supported code",
    "scripts/fetch-ads.sh:2:65 apify/facebook-posts-scraper supported store-url",
    "scripts/fetch-ads.sh:3:49 apify~facebook-posts-scraper supported rest",
    "src/leads.js:2:28 compass/crawler-google-places supported store-url",
    "src/leads.js:9:35 compass/crawler-google-places supported code",
    "src/leads.js:23:58 clockworks~tiktok-scraper supported rest",
    "src/reels.ts:3:22 apify/instagram-reel-scraper supported code",
    "src/reels.ts:4:27 deepmine/tiktok-scraper preternix-slug code",
    "src/reels.ts:5:23 vWLDh80tLmggRWba3 preternix-id code",
    "workflows/n8n-youtube-and-reviews.json:8:21 h7sDV53CddomktSi5 supported code",
    "workflows/n8n-youtube-and-reviews.json:10:49 streamers/youtube-scraper supported code",
    "workflows/n8n-youtube-and-reviews.json:11:64 h7sDV53CddomktSi5 supported console",
    "workflows/n8n-youtube-and-reviews.json:23:47 compass~Google-Maps-Reviews-Scraper supported rest",
]


def cents(usd):
    return int(round(usd * 100))


def sample_copy():
    d = tempfile.mkdtemp(prefix="preternix-migrate-")
    shutil.rmtree(d)
    shutil.copytree(SAMPLE, d)
    os.makedirs(os.path.join(d, "node_modules", "apify-sample"))
    with open(os.path.join(d, "node_modules", "apify-sample", "index.js"), "w") as fh:
        fh.write("export const A = 'apify/instagram-scraper';\n")
    os.makedirs(os.path.join(d, ".git"))
    with open(os.path.join(d, ".git", "config"), "w") as fh:
        fh.write("[remote] url = clockworks/tiktok-scraper\n")
    os.makedirs(os.path.join(d, "assets"))
    with open(os.path.join(d, "assets", "logo.json"), "wb") as fh:
        fh.write(b"{\x00apify}")
    return d


def tree_hash(d):
    out = {}
    for base, _dirs, files in os.walk(d):
        for name in files:
            full = os.path.join(base, name)
            with open(full, "rb") as fh:
                out[os.path.relpath(full, d)] = hashlib.sha256(fh.read()).hexdigest()
    return out


def read(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return fh.read()


class SampleTest(unittest.TestCase):
    def setUp(self):
        self.dir = sample_copy()

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)


class CatalogTest(unittest.TestCase):
    def test_twenty_required_actors_with_snapshot_ids(self):
        self.assertEqual(sorted(r["rival"] for r in pm.RIVALS), sorted(REQUIRED))
        for r in pm.RIVALS:
            self.assertEqual(r["rivalId"], pm.SNAPSHOT["actors"][r["rival"]]["id"])
            self.assertEqual(r["targetId"], pm.SNAPSHOT["actors"][r["target"]]["id"])
            self.assertRegex(r["targetId"], r"^[A-Za-z0-9]{17}$")
            self.assertFalse(pm.SNAPSHOT["actors"][r["rival"]]["isDeprecated"])

    def test_priced_addons_are_only_included_features(self):
        for r in pm.RIVALS:
            for a in r["addons"]:
                self.assertTrue(a["preternix"].startswith("Included"), (r["rival"], a["event"]))

    def test_find_rival(self):
        self.assertEqual(pm.find_rival("clockworks~tiktok-scraper")["rival"], "clockworks/tiktok-scraper")
        self.assertEqual(pm.find_rival("GdWCkxBtKWOsKjdch")["rival"], "clockworks/tiktok-scraper")
        self.assertEqual(pm.find_rival("https://apify.com/compass/Google-Maps-Reviews-Scraper")["rival"],
                         "compass/google-maps-reviews-scraper")
        self.assertIsNone(pm.find_rival("apify/instagram-scraper-pro"))

    def test_money(self):
        self.assertEqual(pm.to_nano("0.000525"), 525000)
        self.assertEqual(pm.nano_to_cents(5_000_000), 1)
        self.assertEqual(pm.fmt_cents(1234567), "$12,345.67")
        self.assertEqual(pm.fmt_nano(525000 * 1000), "$0.525")


class ScanTest(SampleTest):
    def test_exact_references_and_skips(self):
        scan = pm.scan_project(self.dir)
        got = ["%s:%d:%d %s %s %s" % (r["file"], r["line"], r["column"], r["text"], r["status"], r["context"])
               for r in scan["references"]]
        self.assertEqual(got, EXPECTED_REFS)
        self.assertEqual(scan["filesScanned"], 9)
        kinds = {f["file"]: f["kind"] for f in scan["files"]}
        self.assertEqual(kinds["workflows/n8n-youtube-and-reviews.json"], "n8n")
        self.assertEqual(kinds["make/blueprint.json"], "make")

    def test_option_values(self):
        scan = pm.scan_project(self.dir)

        def find(file, option):
            return next(o for o in scan["options"] if o["file"] == file and o["option"] == option)

        self.assertEqual(find("workflows/n8n-youtube-and-reviews.json", "oldestPostDate")["value"], "30 days")
        self.assertEqual(find("make/blueprint.json", "resultsPerPage")["value"], 100)
        self.assertEqual(find("src/leads.js", "leastDiggs")["to"], "minLikes")
        self.assertEqual(find("notebooks/analysis.ipynb", "includeAboutSection")["status"], "left-out")

    def test_look_alikes(self):
        text = "\n".join([
            "see https://github.com/apify/instagram-scraper",
            "a = 'apify/instagram-scraper-pro'",
            "import x from '@apify/instagram-scraper'",
            "c = 'apify/instagram-scraper.git'",
            "ok = 'APIFY/Instagram-Scraper'",
        ])
        refs = pm.scan_text(text, "x.py")["refs"]
        self.assertEqual(["%d:%s" % (r["line"], r["text"]) for r in refs], ["5:APIFY/Instagram-Scraper"])


class EstimateTest(SampleTest):
    def one(self, actor, plan, **kw):
        opts = dict(rivals=[actor], monthly_rows=100000, plan=plan, runs_per_month=30)
        opts.update(kw)
        return pm.estimate(**opts)["items"][0]

    def test_tiktok_all_plans(self):
        expected = {"free": (370 + 130 + 0.03, 17), "starter": (300 + 100 + 0.03, 17),
                    "scale": (230 + 80 + 0.03, 16), "business": (170 + 60 + 0.03, 15)}
        for plan, (rival, ours) in expected.items():
            i = self.one("clockworks/tiktok-scraper", plan)
            self.assertEqual(i["rivalCents"], cents(rival), plan)
            self.assertEqual(i["ourCents"], cents(ours), plan)

    def test_compass_like_for_like(self):
        self.assertEqual(self.one("compass/crawler-google-places", "free")["rivalCents"], cents(900.01))
        biz = pm.estimate_json(pm.estimate(rivals=["compass/crawler-google-places"], plan="business"))
        self.assertEqual(biz["actors"][0]["currentBill"]["monthlyUsd"], "412.51")
        self.assertEqual(biz["actors"][0]["savings"]["annualUsd"], "4890.12")
        self.assertEqual(biz["actors"][0]["savings"]["timesLower"], "82.5")

    def test_units_and_flat_prices(self):
        g = self.one("apify/google-search-scraper", "starter")
        self.assertEqual(g["lines"][0]["units"], 10000)
        self.assertEqual(g["rivalCents"], cents(25))
        for plan in ("free", "starter", "scale", "business"):
            self.assertEqual(self.one("pintostudio/youtube-transcript-scraper", plan)["rivalCents"], cents(1000))

    def test_paid_only_addons(self):
        free = self.one("xmolodtsov/tiktok-search-scraper", "free", addons="popularity-filter,search-sorting")
        self.assertEqual(free["rivalCents"], cents(30))
        starter = self.one("xmolodtsov/tiktok-search-scraper", "starter", addons="popularity-filter,search-sorting")
        self.assertEqual(starter["rivalCents"], cents(185))

    def test_auto_addons_from_scan(self):
        r = pm.estimate(scan=pm.scan_project(self.dir))
        compass = next(i for i in r["items"] if i["rival"] == "compass/crawler-google-places")
        self.assertEqual(["%sx%d" % (l["event"], l["count"]) for l in compass["lines"]],
                         ["place-scrapedx1", "contact-details-scrapedx1", "filter-appliedx2", "apify-actor-startx1"])
        self.assertEqual(len(r["items"]), 14)

    def test_errors(self):
        with self.assertRaises(pm.MigrateError):
            pm.estimate(rivals=["nobody/nothing"])
        with self.assertRaises(pm.MigrateError):
            pm.estimate(plan="platinum")
        with self.assertRaises(pm.MigrateError):
            pm.estimate(addons="auto")
        self.assertEqual(pm.run(["estimate", "--monthly-rows", "lots"])[0], 1)


class MigrateTest(SampleTest):
    def test_ambiguous_write_flags(self):
        before = tree_hash(self.dir)
        for flags in [["--apply=false"], ["--apply", "--check"], ["--apply", "--no-backup=false"],
                      ["--apply", "extra-folder"], ["--apply", "--compat-dir="]]:
            with self.subTest(flags=flags):
                code, _, error = pm.run(["migrate", self.dir, *flags])
                self.assertEqual(code, 2)
                self.assertTrue(error.strip())
                self.assertEqual(tree_hash(self.dir), before)

    def test_dry_run_then_apply(self):
        before = tree_hash(self.dir)
        dry = pm.migrate_project(self.dir)
        self.assertEqual(tree_hash(self.dir), before)
        self.assertEqual(dry["summary"]["referencesRewritten"], 20)
        pm.migrate_project(self.dir, apply=True)
        leads = read(os.path.join(self.dir, "src", "leads.js"))
        self.assertIn("client.actor('tCSAxbHnQ5BBxJOFK')", leads)
        self.assertIn("acts/vWLDh80tLmggRWba3/run-sync-get-dataset-items", leads)
        self.assertIn("https://apify.com/deepmine/google-maps-scraper", leads)
        self.assertEqual(read(os.path.join(self.dir, "src", "leads.js.bak")), read(os.path.join(SAMPLE, "src", "leads.js")))
        with open(os.path.join(self.dir, "make", "blueprint.json")) as fh:
            make = json.load(fh)
        self.assertEqual([m["mapper"]["actorId"] for m in make["flow"]], ["vWLDh80tLmggRWba3", "wzZZyjZ3cBiGxpCix"])
        self.assertTrue(os.path.exists(os.path.join(self.dir, "preternix_compat.py")))
        rest = [r for r in pm.scan_project(self.dir)["references"] if r["status"] == "supported"]
        self.assertEqual(rest, [])

    def test_idempotent(self):
        pm.migrate_project(self.dir, apply=True)
        once = tree_hash(self.dir)
        again = pm.migrate_project(self.dir, apply=True)
        self.assertEqual(again["summary"]["referencesRewritten"], 0)
        self.assertEqual([c["action"] for c in again["compat"]], ["unchanged", "unchanged"])
        self.assertEqual(tree_hash(self.dir), once)
        self.assertEqual(pm.run(["migrate", self.dir, "--check"])[0], 0)

    def test_check_no_backup_slug_style(self):
        self.assertEqual(pm.run(["migrate", self.dir, "--check"])[0], 1)
        r = pm.migrate_project(self.dir, apply=True, backup=False, id_style="slug", compat="none")
        self.assertEqual(r["backups"], [])
        self.assertIn("client.actor('deepmine/google-maps-scraper')", read(os.path.join(self.dir, "src", "leads.js")))

    def test_crlf_and_mode(self):
        out = pm.rewrite_text("a = 'apify/instagram-scraper'\r\nb = 1\r\n", "a.py")
        self.assertEqual(out["text"], "a = 'wUmOKV5HV0IaQ4r4d'\r\nb = 1\r\n")
        sh = os.path.join(self.dir, "scripts", "fetch-ads.sh")
        os.chmod(sh, 0o755)
        pm.migrate_project(self.dir, apply=True)
        self.assertEqual(stat.S_IMODE(os.stat(sh).st_mode), 0o755)

    def test_bom_survives(self):
        path = os.path.join(self.dir, "src", "bom.js")
        with open(path, "wb") as fh:
            fh.write(b"\xef\xbb\xbfconst a = 'apify/instagram-scraper';\n")
        pm.migrate_project(self.dir, apply=True)
        with open(path, "rb") as fh:
            self.assertEqual(fh.read(), b"\xef\xbb\xbfconst a = 'wUmOKV5HV0IaQ4r4d';\n")

    def test_edited_compat_kept(self):
        with open(os.path.join(self.dir, "preternix_compat.py"), "w") as fh:
            fh.write("# my edits\n")
        r = pm.migrate_project(self.dir, apply=True)
        self.assertEqual(next(c for c in r["compat"] if c["file"] == "preternix_compat.py")["action"], "kept-yours")
        r = pm.migrate_project(self.dir, apply=True, force_compat=True)
        self.assertEqual(next(c for c in r["compat"] if c["file"] == "preternix_compat.py")["action"], "replace")

    def test_flags_not_silent(self):
        code, out, _ = pm.run(["migrate", self.dir])
        self.assertEqual(code, 0)
        self.assertIn("src/leads.js:16 maximumLeadsEnrichmentRecords (compass/crawler-google-places) LEFT OUT:", out)
        self.assertIn("jobs/pipeline.py:13 count (curious_coder/linkedin-jobs-scraper) RENAME: Write maxResults instead of count.", out)


class CompatTest(unittest.TestCase):
    def test_embedded_tables(self):
        with open(os.path.join(ROOT, "compat", "pairs.json"), encoding="utf-8") as fh:
            self.assertEqual(pc.PAIRS, json.load(fh))
        self.assertEqual(len(pc.list_pairs()), 20)

    def test_golden_replay_for_original_pairs(self):
        with open(os.path.join(ROOT, "tests", "fixtures", "adapter-golden", "cases.json"), encoding="utf-8") as fh:
            cases = json.load(fh)
        with open(os.path.join(ROOT, "tests", "fixtures", "adapter-golden", "golden.json"), encoding="utf-8") as fh:
            golden = json.load(fh)
        for pid, cs in cases.items():
            pair = pc.get_pair(pid)
            g = golden[pid]
            for target in pair.get("targets") or [pair["ours"]]:
                fwd = pc.to_our_input(pid, cs["rivalInput"], target=target)
                back = pc.to_rival_input(pid, fwd["input"], target=target)
                self.assertEqual({"ourInput": fwd["input"], "ourInputWarnings": fwd["warnings"],
                                  "rivalInputBack": back["input"], "rivalInputBackWarnings": back["warnings"]},
                                 g[target], pid)
            self.assertEqual(pc.to_rival_rows(pid, cs["ourRows"]), g["rivalRows"], pid)
            self.assertEqual(pc.to_rival_rows(pid, cs["ourRows"], mode="merge"), g["mergeRows"], pid)
            self.assertEqual(pc.to_our_rows(pid, cs["rivalRows"]), g["ourRowsFromRival"], pid)
            self.assertEqual(pc.to_our_rows(pid, cs["rivalRows"], mode="merge"), g["mergeOurRowsFromRival"], pid)

    def test_company_name_and_new_pairs(self):
        row = pc.normalize_rows("curious_coder/linkedin-jobs-scraper", [{"jobId": "1", "company": "Acme GmbH"}])[0]
        self.assertEqual(row["companyName"], "Acme GmbH")
        seg = pc.normalize_rows("pintostudio/youtube-transcript-scraper",
                                [{"transcript": [{"start": 0.417, "duration": 1.083, "text": "Hello"},
                                                 {"start": 2.0, "duration": 1, "text": "x"}]}])[0]
        self.assertEqual(seg, {"data": [{"start": "0.417", "dur": "1.083", "text": "Hello"},
                                        {"start": "2", "dur": "1", "text": "x"}]})
        ad = pc.normalize_rows("XtaWFhbtfxyzqrFmd", [{"pageName": "Acme", "adArchiveId": "9"}])[0]
        self.assertEqual(ad, {"page_name": "Acme", "ad_archive_id": "9"})
        job = pc.to_preternix_input("xmolodtsov/tiktok-search-scraper",
                                    {"keywords": ["a"], "dateRange": "THIS_MONTH", "sortType": "MOST_LIKED",
                                     "downloadVideos": True})
        self.assertEqual(job["actorId"], "1SpIR6vF0cL8oUfaU")
        self.assertEqual(job["input"], {"datePosted": "thisMonth", "sortOrder": "mostLikes", "keywords": ["a"]})
        self.assertEqual([w["field"] for w in job["warnings"]], ["downloadVideos"])
        posts = pc.to_preternix_input("apify/facebook-posts-scraper", {"resultsLimit": 5})
        self.assertEqual(posts["input"], {"apifyCompatible": True, "resultsLimit": 5})
        with self.assertRaises(ValueError):
            pc.pair_for("deepmine/tiktok-scraper")


@unittest.skipUnless(shutil.which("node"), "node not found")
class ParityTest(SampleTest):
    def test_node_and_python_print_the_same(self):
        cases = [["scan", self.dir, "--json"], ["estimate", self.dir, "--json"], ["estimate", "--plan", "free"],
                 ["list"], ["migrate", self.dir], ["estimate", "--actor", "trudax~reddit-scraper-lite", "--plan", "scale"]]
        for args in cases:
            node = subprocess.run(["node", os.path.join(ROOT, "bin", "preternix-migrate.mjs")] + args,
                                  capture_output=True, text=True)
            code, out, _ = pm.run(args)
            self.assertEqual(node.returncode, code, args)
            self.assertEqual(node.stdout, out, args)

    def test_apply_gives_the_same_tree(self):
        other = sample_copy()
        try:
            subprocess.run(["node", os.path.join(ROOT, "bin", "preternix-migrate.mjs"), "migrate", other, "--apply"],
                           check=True, capture_output=True)
            pm.migrate_project(self.dir, apply=True)
            self.assertEqual(tree_hash(other), tree_hash(self.dir))
        finally:
            shutil.rmtree(other, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
