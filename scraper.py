import os
from apify_client import ApifyClient

client = ApifyClient(os.environ["APIFY_TOKEN"])


def search_places(query, location, limit=10):
    run_input = {
        "searchStringsArray": [query],
        "locationQuery": location,
        "maxCrawledPlacesPerSearch": limit,
        "language": "en",
    }
    run = client.actor("compass/crawler-google-places").call(run_input=run_input)
    return list(client.dataset(run.default_dataset_id).iterate_items())


def main():
    for place in search_places("dentists", "Austin, Texas"):
        print(
            place.get("title", "-"),
            place.get("phone", "-"),
            place.get("website", "-"),
            place.get("totalScore", "-"),
            place.get("address", "-"),
            sep=" | ",
        )


if __name__ == "__main__":
    main()