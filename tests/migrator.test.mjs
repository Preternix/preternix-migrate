// node --test tests/*.test.mjs   (Node.js 18.17+, no packages)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync, existsSync, statSync, chmodSync, rmSync } from 'node:fs';
import { join } from 'node:path';
import { spawnSync } from 'node:child_process';
import { sampleCopy, treeHash, ROOT, SAMPLE, readJson } from './helpers.mjs';
import { RIVALS, SNAPSHOT, findRival, toNano, nanoToCents, fmtCents } from '../lib/catalog.mjs';
import { scanProject, scanText, parseValue, isOn } from '../lib/scan.mjs';
import { estimate, toJson } from '../lib/estimate.mjs';
import { migrateProject, rewriteText } from '../lib/migrate.mjs';
import { run } from '../lib/cli.mjs';

const REQUIRED = [
  'compass/crawler-google-places', 'compass/google-maps-reviews-scraper', 'lukaskrivka/google-maps-with-contact-details',
  'apify/instagram-scraper', 'apify/instagram-reel-scraper', 'apify/instagram-profile-scraper', 'clockworks/tiktok-scraper',
  'xmolodtsov/tiktok-search-scraper', 'clockworks/tiktok-comments-scraper', 'streamers/youtube-scraper',
  'pintostudio/youtube-transcript-scraper', 'curious_coder/linkedin-jobs-scraper', 'valig/linkedin-jobs-scraper',
  'trudax/reddit-scraper-lite', 'automation-lab/reddit-scraper', 'junglee/amazon-crawler', 'apify/facebook-posts-scraper',
  'apify/facebook-comments-scraper', 'curious_coder/facebook-ads-library-scraper', 'apify/google-search-scraper',
];

// Immutable Actor IDs read from the public Apify API on 2026-12-15 (and, for 12 of them, the Preternix MCP catalog).
const TARGET_IDS = {
  'deepmine/google-maps-scraper': 'tCSAxbHnQ5BBxJOFK', 'deepmine/google-maps-reviews-scraper': 'ncYI1IULrE3QcWDZj',
  'deepmine/instagram-scraper': 'wUmOKV5HV0IaQ4r4d', 'deepmine/instagram-reels-search': 'snzcjRT2aFXVctn7N',
  'deepmine/instagram-profile-scraper': '1KZWzXLQKCUEM7zyC', 'deepmine/tiktok-scraper': 'vWLDh80tLmggRWba3',
  'deepmine/tiktok-search-api': '1SpIR6vF0cL8oUfaU', 'deepmine/tiktok-comments-scraper': 'ta2wlC3ylMM9Gio8v',
  'deepmine/youtube-scraper': '5VwXmeTWZgeo0fxXf', 'deepmine/youtube-transcript-scraper': 'OWaOXhgz5ctv4lyHA',
  'deepmine/linkedin-jobs-search': '0IXbIKrdAJaQ1rQVM', 'deepmine/reddit-scraper': 'avf0RUdxmNzcfNrQL',
  'deepmine/amazon-scraper': 'GsN8igy4o34xIpKM8', 'deepmine/facebook-posts-scraper': 'XGivOUAkUfVQgA5h9',
  'deepmine/facebook-comments-scraper': 'zr30S8WDFvgRPbIBF', 'deepmine/meta-ad-library': 'wzZZyjZ3cBiGxpCix',
  'deepmine/google-search-scraper': 'uc5ZtP1Rj3ehlCb5K',
};

const cents = (usd) => BigInt(Math.round(usd * 100));

// ------------------------------------------------------------------------------------------------ catalog

test('catalog covers all 20 required Actors with IDs from the live snapshot', () => {
  assert.equal(RIVALS.length, 20);
  assert.deepEqual(RIVALS.map((r) => r.rival).sort(), [...REQUIRED].sort());
  for (const r of RIVALS) {
    assert.equal(r.rivalId, SNAPSHOT.actors[r.rival].id, r.rival);
    assert.equal(r.targetId, TARGET_IDS[r.target], r.target);
    assert.match(r.rivalId, /^[A-Za-z0-9]{17}$/);
    assert.ok(SNAPSHOT.actors[r.rival].pricing.events[r.rivalPrimaryEvent].primary, r.rival);
    assert.equal(SNAPSHOT.actors[r.rival].isDeprecated, false, `${r.rival} is deprecated`);
  }
});

