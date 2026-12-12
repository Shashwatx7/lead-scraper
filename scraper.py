import os

import gspread
from apify_client import ApifyClient

client = ApifyClient(os.environ["APIFY_TOKEN"])

HEADERS = ["Name", "Phone", "Website", "Rating", "Address"]
FIELDS = ["title", "phone", "website", "totalScore", "address"]


def search_places(query, location, limit=10):
    run_input = {
        "searchStringsArray": [query],
        "locationQuery": location,
        "maxCrawledPlacesPerSearch": limit,
        "language": "en",
    }
    run = client.actor("compass/crawler-google-places").call(run_input=run_input)
    return list(client.dataset(run.default_dataset_id).iterate_items())


def to_rows(places):
    return [[place.get(field) or "" for field in FIELDS] for place in places]


def write_to_sheet(rows, sheet_id):
    gc = gspread.service_account(filename="credentials.json")
    worksheet = gc.open_by_key(sheet_id).sheet1
    worksheet.clear()
    worksheet.update(values=[HEADERS] + rows, range_name="A1")
    worksheet.format("A1:E1", {"textFormat": {"bold": True}})
    worksheet.freeze(rows=1)
    worksheet.columns_auto_resize(0, len(HEADERS))


def main():
    places = search_places("dentists", "Austin, Texas")
    write_to_sheet(to_rows(places), os.environ["SHEET_ID"])
    print(f"Wrote {len(places)} places to the sheet.")


if __name__ == "__main__":
    main()