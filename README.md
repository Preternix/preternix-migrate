<a href="https://preternix.com"><img src="https://preternix.com/apple-touch-icon.png" alt="Preternix" width="56" height="56"></a>

# preternix-migrate

## Switch from Compass, Clockworks, Streamers or Apify in 10 seconds

**5x to 30x cheaper on the ten jobs below. $0 start fee. No login or cookies.** One command finds the Actor IDs in your project and shows the bill before and after:

```diff
- client.actor("compass/crawler-google-places").call(run_input=run_input)
+ client.actor("tCSAxbHnQ5BBxJOFK").call(run_input=run_input)  # deepmine/google-maps-scraper
```

| Job | You use today | Change to | Starter | Business | Cheaper |
|---|---|---|---:|---:|---:|
| Google Maps places | `compass/crawler-google-places` | [`deepmine/google-maps-scraper`](https://apify.com/deepmine/google-maps-scraper) | $3.00 to **$0.07** | $1.50 to **$0.05** | **30x** |
| Instagram posts | `apify/instagram-scraper` | [`deepmine/instagram-scraper`](https://apify.com/deepmine/instagram-scraper) | $2.30 to **$0.08** | $1.50 to **$0.08** | **18x** |
| TikTok videos | `clockworks/tiktok-scraper` | [`deepmine/tiktok-scraper`](https://apify.com/deepmine/tiktok-scraper) | $3.00 to **$0.17** | $1.70 to **$0.15** | **11x** |
| YouTube videos | `streamers/youtube-scraper` | [`deepmine/youtube-scraper`](https://apify.com/deepmine/youtube-scraper) | $3.00 to **$0.25** | $2.40 to **$0.19** | **11x** |
| LinkedIn jobs | `curious_coder/linkedin-jobs-scraper` | [`deepmine/linkedin-jobs-search`](https://apify.com/deepmine/linkedin-jobs-search) | $1.00 to **$0.055** | $1.00 to **$0.049** | **18x** |
| Facebook posts | `apify/facebook-posts-scraper` | [`deepmine/facebook-posts-scraper`](https://apify.com/deepmine/facebook-posts-scraper) | $4.00 to **$0.45** | $2.00 to **$0.34** | **5x** |
| Facebook comments | `apify/facebook-comments-scraper` | [`deepmine/facebook-comments-scraper`](https://apify.com/deepmine/facebook-comments-scraper) | $2.00 to **$0.15** | $1.40 to **$0.12** | **11x** |
| Meta Ad Library ads | `curious_coder/facebook-ads-library-scraper` | [`deepmine/meta-ad-library`](https://apify.com/deepmine/meta-ad-library) | $0.75 to **$0.13** | $0.75 to **$0.10** | **5x** |
| Reddit posts | `automation-lab/reddit-scraper` | [`deepmine/reddit-scraper`](https://apify.com/deepmine/reddit-scraper) | $1.00 to **$0.07** | $0.60 to **$0.05** | **12x** |
| Amazon products | `junglee/Amazon-crawler` | [`deepmine/amazon-scraper`](https://apify.com/deepmine/amazon-scraper) | $4.00 to **$0.25** | $3.00 to **$0.19** | **15x** |

USD per 1,000 results, Apify Store list prices checked December 24, 2026. "Cheaper" is the smallest gap over the Free, Starter, Scale and Business plans, rounded down, before start fees and add-ons. All 20 supported Actors are in the [full table](#supported-actors-and-snapshot-prices).

Find supported Apify Actor references in source files, n8n workflows and Make blueprints. Compare costs using the bundled Store snapshot, then preview which references will change. The scanner works offline and cannot resolve names assembled at runtime.

The CLI supports 20 source Actors. It flags input options that need attention and provides a helper to map output columns. Check those mappings against sample rows before switching a pipeline.

## Quick start

Use Node.js 18.17 or later. Replace `./my-project` with your project folder. The first `npx` call downloads the package. The commands below read local files and leave them unchanged.

```bash
npx preternix-migrate scan ./my-project
npx preternix-migrate estimate ./my-project --monthly-rows 100000 --plan business
npx preternix-migrate migrate ./my-project
```

Review the proposed changes and commit your current work before running `npx preternix-migrate migrate ./my-project --apply`. By default the first backup of each changed source file is kept as `.bak`.

From a source checkout, replace `npx preternix-migrate` with `node bin/preternix-migrate.mjs` or `python3 preternix_migrate.py` (Python 3.8+). Both use the same bundled prices.

## scan

Walks your project and reports every reference to a supported Actor with its exact `file:line:column`:

```text
Scanned 9 files: 19 references to 14 supported Actors.

.env:2:12  apify/google-search-scraper  [env, code]  apify/google-search-scraper -> deepmine/google-search-scraper (uc5ZtP1Rj3ehlCb5K)
.env:3:37  apify/instagram-scraper  [env, mcp]  apify/instagram-scraper -> deepmine/instagram-scraper (wUmOKV5HV0IaQ4r4d)
.env:3:61  deepmine/reddit-scraper  [env, mcp]  Preternix slug, rename-proof ID is avf0RUdxmNzcfNrQL
config/actors.yaml:2:10  junglee/Amazon-crawler  [yaml, code]  junglee/amazon-crawler -> deepmine/amazon-scraper (GsN8igy4o34xIpKM8)
```

- **Files read:** `.js`, `.mjs`, `.cjs`, `.jsx`, `.ts`, `.tsx`, `.py`, `.ipynb`, `.json` (n8n workflows and Make blueprints are recognized), `.yaml`, `.yml`, `.toml`, `.ini`, `.cfg`, `.conf`, `.env` and `.env.*`, and shell scripts.
- **Skipped:** `node_modules`, `.git`, virtual environments, caches, `.bak` backups, binary files and files over 5 MB.
- **Matched:** `owner/name` and `owner~name` in any letter case, Apify API, Console and Store URLs, and the permanent Actor IDs that n8n and Make store. Look-alikes such as GitHub paths, npm scopes and longer Actor names are left alone.
- **Options:** the input options written next to each reference are read too, so `estimate` can price the add-ons you really use and `migrate` can tell you which options change.

Add `--json` for machine-readable output.

## estimate

Prices each Actor you use now against its Preternix drop-in, line by line:

<!-- BEGIN EXAMPLE_ESTIMATE -->
```text
$ preternix-migrate estimate --actor compass/crawler-google-places --actor clockworks/tiktok-scraper --actor curious_coder/linkedin-jobs-scraper --monthly-rows 100000 --plan business
Preternix switch estimate
Plan: Business | 100,000 rows per Actor per month | 30 runs per month | add-ons: like-for-like
Prices: live Apify Store list prices read 2026-12-25 03:10 UTC

1. compass/crawler-google-places -> deepmine/google-maps-scraper (Actor ID tCSAxbHnQ5BBxJOFK)
   Scraped place                                100,000 places at $1.50 per 1,000                 $150.00
   Add-on: Additional place details scraped     100,000 places at $1.05 per 1,000                 $105.00
   Add-on: Company contacts enrichment          100,000 places at $1.05 per 1,000                 $105.00
   Add-on: Filter applied                       100,000 places at $0.525 per 1,000                 $52.50
   Actor Start (4,096 MB default memory)        30 runs at $0.0002 each                             $0.01
   Current monthly bill                                                                           $412.51
   Preternix: Place                             100,000 places at $0.05 per 1,000                   $5.00
   You save $407.51 a month and $4,890.12 a year (98.8% less, 82.5x lower).
   Base price only, no add-ons: you save $145.01 a month.
   Not counted (billed per use): social-profile-scraped, review-scraped, image-scraped, lead-scraped, lead-email-verified, competitor-analyzed. See --json for each one.

2. clockworks/tiktok-scraper -> deepmine/tiktok-scraper (Actor ID vWLDh80tLmggRWba3)
   Result                                       100,000 videos at $1.70 per 1,000                 $170.00
   Add-on: Date filter                          100,000 videos at $0.60 per 1,000                  $60.00
   Actor start                                  30 runs at $0.001 each                              $0.03
   Current monthly bill                                                                           $230.03
   Preternix: Video                             100,000 videos at $0.15 per 1,000                  $15.00
   You save $215.03 a month and $2,580.36 a year (93.5% less, 15.3x lower).
   Base price only, no add-ons: you save $155.03 a month.
   Not counted (billed per use): video-download, scrape-as-in-country, comment-dataset-item, follower-dataset-item, transcription-minute, ai-video-description, ai-video-summary. See --json for each one.

3. curious_coder/linkedin-jobs-scraper -> deepmine/linkedin-jobs-search (Actor ID 0IXbIKrdAJaQ1rQVM)
   result                                       100,000 jobs at $1.00 per 1,000                   $100.00
   Actor Start (512 MB default memory)          30 runs at $0.000025 each                           $0.00
   Current monthly bill                                                                           $100.00
   Preternix: Job                               100,000 jobs at $0.049 per 1,000                    $4.90
   You save $95.10 a month and $1,141.20 a year (95.1% less, 20.4x lower).

Total for 3 Actors: current $742.54 a month, Preternix $24.90 a month.
You save $717.64 a month and $8,611.68 a year.
Base prices only, no add-ons: you save $395.14 a month.
High volume or custom terms: enterprise@preternix.com
```
<!-- END EXAMPLE_ESTIMATE -->

How the bill is built:

- **Base price:** the Actor's primary charge per result, on your Apify plan (`--plan free`, `starter`, `scale` or `business`).
- **Add-ons:** with a project folder, `--addons auto` (the default) prices the add-ons your own input turns on, such as `scrapeContacts: true` or a date filter. Without a folder, `like-for-like` (the default) counts the add-ons in the table below, which Preternix includes in its one per-row price. Use `--addons none` for base prices only, or name events: `--addons filter-applied,contact-details-scraped`.
- **Only included features are priced.** An add-on is added to your current bill only when the Preternix Actor gives you the same data at no extra charge. Charges that depend on what a run finds (reviews, images, leads, comments, transcript minutes) and features Preternix does not offer are listed by name under "Not counted" instead of being guessed.
- **Start fees:** each Actor's own start event per run (`--runs-per-month`, default 30). Apify's standard start event is billed per GB of the Actor's default memory.
- **Units:** Google Search Results Scraper bills per results page of about 10 results, so 100,000 rows count as 10,000 pages.
- **Rounding:** every line is rounded to the cent and the totals add up the lines you see. Yearly savings are the monthly savings times 12.
- **Paid-plan add-ons:** add-ons that an Actor sells only on paid plans are left out of a Free plan bill, with a note.

Add `--json` for the full invoice, including every add-on that was not counted and what Preternix does instead.

<!-- BEGIN ADDONS -->
| Actor you use now | Add-on events counted in like-for-like mode | Extra per 1,000, Free / Business | On Preternix |
|---|---|---:|---|
| `compass/crawler-google-places` | Add-on: Additional place details scraped (`place-details-scraped`) | $2.00 / $1.05 | Included: scrapePlaceDetailPage is on by default |
| `compass/crawler-google-places` | Add-on: Company contacts enrichment (`contact-details-scraped`) | $2.00 / $1.05 | Included: scrapeContacts is on by default |
| `compass/crawler-google-places` | Add-on: Filter applied (`filter-applied`) | $1.00 / $0.525 | Included: category, name match, rating, website and closed-place filters |
| `lukaskrivka/google-maps-with-contact-details` | Add-on: Additional place details scraped (`place-details-scraped`) | $3.00 / $1.00 | Included: scrapePlaceDetailPage is on by default |
| `lukaskrivka/google-maps-with-contact-details` | Add-on: Company contacts enrichment (`contact-details-scraped`) | $2.50 / $1.00 | Included: scrapeContacts is on by default |
| `clockworks/tiktok-scraper` | Add-on: Date filter (`filter-applied`) | $1.30 / $0.60 | Included: postedAfter, postedBefore and datePosted |
| `streamers/youtube-scraper` | Add-on: Date range for channels (`date-filter`) | $1.30 / $0.60 | Included: oldestPostDate and newestPostDate |
| `apify/facebook-posts-scraper` | Add-on: Date filter (`filter-applied`) | $2.00 / $0.60 | Included: onlyPostsNewerThan and onlyPostsOlderThan |
<!-- END ADDONS -->

## migrate

Dry run by default: prints every change and writes nothing. Add `--apply` to write.

```text
src/leads.js (javascript)
  line 2: compass/crawler-google-places -> deepmine/google-maps-scraper  [compass/crawler-google-places, store-url]
  line 9: compass/crawler-google-places -> tCSAxbHnQ5BBxJOFK  [compass/crawler-google-places, code]
  line 23: clockworks~tiktok-scraper -> vWLDh80tLmggRWba3  [clockworks/tiktok-scraper, rest]

Input options to check (files are not edited for these):
  jobs/pipeline.py:13 count (curious_coder/linkedin-jobs-scraper) RENAME: Write maxResults instead of count.
```

| Where the reference is | What it becomes |
|---|---|
| Code, config, `.env`, n8n and Make fields, `api.apify.com/v2/acts/...` URLs, Console URLs | The Preternix Actor ID, for example `tCSAxbHnQ5BBxJOFK` |
| Store page links (`https://apify.com/...`) and MCP tool lists (`mcp.apify.com?tools=...`) | `deepmine/<name>`, because those pages and tools are addressed by name |
| `deepmine/<name>` references you already have | The Actor ID as well, so they become rename-proof too |

What else it does:

- **Flags input options instead of dropping them.** Each option of the old Actor found in your files is reported as RENAME (write the new name), CONVERT (`toPreternixInput()` converts it for you), LEFT OUT (with the reason: included at no extra charge, or not offered) or NOTE. Option names in your files are never edited automatically.
- **Writes the column normalizer.** `preternix_compat.mjs`, `preternix_compat.py` or both land in your project root (or `--compat-dir`), matching the languages it found. A copy you have edited is kept unless you pass `--force-compat`.
- **Backups and safety.** A `.bak` copy of each changed file is kept (skip with `--no-backup`); an existing `.bak` is never overwritten. Files are written atomically and keep their permissions and line endings.
- **CI friendly.** `--check` exits with code 1 while changes are pending, so a pipeline can fail until the switch is done.
- **Slugs instead of IDs.** `--id-style slug` writes `deepmine/<name>` everywhere.

## Rename-proof Actor IDs

Every Apify Actor has a permanent 17-character Actor ID. Code that calls an Actor by its ID keeps working even if the owner's username or the Actor's name changes later. The Apify API, `apify-client` for JavaScript and Python, the n8n Apify node and the Make Apify module all accept the ID wherever they accept `owner/name`:

```js
import { ApifyClient } from 'apify-client';

const client = new ApifyClient({ token: process.env.APIFY_TOKEN });
const input = { searchStringsArray: ['dentist'], locationQuery: 'Austin, TX', maxCrawledPlacesPerSearch: 5 };
const run = await client.actor('tCSAxbHnQ5BBxJOFK').call(input, { maxTotalChargeUsd: 1 });
```

```bash
curl -X POST "https://api.apify.com/v2/acts/tCSAxbHnQ5BBxJOFK/run-sync-get-dataset-items?maxTotalChargeUsd=1" \
  -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
  -d '{"searchStringsArray": ["dentist"], "locationQuery": "Austin, TX, USA", "maxCrawledPlacesPerSearch": 50}'
```

## Keep your column names: preternix_compat

The generated helper converts a saved input and maps result rows back to the column names your code reads. Run these examples next to the helper files created by `migrate --apply --compat both`. Both examples use a sample result and make no API calls.

```js
import { toPreternixInput, normalizeRows } from './preternix_compat.mjs';

const previous = 'curious_coder/linkedin-jobs-scraper';
const job = toPreternixInput(previous, { keywords: 'data engineer' });
console.log(job.input, job.warnings);
const rows = normalizeRows(previous, [{ company: 'Example' }]);
console.log(rows[0].companyName);
```

```python
from preternix_compat import normalize_rows, to_preternix_input

previous = "apify/instagram-reel-scraper"
job = to_preternix_input(previous, {"username": ["natgeo"]})
print(job["input"], job["warnings"])
rows = normalize_rows(previous, [{"likes": 12}])
print(rows[0]["likesCount"])
```

- Pass the old Actor as `owner/name`, `owner~name`, its Store URL or its Actor ID.
- The default mode returns only the old Actor's columns. `mode: 'merge'` (Python: `mode="merge"`) keeps every Preternix column and adds the old names next to them.
- `warnings` lists every input option that was left out, with the reason.
- All 20 mapping tables are in `compat/pairs.json`. Columns the Preternix Actor does not produce are listed there under `notAvailable`, and each table names the live schema it was built from.

## Supported Actors and snapshot prices

Base price per 1,000 results on the Apify Free and Business plans, read from the public Apify Store on December 24, 2026. Preternix Actors have no start fee and no add-on fees on these rows; see `estimate` for add-ons, start fees and the Starter and Scale plans.

<!-- BEGIN SUPPORTED -->
| Platform | Actor you use now | Preternix drop-in | Preternix Actor ID | Now, Free / Business | Preternix, Free / Business |
|---|---|---|---|---:|---:|
| Google Maps | `compass/crawler-google-places` | [`deepmine/google-maps-scraper`](https://apify.com/deepmine/google-maps-scraper) | `tCSAxbHnQ5BBxJOFK` | $4.00 / $1.50 | **$0.07 / $0.05** |
| Google Maps | `lukaskrivka/google-maps-with-contact-details` | [`deepmine/google-maps-scraper`](https://apify.com/deepmine/google-maps-scraper) | `tCSAxbHnQ5BBxJOFK` | $5.00 / $2.10 | **$0.07 / $0.05** |
| Google Maps | `compass/google-maps-reviews-scraper` | [`deepmine/google-maps-reviews-scraper`](https://apify.com/deepmine/google-maps-reviews-scraper) | `ncYI1IULrE3QcWDZj` | $0.60 / $0.30 | **$0.035 / $0.025** |
| Instagram | `apify/instagram-scraper` | [`deepmine/instagram-scraper`](https://apify.com/deepmine/instagram-scraper) | `wUmOKV5HV0IaQ4r4d` | $2.70 / $1.50 | **$0.08 / $0.08** |
| Instagram | `apify/instagram-reel-scraper` | [`deepmine/instagram-reels-search`](https://apify.com/deepmine/instagram-reels-search) | `snzcjRT2aFXVctn7N` | $2.60 / $1.00 | **$0.65 / $0.49** |
| Instagram | `apify/instagram-profile-scraper` | [`deepmine/instagram-profile-scraper`](https://apify.com/deepmine/instagram-profile-scraper) | `1KZWzXLQKCUEM7zyC` | $2.60 / $1.60 | **$0.49 / $0.45** |
| TikTok | `clockworks/tiktok-scraper` | [`deepmine/tiktok-scraper`](https://apify.com/deepmine/tiktok-scraper) | `vWLDh80tLmggRWba3` | $3.70 / $1.70 | **$0.17 / $0.15** |
| TikTok | `xmolodtsov/tiktok-search-scraper` | [`deepmine/tiktok-search-api`](https://apify.com/deepmine/tiktok-search-api) | `1SpIR6vF0cL8oUfaU` | $0.30 / $0.20 | **$0.15 / $0.12** |
| TikTok | `clockworks/tiktok-comments-scraper` | [`deepmine/tiktok-comments-scraper`](https://apify.com/deepmine/tiktok-comments-scraper) | `ta2wlC3ylMM9Gio8v` | $1.25 / $0.50 | **$0.15 / $0.10** |
| YouTube | `streamers/youtube-scraper` | [`deepmine/youtube-scraper`](https://apify.com/deepmine/youtube-scraper) | `5VwXmeTWZgeo0fxXf` | $4.00 / $2.40 | **$0.25 / $0.19** |
| YouTube | `pintostudio/youtube-transcript-scraper` | [`deepmine/youtube-transcript-scraper`](https://apify.com/deepmine/youtube-transcript-scraper) | `OWaOXhgz5ctv4lyHA` | $10.00 / $10.00 | **$0.39 / $0.29** |
| LinkedIn | `curious_coder/linkedin-jobs-scraper` | [`deepmine/linkedin-jobs-search`](https://apify.com/deepmine/linkedin-jobs-search) | `0IXbIKrdAJaQ1rQVM` | $2.00 / $1.00 | **$0.055 / $0.049** |
| LinkedIn | `valig/linkedin-jobs-scraper` | [`deepmine/linkedin-jobs-search`](https://apify.com/deepmine/linkedin-jobs-search) | `0IXbIKrdAJaQ1rQVM` | $0.40 / $0.28 | **$0.055 / $0.049** |
| Reddit | `trudax/reddit-scraper-lite` | [`deepmine/reddit-scraper`](https://apify.com/deepmine/reddit-scraper) | `avf0RUdxmNzcfNrQL` | $1.80 / $1.00 | **$0.07 / $0.05** |
| Reddit | `automation-lab/reddit-scraper` | [`deepmine/reddit-scraper`](https://apify.com/deepmine/reddit-scraper) | `avf0RUdxmNzcfNrQL` | $1.15 / $0.60 | **$0.07 / $0.05** |
| Amazon | `junglee/amazon-crawler` | [`deepmine/amazon-scraper`](https://apify.com/deepmine/amazon-scraper) | `GsN8igy4o34xIpKM8` | $5.00 / $3.00 | **$0.25 / $0.19** |
| Facebook | `apify/facebook-posts-scraper` | [`deepmine/facebook-posts-scraper`](https://apify.com/deepmine/facebook-posts-scraper) | `XGivOUAkUfVQgA5h9` | $5.00 / $2.00 | **$0.45 / $0.34** |
| Facebook | `apify/facebook-comments-scraper` | [`deepmine/facebook-comments-scraper`](https://apify.com/deepmine/facebook-comments-scraper) | `zr30S8WDFvgRPbIBF` | $2.50 / $1.40 | **$0.15 / $0.12** |
| Meta Ad Library | `curious_coder/facebook-ads-library-scraper` | [`deepmine/meta-ad-library`](https://apify.com/deepmine/meta-ad-library) | `wzZZyjZ3cBiGxpCix` | $0.75 / $0.75 | **$0.13 / $0.10** |
| Google Search | `apify/google-search-scraper` | [`deepmine/google-search-scraper`](https://apify.com/deepmine/google-search-scraper) | `uc5ZtP1Rj3ehlCb5K` | $0.45 / $0.18 | **$0.18 / $0.12** |
<!-- END SUPPORTED -->

Google Search Results Scraper bills per results page ($4.50 Free and $1.80 Business per 1,000 pages of about 10 results); the table shows that price per 1,000 results so both columns use the same unit.

## Where the numbers come from

- **Prices and Actor IDs:** the public Apify Store API, read on December 24, 2026 (`data/live-snapshot.json`). These are list prices per event on each plan. Prices can change, so check each Actor's Store page before you switch.
- **Input options and output columns:** each Actor's live input schema and dataset schema, read on December 24, 2026. Where an Actor publishes no dataset schema, `compat/pairs.json` says which source was used.
- **Platform usage:** Reddit Scraper Lite also bills Apify platform usage to you on top of its result price. `estimate` notes this; that usage is not included in its numbers.
- **Free plan:** Apify includes $5 of usage credit a month. Each Actor's Store page lists its own Free plan limits.
- **Refreshing the data:** `python3 tools/snapshot.py --fetch <dir>` (read-only requests) and `python3 tools/snapshot.py --from-raw <dir>`, then `python3 tools/build_data.py`, `python3 tools/embed_pairs.py` and `python3 tools/readme_tables.py`.

## Tests

```bash
node --test tests/*.test.mjs
python3 -m unittest discover -s tests -p 'test_*.py'
```

The suites scan a sample project with JavaScript, TypeScript, Python, a notebook, an n8n workflow, a Make blueprint, YAML, `.env` and a shell script; check the bill math on all four plans; prove that a dry run writes nothing and that `--apply` is idempotent; replay the column-mapping fixtures; and check that Node.js and Python print the same bytes.

## FAQ

**Does it send my code or data anywhere?**
No. Every command runs on your machine against the bundled price snapshot.

**Will my n8n Apify node keep working?**
Yes. The node stores the Actor ID in its `actorId` field, which becomes the Preternix Actor ID. The display label inside the node may still show the old Actor's name until you pick the Actor again in the node.

**How do I undo a migration?**
Every changed file has a `.bak` copy next to it with the original content. Move it back over the file.

**Does it change my input options?**
No. It reports each one with what to do. Use `toPreternixInput()` to convert a saved input at run time, or apply the RENAME lines by hand.

**Can I price a different volume or plan?**
Yes: `--monthly-rows 1000000 --plan starter`. Rows are counted per Actor.

## High volume

Running 100,000 rows a month or more, or need custom terms? Write to **enterprise@preternix.com** with the Actors you use and your monthly volume.

[Preternix](https://preternix.com). Web data infrastructure and applied compute systems.

## License

[MIT](./LICENSE)
