import json, sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin
from urllib.request import Request, urlopen
from urllib.robotparser import RobotFileParser

ARCHIVE = "https://bassdrivearchive.com/6%20-%20Saturday/Full%20Circle%20Show%20-%20Russ%20T/"
AGENT = "full-circle-updater"
OUT = Path("shows.json")

def get(url):
    with urlopen(Request(url, headers={"User-Agent": AGENT}), timeout=30) as r:
        return r.read().decode("utf-8", "replace")

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.found = []
    def handle_starttag(self, tag, attrs):
        href = dict(attrs).get("href") or ""
        if tag == "a" and href.lower().endswith(".mp3"):
            self.found.append(urljoin(ARCHIVE, href))

robots = RobotFileParser()
robots.parse(get(urljoin(ARCHIVE, "/robots.txt")).splitlines())
if not robots.can_fetch(AGENT, ARCHIVE):
    sys.exit("robots.txt does not allow this. Ask the site owner for permission.")

parser = Links()
parser.feed(get(ARCHIVE))
if not parser.found:
    sys.exit("No MP3 links found; leaving shows.json unchanged.")

shows = {s["url"]: s for s in json.loads(OUT.read_text())} if OUT.exists() else {}
for url in parser.found:
    shows[url] = {"name": unquote(url.rsplit("/", 1)[-1]), "url": url}
OUT.write_text(json.dumps(sorted(shows.values(), key=lambda s: s["name"]), indent=1) + "\n")
