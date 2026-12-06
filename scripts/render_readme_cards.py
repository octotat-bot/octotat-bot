"""Render all profile cards from local JSON. No network data fetching here,
except pinned open-source font downloads on a cold font cache."""
import base64
import calendar
import datetime as dt
import functools
import html
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get("CARD_OUTPUT_DIR", ROOT / "cards"))
STATIC = os.environ.get("STATIC") == "1"
MID, RAISED, LINE, BURG, DEEP, CLARET, IVORY, ASH = (
    "#070b14", "#11141d", "#2a2f3d", "#800020", "#4a0012", "#d0344f", "#efe9dc", "#a19f97")
PIN = "4662aa00aa3cbe69de11428b65ead922c2ab9683"
FONT_PATHS = {
    "Anton": "ofl/anton/Anton-Regular.ttf",
    "Geist": "ofl/geist/Geist[wght].ttf",
    "Geist Mono": "ofl/geistmono/GeistMono[wght].ttf",
}
PROJECTS = [
    ("repomind", "RepoMind", "AI / RETRIEVAL", "Find code with file and line citations.", "Retrieval regression tests verify ranking behavior."),
    ("marginalia", "Marginalia", "AI / DOCUMENTS", "Ask a PDF. Trace answers to the source.", "16/16 sample questions passed, including refusals."),
    ("water", "Water Quality Prediction", "ML / EVALUATION", "Compare models on held-out river stations.", "Ten shared station splits; paired model comparisons."),
    ("dreamsignal", "DreamSignal", "FULL STACK / AI", "Voice entries with streamed processing updates.", "Late subscribers receive the current event-stream state."),
    ("resume", "Smart Resume Analyzer", "AI / EVALUATION", "Score resumes using six weighted criteria.", "336 backend tests; 98% line coverage."),
    ("ops-pilot", "OpsPilot", "FULL STACK / WORKFLOWS", "Route requests through assigned approval stages.", "Workflow snapshots preserve in-progress approvals."),
    ("repetite", "Repetite", "NATIVE IOS / PRODUCT", "Training and food in one native iOS app.", "SwiftUI, SwiftData and HealthKit; solo design and build."),
]
TILES = [
    ("full-stack", "01", "FULL STACK", "Workflows. APIs.", "Systems that ship."),
    ("ai-ml", "02", "AI / ML", "Models. Retrieval.", "Evidence over guesses."),
    ("product", "03", "PRODUCT", "Native iOS.", "Built for real use."),
]
def esc(s):
    return html.escape(str(s), quote=True)

@functools.lru_cache(maxsize=3)
def font_face(family):
    cache = Path(os.environ.get("PROFILE_FONT_CACHE", ROOT / ".font-cache"))
    cache.mkdir(parents=True, exist_ok=True)
    stem = family.lower().replace(" ", "-")
    source = cache / (stem + "-" + PIN[:10] + ".ttf")
    dest = cache / (stem + "-" + PIN[:10] + "-latin.woff")
    if not source.exists():
        url = "https://raw.githubusercontent.com/google/fonts/" + PIN + "/" + urllib.parse.quote(FONT_PATHS[family], safe="/")
        with urllib.request.urlopen(url, timeout=40) as response:
            raw = response.read()
        source.write_bytes(raw)
    if not dest.exists():
        from fontTools.ttLib import TTFont
        with TTFont(source) as font:
            names = {n.toUnicode() for n in font["name"].names if n.nameID in (1, 16)}
            if not any(family.lower() in n.lower() for n in names):
                raise ValueError(f"Unexpected font family: {names}")
        subprocess.run(["pyftsubset", str(source), "--output-file=" + str(dest),
                        "--flavor=woff", "--unicodes=U+0020-007E,U+00A0,U+00A9,U+00B7,U+2013-2014,U+2192,U+2197",
                        "--layout-features=*", "--name-IDs=*"], check=True)
    b64 = base64.b64encode(dest.read_bytes()).decode("ascii")
    weight = "100 900" if family != "Anton" else "400"
    return f"@font-face{{font-family:'{family}';font-weight:{weight};font-style:normal;src:url(data:font/woff;base64,{b64}) format('woff');}}"

