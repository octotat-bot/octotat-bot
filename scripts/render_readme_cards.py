#!/usr/bin/env python3
"""
Render animated SVG cards for the GitHub profile README (midnight black + burgundy).

Reads : scripts/profile.json, data/contributions.json, data/pinned.json, fonts/*.woff
Writes: cards/*.svg and README.md

STATIC=1 python scripts/render_readme_cards.py   -> no animations (final frame), for screenshots
"""
import base64, datetime as dt, html, io, json, os
from pathlib import Path
import xml.etree.ElementTree as ET
from collections import OrderedDict

STATIC = os.environ.get("STATIC") == "1"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)

CFG = json.load(open(P("scripts", "profile.json")))
DATA = json.load(open(P("data", "contributions.json")))
try:
    PINNED = json.load(open(P("data", "pinned.json")))
except FileNotFoundError:
    PINNED = []

USER = CFG["username"]

# ---------- palette ----------
BG = "#0b0a0d"
CARD = "#121014"
BORDER = "#2a1a20"
INK = "#f3ece9"
MUTE = "#8d8286"
BURG = "#8c1d3f"
BURG_HI = "#d4425f"
BURG_DEEP = "#4a1223"
HEAT = ["#1a1317", "#4a1223", "#7a1e35", "#a8284a", "#e0475f"]

e = html.escape


# ---------- fonts (subset + base64) ----------
def font_face(family, file, weight=400, style="normal"):
    path = P("fonts", file)
    if not os.path.exists(path):
        raise SystemExit(f"missing {path} - run scripts/fetch_fonts.py first")
    try:
        from fontTools import subset
        from fontTools.ttLib import TTFont

        opts = subset.Options()
        opts.flavor = "woff"
        opts.layout_features = ["*"]
        opts.name_IDs = [1, 2]
        font = TTFont(path)
        sub = subset.Subsetter(opts)
        sub.populate(unicodes=list(range(0x20, 0x7F)) + [0xB7, 0x2014, 0x2019, 0x2022])
        sub.subset(font)
        buf = io.BytesIO()
        font.flavor = "woff"
        font.save(buf)
        raw = buf.getvalue()
    except Exception:  # fontTools missing -> embed as-is
        raw = open(path, "rb").read()
    b64 = base64.b64encode(raw).decode()
    return (
        f"@font-face{{font-family:'{family}';font-weight:{weight};font-style:{style};"
        f"src:url(data:font/woff;base64,{b64}) format('woff')}}"
    )


FONT_SPECS = {
    "serif": ("Instrument Serif", "serif-400.woff", 400, "normal"),
    "serifi": ("Instrument Serif", "serif-400i.woff", 400, "italic"),
    "s4": ("Geist", "sans-400.woff", 400, "normal"),
    "s6": ("Geist", "sans-600.woff", 600, "normal"),
}
_FONT_CACHE = {}


def fonts_css(*keys):
    out = []
    for k in keys:
        if k not in _FONT_CACHE:
            _FONT_CACHE[k] = font_face(*FONT_SPECS[k])
        out.append(_FONT_CACHE[k])
    return "".join(out)


