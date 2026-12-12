import os
import time

from google import genai
from google.genai import errors

MODEL = "gemini-3.5-flash-lite"

PROMPT = """Write the opening line of a cold email to a local business owner.

Facts:
- Business: {title}
- Category: {category}
- City: {city}
- Google rating: {rating} ({reviews} reviews)
- From their website: {site_summary}

Rules:
- ONE sentence, under 20 words, casual and human, like someone who actually looked at their website.
- Prefer a specific detail from their website: a service, specialty, history, or area they serve.
- Mention the rating only if the website has nothing specific and the rating is 4.5 or higher.
- Use a short, natural version of the business name (e.g. "Kidd Roofing", not the full legal name).
- Never start with "Congratulations", "I saw", "I noticed", or "It is great/impressive".
- Avoid clichés like "no small feat", "keeping up with", "must keep you busy", "takes serious".
- Write grammatically correct, natural English. Don't mention yourself or why you're writing.
- Don't invent facts. No greeting, no pitch, no emojis, no quotes."""


def write_icebreaker(client, lead):
    prompt = PROMPT.format(
        title=lead.get("title") or "",
        category=lead.get("categoryName") or "",
        city=lead.get("city") or "",
        rating=lead.get("totalScore") or "n/a",
        reviews=lead.get("reviewsCount") or 0,
        site_summary=lead.get("site_summary") or "n/a",
    )
    for attempt in range(3):
        try:
            response = client.models.generate_content(model=MODEL, contents=prompt)
            return (response.text or "").strip()
        except errors.APIError as error:
            if error.code != 429 or attempt == 2:
                raise
            time.sleep(30)


def add_icebreakers(leads):
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    for lead in leads:
        try:
            lead["icebreaker"] = write_icebreaker(client, lead)
        except errors.APIError as error:
            print(f"  Skipped icebreaker for {lead.get('title')}: {error}")
            lead["icebreaker"] = ""