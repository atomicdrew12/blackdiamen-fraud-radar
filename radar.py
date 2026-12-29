import truststore
truststore.inject_into_ssl()
import urllib.request
import xml.etree.ElementTree as ET

BANNER = r"""
     /\
    /  \     BLACK DIAMEN FRAUD RADAR
   /    \    Scam threats in your sector
   \    /
    \  /
     \/
"""

FEEDS = {
    "FBI IC3": "https://www.ic3.gov/PSA/RSS",
    "LA County DCBA": "https://dcba.lacounty.gov/feed/",
    "CA Attorney General": "https://oag.ca.gov/news/feed",
    "FBI Los Angeles": "https://www.fbi.gov/feeds/los-angeles-news/rss.xml",
}

FRAUD_WORDS = ["scam", "fraud", "phishing", "swindl", "ponzi", "identity theft",
               "impersonat", "extortion", "money laundering", "counterfeit"]

SCAM_TYPES = {
    "Crypto / investment": ["crypto", "bitcoin", "investment", "ponzi"],
    "Phone / text": ["call", "text", "robocall", "phone"],
    "Identity theft": ["identity", "stolen data", "data breach"],
    "Elder fraud": ["elder", "senior", "older"],
    "Home / contractor": ["contractor", "home", "rent", "housing", "mortgage"],
    "Government impersonation": ["impersonat", "irs", "social security", "police"],
    "Online / email": ["phishing", "email", "online", "website", "cyber"],
}

# Places near Santa Clarita score higher
LOCAL_WORDS = {
    "santa clarita": 5, "valencia": 5, "newhall": 5, "canyon country": 5,
    "san fernando valley": 3, "north hollywood": 3, "palmdale": 3, "lancaster": 3,
    "burbank": 3, "glendale": 3, "pasadena": 3, "gardena": 3, "malibu": 3,
    "long beach": 3, "los angeles": 3, "la county": 3, "california": 1,
}

# Some sources only cover your area, so they start with points
SOURCE_POINTS = {"LA County DCBA": 3, "FBI Los Angeles": 1}


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=20) as response:
        return response.read()


def read_feed(source, url):
    items = []
    root = ET.fromstring(fetch(url))
    for item in list(root.iter("item"))[:25]:
        items.append({
            "source": source,
            "title": (item.findtext("title") or "").strip(),
            "summary": (item.findtext("description") or "").strip(),
            "link": (item.findtext("link") or item.findtext("guid") or "").strip(),
            "date": (item.findtext("pubDate") or "").strip(),
        })
    return items


def is_fraud(item):
    text = (item["title"] + " " + item["summary"]).lower()
    return any(word in text for word in FRAUD_WORDS)


def scam_type(item):
    text = (item["title"] + " " + item["summary"]).lower()
    for name, words in SCAM_TYPES.items():
        if any(word in text for word in words):
            return name
    return "Other fraud"


def local_score(item):
    text = (item["title"] + " " + item["summary"]).lower()
    score = SOURCE_POINTS.get(item["source"], 0)
    score += sum(points for place, points in LOCAL_WORDS.items() if place in text)
    return score


print(BANNER)
threats = []
for source, url in FEEDS.items():
    try:
        for item in read_feed(source, url):
            if is_fraud(item):
                item["type"] = scam_type(item)
                item["score"] = local_score(item)
                threats.append(item)
    except Exception as error:
        print("Could not reach", source, "-", error)

threats.sort(key=lambda t: t["score"], reverse=True)
print(len(threats), "fraud threats detected in your sector")
print()
for t in threats:
    if t["score"] >= 5:
        level = "RED ALERT"
    elif t["score"] >= 3:
        level = "ALERT"
    else:
        level = "WATCH"
    print(level, "|", t["type"], "|", t["source"])
    print("   ", t["title"])
    print("   ", t["link"])
    print()

import csv
with open("threats.csv", "w", newline="") as f:
    fields = ["score", "type", "source", "title", "link", "date"]
    writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(threats)
print("Saved", len(threats), "threats to threats.csv")