BASE_CSS = """
text{font-family:'Geist',system-ui,sans-serif}
.serif{font-family:'Instrument Serif',Georgia,serif}
.o{transform-box:fill-box;transform-origin:center}
.ob{transform-box:fill-box;transform-origin:50% 100%}
@keyframes rise{from{opacity:0;transform:translateY(22px)}to{opacity:1;transform:none}}
@keyframes fade{from{opacity:0}to{opacity:1}}
@keyframes grow{from{transform:scaleY(0)}to{transform:scaleY(1)}}
@keyframes pop{0%{opacity:0;transform:scale(.2)}70%{opacity:1;transform:scale(1.18)}100%{opacity:1;transform:scale(1)}}
@keyframes swing{0%{opacity:0;transform:translateY(46px) rotate(-5deg)}65%{opacity:1;transform:translateY(-7px) rotate(1deg)}100%{opacity:1;transform:none}}
@keyframes ring{0%{opacity:.8;transform:scale(.15)}100%{opacity:0;transform:scale(1)}}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.25}}
@keyframes nudge{0%,100%{transform:translateX(0)}50%{transform:translateX(4px)}}
@keyframes sweep{0%{transform:translateX(-260px)}35%,100%{transform:translateX(1100px)}}
@keyframes breathe{0%,100%{transform:scale(1)}50%{transform:scale(1.04)}}
@keyframes show{0%{opacity:1}98%{opacity:1}100%{opacity:0}}
@keyframes appear{from{opacity:0}to{opacity:1}}
.c{animation:pop .45s cubic-bezier(.2,.8,.2,1) var(--d,0s) both}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""
if STATIC:
    BASE_CSS = BASE_CSS.split("@keyframes")[0] + "*{animation:none!important}"


def anim(name, dur, delay, ease="cubic-bezier(.2,.8,.2,1)", loop=False):
    if STATIC:
        return ""
    it = " infinite" if loop else ""
    fill = "" if loop else " both"
    return f"animation:{name} {dur}s {ease} {delay}s{it}{fill};"


def svg(w, h, body, defs="", title="", fonts=("serif", "s4")):
    t = f"<title>{e(title)}</title>" if title else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="{e(title)}">{t}<defs><style>{fonts_css(*fonts)}{BASE_CSS}</style>{defs}</defs>{body}</svg>'
    )


def card_bg(w, h, r=22):
    return f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="{r}" fill="{CARD}" stroke="{BORDER}"/>'


# ---------- stats ----------
def compute_stats():
    days = sorted(DATA["days"], key=lambda d: d["date"])
    counts = [d["contributionCount"] for d in days]
    active = sum(1 for c in counts if c > 0)

    longest = run = 0
    for c in counts:
        run = run + 1 if c > 0 else 0
        longest = max(longest, run)

    cur = 0
    i = len(counts) - 1
    if i >= 0 and counts[i] == 0:
        i -= 1  # today may not have commits yet
    while i >= 0 and counts[i] > 0:
        cur += 1
        i -= 1

    busiest = max(days, key=lambda d: d["contributionCount"]) if days else {"date": "1970-01-01", "contributionCount": 0}
    bd = dt.date.fromisoformat(busiest["date"])

    months = OrderedDict()
    for d in days:
        months[d["date"][:7]] = months.get(d["date"][:7], 0) + d["contributionCount"]
    months = list(months.items())

    return {
        "days": days,
        "total": sum(counts),
        "active_days": active,
        "longest_streak": longest,
        "current_streak": cur,
        "busiest_n": busiest["contributionCount"],
        "busiest_label": f"{bd.day} {bd.strftime('%b')}",
        "months": [(dt.date.fromisoformat(k + "-01").strftime("%b"), v) for k, v in months],
        "repos": DATA.get("repos", 0),
    }


S = compute_stats()


# ---------- hero ----------
def hero():
    W, H = 900, 330
    d = ""  # no extra defs
    defs = f"""
    <clipPath id="cardclip"><rect width="{W}" height="{H}" rx="22"/></clipPath>
    <clipPath id="nm"><text x="44" y="236" class="serif" font-size="104" font-style="italic">{e(CFG['line2'])}</text></clipPath>
    <radialGradient id="glow" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="{BURG}" stop-opacity=".55"/><stop offset="1" stop-color="{BURG}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="shine" x1="0" x2="1">
      <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#ffd6dd" stop-opacity=".95"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>"""
    b = card_bg(W, H)
    b += f'<g clip-path="url(#cardclip)">'
    b += f'<circle cx="760" cy="150" r="260" fill="url(#glow)"/>'
    rings = [] if os.path.isfile(P("assets", "ascii-portrait.txt")) else [(90, .35), (150, .22), (215, .14), (290, .08)]
    for i, (r, op) in enumerate(rings):
        b += (
            f'<circle class="o" cx="760" cy="150" r="{r}" fill="none" stroke="{BURG_HI}" stroke-opacity="{op}" '
            f'style="{anim("breathe", 7 + i, i * .6, "ease-in-out", True)}"/>'
        )
    b += "</g>"
    # status
    b += f'<circle cx="52" cy="48" r="5" fill="{BURG_HI}" style="{anim("pulse", 1.8, 0, "ease-in-out", True)}"/>'
    b += (
        f'<text x="66" y="53" font-size="13" font-weight="600" letter-spacing="2" fill="{MUTE}" '
        f'style="{anim("fade", .8, .1)}">{e(CFG["status"].upper())}</text>'
    )
    # name
    b += (
        f'<text class="serif o" x="44" y="142" font-size="104" fill="{INK}" '
        f'style="{anim("rise", .9, .25)}">{e(CFG["line1"])}</text>'
    )
    b += (
        f'<g style="{anim("rise", .9, .45)}" class="o">'
        f'<text class="serif" x="44" y="236" font-size="104" font-style="italic" fill="{BURG_HI}">{e(CFG["line2"])}</text>'
        f'<g clip-path="url(#nm)"><rect x="0" y="130" width="220" height="130" fill="url(#shine)" '
        f'transform="skewX(-18)" style="{anim("sweep", 6, 2.4, "ease-in-out", True)}"/></g></g>'
    )
    # tagline
    b += (
        f'<text x="48" y="276" font-size="17" fill="{MUTE}" style="{anim("fade", .9, 1.0)}">{e(CFG["tagline"])}</text>'
    )
    # tracks pills
    x = 48
    for i, t in enumerate(CFG["tracks"]):
        w = 26 + len(t) * 8.4
        b += (
            f'<g class="o" style="{anim("pop", .5, 1.3 + i * .12)}">'
            f'<rect x="{x}" y="292" width="{w:.0f}" height="24" rx="12" fill="{BURG_DEEP}" fill-opacity=".55" stroke="{BURG}" stroke-opacity=".7"/>'
            f'<text x="{x + w/2:.0f}" y="308" text-anchor="middle" font-size="11" font-weight="600" letter-spacing="1.6" fill="{INK}">{e(t)}</text></g>'
        )
        x += w + 10
    # ASCII portrait derived from the supplied left-facing photo.
    # Keep it as real SVG text: no external image or font requests.
    portrait = P("assets", "ascii-portrait.txt")
    if os.path.isfile(portrait):
        rows = Path(portrait).read_text(encoding="utf-8").splitlines()
        # SVG renderers may collapse whitespace. Place runs explicitly to retain
        # the silhouette; size the whole grid to the allotted right-hand area.
        import re
        cols=max(map(len,rows),default=1)
        dx=min(3.15, 275/cols)
        dy=min(5.75, 278/max(len(rows),1))
        x0=900-23-cols*dx
        y0=(H-len(rows)*dy)/2+dy
        b += f'<g fill="{INK}" style="{anim("fade",1.1,.8)}">'
        for i, row in enumerate(rows):
            for run in re.finditer(r"\S+", row):
                chars=run.group()
                b += f'<text x="{x0+run.start()*dx:.3f}" y="{y0+i*dy:.3f}" style="font-family:monospace" font-size="{dy*.94:.3f}" textLength="{len(chars)*dx:.3f}" lengthAdjust="spacingAndGlyphs">{e(chars)}</text>'
        b += "</g>"
    elif os.path.isfile(P("assets", "ascii-portrait.png")):
        raw = base64.b64encode(open(P("assets","ascii-portrait.png"),"rb").read()).decode()
        b += f'<image x="620" y="24" width="260" height="280" preserveAspectRatio="xMidYMid meet" href="data:image/png;base64,{raw}" style="{anim("fade",.9,.9)}"/>'
    else:
        b += (
            f'<text class="serif" x="760" y="160" text-anchor="middle" font-size="30" font-style="italic" fill="{INK}" '
            f'style="{anim("fade", 1, 1.0)}">@{e(USER)}</text>'
            f'<text x="760" y="186" text-anchor="middle" font-size="12" letter-spacing="1" fill="{MUTE}" '
            f'style="{anim("fade", 1, 1.2)}">{e(CFG["site"].replace("https://", ""))}</text>'
        )
    return svg(W, H, b, defs, f"{CFG['name']} - {CFG['tagline']}", ("serif", "serifi", "s4", "s6"))


