import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

FEEDS = {
    "Yahoo Finance": "https://feeds.finance.yahoo.com/rss/2.0/headline?s=QQQ&region=US&lang=en-US",
    "CNBC Tech": "https://www.cnbc.com/id/19854910/device/rss/rss.html",
    "Nasdaq": "https://www.nasdaq.com/feed/rssoutbound?category=Markets",
}


POSITIVE = ["beats", "surge", "jumps", "rally", "record", "gains", "upgrade", "growth", "soars", "rises"]
NEGATIVE = ["miss", "falls", "plunge", "drops", "cuts", "downgrade", "lawsuit", "probe", "slump", "layoffs", "tumbles"]


def tag_headline(title):
    """Count keyword hits; more positive than negative -> positive, and so on."""
    text = title.lower()
    score = sum(w in text for w in POSITIVE) - sum(w in text for w in NEGATIVE)
    return "positive" if score > 0 else "negative" if score < 0 else "neutral"


def parse_feed(xml_text, source):
    items = []
    for item in ET.fromstring(xml_text).iter("item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        if not title or not link:
            continue
        try:
            when = parsedate_to_datetime(item.findtext("pubDate")).timestamp()
        except Exception:
            when = 0
        items.append({"time": when, "source": source, "title": title, "link": link,
                      "tag": tag_headline(title)})
    return items


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=8) as r:
        return r.read()


def get_news(limit=30):
    """Newest first. One broken feed must not break the others."""
    items = []
    for source, url in FEEDS.items():
        try:
            items += parse_feed(fetch(url), source)
        except Exception:
            continue
    items.sort(key=lambda i: i["time"], reverse=True)
    return items[:limit]
