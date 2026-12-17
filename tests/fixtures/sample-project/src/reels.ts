import { ApifyClient } from 'apify-client';

const REELS_ACTOR = "apify/instagram-reel-scraper";
const ALREADY_SWITCHED = "deepmine/tiktok-scraper";
const RENAME_PROOF = "vWLDh80tLmggRWba3";

export async function reels(client: ApifyClient) {
  const input = {
    username: ["natgeo", "nasa"],
    resultsLimit: 30,
    includeSharesCount: true,
    includeDownloadedVideo: false,
  };
  const run = await client.actor(REELS_ACTOR).call(input);
  const tiktok = await client.actor(ALREADY_SWITCHED).call({ hashtags: ["booktok"] });
  return { run, tiktok, id: RENAME_PROOF };
}