# ---------- contribution graph ----------
def heatmap():
    W, H = 900, 222
    days = S["days"]
    nz = sorted(d["contributionCount"] for d in days if d["contributionCount"] > 0)

    def level(c):
        if c <= 0 or not nz:
            return 0
        q = [nz[int(len(nz) * f)] for f in (0.25, 0.5, 0.75)] if len(nz) >= 4 else [1, 2, 3]
        return 1 + sum(c > t for t in q) if c > q[0] else 1

    # pad so first column starts on Sunday
    first = dt.date.fromisoformat(days[0]["date"])
    pad = (first.weekday() + 1) % 7
    cells = [None] * pad + days
    x0, y0, step, size = 48, 74, 15, 12
    b = card_bg(W, H)
    b += f'<text class="serif" x="32" y="46" font-size="28" fill="{INK}" style="{anim("rise", .7, 1.9)}">Contributions</text>'
    b += (
        f'<text x="{W-32}" y="44" text-anchor="end" font-size="13" fill="{MUTE}" style="{anim("fade", .7, 2.0)}">'
        f'{S["total"]:,} in the last year</text>'
    )
    for r, lab in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        b += f'<text x="32" y="{y0 + r*step + 10}" text-anchor="end" font-size="9" fill="{MUTE}">{lab}</text>'
    last_month = None
    for i, d in enumerate(cells):
        col, row = divmod(i, 7)
        if d is None:
            continue
        date = dt.date.fromisoformat(d["date"])
        if row == 0 and date.month != last_month and col < 51:
            b += f'<text x="{x0 + col*step}" y="{y0 - 10}" font-size="10" fill="{MUTE}">{date.strftime("%b")}</text>'
            last_month = date.month
        lv = level(d["contributionCount"])
        delay = 2.0 + col * 0.018
        b += (
            f'<rect class="c o" style="--d:{delay:.2f}s" x="{x0 + col*step}" y="{y0 + row*step}" '
            f'width="{size}" height="{size}" rx="3" fill="{HEAT[lv]}"/>'
        )
    # legend
    lx = W - 32 - (5 * 15 + 60)
    b += f'<text x="{lx}" y="{H-18}" text-anchor="end" font-size="10" fill="{MUTE}">Less</text>'
    for i in range(5):
        b += f'<rect x="{lx + 8 + i*15}" y="{H-28}" width="12" height="12" rx="3" fill="{HEAT[i]}"/>'
    b += f'<text x="{lx + 8 + 5*15 + 4}" y="{H-18}" font-size="10" fill="{MUTE}">More</text>'
    return svg(W, H, b, "", "Contribution graph for the last year")


