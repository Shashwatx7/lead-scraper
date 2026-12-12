import argparse
import csv
import os
import sys

import gspread
from apify_client import ApifyClient
from dotenv import load_dotenv
from gspread.utils import rowcol_to_a1

from emails import add_website_info
from icebreakers import add_icebreakers

load_dotenv()

REQUIRED_ENV = ["APIFY_TOKEN", "GEMINI_API_KEY", "SHEET_ID"]
CREDENTIALS_FILE = "credentials.json"
BACKUP_FILE = "leads.csv"

HEADERS = ["Name", "Email", "Icebreaker", "Phone", "Website", "Rating", "Address"]
FIELDS = ["title", "emails", "icebreaker", "phone", "website", "totalScore", "address"]


def parse_args():
    parser = argparse.ArgumentParser(description="Scrape Google Maps leads into a Google Sheet.")
    parser.add_argument("queries", help='Comma-separated search terms, e.g. "dentists,orthodontists"')
    parser.add_argument("location", help='e.g. "Austin, Texas"')
    parser.add_argument("--limit", type=int, default=10, help="Max places per search term (default: 10)")
    return parser.parse_args()


def check_setup():
    missing = [name for name in REQUIRED_ENV if not os.environ.get(name)]
    if missing:
        sys.exit(f"Missing in .env: {', '.join(missing)}")
    if not os.path.exists(CREDENTIALS_FILE):
        sys.exit(f"Missing {CREDENTIALS_FILE} (Google service account key).")


def search_places(queries, location, limit):
    client = ApifyClient(os.environ["APIFY_TOKEN"])
    run_input = {
        "searchStringsArray": queries,
        "locationQuery": location,
        "maxCrawledPlacesPerSearch": limit,
        "language": "en",
    }
    run = client.actor("compass/crawler-google-places").call(run_input=run_input)
    if run is None:
        sys.exit("Apify run failed. Check the Runs page in Apify Console.")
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


def save_csv(rows, path=BACKUP_FILE):
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(HEADERS)
        writer.writerows(rows)


def write_to_sheet(rows, sheet_id):
    gc = gspread.service_account(filename=CREDENTIALS_FILE)
    worksheet = gc.open_by_key(sheet_id).sheet1
    worksheet.clear()
    worksheet.update(values=[HEADERS] + rows, range_name="A1")
    worksheet.format(f"A1:{rowcol_to_a1(1, len(HEADERS))}", {"textFormat": {"bold": True}})
    worksheet.freeze(rows=1)
    worksheet.columns_auto_resize(0, len(HEADERS))


def main():
    args = parse_args()
    check_setup()
    queries = [q.strip() for q in args.queries.split(",") if q.strip()]
    if not queries:
        sys.exit("Give at least one search term.")

    print("Searching Google Maps...")
    places = search_places(queries, args.location, args.limit)
    leads = clean(places)
    if not leads:
        sys.exit("No open places found. Try a different search term or location.")

    print(f"Scanning {len(leads)} websites for emails...")
    add_website_info(leads)

    print("Writing icebreakers...")
    add_icebreakers(leads)

    rows = to_rows(leads)
    save_csv(rows)
    write_to_sheet(rows, os.environ["SHEET_ID"])

    found = sum(1 for lead in leads if lead["emails"])
    print(f"Done: {len(leads)} leads ({found} with emails). Saved to Google Sheets and {BACKUP_FILE}.")


if __name__ == "__main__":
    main()