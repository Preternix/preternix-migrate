#!/usr/bin/env bash
# Pull Facebook posts for a page. Store page: https://apify.com/apify/facebook-posts-scraper
curl -sS -X POST "https://api.apify.com/v2/acts/apify~facebook-posts-scraper/runs?token=$APIFY_TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"startUrls":[{"url":"https://www.facebook.com/nasa"}],"resultsLimit":50,"onlyPostsNewerThan":"2026-11-01"}'
