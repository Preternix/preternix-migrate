#!/usr/bin/env python3
"""Build data/live-snapshot.json from the public Apify API.

    python3 tools/snapshot.py --fetch RAW_DIR      read-only GET requests, one file per Actor and build
    python3 tools/snapshot.py --from-raw RAW_DIR   write data/live-snapshot.json from those files

Only unauthenticated GET requests to https://api.apify.com/v2/acts/{id} and /builds/default are made.
Nothing is written to Apify. The CLI and the tests never call this script: they read the saved snapshot.
"""
import datetime as dt
import json
import pathlib
import sys
import time
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "live-snapshot.json"
TIERS = ("FREE", "BRONZE", "SILVER", "GOLD")

RIVALS = [
    "compass/crawler-google-places", "compass/google-maps-reviews-scraper",
    "lukaskrivka/google-maps-with-contact-details", "apify/instagram-scraper", "apify/instagram-reel-scraper",
    "apify/instagram-profile-scraper", "clockworks/tiktok-scraper", "xmolodtsov/tiktok-search-scraper",
    "clockworks/tiktok-comments-scraper", "streamers/youtube-scraper", "pintostudio/youtube-transcript-scraper",
    "curious_coder/linkedin-jobs-scraper", "valig/linkedin-jobs-scraper", "trudax/reddit-scraper-lite",
    "automation-lab/reddit-scraper", "junglee/amazon-crawler", "apify/facebook-posts-scraper",
    "apify/facebook-comments-scraper", "curious_coder/facebook-ads-library-scraper", "apify/google-search-scraper",
]
OURS = [
    "deepmine/google-maps-scraper", "deepmine/google-maps-reviews-scraper", "deepmine/instagram-scraper",
    "deepmine/instagram-reels-search", "deepmine/instagram-profile-scraper", "deepmine/tiktok-scraper",
    "deepmine/tiktok-search-api", "deepmine/tiktok-comments-scraper", "deepmine/youtube-scraper",
    "deepmine/youtube-transcript-scraper", "deepmine/linkedin-jobs-search", "deepmine/reddit-scraper",
    "deepmine/amazon-scraper", "deepmine/facebook-posts-scraper", "deepmine/facebook-comments-scraper",
    "deepmine/meta-ad-library", "deepmine/google-search-scraper",
]


def fetch(raw_dir):
    raw_dir.mkdir(parents=True, exist_ok=True)
    for slug in RIVALS + OURS:
        key = slug.replace("/", "~")
        for suffix, name in (("", "act"), ("/builds/default", "build")):
            dest = raw_dir / f"{key}.{name}.json"
            req = urllib.request.Request(f"https://api.apify.com/v2/acts/{key}{suffix}", method="GET")
            with urllib.request.urlopen(req, timeout=30) as resp:
                dest.write_bytes(resp.read())
            time.sleep(0.25)
        print("saved", slug)


def ts(text):
    return dt.datetime.fromisoformat(text.replace("Z", "+00:00"))


def active_pricing(actor, now):
    infos = [p for p in actor.get("pricingInfos") or [] if ts(p["startedAt"]) <= now]
    info = max(infos, key=lambda p: ts(p["startedAt"]))
    if info["pricingModel"] != "PAY_PER_EVENT":
        raise SystemExit(f"{actor['username']}/{actor['name']}: pricing model {info['pricingModel']} is not handled")
    events = {}
    for key, ev in info["pricingPerEvent"]["actorChargeEvents"].items():
        tiered = ev.get("eventTieredPricingUsd") or {}
        if tiered:
            usd = {t: tiered[t]["tieredEventPriceUsd"] for t in TIERS}
        else:
            usd = {t: ev["eventPriceUsd"] for t in TIERS}
        # Store exact decimal text so Node.js and Python read the same number.
        usd = {t: format(round(v, 9), ".9f").rstrip("0").rstrip(".") or "0" for t, v in usd.items()}
        events[key] = {"title": ev.get("eventTitle"), "primary": ev.get("isPrimaryEvent") is True, "usd": usd,
                       "tiered": bool(tiered)}
    return {
        "effectiveAt": info["startedAt"],
        "platformUsagePaidByUser": info.get("isPPEPlatformUsagePaidByUser") is True,
        "events": events,
    }


def slim_input(build):
    schema = build.get("inputSchema")
    schema = json.loads(schema) if isinstance(schema, str) else (schema or {})
    props = {}
    for name, p in (schema.get("properties") or {}).items():
        s = {"type": p.get("type")}
        if "default" in p:
            s["default"] = p["default"]
        if p.get("enum") and len(p["enum"]) <= 60:
            s["enum"] = p["enum"]
        if p.get("minimum") is not None:
            s["min"] = p["minimum"]
        if p.get("maximum") is not None:
            s["max"] = p["maximum"]
        items = p.get("items") or {}
        if isinstance(items, dict) and items.get("enum") and len(items["enum"]) <= 100:
            s["itemsEnum"] = items["enum"]
        props[name] = s
    return {"build": build.get("buildNumber"), "required": schema.get("required") or [], "props": props}


def dataset_fields(build):
    """(field names from the dataset schema, column names shown in its views)."""
    ds = ((build.get("actorDefinition") or {}).get("storages") or {}).get("dataset")
    if not isinstance(ds, dict):
        return [], []
    fields = ds.get("fields") or {}
    names = list((fields.get("properties") or {}).keys()) if isinstance(fields, dict) else []
    cols = []
    for view in (ds.get("views") or {}).values():
        for col in ((view.get("transformation") or {}).get("fields") or []):
            if col not in cols:
                cols.append(col)
    return names, cols


def from_raw(raw_dir):
    now = dt.datetime.now(dt.timezone.utc)
    fetched = []
    actors = {}
    for slug in RIVALS + OURS:
        key = slug.replace("/", "~")
        act_file, build_file = raw_dir / f"{key}.act.json", raw_dir / f"{key}.build.json"
        fetched += [act_file.stat().st_mtime, build_file.stat().st_mtime]
        actor = json.loads(act_file.read_text(encoding="utf-8"))["data"]
        build = json.loads(build_file.read_text(encoding="utf-8"))["data"]
        actors[slug] = {
            "id": actor["id"],
            "apifyName": f"{actor['username']}/{actor['name']}",
            "title": actor.get("title"),
            "isDeprecated": actor.get("isDeprecated") is True,
            "defaultMemoryMbytes": (actor.get("defaultRunOptions") or {}).get("memoryMbytes"),
            "pricing": active_pricing(actor, now),
            "input": slim_input(build),
        }
        actors[slug]["outputFields"], actors[slug]["outputViewColumns"] = dataset_fields(build)
    stamp = dt.datetime.fromtimestamp(max(fetched), dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    snap = {
        "fetchedAt": stamp,
        "source": "https://api.apify.com/v2/acts/{id} and /builds/default (public, read-only GET)",
        "tiers": {"FREE": "Free", "BRONZE": "Starter", "SILVER": "Scale", "GOLD": "Business"},
        "actors": actors,
    }
    OUT.write_text(json.dumps(snap, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {OUT} with {len(actors)} Actors, fetched {stamp}")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("--fetch", "--from-raw"):
        raise SystemExit(__doc__)
    (fetch if sys.argv[1] == "--fetch" else from_raw)(pathlib.Path(sys.argv[2]))
