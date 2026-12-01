"""Fetch the ArtStation RSS feed and write assets/data/artstation.json for the homepage.

ArtStation's RSS has no CORS header, so the browser can't read it directly;
this runs server-side (GitHub Action) and the homepage reads the JSON instead.
Output is deterministic (no timestamps) so the file only changes when the feed does.
"""

import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

FEED_URL = "https://www.artstation.com/snopants.rss"
OUT_PATH = Path(__file__).resolve().parents[2] / "assets" / "data" / "artstation.json"
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/130.0 Safari/537.36"
)
CONTENT_NS = {"content": "http://purl.org/rss/1.0/modules/content/"}
TITLE_SUFFIX = re.compile(r"\s+by Andrew De Spain$", re.IGNORECASE)
IMG_SRC = re.compile(r"<img[^>]+src=[\"']([^\"']+)[\"']", re.IGNORECASE)
FALLBACK_DATE = datetime(1970, 1, 1, tzinfo=timezone.utc).isoformat()


def fetch_feed(url):
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


def first_image(html):
    for src in IMG_SRC.findall(html or ""):
        if src.startswith("https://"):
            return src
    return None


def parse_date(text):
    """UTC ISO date; a missing or malformed pubDate sorts last instead of aborting the update."""
    try:
        return parsedate_to_datetime(text).astimezone(timezone.utc).isoformat()
    except (TypeError, ValueError):
        return FALLBACK_DATE


def parse_item(item):
    link = (item.findtext("link") or "").strip()
    image = first_image(item.findtext("content:encoded", namespaces=CONTENT_NS))
    if not link.startswith("https://www.artstation.com/") or not image:
        return None
    title = TITLE_SUFFIX.sub("", (item.findtext("title") or "").strip()) or "Untitled"
    date = parse_date(item.findtext("pubDate"))
    return {
        "title": title,
        "link": link,
        "image": image,
        "thumb": image.replace("/large/", "/small/", 1),
        "date": date,
    }


def parse_feed(xml_bytes):
    root = ET.fromstring(xml_bytes)
    items = [parse_item(item) for item in root.iter("item")]
    items = [item for item in items if item]
    return sorted(items, key=lambda item: item["date"], reverse=True)


def main():
    items = parse_feed(fetch_feed(FEED_URL))
    if not items:
        sys.exit("No usable items in feed; keeping the existing JSON.")
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    payload = {"source": FEED_URL, "items": items}
    OUT_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {len(items)} items to {OUT_PATH}")


if __name__ == "__main__":
    main()
