"""Nightly jobs: LinkedIn jobs into the warehouse and Reddit brand mentions."""
import os

from apify_client import ApifyClient

client = ApifyClient(os.environ["APIFY_TOKEN"])
REDDIT_ACTOR = "trudax~reddit-scraper-lite"


def linkedin_jobs():
    run = client.actor("curious_coder/linkedin-jobs-scraper").call(run_input={
        "urls": ["https://www.linkedin.com/jobs/search/?keywords=data%20engineer&location=Berlin"],
        "count": 100,
        "scrapeCompany": True,
    })
    rows = client.dataset(run["defaultDatasetId"]).list_items().items
    return [(r["companyName"], r["title"], r["link"]) for r in rows]


def reddit_mentions():
    run = client.actor(REDDIT_ACTOR).call(run_input={"searches": ["acme"], "maxItems": 500, "sort": "new"})
    return client.dataset(run["defaultDatasetId"]).list_items().items