MOTION = """
@media(prefers-reduced-motion:no-preference){
 .rise{animation:rise .72s cubic-bezier(.2,.8,.2,1) both;animation-delay:var(--d)}
 .tile{transform-box:fill-box;transform-origin:center bottom;animation:tilt .9s cubic-bezier(.18,.85,.28,1.15) both;animation-delay:var(--d)}
 .bar{transform-box:fill-box;transform-origin:center bottom;animation:grow .65s ease both;animation-delay:var(--d)}
 .cell{animation:fade .38s ease both;animation-delay:var(--d)}
 .draw{stroke-dasharray:350;animation:draw 1.2s ease both;animation-delay:var(--d)}
 .pulse{animation:pulse 2.5s ease-in-out 3;animation-delay:var(--d)}
 .smil-decor{display:inline}
 @keyframes rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:translateY(0)}}
 @keyframes tilt{from{opacity:0;transform:translateY(15px) rotate(-2deg)}to{opacity:1;transform:none}}
 @keyframes grow{from{transform:scaleY(0)}to{transform:scaleY(1)}}
 @keyframes fade{from{opacity:0}to{opacity:1}}
 @keyframes draw{from{stroke-dashoffset:350}to{stroke-dashoffset:0}}
 @keyframes pulse{50%{opacity:.35}}
}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}.smil-decor{display:none!important}}
"""
def text(x, y, value, size=18, fill=IVORY, family="Geist", anchor="start", extra=""):
    return f'<text x="{x}" y="{y}" fill="{fill}" font-family="{family},Arial,sans-serif" font-size="{size}" text-anchor="{anchor}" {extra}>{esc(value)}</text>'

def group(content, delay, cls="rise"):
    return f'<g class="{cls}" style="--d:{delay:.3f}s">{content}</g>'

def label(x,y,value,fill=ASH,anchor="start"):
    return text(x,y,value,13,fill,"Geist Mono",anchor,'letter-spacing="1"')

def frame(w,h,bg=MID):
    return f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="12" fill="{bg}" stroke="{LINE}"/>'

def svg(w,h,title,body,faces=("Anton","Geist","Geist Mono")):
    css = "".join(font_face(f) for f in faces) + ".smil-decor{display:none}" + ("" if STATIC else MOTION)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title"><title id="title">{esc(title)}</title><style>{css}</style>{body}</svg>\n'

def hero():
    w,h=960,330
    body=frame(w,h)+label(30,33,"MM / ENGINEERING PORTFOLIO")+label(930,33,"INDIA / 2026",anchor="end")
    body+=f'<path d="M30 48H930" stroke="{LINE}"/>'
    body+=group(text(30,145,"MUKUND",92,IVORY,"Anton"),.06)
    body+=group(text(30,247,"MANGLA.",106,CLARET,"Anton"),.24)
    body+=group(text(34,288,"I build apps, agents and the things between.",24),.52)
    body+=group(f'<circle cx="40" cy="311" r="4" fill="{CLARET}" class="pulse" style="--d:.7s"/>'+label(52,316,"FULL STACK / AI-ML"),.7)
    motif=f'<rect x="648" y="72" width="282" height="236" rx="8" fill="{BURG}"/><path d="M648 308L930 72V308Z" fill="{DEEP}"/>'
    motif+=f'<g fill="none" stroke="{IVORY}" stroke-width="1.4" opacity=".8"><circle cx="789" cy="190" r="79"/><circle cx="789" cy="190" r="57"/><path class="draw" style="--d:.4s" d="M695 190H883M789 96V284M729 250L849 130"/></g>'
    motif+=text(789,208,"MM",54,IVORY,"Anton","middle")
    if not STATIC:
        # SMIL is decorative only; CSS hides the entire effect for reduced motion.
        motif+=f'<g class="smil-decor"><circle cx="789" cy="190" r="57" fill="none" stroke="{IVORY}" stroke-width="2" opacity="0"><animate attributeName="r" values="57;91" begin=".7s" dur="1.2s" repeatCount="3"/><animate attributeName="opacity" values=".6;0" begin=".7s" dur="1.2s" repeatCount="3"/></circle></g>'
    body+=group(motif,.35)
    return svg(w,h,"Mukund Mangla — I build apps, agents and the things between.",body)

def tile(index,item):
    slug,num,title,a,b=item
    bg,fg,secondary=[(RAISED,IVORY,ASH),(BURG,IVORY,IVORY),(IVORY,MID,DEEP)][index]
    body=frame(310,174,bg)
    d=.95+index*.14
    art=f'<path d="M22 51H288" stroke="{fg}" opacity=".25"/>'+label(22,32,num+" /",secondary)+text(287,35,"↗",23,fg,"Geist","end")
    art+=text(22,97,title,39,fg,"Anton")+text(22,125,a,17,fg)+text(22,148,b,17,fg)
    return svg(310,174,title,body+group(art,d,"tile"))