# ---------- activity: stats + monthly bars ----------
def activity():
    W, H = 900, 350
    months = S["months"]
    mx = max([v for _, v in months] + [1])
    best = max(range(len(months)), key=lambda i: months[i][1]) if months else 0
    b = card_bg(W, H)
    stats = [
        (f'{S["total"]:,}', "contributions"),
        (str(S["current_streak"]), "day streak"),
        (str(S["longest_streak"]), "longest streak"),
        (f'{S["busiest_n"]}', f'busiest day · {S["busiest_label"]}'),
    ]
    sw = (W - 64) / 4
    for i, (n, lab) in enumerate(stats):
        x = 32 + i * sw
        b += (
            f'<g style="{anim("rise", .7, 2.8 + i * .1)}" class="o">'
            f'<text class="serif" x="{x}" y="78" font-size="56" fill="{INK}">{e(n)}</text>'
            f'<text x="{x + 2}" y="104" font-size="12" letter-spacing="1" fill="{MUTE}">{e(lab.upper())}</text></g>'
        )
    b += f'<line x1="32" x2="{W-32}" y1="130" y2="130" stroke="{BORDER}"/>'
    base, maxh = 300, 130
    bw = (W - 64) / max(len(months), 1)
    for i, (m, v) in enumerate(months):
        h = v / mx * maxh
        x = 32 + i * bw + bw * 0.18
        w = bw * 0.64
        fill = BURG_HI if i == best else BURG_DEEP
        b += (
            f'<rect class="ob" x="{x:.1f}" y="{base-h:.1f}" width="{w:.1f}" height="{h:.1f}" rx="6" fill="{fill}" '
            f'style="{anim("grow", .8, 3.1 + i * .06)}"/>'
        )
        b += f'<text x="{x + w/2:.1f}" y="{base+22}" text-anchor="middle" font-size="11" fill="{MUTE}">{m}</text>'
        if True:
            b += (
                f'<text class="o" x="{x + w/2:.1f}" y="{base-h-10:.1f}" text-anchor="middle" font-size="14" font-weight="600" fill="{INK}" '
                f'style="{anim("pop", .5, 4.0)}">{v}</text>'
            )
    return svg(W, H, b, "", "Contributions per month with streak stats", ("serif", "s4"))


