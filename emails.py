import re
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PAGES = ["", "/contact", "/contact-us", "/about", "/about-us"]
HTTP_HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
JUNK_DOMAINS = ("example.com", "domain.com", "sentry.io", "wixpress.com")
JUNK_ENDINGS = (".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp")


def is_valid(email):
    domain = email.split("@")[1]
    if domain.endswith(JUNK_ENDINGS):
        return False
    return not any(domain == d or domain.endswith("." + d) for d in JUNK_DOMAINS)


def extract_emails(html):
    soup = BeautifulSoup(html, "html.parser")
    emails = set(EMAIL_RE.findall(soup.get_text(" ")))
    for link in soup.select('a[href^="mailto:"]'):
        address = link["href"][len("mailto:"):].split("?")[0].strip()
        if EMAIL_RE.fullmatch(address):
            emails.add(address)
    return {e.lower() for e in emails if is_valid(e)}


def find_emails(website):
    if not website:
        return []
    emails = set()
    for page in PAGES:
        try:
            response = requests.get(urljoin(website, page), headers=HTTP_HEADERS, timeout=10)
        except requests.RequestException:
            continue
        if response.ok and "text/html" in response.headers.get("Content-Type", ""):
            emails |= extract_emails(response.text)
        if emails:
            break
    return sorted(emails)


def add_emails(leads, workers=10):
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = pool.map(find_emails, [lead.get("website") for lead in leads])
    for lead, emails in zip(leads, results):
        lead["emails"] = ", ".join(emails)