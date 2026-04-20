import requests
import xml.etree.ElementTree as ET
from datetime import datetime
import time

FEEDS = [
    {"url": "https://www.armytimes.com/arc/outboundfeeds/rss/",                                                     "name": "Army Times"},
    {"url": "https://www.defensenews.com/arc/outboundfeeds/rss/",                                                   "name": "Defense News"},
    {"url": "https://www.defense.gov/DesktopModules/ArticleCS/RSS.ashx?ContentType=1&Site=945&max=10",              "name": "Defense.gov"},
    {"url": "https://www.ausa.org/rss.xml",                                                                         "name": "AUSA"},
]

_cache = {"items": [], "fetched_at": 0}
CACHE_TTL = 30 * 60

_DATE_FMTS = [
    "%a, %d %b %Y %H:%M:%S %z",
    "%a, %d %b %Y %H:%M:%S GMT",
    "%a, %d %b %Y %H:%M:%S +0000",
    "%Y-%m-%dT%H:%M:%S%z",
    "%Y-%m-%dT%H:%M:%SZ",
]

def _parse_ts(s):
    s = (s or "").strip()
    for fmt in _DATE_FMTS:
        try:
            return datetime.strptime(s, fmt).timestamp()
        except ValueError:
            pass
    return 0

def _format_date(s):
    ts = _parse_ts(s)
    return datetime.fromtimestamp(ts).strftime("%b %-d") if ts else ""

def _parse_feed(feed):
    try:
        r = requests.get(feed["url"], timeout=8,
                         headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        root = ET.fromstring(r.content)
        # RSS 2.0 items or Atom entries
        ns_atom = "http://www.w3.org/2005/Atom"
        items = root.findall(".//item")
        if not items:
            items = root.findall(f".//{{{ns_atom}}}entry")
        results = []
        for item in items:
            title = item.findtext("title") or item.findtext(f"{{{ns_atom}}}title") or ""
            # <link> in RSS 2.0 is a text node; in Atom it's <link href="..."/>
            link = item.findtext("link") or ""
            if not link:
                link_el = item.find(f"{{{ns_atom}}}link")
                if link_el is not None:
                    link = link_el.get("href", "")
            pub = (item.findtext("pubDate") or
                   item.findtext(f"{{{ns_atom}}}published") or
                   item.findtext(f"{{{ns_atom}}}updated") or "")
            title = title.strip()
            link  = link.strip()
            if title and link:
                results.append({
                    "title":  title,
                    "url":    link,
                    "source": feed["name"],
                    "date":   _format_date(pub),
                    "_ts":    _parse_ts(pub),
                })
        return results
    except Exception:
        return []

def get_military_news(force=False):
    now = time.time()
    if not force and _cache["items"] and now - _cache["fetched_at"] < CACHE_TTL:
        return _cache["items"]

    all_items = []
    for feed in FEEDS:
        all_items.extend(_parse_feed(feed))

    all_items.sort(key=lambda x: x["_ts"], reverse=True)
    result = [{k: v for k, v in i.items() if k != "_ts"} for i in all_items[:5]]

    _cache["items"]      = result
    _cache["fetched_at"] = now
    return result