test('MCP catalog IDs agree with the snapshot for every target it lists', () => {
  const mcpPath = join(ROOT, '..', '..', 'src', 'actors.json');
  if (!existsSync(mcpPath)) return;
  const mcp = JSON.parse(readFileSync(mcpPath, 'utf8'));
  let checked = 0;
  for (const [slug, id] of Object.entries(TARGET_IDS)) {
    if (mcp[slug]) { assert.equal(mcp[slug].id, id, slug); checked += 1; }
  }
  assert.ok(checked >= 10);
});

test('only add-ons Preternix includes are priced, and every rival event is described', () => {
  for (const r of RIVALS) {
    const events = Object.keys(SNAPSHOT.actors[r.rival].pricing.events);
    const described = new Set([r.rivalPrimaryEvent, ...r.addons.map((a) => a.event), ...r.otherCharges.map((o) => o.event), ...r.startEvents.map((s) => s.event)]);
    assert.deepEqual(events.filter((e) => !described.has(e)), [], r.rival);
    for (const a of r.addons) assert.match(a.preternix, /^Included/, `${r.rival} ${a.event}`);
    const ours = Object.entries(SNAPSHOT.actors[r.target].pricing.events).filter(([, e]) => e.primary).map(([k]) => k);
    assert.deepEqual(ours, ['apify-default-dataset-item'], r.target);
  }
});

test('findRival accepts slugs, tildes, any case, URLs and Actor IDs', () => {
  assert.equal(findRival('clockworks~tiktok-scraper').rival, 'clockworks/tiktok-scraper');
  assert.equal(findRival('junglee/Amazon-crawler').rival, 'junglee/amazon-crawler');
  assert.equal(findRival('https://apify.com/compass/Google-Maps-Reviews-Scraper').rival, 'compass/google-maps-reviews-scraper');
  assert.equal(findRival('https://console.apify.com/actors/GdWCkxBtKWOsKjdch').rival, 'clockworks/tiktok-scraper');
  assert.equal(findRival('GdWCkxBtKWOsKjdch').rival, 'clockworks/tiktok-scraper');
  assert.equal(findRival('gdwckxbtkwoskjdch'), null);
  assert.equal(findRival('apify/instagram-scraper-pro'), null);
});

test('money helpers are exact', () => {
  assert.equal(toNano('0.000525'), 525000n);
  assert.equal(toNano('0.00104'), 1040000n);
  assert.equal(toNano('10'), 10_000_000_000n);
  assert.equal(nanoToCents(5_000_000n), 1n);
  assert.equal(nanoToCents(4_999_999n), 0n);
  assert.equal(fmtCents(1234567n), '$12,345.67');
  assert.equal(fmtCents(-5n), '-$0.05');
});

// --------------------------------------------------------------------------------------------------- scan

