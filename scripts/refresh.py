"""Daily public Colorado Springs guide. No third-party packages or API keys."""
import hashlib
import json
import re
import time
import sys
import os
from datetime import datetime, date, timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urljoin
from zoneinfo import ZoneInfo

ZONE = ZoneInfo("America/Denver")
DAY = datetime.now(ZONE).date()
TODAY = DAY.isoformat()
FEED = Path("data/events.json")
BASE = "https://www.visitcos.com/events/"
POINT = "38.926735,-104.714341"
NWS = "https://forecast.weather.gov/MapClick.php?lat=38.926735&lon=-104.714341"
AGENT = "ColoradoSpringsFamilyGuide/1.0 (+https://github.com/nbdavisAI123/colorado-springs-family-adventures)"
CACHE = {}


def get(url):
    if url not in CACHE:
        try:
            with urlopen(Request(url, headers={"User-Agent": AGENT}), timeout=10) as response:
                CACHE[url] = response.read(4000000).decode("utf-8", "replace")
        except OSError as error:
            print("::warning::Fetch failed", url, type(error).__name__)
            CACHE[url] = ""
    return CACHE[url]


def weather():
    w = dict(date=TODAY, zip_code="80923", status="unavailable",
             summary="Forecast unavailable. Check the linked forecast.",
             high_f=None, low_f=None, wind=None, precip_percent=None, issued_at=None,
             source_url=NWS, source_name="National Weather Service (80923)")
    try:
        endpoint = json.loads(get("https://api.weather.gov/points/" + POINT))["properties"]["forecast"]
        if not endpoint.startswith("https://api.weather.gov/gridpoints/"):
            raise ValueError()
        props = json.loads(get(endpoint))["properties"]
        periods = [p for p in props["periods"]
                   if datetime.fromisoformat(p["startTime"]).astimezone(ZONE).date() == DAY]
        day = next(p for p in periods if p["isDaytime"])
        night = next((p for p in periods if not p["isDaytime"]), {})
        high = day["temperature"]
        low = night.get("temperature")
        if day["temperatureUnit"] != "F" or night.get("temperatureUnit", "F") != "F" or not -80 <= high <= 140 or (low is not None and not -80 <= low <= high):
            raise ValueError()
        w.update(status="available", high_f=high, low_f=low, summary=day["shortForecast"],
                 wind=" ".join(filter(None, [day.get("windDirection"), day.get("windSpeed")])) or None,
                 precip_percent=(day.get("probabilityOfPrecipitation") or {}).get("value"))
    except (ValueError, TypeError, KeyError, StopIteration, AttributeError):
        print("::warning::No confirmed daytime forecast for 80923")
    w["checked_at"] = datetime.now(ZONE).isoformat(timespec="seconds")
    return w


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.links, self.parts, self.heading = [], [], []
        self.after_heading = []
        self.hidden = self.title = False
        self.feed(html)
        self.text = " ".join(" ".join(self.parts).split())
        self.name = " ".join(" ".join(self.heading).split())

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript"):
            self.hidden = True
        if tag == "h1":
            self.title = True
        if tag == "a":
            link = urljoin(BASE, dict(attrs).get("href") or "")
            if re.fullmatch(re.escape(BASE) + r"[a-z0-9-]+/?", link):
                self.links.append(link)

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript"):
            self.hidden = False
        if tag == "h1":
            self.title = False

    def handle_data(self, value):
        if not self.hidden:
            self.parts.append(value)
            if self.title:
                self.heading.append(value)
            elif self.heading:
                self.after_heading.append(value)


def visitor_event(url, page):
    title = page.name
    if not title or len(title) > 100 or re.search(r"[<>@]|https?://|21\+|adults only|cancel[el]*d|sold out", title, re.I):
        return
    details = " ".join(" ".join(page.after_heading).split())[:1600]
    if not re.search(r"\b(holiday market|zoo|museum|famil\w*|children|kids?|all ages|toddler\w*|storytime|youth|puppet\w*|santa)\b", title + " " + details, re.I):
        return
    if re.search(r"21\+|adults only|cancelled|canceled|sold out|private residence|ages 18|18\+", details, re.I):
        return
    match = re.search(r"([A-Z][a-z]+ \d{1,2}, 20\d\d) (\d{1,2}(?::\d\d)? [AP]M(?: *[–—-] *\d{1,2}(?::\d\d)? [AP]M)?) +(\d{1,5} [\w .'-]{2,64}) *\| *Colorado Springs, CO *\| *(809\d\d)\b", details)
    if not match:
        return
    stamp, hours, street, zipcode = match.groups()
    when = datetime.strptime(stamp, "%B %d, %Y").date()
    if not DAY <= when <= DAY + timedelta(days=120):
        return
    free = bool(re.search(r"Admission: *Free *(?:Map|Website|Event Summary|$)", details, re.I))
    return dict(id="cos-" + hashlib.sha256(url.encode()).hexdigest()[:14], title=title,
                address=f"{street.strip()}, Colorado Springs, CO {zipcode}", venue=street.strip(),
                dates=[when.isoformat()], time=hours, price="Free" if free else "Check listing for pricing",
                min_price=0 if free else None, tags=["Family"], description="Visit Colorado Springs lists this event. Check age limits, availability and registration before visiting.",
                source_url=url, photo_url=url, latitude=None, longitude=None, image=None, verified_on=TODAY)