# ---------- tiles ----------
def tile(i, spec):
    W, H = 290, 190
    val = int(S.get(spec["key"], 0))
    delay = 3.6 + i * 0.18
    defs = f"""
    <clipPath id="tc"><rect width="{W}" height="{H}" rx="22"/></clipPath>
    <linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>
      <stop offset=".5" stop-color="#ffd6dd" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
    <radialGradient id="tg" cx="100%" cy="0%" r="90%"><stop offset="0" stop-color="{BURG}" stop-opacity=".55"/>
      <stop offset="1" stop-color="{BURG}" stop-opacity="0"/></radialGradient>"""
    b = f'<g class="o" style="{anim("swing", 1.0, delay)}">'
    b += card_bg(W, H)
    b += f'<g clip-path="url(#tc)"><rect width="{W}" height="{H}" fill="url(#tg)"/>'
    b += (
        f'<circle class="o" cx="{W-30}" cy="30" r="46" fill="none" stroke="{BURG_HI}" stroke-width="2" '
        f'style="{anim("ring", 2.2, delay + .9, "ease-out", True)}"/>'
    )
    b += (
        f'<rect x="-120" y="0" width="90" height="{H}" fill="url(#sh)" transform="skewX(-18)" '
        f'style="{anim("sweep", 7, delay + 2.2 + i * .5, "ease-in-out", True)}"/></g>'
    )
    b += f'<text x="26" y="42" font-size="12" font-weight="600" letter-spacing="2" fill="{BURG_HI}">{e(spec["label"])}</text>'
    # count-up via stepped opacity frames (CSS, so it respects reduced motion)
    frames = 18
    seen = []
    for f in range(frames):
        n = round(val * (f + 1) / frames)
        seen.append(n)
    total_t = 1.1
    for f, n in enumerate(seen):
        last = f == len(seen) - 1
        fd = delay + 0.5 + total_t * f / frames
        txt = f'<text class="serif" x="24" y="128" font-size="84" fill="{INK}"'
        if STATIC:
            if last:
                b += txt + f">{n}</text>"
            continue
        if last:
            b += txt + f' style="animation:appear .01s linear {fd:.2f}s both">{n}</text>'
        else:
            dur = total_t / frames
            b += txt + f' style="opacity:0;animation:show {dur:.3f}s linear {fd:.2f}s forwards">{n}</text>'
    b += f'<text x="27" y="158" font-size="12" fill="{MUTE}">{e(spec["sub"])}</text>'
    b += (
        f'<g style="{anim("nudge", 1.8, delay + 1.5, "ease-in-out", True)}">'
        f'<path d="M{W-52} {H-36} h22 m-8 -8 l8 8 l-8 8" fill="none" stroke="{INK}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></g>'
    )
    b += "</g>"
    return svg(W, H, b, defs, f'{spec["label"].title()}: {val} {spec["sub"]}', ("serif", "s4", "s6"))