const EXPECTED_REFS = [
  '.env:2:12 apify/google-search-scraper supported code',
  '.env:3:37 apify/instagram-scraper supported mcp',
  '.env:3:61 deepmine/reddit-scraper preternix-slug mcp',
  'config/actors.yaml:2:10 junglee/Amazon-crawler supported code',
  'config/actors.yaml:5:10 pintostudio/youtube-transcript-scraper supported code',
  'config/actors.yaml:8:10 deepmine/some-future-actor preternix-unknown code',
  'jobs/pipeline.py:7:17 trudax~reddit-scraper-lite supported code',
  'jobs/pipeline.py:11:25 curious_coder/linkedin-jobs-scraper supported code',
  'make/blueprint.json:10:21 GdWCkxBtKWOsKjdch supported code',
  'make/blueprint.json:21:21 XtaWFhbtfxyzqrFmd supported code',
  'notebooks/analysis.ipynb:11:27 apify/instagram-profile-scraper supported code',
  'scripts/fetch-ads.sh:2:65 apify/facebook-posts-scraper supported store-url',
  'scripts/fetch-ads.sh:3:49 apify~facebook-posts-scraper supported rest',
  'src/leads.js:2:28 compass/crawler-google-places supported store-url',
  'src/leads.js:9:35 compass/crawler-google-places supported code',
  'src/leads.js:23:58 clockworks~tiktok-scraper supported rest',
  'src/reels.ts:3:22 apify/instagram-reel-scraper supported code',
  'src/reels.ts:4:27 deepmine/tiktok-scraper preternix-slug code',
  'src/reels.ts:5:23 vWLDh80tLmggRWba3 preternix-id code',
  'workflows/n8n-youtube-and-reviews.json:8:21 h7sDV53CddomktSi5 supported code',
  'workflows/n8n-youtube-and-reviews.json:10:49 streamers/youtube-scraper supported code',
  'workflows/n8n-youtube-and-reviews.json:11:64 h7sDV53CddomktSi5 supported console',
  'workflows/n8n-youtube-and-reviews.json:23:47 compass~Google-Maps-Reviews-Scraper supported rest',
];

