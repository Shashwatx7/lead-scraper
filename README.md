# Lead Scraper & AI Enricher

Turn a Google Maps search into a ready-to-use cold outreach list in one command.
**▶ [Watch the 1-minute demo](https://www.youtube.com/watch?v=vgTvuZC6kmE)**

```
python scraper.py "roofing contractors" "Austin, Texas" --limit 20
```

→ A Google Sheet with each business's **name, email, phone, website, rating, address**, and an **AI-written personalised opening line**.

## Example output

| Name | Email | Icebreaker |
|---|---|---|
| Sprauer Roofing | bill***@gmail.com | Handling both insurance claims and full replacements from start to finish makes Sprauer Roofing stand out around Austin. |
| Kidd Roofing | info@kidd*****.com |  Serving both residential and commercial roofs across Austin since 1982 gives Kidd Roofing a rare level of staying power in Central Texas. |

## Features

- **Google Maps search** for any niche and location, with multiple search terms per run
- **Cleans results:** removes duplicates and permanently closed businesses, strips tracking parameters from URLs
- **Email finder:** scans each website's homepage and contact/about pages
- **AI icebreakers:** Gemini writes one specific, human-sounding line per lead using real details from the business's website
- **Exports** to a formatted Google Sheet, plus a local CSV backup

## How it works

1. [Apify](https://apify.com) Google Maps Scraper → business listings
2. `requests` + `BeautifulSoup` → emails and a short website summary (10 sites in parallel)
3. Gemini API → personalised icebreakers
4. `gspread` → Google Sheets

## Setup

Requires Python 3.11+.

```
git clone https://github.com/Shashwatx7/lead-scraper.git
cd lead-scraper
python -m venv venv
venv\Scripts\activate        # Windows (macOS/Linux: source venv/bin/activate)
pip install -r requirements.txt
```

1. Create a `.env` file:
   ```
   APIFY_TOKEN=your-apify-token
   GEMINI_API_KEY=your-gemini-key
   SHEET_ID=your-google-sheet-id
   ```
2. Create a Google Cloud service account, enable the Google Sheets API, and save its JSON key as `credentials.json`.
3. Share your Google Sheet with the service account's email as **Editor**.

## Usage

```
python scraper.py "dentists,orthodontists" "Austin, Texas" --limit 20
python scraper.py --help
```

## Notes

- **Email coverage depends on the niche.** Trades and services often publish emails; medical and dental practices usually use contact forms instead. Every lead still includes phone and website.
- Use the data responsibly and follow cold-email laws (e.g. CAN-SPAM, GDPR) in your target market.

## Tech

Python · Apify · Gemini API · BeautifulSoup · gspread