# ---------- pinned repo cards ----------
def wrap(text, width=58, lines=2):
    words, out, cur = (text or "").split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width:
            out.append(cur)
            cur = w
            if len(out) == lines:
                break
        else:
            cur = (cur + " " + w).strip()
    if len(out) < lines and cur:
        out.append(cur)
    if len(out) == lines and len(words) and " ".join(out) != text:
        out[-1] = out[-1][: width - 3].rstrip() + "..."
    return out[:lines]


def repo_card(i, repo):
    W, H = 440, 160
    delay = 4.4 + i * 0.15
    b = f'<g class="o" style="{anim("rise", .8, delay)}">' + card_bg(W, H, 20)
    if repo:
        b += f'<text class="serif" x="26" y="52" font-size="32" fill="{INK}">{e(repo["name"])}</text>'
        for j, line in enumerate(wrap(repo.get("description") or "No description yet.")):
            b += f'<text x="27" y="{82 + j*20}" font-size="13" fill="{MUTE}">{e(line)}</text>'
        lang = repo.get("primaryLanguage") or {}
        x = 27
        if lang:
            b += f'<circle cx="{x+5}" cy="{H-30}" r="5" fill="{lang.get("color") or BURG_HI}"/>'
            b += f'<text x="{x+18}" y="{H-26}" font-size="12" fill="{INK}">{e(lang["name"])}</text>'
            x += 34 + len(lang["name"]) * 7
        b += f'<path transform="translate({x},{H-37}) scale(.75)" d="M9 1l2.6 5.4 5.9.8-4.3 4.1 1 5.8L9 14.4 3.8 17.1l1-5.8L.5 7.2l5.9-.8z" fill="none" stroke="{MUTE}" stroke-width="1.6" stroke-linejoin="round"/>'
        b += f'<text x="{x+18}" y="{H-26}" font-size="12" fill="{MUTE}">{repo.get("stargazerCount", 0)}</text>'
        b += f'<text x="{W-26}" y="46" text-anchor="end" font-size="11" letter-spacing="1.5" fill="{BURG_HI}" font-weight="600">{("FEATURED" if repo.get("featured") else "PINNED")}</text>'
    else:
        b += f'<text class="serif" x="26" y="66" font-size="30" font-style="italic" fill="{MUTE}">Pin a repository</text>'
        b += f'<text x="27" y="96" font-size="13" fill="{MUTE}">Pin up to 6 repos on your profile and they appear here.</text>'
    b += "</g>"
    name = repo["name"] if repo else "Empty slot"
    return svg(W, H, b, "", f"Repository: {name}", ("serif", "serifi", "s4", "s6"))


# ---------- now building ----------
def building():
    W, H = 900, 96
    b = card_bg(W, H, 20)
    b += f'<circle cx="38" cy="{H/2}" r="5" fill="{BURG_HI}" style="{anim("pulse", 1.6, 0, "ease-in-out", True)}"/>'
    b += f'<text x="56" y="{H/2+4}" font-size="12" font-weight="600" letter-spacing="2" fill="{MUTE}">NOW BUILDING</text>'
    x = 200
    for i, n in enumerate(CFG["now_building"]):
        w = 40 + len(n) * 12
        b += (
            f'<g class="o" style="{anim("pop", .5, 5.2 + i * .12)}">'
            f'<rect x="{x}" y="{H/2-20}" width="{w}" height="40" rx="20" fill="{BURG_DEEP}" fill-opacity=".5" stroke="{BURG}" stroke-opacity=".8"/>'
            f'<text class="serif" x="{x + w/2}" y="{H/2+7}" text-anchor="middle" font-size="22" fill="{INK}">{e(n)}</text></g>'
        )
        x += w + 12
    return svg(W, H, b, "", "Currently building: " + ", ".join(CFG["now_building"]), ("serif", "s4", "s6"))