def load():
    path=ROOT/"data"/"contributions.json"
    source=json.loads(path.read_text(encoding="utf-8"))
    start,end=map(dt.date.fromisoformat,(source["from"],source["to"]))
    data=source["public_daily_counts"]
    dates=[start+dt.timedelta(days=i) for i in range((end-start).days+1)]
    if len(dates)!=365 or any(k not in {str(d) for d in dates} or type(v) is not int or v<0 for k,v in data.items()):
        raise ValueError("Invalid contribution JSON")
    return dates,data

def metrics(dates,data):
    missing=len(dates)-len(data)
    suffix="+" if missing else ""
    total=sum(data.values())
    active=sum(v>0 for v in data.values())
    day=max(sorted(data),key=data.get,default=None)
    best=data[day] if day else 0
    if not best: day=None
    end=dates[-1]
    d=end if data.get(str(end),0)>0 else end-dt.timedelta(days=1)
    streak=0
    known=str(end) in data
    while d>=dates[0] and data.get(str(d),0)>0:
        streak+=1
        d-=dt.timedelta(days=1)
    if d>=dates[0] and str(d) not in data: known=False
    return missing,suffix,total,active,day,best,(str(streak)+("+" if d<dates[0] else "")) if known else "—"

def activity(dates,data):
    missing,suffix,total,active,day,best,streak=metrics(dates,data)
    w,h=960,365
    body=frame(w,h)+label(28,31,"04 / CONTRIBUTIONS PER MONTH")+label(932,31,f"{len(data)}/365 DAYS / {dates[-1]}",anchor="end")
    vals=[(str(total)+suffix,"CONTRIBUTIONS"),(streak,"CURRENT STREAK / DAYS"),(str(active)+suffix,"ACTIVE DAYS"),(str(best)+suffix,"BUSIEST DAY / COUNT")]
    for i,(val,lab) in enumerate(vals):
        x=28+i*233
        b=text(x,98,val,49,IVORY,"Anton")+label(x,122,lab)
        if i==3 and day: b+=label(x,140,day,ASH)
        body+=group(b,1.4+i*.08)
    body+=f'<path d="M28 153H932 M28 297H932" stroke="{LINE}"/>'
    monthly={}
    unknown=set()
    for d in dates:
        key=str(d)[:7]; monthly[key]=monthly.get(key,0)+data.get(str(d),0)
        if str(d) not in data: unknown.add(key)
    peak=max(monthly.values(),default=1) or 1
    step=904/len(monthly)
    for i,(month,n) in enumerate(monthly.items()):
        x=28+i*step; height=n/peak*108
        fill=CLARET if n==peak else BURG
        if n:
            body+=f'<rect class="bar" style="--d:{1.65+i*.045:.3f}s" x="{x+8:.2f}" y="{297-height:.2f}" width="{step-16:.2f}" height="{height:.2f}" rx="2" fill="{fill}"/>'
        body+=group(text(round(x+step/2,2),round(289-height,2),str(n)+("+" if month in unknown else ""),13,IVORY,"Geist Mono","middle")+label(round(x+step/2,2),319,calendar.month_abbr[int(month[5:])]+" "+month[2:4],ASH,"middle"),1.8+i*.045)
    body+=label(28,348,f"ROLLING YEAR / EDGE MONTHS MAY BE PARTIAL / {missing} UNKNOWN DAYS")
    return svg(w,h,"Monthly contributions, current streak, active days and busiest day",body)

def project(i,item):
    slug,name,kind,desc,evidence=item
    w,h=960,146
    body=frame(w,h,RAISED)
    body+=f'<rect x="1" y="1" width="10" height="144" rx="5" fill="{BURG}"/>'
    a=label(31,30,f"{i+1:02d} / {kind}")+text(31,76,name.upper(),38,IVORY,"Anton")
    a+=text(32,105,desc,18)+text(32,128,evidence,15,ASH)
    a+=text(925,75,"↗",30,IVORY,"Geist","end")+label(927,124,"VIEW REPO",ASH,"end")
    body+=group(a,2.45+i*.15)
    return svg(w,h,name+" — "+desc+" "+evidence,body)

def experience():
    body=frame(960,148,IVORY)+label(28,28,"05 / EXPERIENCE",DEEP)
    for i,(company,role,date) in enumerate([("LogicVeda","Web Development Intern","DEC 2026 / PRESENT"),("Mindenious","AI/ML Intern","JUL 2026"),("SkillOrbit","AI Intern","AUG 2026")]):
        x=28+i*307
        body+=group(text(x,70,company.upper(),32,MID,"Anton")+text(x,99,role,18,MID)+label(x,126,date,DEEP),2.25+i*.08)
    return svg(960,148,"Internships at LogicVeda, Mindenious and SkillOrbit",body)

