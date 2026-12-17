// Output-column normalizer fidelity: the 11 original pairs replay their golden fixtures exactly, and the 9 new
// pairs map real columns both ways.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readJson } from './helpers.mjs';
import * as c from '../compat/preternix_compat.mjs';

const CASES = readJson('tests/fixtures/adapter-golden/cases.json');
const GOLDEN = readJson('tests/fixtures/adapter-golden/golden.json');

test('embedded tables equal compat/pairs.json and cover 20 Actors', () => {
  assert.deepEqual(c.PAIRS, readJson('compat/pairs.json'));
  assert.equal(c.listPairs().length, 20);
  assert.equal(Object.keys(c.TARGETS).length, 20);
  for (const p of c.listPairs()) assert.match(p.ours, /^deepmine\//);
  assert.deepEqual(c.TARGETS['clockworks/tiktok-scraper'], { rivalId: 'GdWCkxBtKWOsKjdch', target: 'deepmine/tiktok-scraper', targetId: 'vWLDh80tLmggRWba3' });
});

test('the 11 original pairs reproduce their golden fixtures exactly', () => {
  for (const [id, cs] of Object.entries(CASES)) {
    const pair = c.getPair(id);
    const g = GOLDEN[id];
    for (const target of pair.targets || [pair.ours]) {
      const fwd = c.toOurInput(id, cs.rivalInput, { target });
      const back = c.toRivalInput(id, fwd.input, { target });
      assert.deepEqual({ ourInput: fwd.input, ourInputWarnings: fwd.warnings, rivalInputBack: back.input, rivalInputBackWarnings: back.warnings }, g[target], `${id} ${target}`);
    }
    assert.deepEqual(c.toRivalRows(id, cs.ourRows), g.rivalRows, `${id} rivalRows`);
    assert.deepEqual(c.toRivalRows(id, cs.ourRows, { mode: 'merge' }), g.mergeRows, `${id} mergeRows`);
    assert.deepEqual(c.toOurRows(id, cs.rivalRows), g.ourRowsFromRival, `${id} ourRowsFromRival`);
    assert.deepEqual(c.toOurRows(id, cs.rivalRows, { mode: 'merge' }), g.mergeOurRowsFromRival, `${id} mergeOurRowsFromRival`);
    if (cs.apiRows) assert.deepEqual(c.toRivalRows(id, cs.apiRows), g.rivalRowsFromApi, `${id} apiRows`);
  }
  assert.deepEqual(c.toRivalPages(CASES['apify-google-search-scraper'].ourRows), GOLDEN['apify-google-search-scraper'].pages);
});

test('pairFor resolves slugs, tildes, any case, Store URLs and Actor IDs, and rejects others', () => {
  assert.equal(c.pairFor('curious_coder~linkedin-jobs-scraper'), 'curious-coder-linkedin-jobs-scraper');
  assert.equal(c.pairFor('https://apify.com/junglee/Amazon-crawler'), 'junglee-amazon-crawler');
  assert.equal(c.pairFor('h7sDV53CddomktSi5'), 'streamers-youtube-scraper');
  assert.equal(c.pairFor('apify-instagram-scraper'), 'apify-instagram-scraper');
  assert.throws(() => c.pairFor('deepmine/tiktok-scraper'), /No Preternix drop-in/);
});

test('Curious Coder LinkedIn rows keep companyName and the other columns pipelines read', () => {
  const [row] = c.normalizeRows('curious_coder/linkedin-jobs-scraper', [{ jobId: '4012345678', jobUrl: 'https://www.linkedin.com/jobs/view/4012345678', title: 'Data Engineer', company: 'Acme GmbH', companyUrl: 'https://www.linkedin.com/company/acme', location: 'Berlin', description: 'Build pipelines.' }]);
  assert.equal(row.companyName, 'Acme GmbH');
  assert.equal(row.id, '4012345678');
  assert.equal(row.link, 'https://www.linkedin.com/jobs/view/4012345678');
  assert.equal(row.companyLinkedinUrl, 'https://www.linkedin.com/company/acme');
  assert.equal(row.descriptionText, 'Build pipelines.');
});

test('Apify Reels rows get the Reel Scraper column names', () => {
  const [row] = c.normalizeRows('apify/instagram-reel-scraper', [{ reelId: '3830181552961271546', reelUrl: 'https://www.instagram.com/reel/DX7lzTOJ1p6/', likes: 12, comments: 3, plays: 900, shareCount: 4, authorUsername: 'natgeo', postedAt: '2026-11-02T10:00:00Z' }]);
  assert.equal(row.id, '3830181552961271546');
  assert.equal(row.url, 'https://www.instagram.com/reel/DX7lzTOJ1p6/');
  assert.equal(row.likesCount, 12);
  assert.equal(row.videoPlayCount, 900);
  assert.equal(row.sharesCount, 4);
  assert.equal(row.ownerUsername, 'natgeo');
  assert.equal(row.timestamp, '2026-11-02T10:00:00.000Z');
});

test('xmolodtsov TikTok search: rows and input', () => {
  const [video] = c.normalizeRows('xmolodtsov/tiktok-search-scraper', [{ id: '7300000000000000001', desc: 'skincare routine', plays: 5400, likes: 300, url: 'https://www.tiktok.com/@glow/video/7300000000000000001', keyword: 'skincare routine', author: 'glow', followers: 1200 }]);
  assert.deepEqual(
    { title: video.title, views: video.views, postPage: video.postPage, searchKeyword: video.searchKeyword, uniqueId: video.uniqueId, profileUrl: video.profileUrl, followerCount: video.followerCount, likes: video.likes },
    { title: 'skincare routine', views: 5400, postPage: 'https://www.tiktok.com/@glow/video/7300000000000000001', searchKeyword: 'skincare routine', uniqueId: 'glow', profileUrl: 'https://www.tiktok.com/@glow', followerCount: 1200, likes: 300 },
  );
  const job = c.toPreternixInput('xmolodtsov/tiktok-search-scraper', { keywords: ['skincare routine'], maxItems: 500, maxItemsPerKeyword: 250, dateRange: 'THIS_MONTH', sortType: 'MOST_LIKED', minLikes: 1000, includeTranscript: true, downloadVideos: true, searchCountry: 'GB' });
  assert.equal(job.actorId, '1SpIR6vF0cL8oUfaU');
  assert.deepEqual(job.input, { maxVideosTotal: 500, maxVideosPerKeyword: 250, datePosted: 'thisMonth', sortOrder: 'mostLikes', includeTranscripts: true, keywords: ['skincare routine'], minLikes: 1000 });
  assert.deepEqual(job.warnings.map((w) => w.field), ['searchCountry', 'downloadVideos']);
});

test('pintostudio transcripts: data segments and input', () => {
  const [row] = c.normalizeRows('pintostudio/youtube-transcript-scraper', [{ videoId: 'IELMSD2kdmk', transcript: [{ start: 0.417, end: 1.5, duration: 1.083, text: 'Hello' }, { start: 2, end: 3, duration: 1, text: 'world' }] }]);
  assert.deepEqual(row, { data: [{ start: '0.417', dur: '1.083', text: 'Hello' }, { start: '2', dur: '1', text: 'world' }] });
  const back = c.toOurRow('pintostudio-youtube-transcript-scraper', row);
  assert.deepEqual(back, { transcript: [{ start: 0.417, duration: 1.083, text: 'Hello' }, { start: 2, duration: 1, text: 'world' }] });
  const job = c.toPreternixInput('pintostudio/youtube-transcript-scraper', { videoUrl: 'https://www.youtube.com/watch?v=IELMSD2kdmk', targetLanguage: 'es' });
  assert.deepEqual(job.input, { urls: ['https://www.youtube.com/watch?v=IELMSD2kdmk'], languages: ['es'] });
});

test('Facebook pairs: posts ask for the Apify row shape, comments map name', () => {
  const posts = c.toPreternixInput('apify/facebook-posts-scraper', { startUrls: [{ url: 'https://www.facebook.com/nasa' }], resultsLimit: 50, onlyPostsNewerThan: '2026-11-01' });
  assert.deepEqual(posts.input, { apifyCompatible: true, startUrls: [{ url: 'https://www.facebook.com/nasa' }], resultsLimit: 50, onlyPostsNewerThan: '2026-11-01' });
  assert.equal(c.toPreternixInput('apify/facebook-posts-scraper', { apifyCompatible: false }).input.apifyCompatible, false);
  const [comment] = c.normalizeRows('apify/facebook-comments-scraper', [{ profileName: 'Example User', text: 'Nice', likesCount: 2, commentUrl: 'https://www.facebook.com/x', threadingDepth: 0, extra: 1 }]);
  assert.deepEqual(comment, { name: 'Example User', profileName: 'Example User', text: 'Nice', likesCount: 2, commentUrl: 'https://www.facebook.com/x', threadingDepth: 0 });
});

test('Curious Coder Meta ads: snake_case columns and input', () => {
  const [ad] = c.normalizeRows('curious_coder/facebook-ads-library-scraper', [{ adArchiveId: '1234567890', pageName: 'Acme', pageId: '99', isActive: true, adLibraryUrl: 'https://www.facebook.com/ads/library/?id=1234567890', collationCount: 3, adsCount: 5, currency: 'USD' }]);
  assert.deepEqual(ad, { currency: 'USD', page_name: 'Acme', ad_library_url: 'https://www.facebook.com/ads/library/?id=1234567890', is_active: true, ad_archive_id: '1234567890', page_id: '99', collation_count: 3, ads_count: 5 });
  const job = c.toPreternixInput('curious_coder/facebook-ads-library-scraper', { urls: [{ url: 'https://www.facebook.com/ads/library/?q=shoes' }], limitPerSource: 200, count: 500, scrapeAdDetails: true, 'scrapePageAds.sortBy': 'most_recent', 'scrapePageAds.period': 'last7d' });
  assert.deepEqual(job.input, { startUrls: [{ url: 'https://www.facebook.com/ads/library/?q=shoes' }], maxAdsPerQuery: 200, includeAdDetails: true, sortBy: 'recent' });
  assert.deepEqual(job.warnings.map((w) => w.field), ['count', 'scrapePageAds.period']);
});

test('Google Maps: Compass input keeps its names, lead options are flagged, reviews map rank', () => {
  const job = c.toPreternixInput('compass/crawler-google-places', { searchStringsArray: ['dentist'], locationQuery: 'Austin, TX', scrapeContacts: true, placeMinimumStars: 'four', scrapeSocialMediaProfiles: { facebooks: true, instagrams: false }, maximumLeadsEnrichmentRecords: 2, scrapeOrderOnline: true });
  assert.equal(job.actorId, 'tCSAxbHnQ5BBxJOFK');
  assert.equal(job.input.enrichSocialProfiles, true);
  assert.equal(job.input.scrapeContacts, true);
  assert.deepEqual(job.warnings.map((w) => w.field), ['maximumLeadsEnrichmentRecords', 'scrapeOrderOnline']);
  const [review] = c.normalizeRows('compass/google-maps-reviews-scraper', [{ reviewId: 'r1', stars: 5, text: 'Great', placeRank: 2, title: 'Cafe', placeName: 'Cafe' }]);
  assert.deepEqual(review, { text: 'Great', reviewId: 'r1', stars: 5, title: 'Cafe', rank: 2 });
  const [profile] = c.normalizeRows('apify/instagram-profile-scraper', [{ username: 'nasa', followersCount: 98000000, verified: true, private: false, engagementRate: 0.4 }]);
  assert.deepEqual(profile, { username: 'nasa', followersCount: 98000000, private: false, verified: true });
});

test('merge mode keeps every Preternix column and adds the old names', () => {
  const [row] = c.normalizeRows('clockworks/tiktok-scraper', [{ id: '1', likes: 5, plays: 10 }], { mode: 'merge' });
  assert.equal(row.likes, 5);
  assert.equal(row.plays, 10);
  assert.equal(row.id, '1');
});