test('scan finds every reference with exact file:line:column and skips node_modules, .git and binaries', () => {
  const dir = sampleCopy();
  try {
    const scan = scanProject(dir);
    const got = scan.references.map((r) => `${r.file}:${r.line}:${r.column} ${r.text} ${r.status} ${r.context}`);
    assert.deepEqual(got, EXPECTED_REFS);
    assert.equal(scan.filesScanned, 9);
    assert.ok(!scan.references.some((r) => /node_modules|\.git\/|assets\//.test(r.file)));
    const kinds = Object.fromEntries(scan.files.map((f) => [f.file, f.kind]));
    assert.equal(kinds['workflows/n8n-youtube-and-reviews.json'], 'n8n');
    assert.equal(kinds['make/blueprint.json'], 'make');
    assert.equal(kinds['notebooks/analysis.ipynb'], 'notebook');
    assert.equal(kinds['.env'], 'env');
  } finally { rmSync(dir, { recursive: true, force: true }); }
});

test('scan ignores look-alikes: GitHub paths, longer names and npm scopes', () => {
  const { refs } = scanText([
    'see https://github.com/apify/instagram-scraper',
    "const a = 'apify/instagram-scraper-pro';",
    "import x from '@apify/instagram-scraper';",
    "const b = 'myapify/instagram-scraper';",
    "const c = 'apify/instagram-scraper.git';",
    "const ok = 'APIFY/Instagram-Scraper';",
  ].join('\n'), 'x.js');
  assert.deepEqual(refs.map((r) => `${r.line}:${r.text}`), ['6:APIFY/Instagram-Scraper']);
});

test('scan reads option values from code, YAML, n8n escaped JSON and Make strings', () => {
  const dir = sampleCopy();
  try {
    const scan = scanProject(dir);
    const find = (file, option) => scan.options.find((o) => o.file === file && o.option === option);
    assert.deepEqual(find('workflows/n8n-youtube-and-reviews.json', 'oldestPostDate').value, '30 days');
    assert.equal(find('make/blueprint.json', 'resultsPerPage').value, 100);
    assert.equal(find('make/blueprint.json', 'scrapePageAds.period').status, 'left-out');
    assert.equal(find('src/leads.js', 'scrapeContacts').value, true);
    assert.equal(find('src/leads.js', 'leastDiggs').status, 'rename');
    assert.equal(find('src/leads.js', 'leastDiggs').to, 'minLikes');
    assert.equal(find('jobs/pipeline.py', 'scrapeCompany').value, true);
    assert.equal(find('src/reels.ts', 'includeSharesCount').reason, 'Share counts are already in every row as shareCount, at no extra charge.');
    assert.equal(find('notebooks/analysis.ipynb', 'includeAboutSection').status, 'left-out');
  } finally { rmSync(dir, { recursive: true, force: true }); }
});

test('parseValue and isOn handle literals and leave expressions unknown', () => {
  assert.deepEqual(parseValue(' True,'), { kind: 'bool', value: true });
  assert.deepEqual(parseValue(' \\"7 days\\",'), { kind: 'string', value: '7 days' });
  assert.deepEqual(parseValue(' 1.0'), { kind: 'number', value: 1 });
  assert.equal(isOn(parseValue(' process.env.X')), null);
  assert.equal(isOn(parseValue(" 'all'"), 'notIn', ['all']), false);
  assert.equal(isOn(parseValue(" 'only'"), 'notIn', ['all']), true);
  assert.equal(isOn(parseValue(' []')), false);
  assert.equal(isOn(parseValue(' 0')), false);
});

// ------------------------------------------------------------------------------------------------ estimate

function one(actor, plan, opts = {}) {
  const r = estimate({ rivals: [actor], monthlyRows: 100000, plan, runsPerMonth: 30, ...opts });
  return r.items[0];
}

test('bill math: Clockworks TikTok with date filter on all four plans', () => {
  // result + date filter per video, $0.001 start x 30 runs; Preternix one price per video.
  const expected = {
    free: [370 + 130 + 0.03, 25],
    starter: [300 + 100 + 0.03, 25],
    scale: [230 + 80 + 0.03, 22],
    business: [170 + 60 + 0.03, 19],
  };
  for (const [plan, [rival, ours]] of Object.entries(expected)) {
    const i = one('clockworks/tiktok-scraper', plan);
    assert.equal(i.rivalCents, cents(rival), plan);
    assert.equal(i.ourCents, cents(ours), plan);
  }
});

test('bill math: Compass like-for-like is base + details + contacts + 1 filter + start per GB', () => {
  const free = one('compass/crawler-google-places', 'free');
  assert.equal(free.rivalCents, cents(400 + 200 + 200 + 100 + 0.01)); // 30 x $0.00005 x 4 GB = $0.006
  assert.equal(free.ourCents, cents(7));
  const biz = one('compass/crawler-google-places', 'business');
  assert.equal(biz.rivalCents, cents(150 + 105 + 105 + 52.5 + 0.01));
  assert.equal(biz.ourCents, cents(5));
  const json = toJson(estimate({ rivals: ['compass/crawler-google-places'], monthlyRows: 100000, plan: 'business' }));
  assert.equal(json.actors[0].savings.monthlyUsd, '407.51');
  assert.equal(json.actors[0].savings.annualUsd, '4890.12');
  assert.equal(json.actors[0].savings.timesLower, '82.5');
  assert.equal(json.actors[0].currentBill.baseOnlyMonthlyUsd, '150.01');
});

test('bill math: Google Search bills pages of 10 results; pintostudio is a flat $0.01', () => {
  const g = one('apify/google-search-scraper', 'starter');
  assert.equal(g.lines[0].units, 10000);
  assert.equal(g.rivalCents, cents(25)); // 10,000 pages x $0.0025, start fee rounds to $0.00
  assert.equal(g.ourCents, cents(15));
  for (const plan of ['free', 'starter', 'scale', 'business']) assert.equal(one('pintostudio/youtube-transcript-scraper', plan).rivalCents, cents(1000));
  assert.equal(one('pintostudio/youtube-transcript-scraper', 'business').ourCents, cents(29));
});

test('paid-only add-ons are left out on Free and priced on paid plans', () => {
  const free = one('xmolodtsov/tiktok-search-scraper', 'free', { addons: 'popularity-filter,search-sorting' });
  assert.equal(free.rivalCents, cents(30));
  assert.ok(free.notes.some((n) => n.includes('paid Apify plans only')));
  const starter = one('xmolodtsov/tiktok-search-scraper', 'starter', { addons: 'popularity-filter,search-sorting' });
  assert.equal(starter.rivalCents, cents(25 + 80 + 80));
});

test('auto add-ons come from the options in the scanned project', () => {
  const dir = sampleCopy();
  try {
    const r = estimate({ scan: scanProject(dir), monthlyRows: 100000, plan: 'business' });
    assert.equal(r.addons, 'auto');
    const compass = r.items.find((i) => i.rival === 'compass/crawler-google-places');
    assert.deepEqual(compass.lines.map((l) => `${l.event}x${l.count}`), ['place-scrapedx1', 'contact-details-scrapedx1', 'filter-appliedx2', 'apify-actor-startx1']);
    const reel = r.items.find((i) => i.rival === 'apify/instagram-reel-scraper');
    assert.ok(reel.lines.some((l) => l.event === 'shares-count'));
    const yt = r.items.find((i) => i.rival === 'streamers/youtube-scraper');
    assert.ok(yt.lines.some((l) => l.event === 'date-filter'));
    assert.equal(r.items.length, 14);
  } finally { rmSync(dir, { recursive: true, force: true }); }
});

test('estimate edge cases and errors', () => {
  const zero = one('apify/instagram-scraper', 'business', { monthlyRows: 0, runsPerMonth: 0 });
  assert.equal(zero.rivalCents, 0n);
  assert.throws(() => estimate({ rivals: ['nobody/nothing'] }), /not a supported Actor/);
  assert.throws(() => estimate({ plan: 'platinum' }), /Unknown plan/);
  assert.throws(() => estimate({ addons: 'auto' }), /pass a folder/);
  assert.throws(() => estimate({ addons: 'made-up-event' }), /Unknown add-on/);
  assert.equal(run(['estimate', '--monthly-rows', 'lots']).code, 1);
  assert.equal(run(['estimate', '--plan']).code, 2);
});

test('estimate CLI prints the invoice and the enterprise contact', () => {
  const { code, stdout } = run(['estimate', '--monthly-rows', '100000', '--plan', 'business']);
  assert.equal(code, 0);
  assert.match(stdout, /Total for 20 Actors: current \$[\d,]+\.\d\d a month, Preternix \$[\d,]+\.\d\d a month\./);
  assert.match(stdout, /enterprise@preternix\.com/);
  assert.ok(!/[\u2010-\u2015\u2212]/.test(stdout), 'no dashes');
  const j = JSON.parse(run(['estimate', '--json', '--actor', 'apify/instagram-scraper', '--plan', 'scale']).stdout);
  assert.equal(j.actors[0].preternix.actorId, 'wUmOKV5HV0IaQ4r4d');
  assert.equal(j.actors[0].currentBill.monthlyUsd, '190.00');
  assert.equal(j.actors[0].preternixBill.monthlyUsd, '10.00');
});

// ------------------------------------------------------------------------------------------------- migrate

test('dry run writes nothing; apply rewrites to immutable IDs and keeps .bak originals', () => {
  const dir = sampleCopy();
  try {
    const before = treeHash(dir);
    const dry = migrateProject(dir);
    assert.deepEqual(treeHash(dir), before);
    assert.equal(dry.summary.referencesRewritten, 20);
    const applied = migrateProject(dir, { apply: true });
    assert.equal(applied.summary.referencesRewritten, 20);
    const leads = readFileSync(join(dir, 'src', 'leads.js'), 'utf8');
    assert.match(leads, /client\.actor\('tCSAxbHnQ5BBxJOFK'\)/);
    assert.match(leads, /acts\/vWLDh80tLmggRWba3\/run-sync-get-dataset-items/);
    assert.match(leads, /https:\/\/apify\.com\/deepmine\/google-maps-scraper/);
    assert.match(leads, /github\.com\/apify\/instagram-scraper/);
    assert.match(leads, /apify\/instagram-scraper-pro/);
    assert.equal(readFileSync(join(dir, 'src', 'leads.js.bak'), 'utf8'), readFileSync(join(SAMPLE, 'src', 'leads.js'), 'utf8'));
    assert.match(readFileSync(join(dir, '.env'), 'utf8'), /tools=deepmine\/instagram-scraper,deepmine\/reddit-scraper/);
    assert.match(readFileSync(join(dir, 'src', 'reels.ts'), 'utf8'), /ALREADY_SWITCHED = "vWLDh80tLmggRWba3"/);
    const make = JSON.parse(readFileSync(join(dir, 'make', 'blueprint.json'), 'utf8'));
    assert.deepEqual(make.flow.map((m) => m.mapper.actorId), ['vWLDh80tLmggRWba3', 'wzZZyjZ3cBiGxpCix']);
    const n8n = JSON.parse(readFileSync(join(dir, 'workflows', 'n8n-youtube-and-reviews.json'), 'utf8'));
    assert.equal(n8n.nodes[0].parameters.actorId.value, '5VwXmeTWZgeo0fxXf');
    assert.equal(n8n.nodes[1].parameters.url, 'https://api.apify.com/v2/acts/ncYI1IULrE3QcWDZj/run-sync-get-dataset-items');
    assert.ok(existsSync(join(dir, 'preternix_compat.mjs')) && existsSync(join(dir, 'preternix_compat.py')));
    assert.equal(readFileSync(join(dir, 'node_modules', 'apify-sample', 'index.js'), 'utf8'), "export const A = 'apify/instagram-scraper';\n");
    assert.deepEqual(scanProject(dir).references.filter((r) => r.status === 'supported').map((r) => `${r.file}:${r.line}`), []);
  } finally { rmSync(dir, { recursive: true, force: true }); }
});

test('apply is idempotent: a second run changes no file and --check passes', () => {
  const dir = sampleCopy();
  try {
    migrateProject(dir, { apply: true });
    const once = treeHash(dir);
    const again = migrateProject(dir, { apply: true });
    assert.equal(again.summary.referencesRewritten, 0);
    assert.deepEqual(again.compat.map((c) => c.action), ['unchanged', 'unchanged']);
    assert.deepEqual(treeHash(dir), once);
    assert.equal(run(['migrate', dir, '--check']).code, 0);
  } finally { rmSync(dir, { recursive: true, force: true }); }
});

test('--check fails while changes are pending; --no-backup, --id-style slug and --compat none', () => {
  const dir = sampleCopy();
  try {
    assert.equal(run(['migrate', dir, '--check']).code, 1);
    const r = migrateProject(dir, { apply: true, backup: false, idStyle: 'slug', compat: 'none' });
    assert.equal(r.backups.length, 0);
    assert.equal(r.compat.length, 0);
    assert.ok(!existsSync(join(dir, 'src', 'leads.js.bak')));
    const leads = readFileSync(join(dir, 'src', 'leads.js'), 'utf8');
    assert.match(leads, /client\.actor\('deepmine\/google-maps-scraper'\)/);
    assert.match(leads, /acts\/deepmine~tiktok-scraper\//);
  } finally { rmSync(dir, { recursive: true, force: true }); }
});

test('an edited compat file is kept unless --force-compat', () => {
  const dir = sampleCopy();
  try {
    writeFileSync(join(dir, 'preternix_compat.py'), '# my edits\n');
    const kept = migrateProject(dir, { apply: true });
    assert.equal(kept.compat.find((c) => c.file === 'preternix_compat.py').action, 'kept-yours');
    assert.equal(readFileSync(join(dir, 'preternix_compat.py'), 'utf8'), '# my edits\n');
    const forced = migrateProject(dir, { apply: true, forceCompat: true });
    assert.equal(forced.compat.find((c) => c.file === 'preternix_compat.py').action, 'replace');
    assert.equal(readFileSync(join(dir, 'preternix_compat.py'), 'utf8'), readFileSync(join(ROOT, 'compat', 'preternix_compat.py'), 'utf8'));
  } finally { rmSync(dir, { recursive: true, force: true }); }
});

test('rewrite keeps CRLF line endings, other text and file mode', () => {
  const text = "a = 'apify/instagram-scraper'\r\nb = 'x'\r\n";
  const out = rewriteText(text, 'a.py');
  assert.equal(out.text, "a = 'wUmOKV5HV0IaQ4r4d'\r\nb = 'x'\r\n");
  const dir = sampleCopy();
  try {
    const sh = join(dir, 'scripts', 'fetch-ads.sh');
    chmodSync(sh, 0o755);
    migrateProject(dir, { apply: true });
    assert.equal(statSync(sh).mode & 0o777, 0o755);
  } finally { rmSync(dir, { recursive: true, force: true }); }
});

test('a UTF-8 byte order mark survives a rewrite', () => {
  const dir = sampleCopy();
  try {
    const file = join(dir, 'src', 'bom.js');
    writeFileSync(file, Buffer.concat([Buffer.from([0xef, 0xbb, 0xbf]), Buffer.from("const a = 'apify/instagram-scraper';\n")]));
    migrateProject(dir, { apply: true });
    const bytes = readFileSync(file);
    assert.deepEqual([...bytes.subarray(0, 3)], [0xef, 0xbb, 0xbf]);
    assert.equal(bytes.subarray(3).toString('utf8'), "const a = 'wUmOKV5HV0IaQ4r4d';\n");
  } finally { rmSync(dir, { recursive: true, force: true }); }
});

test('migrate flags options instead of dropping them silently', () => {
  const dir = sampleCopy();
  try {
    const { stdout } = run(['migrate', dir]);
    assert.match(stdout, /src\/leads\.js:16 maximumLeadsEnrichmentRecords \(compass\/crawler-google-places\) LEFT OUT: Employee lead enrichment is not offered\./);
    assert.match(stdout, /jobs\/pipeline\.py:13 count \(curious_coder\/linkedin-jobs-scraper\) RENAME: Write maxResults instead of count\./);
    assert.match(stdout, /config\/actors\.yaml:8 deepmine\/some-future-actor/);
    assert.match(stdout, /dry run \(no files written; add --apply to write\)/);
  } finally { rmSync(dir, { recursive: true, force: true }); }
});

// ------------------------------------------------------------------------------------- Node and Python agree

const python = spawnSync('python3', ['--version']).status === 0;

test('Python CLI prints byte-identical output', { skip: !python && 'python3 not found' }, () => {
  const dir = sampleCopy();
  try {
    const cases = [
      ['scan', dir, '--json'], ['estimate', dir, '--json'], ['estimate', '--plan', 'free'],
      ['estimate', '--actor', 'apify/google-search-scraper', '--plan', 'starter', '--json'], ['list', '--json'],
      ['migrate', dir, '--json'], ['estimate', '--monthly-rows', '1234567', '--plan', 'scale', '--addons', 'none'],
    ];
    for (const args of cases) {
      const py = spawnSync('python3', ['-I', join(ROOT, 'preternix_migrate.py'), ...args], { encoding: 'utf8' });
      const node = run(args);
      assert.equal(py.status, node.code, args.join(' '));
      assert.equal(py.stdout, node.stdout, args.join(' '));
    }
  } finally { rmSync(dir, { recursive: true, force: true }); }
});

test('bundled data is what tools/build_data.py writes', { skip: !python && 'python3 not found' }, () => {
  const r = spawnSync('python3', ['-I', join(ROOT, 'tools', 'build_data.py'), '--check'], { encoding: 'utf8' });
  assert.equal(r.status, 0, r.stderr || r.stdout);
  assert.equal(readJson('data/catalog.json').pricesCheckedAt, SNAPSHOT.fetchedAt);
});

test('ambiguous write flags fail before any file changes', (t) => {
  const dir = sampleCopy();
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const before = treeHash(dir);
  for (const flags of [['--apply=false'], ['--apply', '--check'], ['--apply', '--no-backup=false'],
    ['--apply', 'extra-folder'], ['--apply', '--compat-dir=']]) {
    const result = run(['migrate', dir, ...flags]);
    assert.equal(result.code, 2);
    assert.ok(result.stderr.trim());
    assert.deepEqual(treeHash(dir), before);
  }
});
