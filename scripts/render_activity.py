"""Fetch public contribution calendar, validate actual counts, and render SVG.
STATIC=1 renders without animation. --self-test uses synthetic data only in memory.
"""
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

USER = "octotat-bot"
PAPER, INK, ACCENT, GOLD = "#F2EDE3", "#0B0B0D", "#681F32", "#C8B79E"
ROOT = Path(__file__).resolve().parents[1]
TODAY = dt.datetime.now(dt.timezone.utc).date()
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
    url = f"https://github.com/users/{USER}/contributions?from={START}&to={TODAY}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html"})
    with urllib.request.urlopen(req, timeout=45) as response:
        parser = CalendarParser()
        parser.feed(response.read().decode("utf-8"))
    data = {}
    for date, cell in parser.cells.items():
        if not str(START) <= date <= str(TODAY):
            continue
        value = None
        if cell.get("data-count", "").isdigit():
            value = int(cell["data-count"])
        else:
            for candidate in (parser.tips.get(cell.get("id"), ""), cell.get("aria-label", ""), cell.get("title", "")):
                value = count(candidate)
                if value is not None:
                    break
        if value is not None:
            data[date] = value
    expected = {(START + dt.timedelta(days=i)).isoformat() for i in range(365)}
    if set(data) != expected:
        raise RuntimeError(f"Expected 365 exact daily counts; received {len(data)}. Keeping last valid cards.")
    return data

def render(data, start, today, static=False):
    ordered = sorted(data.items())
    total = sum(data.values())
    active = sum(n > 0 for n in data.values())
    best = max(data.values(), default=0)
    streak = 0
    d = today if data.get(str(today), 0) else today - dt.timedelta(days=1)
    while data.get(str(d), 0) > 0:
        streak += 1
        d -= dt.timedelta(days=1)
    monthly = {}
    for day, n in ordered:
        monthly[day[:7]] = monthly.get(day[:7], 0) + n
    peak = max(monthly.values(), default=0)
    css = "" if static else """<style>
    @media(prefers-reduced-motion:no-preference){
      .bar{transform-box:fill-box;transform-origin:center bottom;animation:grow .85s ease both;animation-delay:var(--d)}
      .cell{animation:fade .55s ease both;animation-delay:var(--d)}
      @keyframes grow{from{transform:scaleY(0)}to{transform:scaleY(1)}}
      @keyframes fade{from{opacity:.1}to{opacity:1}}
    }</style>"""
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="460" viewBox="0 0 1040 460" role="img" aria-labelledby="title"><title id="title">{total} public contributions, {active} active days, {streak} day current streak, busiest day {best} contributions</title>{css}',
         f'<rect x=".5" y=".5" width="1039" height="459" rx="15" fill="{PAPER}" stroke="{GOLD}"/>',
         f'<g font-family="Arial,sans-serif" fill="{ACCENT}"><text x="32" y="32" font-size="13" letter-spacing="2">ACTIVITY / ROLLING 365 DAYS</text><text x="1008" y="32" text-anchor="end" font-size="13">PUBLIC DATA · {today.isoformat()}</text></g>']
    for x, value, label in zip((32, 280, 528, 776), (total, active, streak, best), ("CONTRIBUTIONS", "ACTIVE DAYS", "CURRENT STREAK / DAYS", "BUSIEST DAY")):
        p.append(f'<text x="{x}" y="88" font-family="Georgia,serif" font-size="45" fill="{INK}">{value:,}</text><text x="{x}" y="112" font-family="Arial,sans-serif" font-size="13" fill="{ACCENT}" letter-spacing=".6">{label}</text>')
    p.append(f'<path d="M32 130H1008 M32 275H1008" stroke="{GOLD}"/><text x="32" y="155" font-family="Arial,sans-serif" font-size="13" fill="{ACCENT}">MONTHLY CONTRIBUTIONS · EDGE MONTHS MAY BE PARTIAL</text>')
    step = 976 / len(monthly)
    for i, (month, n) in enumerate(monthly.items()):
        x = 32 + i * step
        h = 70 * n / max(peak, 1)
        fill = ACCENT if n == peak and peak else "#BBA0A2"
        if n:
            p.append(f'<rect class="bar" style="--d:{i*.045:.2f}s" x="{x+5:.1f}" y="{239-h:.1f}" width="{step-12:.1f}" height="{h:.1f}" rx="3" fill="{fill}"/>')
        p.append(f'<text x="{x+step/2:.1f}" y="{max(164,232-h):.1f}" text-anchor="middle" font-family="Arial,sans-serif" font-size="12" fill="{INK}">{n}</text><text x="{x+step/2:.1f}" y="257" text-anchor="middle" font-family="Arial,sans-serif" font-size="12" fill="{ACCENT}">{calendar.month_abbr[int(month[5:])]} {month[2:4]}</text>')
    p.append(f'<text x="32" y="299" font-family="Arial,sans-serif" font-size="13" fill="{ACCENT}">CONTRIBUTION CALENDAR</text>')
    first = start - dt.timedelta(days=(start.weekday()+1)%7)
    levels = ("#E3D9CE", "#D4B6BA", "#B87987", "#934457", ACCENT)
    for day, n in ordered:
        date = dt.date.fromisoformat(day)
        week, weekday = divmod((date-first).days, 7)
        level = 0 if n == 0 else min(4, 1 + int(3*n/max(best,1)))
        x, y = 42+week*18, 315+weekday*18
        p.append(f'<rect class="cell" style="--d:{.3+week*.018:.2f}s" x="{x}" y="{y}" width="14" height="14" rx="3" fill="{levels[level]}"><title>{day}: {n} contributions</title></rect>')
    p.append(f'<text x="32" y="451" font-family="Arial,sans-serif" font-size="12" fill="{ACCENT}">Daily counts · public profile visibility · streak may still be active if today is incomplete.</text></svg>')
    return "\n".join(p)

def main():
    if "--self-test" in sys.argv:
        parser = CalendarParser()
        parser.feed('<td id="d1" data-date="2026-12-06" data-level="2"></td><tool-tip for="d1">12 contributions on December 6th.</tool-tip>')
        assert count(parser.tips["d1"]) == 12
        assert count("No contributions on Sunday") == 0
        synthetic = {str(START + dt.timedelta(days=i)): i % 5 for i in range(365)}
        import xml.etree.ElementTree as ET
        ET.fromstring(render(synthetic, START, TODAY, True))
        ET.fromstring(render(synthetic, START, TODAY))
        print("Parser and SVG smoke tests passed; no fixture was written.")
        return
    data = fetch()
    graphic = render(data, START, TODAY, os.environ.get("STATIC") == "1")
    import xml.etree.ElementTree as ET
    ET.fromstring(graphic)
    (ROOT / "cards" / "activity.svg").write_text(graphic, encoding="utf-8")
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data" / "contributions.json").write_text(json.dumps({"from":str(START),"to":str(TODAY),"public_daily_counts":data}, indent=2)+"\n", encoding="utf-8")

if __name__ == "__main__":
    main()