def graph(dates,data):
    w,h=960,221
    missing,suffix,total,active,day,best,streak=metrics(dates,data)
    body=frame(w,h)+label(28,29,"06 / CONTRIBUTION GRAPH")+label(932,29,f"{total}{suffix} CONTRIBUTIONS / {len(data)}/365 DAYS",anchor="end")
    first=dates[0]-dt.timedelta(days=(dates[0].weekday()+1)%7)
    palette=("#202532","#4a0012","#800020","#b02342",CLARET)
    prior=None
    for date in dates:
        week,dow=divmod((date-first).days,7)
        x=40+week*16.5; y=62+dow*16
        n=data.get(str(date))
        level=0 if not n else min(4,1+int(3*n/max(best,1)))
        fill=palette[level] if n is not None else ASH
        tooltip="count unavailable" if n is None else f"{n} contributions"
        body+=f'<rect class="cell" style="--d:{3.7+week*.018:.3f}s" x="{x:.2f}" y="{y}" width="12.5" height="12.5" rx="2" fill="{fill}"><title>{date}: {tooltip}</title></rect>'
        month=date.month
        if month!=prior:
            if week>0 or date.day<=7: body+=label(round(x,2),52,calendar.month_abbr[month])
            prior=month
    body+=label(40,196,"LESS")+label(210,196,"MORE")
    for i,fill in enumerate(palette): body+=f'<rect x="{92+i*22}" y="185" width="14" height="14" rx="2" fill="{fill}"/>'
    body+=label(932,196,f"{missing} UNKNOWN DAYS / GREY",anchor="end")
    return svg(w,h,"Burgundy public contribution heatmap",body,("Geist Mono",))

CONTACTS = [
    ("portfolio", "PORTFOLIO", "web"),
    ("linkedin", "LINKEDIN", "in"),
    ("email", "EMAIL", "mail"),
    ("leetcode", "LEETCODE", "code"),
]

def contact(i, item):
    slug, title, icon = item
    w,h=228,57
    bg=BURG if i==0 else RAISED
    stroke=IVORY if i==0 else ASH
    body=frame(w,h,bg)
    # Simple line icons; the entire image is wrapped in an external README link.
    marks={
        "web": '<circle cx="24" cy="28" r="9"/><ellipse cx="24" cy="28" rx="4" ry="9"/><path d="M15 28h18"/>',
        "in": '<rect x="15" y="19" width="18" height="18" rx="3"/><path d="M20 26v7m5-7v7m0-4q5-6 5 0v4"/><circle cx="20" cy="23" r=".8"/>',
        "mail": '<rect x="14" y="21" width="20" height="15" rx="2"/><path d="m14 22 10 8 10-8"/>',
        "code": '<path d="m21 22-7 6 7 6m6-12 7 6-7 6m-1-15-4 18"/>',
    }
    art=f'<g fill="none" stroke="{stroke}" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round">{marks[icon]}</g>'
    art+=text(44,34,title,15,IVORY,"Geist Mono")
    art+=text(210,34,"↗",18,IVORY,"Geist","end")
    body+=group(art,.62+i*.06)
    return svg(w,h,title,body,("Geist","Geist Mono"))

def main():
    dates,data=load()
    cards={"hero.svg":hero(),"activity.svg":activity(dates,data),"experience.svg":experience(),"graph.svg":graph(dates,data)}
    for i,item in enumerate(CONTACTS): cards["contact-"+item[0]+".svg"]=contact(i,item)
    for i,item in enumerate(TILES): cards[item[0]+".svg"]=tile(i,item)
    for i,item in enumerate(PROJECTS): cards[item[0]+".svg"]=project(i,item)
    OUT.mkdir(parents=True,exist_ok=True)
    for name,graphic in cards.items():
        root=ET.fromstring(graphic)
        assert root.tag.endswith("svg")
        assert "data:font/woff;base64," in graphic
        if STATIC:
            assert "@keyframes" not in graphic and "<animate" not in graphic
        else:
            assert "prefers-reduced-motion" in graphic
        (OUT/name).write_text(graphic,encoding="utf-8")
    print(f"Rendered and validated {len(cards)} {'static' if STATIC else 'animated'} SVG cards in {OUT}")

if __name__=="__main__":
    main()
