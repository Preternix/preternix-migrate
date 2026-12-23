#!/usr/bin/env python3
"""Build data/catalog.json and compat/pairs.json from the saved live snapshot. Offline and deterministic.

    python3 tools/build_data.py          write both files, then run: python3 tools/embed_pairs.py
    python3 tools/build_data.py --check  fail if either file differs from what this script would write

Facts (Actor IDs, prices, input fields, output columns) come from data/live-snapshot.json. This file only says
how each rival maps to its Preternix drop-in: which add-on events a rival option turns on, which input fields
are renamed or not offered, and which output columns are renamed.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SNAP = json.loads((ROOT / "data" / "live-snapshot.json").read_text(encoding="utf-8"))
BASE = json.loads((ROOT / "tools" / "sources" / "base-pairs.json").read_text(encoding="utf-8"))
EXTRA_FIELDS = json.loads((ROOT / "tools" / "sources" / "output-fields.json").read_text(encoding="utf-8"))
A = SNAP["actors"]


def T(option, when="truthy", values=None):
    """A rival input option that turns an add-on on. when: truthy | notIn (value set and not one of values)."""
    t = {"option": option, "when": when}
    if values is not None:
        t["values"] = values
    return t


def addon(event, preternix, triggers=(), count="any", like_for_like=0, paid_only=False, always=False):
    return {"event": event, "triggers": list(triggers), "count": count, "always": always,
            "likeForLike": like_for_like, "paidPlansOnly": paid_only, "preternix": preternix}


def extra(event, per, preternix):
    return {"event": event, "per": per, "preternix": preternix}


GMAPS_FILTERS = [T("categoryFilterWords"), T("searchMatching", "notIn", ["all"]), T("placeMinimumStars"),
                 T("website", "notIn", ["allPlaces"]), T("skipClosedPlaces")]
GMAPS_FILTER_NOTE = "Included: category, name match, rating, website and closed-place filters"

# One entry per rival. pair = the compat table id. noun = what one billed row is.
RIVALS = [
    dict(rival="compass/crawler-google-places", platform="Google Maps", target="deepmine/google-maps-scraper",
         pair="compass-crawler-google-places", noun="place",
         priced=[
             addon("place-details-scraped", "Included: scrapePlaceDetailPage is on by default",
                   [T("scrapePlaceDetailPage"), T("maxReviews"), T("maxImages")], like_for_like=1),
             addon("contact-details-scraped", "Included: scrapeContacts is on by default",
                   [T("scrapeContacts")], like_for_like=1),
             addon("filter-applied", GMAPS_FILTER_NOTE, GMAPS_FILTERS, count="each", like_for_like=1),
         ],
         extras=[
             extra("social-profile-scraped", "social profile", "Included: enrichSocialProfiles"),
             extra("review-scraped", "review", "Included: up to 15 reviews per place"),
             extra("image-scraped", "image", "Included: up to 100 photos per place"),
             extra("lead-scraped", "lead", "Not offered"),
             extra("lead-email-verified", "verified email", "Not offered (verifyEmails checks format and mail domain only)"),
             extra("competitor-analyzed", "competitor", "Not offered"),
         ]),
    dict(rival="lukaskrivka/google-maps-with-contact-details", platform="Google Maps",
         target="deepmine/google-maps-scraper", pair="lukaskrivka-google-maps-with-contact-details", noun="place",
         priced=[
             addon("place-details-scraped", "Included: scrapePlaceDetailPage is on by default",
                   [T("scrapePlaceDetailPage")], like_for_like=1),
             addon("contact-details-scraped", "Included: scrapeContacts is on by default", always=True,
                   like_for_like=1),
             addon("filter-applied", GMAPS_FILTER_NOTE, GMAPS_FILTERS, count="each"),
         ],
         extras=[
             extra("social-profile-scraped", "social profile", "Included: enrichSocialProfiles"),
             extra("lead-scraped", "lead", "Not offered"),
             extra("lead-email-verified", "verified email", "Not offered (verifyEmails checks format and mail domain only)"),
         ]),
    dict(rival="compass/google-maps-reviews-scraper", platform="Google Maps",
         target="deepmine/google-maps-reviews-scraper", pair="compass-google-maps-reviews-scraper", noun="review"),
    dict(rival="apify/instagram-scraper", platform="Instagram", target="deepmine/instagram-scraper",
         pair="apify-instagram-scraper", noun="result"),
    dict(rival="apify/instagram-reel-scraper", platform="Instagram", target="deepmine/instagram-reels-search",
         pair="apify-instagram-reel-scraper", noun="reel",
         priced=[addon("shares-count", "Included: every row has shareCount", [T("includeSharesCount")], paid_only=True)],
         extras=[
             extra("transcript", "audio minute", "Included: includeTranscript"),
             extra("video-download", "MB downloaded", "Not offered: every row has a videoUrl link"),
         ]),
    dict(rival="apify/instagram-profile-scraper", platform="Instagram", target="deepmine/instagram-profile-scraper",
         pair="apify-instagram-profile-scraper", noun="profile",
         extras=[extra("about-account", "profile", "Not offered (date joined and country of origin)")]),
    dict(rival="clockworks/tiktok-scraper", platform="TikTok", target="deepmine/tiktok-scraper",
         pair="clockworks-tiktok-scraper", noun="video",
         priced=[
             addon("filter-applied", "Included: postedAfter, postedBefore and datePosted",
                   [T("oldestPostDateUnified"), T("newestPostDate"), T("videoSearchDateFilter", "notIn", ["ALL_TIME"])],
                   like_for_like=1),
             addon("popularity-filter-applied", "Included: minLikes and maxLikes", [T("leastDiggs"), T("mostDiggs")]),
             addon("mobile-filter-sorting-applied", "Included: sortOrder",
                   [T("videoSearchSorting", "notIn", ["MOST_RELEVANT"])]),
         ],
         extras=[
             extra("video-download", "video", "Depends on the Actor version: every row has a videoUrl link"),
             extra("scrape-as-in-country", "result", "Included: proxyCountryCode"),
             extra("comment-dataset-item", "comment", "Included: maxCommentsPerVideo"),
             extra("follower-dataset-item", "follower", "Not offered"),
             extra("transcription-minute", "video minute", "Not offered (TikTok subtitles are included)"),
             extra("ai-video-description", "video second", "Not offered"),
             extra("ai-video-summary", "video second", "Not offered"),
         ]),
    dict(rival="xmolodtsov/tiktok-search-scraper", platform="TikTok", target="deepmine/tiktok-search-api",
         pair="xmolodtsov-tiktok-search-scraper", noun="video",
         priced=[
             addon("popularity-filter", "Included: minLikes, maxLikes, minPlays and maxPlays",
                   [T("minLikes"), T("maxLikes"), T("minPlays"), T("maxPlays")], paid_only=True),
             addon("search-sorting", "Included: sortOrder mostLikes", [T("serverSideSorting", "notIn", ["OFF"])],
                   paid_only=True),
             addon("creator-search-result", "Included: searchMode creators at the same row price",
                   [T("searchMode", "notIn", ["VIDEOS"])], paid_only=True),
         ],
         extras=[
             extra("comment", "comment", "Included: commentsPerPost, up to 100"),
             extra("author-profile", "creator", "Included: includeAuthorProfile"),
             extra("transcript", "transcript", "Included: includeTranscripts"),
             extra("video-download-540p", "video", "Not offered"),
             extra("video-download-720p", "video", "Not offered"),
             extra("video-download-1080p", "video", "Not offered"),
             extra("country-targeting", "result", "Not offered"),
         ]),
    dict(rival="clockworks/tiktok-comments-scraper", platform="TikTok", target="deepmine/tiktok-comments-scraper",
         pair="clockworks-tiktok-comments-scraper", noun="comment"),
    dict(rival="streamers/youtube-scraper", platform="YouTube", target="deepmine/youtube-scraper",
         pair="streamers-youtube-scraper", noun="video",
         priced=[addon("date-filter", "Included: oldestPostDate and newestPostDate", [T("oldestPostDate")],
                       like_for_like=1)],
         extras=[
             extra("ai-video-description", "video", "Not offered"),
             extra("ai-video-summary", "video", "Not offered"),
             extra("transcribeMinute", "video minute", "Not offered (YouTube subtitles are included)"),
         ]),
    dict(rival="pintostudio/youtube-transcript-scraper", platform="YouTube",
         target="deepmine/youtube-transcript-scraper", pair="pintostudio-youtube-transcript-scraper", noun="transcript"),
    dict(rival="curious_coder/linkedin-jobs-scraper", platform="LinkedIn", target="deepmine/linkedin-jobs-search",
         pair="curious-coder-linkedin-jobs-scraper", noun="job"),
    dict(rival="valig/linkedin-jobs-scraper", platform="LinkedIn", target="deepmine/linkedin-jobs-search",
         pair="valig-linkedin-jobs-scraper", noun="job"),
    dict(rival="trudax/reddit-scraper-lite", platform="Reddit", target="deepmine/reddit-scraper",
         pair="trudax-reddit-scraper-lite", noun="result"),
    dict(rival="automation-lab/reddit-scraper", platform="Reddit", target="deepmine/reddit-scraper",
         pair="automation-lab-reddit-scraper", noun="post",
         extras=[extra("comment", "comment", "Comment rows are billed at the same one row price")]),
    dict(rival="junglee/amazon-crawler", platform="Amazon", target="deepmine/amazon-scraper",
         pair="junglee-amazon-crawler", noun="product",
         extras=[
             extra("offer", "offer", "Included: offer data is in the product price"),
             extra("seller", "seller", "Included: seller data is in the product price"),
             extra("deliveryLocation", "delivery location", "Included: countryCode and zipCode"),
         ]),
    dict(rival="apify/facebook-posts-scraper", platform="Facebook", target="deepmine/facebook-posts-scraper",
         pair="apify-facebook-posts-scraper", noun="post",
         priced=[addon("filter-applied", "Included: onlyPostsNewerThan and onlyPostsOlderThan",
                       [T("onlyPostsNewerThan"), T("onlyPostsOlderThan")], like_for_like=1)]),
    dict(rival="apify/facebook-comments-scraper", platform="Facebook", target="deepmine/facebook-comments-scraper",
         pair="apify-facebook-comments-scraper", noun="comment",
         priced=[addon("filter-applied", "Included: onlyCommentsNewerThan", [T("onlyCommentsNewerThan")])]),
    dict(rival="curious_coder/facebook-ads-library-scraper", platform="Meta Ad Library",
         target="deepmine/meta-ad-library", pair="curious-coder-facebook-ads-library-scraper", noun="ad"),
    dict(rival="apify/google-search-scraper", platform="Google Search", target="deepmine/google-search-scraper",
         pair="apify-google-search-scraper", noun="search result", rival_rows_per_unit=10,
         rival_unit="results page",
         extras=[
             extra("ai-overview-scraped", "page with an AI Overview", "Included: includeAiOverview"),
             extra("ads-scraped", "page with ads", "Included: ads come back when Google shows them"),
             extra("ai-mode-result-scraped", "AI Mode answer", "Not offered"),
             extra("perplexity-ai-result-scraped", "Perplexity answer", "Not offered"),
             extra("chatgpt-result-scraped", "ChatGPT answer", "Not offered"),
             extra("copilot-result-scraped", "Copilot answer", "Not offered"),
             extra("gemini-result-scraped", "Gemini answer", "Not offered"),
             extra("lead-scraped", "lead", "Not offered"),
             extra("lead-email-verified", "verified email", "Not offered"),
             extra("website-content-scraped", "page", "Not offered"),
         ]),
]

START_EVENTS = {"actor-start": False, "start": False, "apify-actor-start": True}  # True: billed per GB of memory

# ------------------------------------------------------------------------------- compat pairs (9 new ones)

NOT_OFFERED = "No matching option on {target}; it is left out."


def drop(option, reason):
    return {"from": option, "drop": reason}


GMAPS_DROPS = [
    drop("maximumLeadsEnrichmentRecords", "Employee lead enrichment is not offered. Website emails, phones and social links come with scrapeContacts, which is on by default."),
    drop("leadsEnrichmentDepartments", "Only used by employee lead enrichment, which is not offered."),
    drop("verifyLeadsEnrichmentEmails", "Lead email verification is not offered. verifyEmails checks the format and mail domain of emails found on each website."),
    drop("scrapeTableReservationProvider", "Table reservation provider data is not offered."),
    drop("scrapeOrderOnline", "Online ordering data is not offered."),
    drop("maxQuestions", "Questions and answers are not offered."),
    drop("includeWebResults", "The web results section is not offered."),
    drop("scrapeDirectories", "This switch is not offered."),
]

NEW_PAIRS = {
    "compass-crawler-google-places": {
        "input": {
            "rules": [{"from": "scrapeSocialMediaProfiles", "to": "enrichSocialProfiles", "transform": "anyTrue"}]
            + GMAPS_DROPS + [
                drop("scrapeImageAuthors", "This switch is not offered."),
                drop("enableCompetitorAnalysis", "AI competitor analysis is not offered."),
                drop("maxCompetitorsToAnalyze", "AI competitor analysis is not offered."),
                drop("allPlacesNoSearchAction", "The Scrape all places mode is not offered. Search with searchStringsArray and an area instead."),
            ],
            "shared": "auto",
        },
        "rivalFields": ("lukaskrivka/google-maps-with-contact-details",
                        "compass/crawler-google-places publishes no dataset schema; its place columns are read from lukaskrivka/google-maps-with-contact-details, which documents the same place format"),
        "map": [],
    },
    "lukaskrivka-google-maps-with-contact-details": {
        "input": {
            "rules": [{"from": "scrapeSocialMediaProfiles", "to": "enrichSocialProfiles", "transform": "anyTrue"}] + GMAPS_DROPS,
            "shared": "auto",
        },
        "map": [],
    },
    "compass-google-maps-reviews-scraper": {"input": {"rules": [], "shared": "auto"}, "map": [["rank", "placeRank"]]},
    "apify-instagram-profile-scraper": {
        "input": {"rules": [drop("includeAboutSection", "About-account data (date joined, country of origin) is not offered. Bio, links, category and public contact fields come with includeDetails, which is on by default.")],
                  "shared": "auto"},
        "map": [],
    },
    "xmolodtsov-tiktok-search-scraper": {
        "input": {
            "rules": [
                {"from": "searchMode", "to": "searchMode", "map": {"VIDEOS": "videos", "CREATORS": "creators"}},
                {"from": "maxItems", "to": "maxVideosTotal"},
                {"from": "maxItemsPerKeyword", "to": "maxVideosPerKeyword"},
                {"from": "dateRange", "to": "datePosted", "dropValues": ["ALL"],
                 "map": {"THIS_WEEK": "thisWeek", "THIS_MONTH": "thisMonth", "LAST_3_MONTHS": "3months", "LAST_6_MONTHS": "6months"}},
                {"from": "serverSideSorting", "to": "sortOrder", "dropValues": ["OFF"], "map": {"MOST_LIKED": "mostLikes"}},
                {"from": "sortType", "to": "sortOrder", "map": {"RELEVANCE": "relevance", "MOST_LIKED": "mostLikes", "DATE_POSTED": "mostRecent"}},
                {"from": "maxPostsPerAuthor", "to": "maxVideosPerAuthor"},
                {"from": "includeTranscript", "to": "includeTranscripts"},
                drop("searchCountry", "Searching from another country is not offered."),
                drop("downloadVideos", "Video files are not stored. Every row has a videoUrl link."),
                drop("videoQuality", "Only used with downloadVideos, which is not offered."),
            ],
            "shared": "auto",
            "unknown": "drop",
        },
        "map": [
            ["title", "desc"], ["views", "plays"], ["postPage", "url"], ["searchKeyword", "keyword"],
            ["uniqueId", ["handle", "author"]], ["followerCount", "followers"], ["followingCount", "following"],
            ["heartCount", "authorLikes"], ["signature", ["bio", "authorBio"]], ["avatarLarger", "authorAvatarLarge"],
            ["profileUrl", [["handle", "tiktokProfileUrl"], ["author", "tiktokProfileUrl"]]],
        ],
    },
    "pintostudio-youtube-transcript-scraper": {
        "input": {"rules": [{"from": "videoUrl", "to": "urls", "transform": "toList"},
                            {"from": "targetLanguage", "to": "languages", "transform": "toList"}],
                  "shared": "auto"},
        "map": [["data", "transcript", "pintoSegments"]],
    },
    "apify-facebook-posts-scraper": {
        "input": {"rules": [{"special": "apifyCompatibleOn"}], "shared": "auto"},
        "map": [],
    },
    "apify-facebook-comments-scraper": {"input": {"rules": [], "shared": "auto"}, "map": [["name", "profileName"]]},
    "curious-coder-facebook-ads-library-scraper": {
        "input": {
            "rules": [
                {"from": "urls", "to": "startUrls", "transform": "urlObjects"},
                {"from": "limitPerSource", "to": "maxAdsPerQuery"},
                {"from": "count", "to": "maxAdsPerQuery"},
                {"from": "scrapeAdDetails", "to": "includeAdDetails"},
                {"from": "scrapePageAds.activeStatus", "to": "activeStatus"},
                {"from": "scrapePageAds.sortBy", "to": "sortBy", "map": {"impressions_desc": "impressions", "most_recent": "recent"}},
                {"from": "scrapePageAds.countryCode", "to": "country"},
                {"from": "proxy", "to": "proxyConfiguration"},
                drop("scrapePageAds.period", "Relative periods are not offered. Set dateFrom to a YYYY-MM-DD date instead."),
                drop("runTag", "Run tags are not read by deepmine/meta-ad-library."),
            ],
            "shared": "auto",
        },
        "map": [
            ["page_name", "pageName"], ["ad_library_url", "adLibraryUrl"], ["is_active", "isActive"],
            ["ad_archive_id", "adArchiveId"], ["page_id", "pageId"], ["collation_count", "collationCount"],
            ["ads_count", "adsCount"],
        ],
    },
}


def output_fields(slug):
    build = A[slug]["input"]["build"]
    if A[slug]["outputFields"]:
        return A[slug]["outputFields"], f"dataset schema fields of the live {slug} build {build}"
    if A[slug]["outputViewColumns"]:
        return A[slug]["outputViewColumns"], f"dataset view columns of the live {slug} build {build}"
    if slug in EXTRA_FIELDS:
        return EXTRA_FIELDS[slug]["fields"], EXTRA_FIELDS[slug]["source"]
    raise SystemExit(f"no output columns for {slug}")


def schema_for(target):
    out = {}
    for name, p in A[target]["input"]["props"].items():
        s = {"type": p["type"]}
        for k in ("enum", "min", "max", "itemsEnum"):
            if k in p:
                s[k] = p[k]
        out[name] = s
    return out


def build_new_pair(spec_row, spec):
    rival, target = spec_row["rival"], spec_row["target"]
    rival_props = A[rival]["input"]["props"]
    target_props = A[target]["input"]["props"]
    rules = spec["input"]["rules"]
    handled = {r["from"] for r in rules if "from" in r}
    for r in rules:
        assert "special" in r or r["from"] in rival_props, f"{rival}: rule names unknown field {r.get('from')}"
        if "to" in r:
            assert r["to"] in target_props, f"{target}: rule writes unknown field {r['to']}"
    shared = [k for k in rival_props if k in target_props and k not in handled]
    leftovers = [k for k in rival_props if k not in target_props and k not in handled]
    for k in leftovers:  # every rival option is either mapped, shared or flagged: nothing is dropped silently
        rules.append(drop(k, NOT_OFFERED.format(target=target)))
    ours, ours_source = output_fields(target)
    rival_slug, rival_note = spec.get("rivalFields", (rival, None))
    theirs, theirs_source = output_fields(rival_slug)
    mapped = {m[0] for m in spec["map"]}
    for m in spec["map"]:
        assert m[0] in theirs, f"{rival}: mapped column {m[0]} is not a {rival_slug} column"
        sources = m[1] if isinstance(m[1], list) else [m[1]]
        for s in sources:
            path = s[0] if isinstance(s, list) else s
            assert path in ours, f"{target}: mapped source {path} is not a {target} column"
    keep = [f for f in theirs if f in ours and f not in mapped]
    not_available = [f for f in theirs if f not in ours and f not in mapped]
    pair = {
        "rival": rival,
        "ours": target,
        "input": {"rules": rules, "shared": shared},
        "output": {"keep": keep, "map": spec["map"], "notAvailable": not_available},
        "sources": {"rivalColumns": rival_note or theirs_source, "ourColumns": ours_source},
    }
    return pair


def build():
    pairs = {}
    schemas = dict(BASE["schemas"])
    by_pair = {r["pair"]: r for r in RIVALS}
    for pid, row in by_pair.items():
        if pid in BASE["pairs"]:
            p = json.loads(json.dumps(BASE["pairs"][pid]))
            assert p["rival"].lower() == row["rival"] and p["ours"] == row["target"], pid
            p["sources"] = {"tables": "Preternix drop-in adapter tables, checked against live builds on 2026-12-15"}
        else:
            p = build_new_pair(row, NEW_PAIRS[pid])
        p["rival"] = row["rival"]
        p["rivalId"] = A[row["rival"]]["id"]
        p["oursId"] = A[row["target"]]["id"]
        for t in p.get("targets") or [p["ours"]]:
            if t in A:  # the live form, so new options and allowed values are known here too
                schemas[t] = schema_for(t)
        pairs[pid] = p
    pairs_doc = {"version": "2.0.0", "checked": SNAP.get("schemasFetchedAt", SNAP["fetchedAt"])[:10], "pairs": pairs,
                 "schemas": {k: schemas[k] for k in sorted(schemas)},
                 "schemasChecked": "Live default builds read on " + SNAP.get("schemasFetchedAt", SNAP["fetchedAt"])[:10]}

    entries = []
    for row in RIVALS:
        rival, target = A[row["rival"]], A[row["target"]]
        events = rival["pricing"]["events"]
        primary = [k for k, e in events.items() if e["primary"]]
        assert len(primary) == 1, row["rival"]
        ours_primary = [k for k, e in target["pricing"]["events"].items() if e["primary"]]
        assert ours_primary == ["apify-default-dataset-item"], row["target"]
        for a in row.get("priced", []):
            assert a["event"] in events, f"{row['rival']}: no event {a['event']}"
            for t in a["triggers"]:
                assert t["option"] in rival["input"]["props"], f"{row['rival']}: no option {t['option']}"
            assert a["preternix"].startswith("Included"), f"{row['rival']}: only included add-ons are priced"
        for e in row.get("extras", []):
            assert e["event"] in events, f"{row['rival']}: no event {e['event']}"
        covered = set(primary) | {a["event"] for a in row.get("priced", [])} | {e["event"] for e in row.get("extras", [])}
        starts = [{"event": k, "perGb": START_EVENTS[k]} for k in events if k in START_EVENTS]
        missing = set(events) - covered - {s["event"] for s in starts}
        assert not missing, f"{row['rival']}: events not described: {sorted(missing)}"
        our_extra = [k for k in target["pricing"]["events"] if k != "apify-default-dataset-item"]
        entries.append({
            "rival": row["rival"],
            "rivalApifyName": rival["apifyName"],
            "rivalId": rival["id"],
            "platform": row["platform"],
            "target": row["target"],
            "targetId": target["id"],
            "pair": row["pair"],
            "noun": row["noun"],
            "rivalPrimaryEvent": primary[0],
            "rivalUnit": row.get("rival_unit", row["noun"]),
            "rivalRowsPerUnit": row.get("rival_rows_per_unit", 1),
            "rivalMemoryMbytes": rival["defaultMemoryMbytes"],
            "rivalPlatformUsageExtra": rival["pricing"]["platformUsagePaidByUser"],
            "startEvents": starts,
            "addons": row.get("priced", []),
            "otherCharges": row.get("extras", []),
            "targetOptionalEvents": our_extra,
        })
    catalog = {"version": "2.0.0", "pricesCheckedAt": SNAP["fetchedAt"], "rivals": entries,
               "ours": sorted({e["target"] for e in entries})}
    return catalog, pairs_doc


def dump(obj):
    return json.dumps(obj, indent=1, ensure_ascii=False) + "\n"


if __name__ == "__main__":
    catalog, pairs = build()
    files = {ROOT / "data" / "catalog.json": dump(catalog), ROOT / "compat" / "pairs.json": dump(pairs)}
    if "--check" in sys.argv:
        stale = [str(p.relative_to(ROOT)) for p, text in files.items() if p.read_text(encoding="utf-8") != text]
        if stale:
            raise SystemExit("out of date: " + ", ".join(stale))
        print("catalog.json and pairs.json are up to date")
    else:
        for path, text in files.items():
            path.write_text(text, encoding="utf-8")
        print(f"wrote {len(catalog['rivals'])} rivals and {len(pairs['pairs'])} pairs")
