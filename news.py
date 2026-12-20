import requests
from bs4 import BeautifulSoup

# --- Configuration ---
# Change SOURCE to any supported option: "axios", "ap", "bbc", "npr", or "custom"
# For "custom", set CUSTOM_URL and update the scrape_custom() function below.
SOURCE = "axios"
CUSTOM_URL = ""
MAX_HEADLINES = 6

def get_headlines():
    try:
        if SOURCE == "axios":
            try:
                items = scrape_axios()
            except Exception:
                items = []
            return items or scrape_bbc()
        elif SOURCE == "ap":
            return scrape_ap()
        elif SOURCE == "bbc":
            return scrape_bbc()
        elif SOURCE == "npr":
            return scrape_npr()
        elif SOURCE == "custom":
            return scrape_custom()
        else:
            return [{"title": f"Unknown news source: {SOURCE}", "url": "#"}]
    except Exception as e:
        return [{"title": f"Could not load news: {e}", "url": "#"}]

def scrape_axios():
    # Axios AM itself is behind Cloudflare, so use the public Axios RSS feed
    import xml.etree.ElementTree as ET
    r = requests.get("https://api.axios.com/feed/", headers={"User-Agent": "Mozilla/5.0"}, timeout=8)
    root = ET.fromstring(r.content)
    headlines = []
    for item in root.iter("item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        if title and link:
            headlines.append({"title": title, "url": link})
        if len(headlines) >= MAX_HEADLINES:
            break
    return headlines

def scrape_ap():
    r = requests.get("https://apnews.com/", headers={"User-Agent": "Mozilla/5.0"}, timeout=8)
    soup = BeautifulSoup(r.text, "html.parser")
    headlines = []
    for a in soup.select("a[href]"):
        text = a.get_text(strip=True)
        href = a["href"]
        if len(text) > 40 and "/article/" in href:
            url = href if href.startswith("http") else "https://apnews.com" + href
            if not any(h["title"] == text for h in headlines):
                headlines.append({"title": text, "url": url})
        if len(headlines) >= MAX_HEADLINES:
            break
    return headlines

def scrape_bbc():
    r = requests.get("https://www.bbc.com/news", headers={"User-Agent": "Mozilla/5.0"}, timeout=8)
    soup = BeautifulSoup(r.text, "html.parser")
    headlines = []
    for a in soup.select("a[href]"):
        h = a.find(["h2", "h3"])
        text = h.get_text(strip=True) if h else a.get_text(strip=True)
        href = a["href"]
        if len(text) > 25 and "/news/articles/" in href:
            url = href if href.startswith("http") else "https://www.bbc.com" + href
            if not any(h["title"] == text for h in headlines):
                headlines.append({"title": text, "url": url})
        if len(headlines) >= MAX_HEADLINES:
            break
    return headlines

def scrape_npr():
    r = requests.get("https://www.npr.org/sections/news/", headers={"User-Agent": "Mozilla/5.0"}, timeout=8)
    soup = BeautifulSoup(r.text, "html.parser")
    headlines = []
    for a in soup.select("a[href]"):
        text = a.get_text(strip=True)
        href = a["href"]
        if len(text) > 40 and "npr.org" in href:
            if not any(h["title"] == text for h in headlines):
                headlines.append({"title": text, "url": href})
        if len(headlines) >= MAX_HEADLINES:
            break
    return headlines

def scrape_custom():
    # To add your own source:
    # 1. Set SOURCE = "custom" and CUSTOM_URL = "https://your-news-site.com" above
    # 2. Inspect the site's HTML and update the selector below
    r = requests.get(CUSTOM_URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=8)
    soup = BeautifulSoup(r.text, "html.parser")
    headlines = []
    for a in soup.select("a[href]"):  # <-- update selector to match your site
        text = a.get_text(strip=True)
        href = a["href"]
        if len(text) > 40:
            url = href if href.startswith("http") else CUSTOM_URL.rstrip("/") + "/" + href.lstrip("/")
            if not any(h["title"] == text for h in headlines):
                headlines.append({"title": text, "url": url})
        if len(headlines) >= MAX_HEADLINES:
            break
    return headlines