def refresh(data):
    catalog = json.loads(Path("scripts/venues.json").read_text())
    forecast = weather()
    events = []
    for e in catalog["events"]:
        key = e["id"]
        dates = [x for x in e["dates"] if x >= TODAY]
        park = key in ("park", "garden-of-the-gods")
        if not dates and not park:
            continue
        page = Page(get(e["source_url"]))
        body = page.text.lower()
        if not body or re.search(r"event (?:has been |is )?(?:cancelled|canceled|sold out)", body):
            continue
        if park:
            if key == "park" and "venezia" not in body:
                continue
            if key != "park":
                if "park hours" not in body:
                    continue
                e.update(title="Garden of the Gods scenic outing", time="Daylight recommended · check seasonal park hours",
                         description="Explore the red rock formations by car or on foot. Visitor center hours vary and it closes on Thanksgiving, Christmas and New Year's Day.")
            dates = [(DAY + timedelta(days=i)).isoformat() for i in range(8)]
        elif not any(marker in body for marker in {"market":["december 4-6","16-23"],"santa":["december 20"],"money":["december 22, 2026"],"gym":["december 19"],"disney":["march 25"]}.get(key, [])):
            continue
        if key == "santa" and TODAY == "2026-12-20":
            e.update(time="1–4 PM", description="Visit Santa and Mrs. Claus at Wildlife Mountain. Check for available registration slots.")
        events.append(dict(e, dates=dates, verified_on=TODAY))
    links = list(dict.fromkeys(Page(get(BASE)).links))
    print("VisitCOS event links", len(links))
    categories = {"this-weekend", "annual", "holidays", "live-music-concerts", "free-events"}
    for url in [u for u in links if u.rstrip("/").split("/")[-1] not in categories][:28]:
        if len(events) >= 30 or any(e["source_url"].rstrip("/") == url.rstrip("/") for e in events):
            continue
        time.sleep(0.6)
        try:
            detail = Page(get(url))
            item = visitor_event(url, detail)
        except ValueError:
            continue
        if item and not any(set(e["dates"]) & set(item["dates"]) and
                            (e["title"].casefold() == item["title"].casefold() or
                             e["address"].split()[0] == item["address"].split()[0] and e["address"][-5:] == item["address"][-5:])
                            for e in events):
            print("Matched public listing", url)
            events.append(item)
    if not any(e["id"].startswith("cos-") for e in events):
        print("::warning::No new qualifying Visit COS listings. Check calendar format.")
    if not events:
        raise RuntimeError("No confirmed outings. Keeping prior snapshot.")
    offers = []
    for g in catalog["getaways"]:
        if g["id"] == "chicago" and TODAY <= "2027-12-31":
            page = Page(get(g["source_url"])).text
            if "20% off" in page and "Dec 31 2027" in page:
                offers.append(g)
    data.update(as_of=TODAY, events=sorted(events, key=lambda e:e["dates"][0]), getaways=offers, weather=forecast)
    return data


if __name__ == "__main__":
    print("Refresh check", TODAY, os.getenv("GITHUB_EVENT_NAME", "local"))
    data = json.loads(FEED.read_text())
    if data["as_of"] > TODAY or data["schema_version"] != 1:
        raise ValueError("Unexpected feed version or date")
    if data["as_of"] != TODAY or data["weather"]["status"] != "available" or "--force" in sys.argv:
        result = refresh(data)
        if datetime.now(ZONE).date() != DAY:
            raise RuntimeError("Date changed during refresh")
        FEED.write_text(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n")
    elif os.getenv("GITHUB_EVENT_NAME") == "push":
        preview = refresh(dict(data))
        print("Live source test (preserving today's published feed):",
              len(preview["events"]), "activities,",
              sum(e["id"].startswith("cos-") for e in preview["events"]), "calendar matches,",
              preview["weather"]["status"], "weather")
    print(TODAY, len(data["events"]), "events", data["weather"]["status"])