# ---------- write everything ----------
def write(name, content):
    os.makedirs(P("cards"), exist_ok=True)
    output = os.environ.get("CARD_OUTPUT_DIR", P("cards"))
    os.makedirs(output, exist_ok=True)
    ET.fromstring(content)
    if STATIC:
        assert "@keyframes" not in content
    with open(os.path.join(output, name), "w", encoding="utf-8") as f:
        f.write(content)
    print(f"cards/{name}  {len(content)//1024} KB")


def contact(i, name):
    W,H=216,50
    b=card_bg(W,H,15)
    b+=f'<g class="o" style="{anim("rise",.55,1.45+i*.08)}">'
    b+=f'<text x="18" y="31" font-size="14" font-weight="600" fill="{INK}">{e(name.upper())}</text>'
    b+=f'<path d="M190 19h12v12m0-12-12 12" fill="none" stroke="{BURG_HI}" stroke-width="1.6" stroke-linecap="round"/>'
    b+="</g>"
    return svg(W,H,b,title=name,fonts=("s4","s6"))

def main():
    write("hero.svg", hero())
    write("heatmap.svg", heatmap())
    write("activity.svg", activity())
    for i, spec in enumerate(CFG["tiles"]):
        write(f"tile-{i+1}.svg", tile(i, spec))
    for i, repo in enumerate(PINNED):
        write(f"repo-{i+1}.svg", repo_card(i, repo))
    write("building.svg", building())
    for i,(name,link) in enumerate(CFG["contact"]):
        write(f"contact-{i+1}.svg", contact(i,name))

    gh = f"https://github.com/{USER}"
    # tiles: active days -> profile, streak -> profile, repos -> repositories tab
    tile_links = [gh, gh, f"{gh}?tab=repositories"]
    lines = ['<div align="center">', ""]
    lines.append(f'<a href="{CFG["site"]}"><img src="./cards/hero.svg" width="100%" alt="{e(CFG["name"])}"/></a>')
    lines.append("<br/>")
    for i,(name,link) in enumerate(CFG["contact"]):
        lines.append(f'<a href="{e(link)}"><img src="./cards/contact-{i+1}.svg" width="24%" alt="{e(name)}"/></a>')
    lines.append("<br/>")
    lines.append(f'<img src="./cards/heatmap.svg" width="100%" alt="Contribution graph"/>')
    lines.append("<br/>")
    lines.append(f'<img src="./cards/activity.svg" width="100%" alt="Monthly contributions and streaks"/>')
    lines.append("<br/>")
    for i, link in enumerate(tile_links[: len(CFG["tiles"])]):
        lines.append(f'<a href="{link}"><img src="./cards/tile-{i+1}.svg" width="32.5%" alt="{e(CFG["tiles"][i]["label"])}"/></a>')
    lines.append("<br/>")
    for i, repo in enumerate(PINNED):
        url = repo["url"]
        nm = repo["name"]
        lines.append(f'<a href="{url}"><img src="./cards/repo-{i+1}.svg" width="49%" alt="{e(nm)}"/></a>')
    lines.append("<br/>")
    lines.append(f'<img src="./cards/building.svg" width="100%" alt="Now building"/>')
    lines += ["", "</div>", ""]
    if os.environ.get("CARD_OUTPUT_DIR"):
        return
    with open(P("README.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("README.md")


if __name__ == "__main__":
    main()
