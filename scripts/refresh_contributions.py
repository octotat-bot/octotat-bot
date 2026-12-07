"""Refresh public daily contribution JSON; rendering is separate."""
import calendar
import datetime as dt
import html
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import sys
import urllib.request

from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
PROFILE = json.loads((ROOT / "scripts" / "profile.json").read_text())
USER = os.environ.get("GH_USER") or PROFILE["username"]
TODAY = dt.datetime.now(ZoneInfo(PROFILE["timezone"])).date()
START = TODAY - dt.timedelta(days=364)

class CalendarParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.cells, self.tips = {}, {}
        self.tip = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("data-date") and a.get("data-level") is not None:
            self.cells[a["data-date"]] = a
        if tag in ("tool-tip", "tooltip") and a.get("for"):
            self.tip = a["for"]
            self.tips[self.tip] = ""

    def handle_data(self, data):
        if self.tip:
            self.tips[self.tip] += data

    def handle_endtag(self, tag):
        if tag in ("tool-tip", "tooltip"):
            self.tip = None

def count(text):
    if re.search(r"\bno contributions?\b", text, re.I):
        return 0
    m = re.search(r"\b([\d,]+)\s+contributions?\b", text, re.I)
    return int(m.group(1).replace(",", "")) if m else None

def fetch():
    expected = {(START + dt.timedelta(days=i)).isoformat() for i in range(365)}
    data = {}

    def collect(url):
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html"})
        with urllib.request.urlopen(req, timeout=35) as response:
            parser = CalendarParser()
            parser.feed(response.read().decode("utf-8"))
        for date, cell in parser.cells.items():
            if date not in expected:
                continue
            value = None
            if cell.get("data-count", "").isdigit():
                value = int(cell["data-count"])
            else:
                for candidate in (parser.tips.get(cell.get("id"), ""), cell.get("aria-label", ""), cell.get("title", "")):
                    value = count(candidate)
                    if value is not None:
                        break
                if value is None and cell.get("data-level") == "0":
                    value = 0
            if value is not None:
                data.setdefault(date, value)

    base = f"https://github.com/users/{USER}/contributions"
    urls = [f"{base}?from={START}&to={TODAY}", base]
    for year in sorted({START.year, TODAY.year}):
        urls.append(f"{base}?from={year}-01-01&to={year}-12-31")
    for url in urls:
        if len(data) == len(expected):
            break
        try:
            collect(url)
        except (OSError, ValueError) as exc:
            print(f"Calendar request failed: {exc}")
    if len(data) < 300:
        raise RuntimeError(f"Only {len(data)} daily counts recovered; retaining previous card.")
    print(f"Recovered {len(data)} of 365 dates; {sum(data.values())} visible contributions; missing days remain unknown.")
    return data

def main():
    if "--self-test" in sys.argv:
        p=CalendarParser()
        p.feed('<td id="d1" data-date="2026-12-06" data-level="2"></td><tool-tip for="d1">12 contributions on December 6th.</tool-tip>')
        assert count(p.tips["d1"]) == 12 and count("No contributions on Sunday") == 0
        print("Contribution parser test passed")
        return
    data=fetch()
    target=ROOT/"data"/"contributions.json"
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps({"from":str(START),"to":str(TODAY),"unknown_days":365-len(data),"public_daily_counts":dict(sorted(data.items()))},indent=2)+"\n",encoding="utf-8")

if __name__=="__main__":
    main()
