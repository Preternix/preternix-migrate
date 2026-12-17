// Lead list job: Google Maps places with website contacts, plus a TikTok trend pull.
// Docs: https://apify.com/compass/crawler-google-places
// Source of the client library: https://github.com/apify/instagram-scraper (not an Actor reference)
import { ApifyClient } from 'apify-client';

const client = new ApifyClient({ token: process.env.APIFY_TOKEN });

export async function austinDentists() {
  const run = await client.actor('compass/crawler-google-places').call({
    searchStringsArray: ['dentist'],
    locationQuery: 'Austin, TX, USA',
    maxCrawledPlacesPerSearch: 200,
    scrapeContacts: true,
    placeMinimumStars: '4',
    skipClosedPlaces: true,
    maximumLeadsEnrichmentRecords: 2,
  });
  const { items } = await client.dataset(run.defaultDatasetId).listItems();
  return items.map((p) => ({ name: p.title, rating: p.totalScore, phone: p.phone }));
}

export async function booktok() {
  const res = await fetch('https://api.apify.com/v2/acts/clockworks~tiktok-scraper/run-sync-get-dataset-items', {
    method: 'POST',
    headers: { Authorization: `Bearer ${process.env.APIFY_TOKEN}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({ hashtags: ['booktok'], resultsPerPage: 50, oldestPostDateUnified: '7 days', leastDiggs: 1000 }),
  });
  return res.json();
}

// Not a supported Actor: must be left alone.
export const OTHER = 'apify/instagram-scraper-pro';
