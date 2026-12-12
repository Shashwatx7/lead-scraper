import argparse
import os

import gspread
from apify_client import ApifyClient
from dotenv import load_dotenv
from gspread.utils import rowcol_to_a1

from emails import add_website_info
from icebreakers import add_icebreakers

load_dotenv()

client = ApifyClient(os.environ["APIFY_TOKEN"])

HEADERS = ["Name", "Email", "Icebreaker", "Phone", "Website", "Rating", "Address"]
FIELDS = ["title", "emails", "icebreaker", "phone", "website", "totalScore", "address"]


def parse_args():
    parser = argparse.ArgumentParser(description="Scrape Google Maps leads into a Google Sheet.")
    parser.add_argument("queries", help='Comma-separated search terms, e.g. "dentists,orthodontists"')
    parser.add_argument("location", help='e.g. "Austin, Texas"')
    parser.add_argument("--limit", type=int, default=10, help="Max places per search term (default: 10)")
    return parser.parse_args()


def search_places(queries, location, limit):
    run_input = {
        "searchStringsArray": queries,
        "locationQuery": location,
        "maxCrawledPlacesPerSearch": limit,
        "language": "en",
    }
    run = client.actor("compass/crawler-google-places").call(run_input=run_input)
    return list(client.dataset(run.default_dataset_id).iterate_items())


def clean(places):
    seen = set()
    unique = []
    for place in places:
        if place.get("permanentlyClosed"):
            continue
        key = place.get("placeId") or (place.get("title"), place.get("address"))
        if key in seen:
            continue
        seen.add(key)
        if place.get("website"):
            place["website"] = place["website"].split("?")[0]
        unique.append(place)
    return unique


def to_rows(places):
    return [[place.get(field) or "" for field in FIELDS] for place in places]


def write_to_sheet(rows, sheet_id):
    gc = gspread.service_account(filename="credentials.json")
    worksheet = gc.open_by_key(sheet_id).sheet1
    worksheet.clear()
    worksheet.update(values=[HEADERS] + rows, range_name="A1")
    worksheet.format(f"A1:{rowcol_to_a1(1, len(HEADERS))}", {"textFormat": {"bold": True}})
    worksheet.freeze(rows=1)
    worksheet.columns_auto_resize(0, len(HEADERS))


def main():
    args = parse_args()
    queries = [q.strip() for q in args.queries.split(",") if q.strip()]

    places = search_places(queries, args.location, args.limit)
    leads = clean(places)
    add_website_info(leads)
    add_icebreakers(leads)
    write_to_sheet(to_rows(leads), os.environ["SHEET_ID"])

    found = sum(1 for lead in leads if lead["emails"])
    print(f"Found {len(places)} places, wrote {len(leads)} unique open leads, {found} with emails.")


if __name__ == "__main__":
    main()