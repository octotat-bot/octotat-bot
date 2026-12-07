"""Download and subset the supplied Instrument Serif and Geist faces.
Pinned upstream Google Fonts sources; license notices are in fonts/.
"""
import os, urllib.request, urllib.parse, tempfile, subprocess
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT=Path(__file__).resolve().parents[1]
PIN="4662aa00aa3cbe69de11428b65ead922c2ab9683"
FONTS={
 "serif-400.woff": ("ofl/instrumentserif/InstrumentSerif-Regular.ttf",None),
 "serif-400i.woff": ("ofl/instrumentserif/InstrumentSerif-Italic.ttf",None),
 "sans-400.woff": ("ofl/geist/Geist[wght].ttf",400),
 "sans-600.woff": ("ofl/geist/Geist[wght].ttf",600),
}
(ROOT/"fonts").mkdir(exist_ok=True)
for name,(path,weight) in FONTS.items():
    dest=ROOT/"fonts"/name
    if dest.exists() and dest.read_bytes()[:4]==b"wOFF":
        continue
    with tempfile.TemporaryDirectory() as tmp:
        source=Path(tmp)/"source.ttf"
        url="https://raw.githubusercontent.com/google/fonts/"+PIN+"/"+urllib.parse.quote(path,safe="/")
        with urllib.request.urlopen(url,timeout=40) as response:
            source.write_bytes(response.read())
        if weight:
            with TTFont(source, recalcTimestamp=False) as f:
                static=instantiateVariableFont(f,{"wght":weight})
                static.save(source)
        subprocess.run(["pyftsubset",str(source),"--output-file="+str(dest),"--flavor=woff","--no-recalc-timestamp","--unicodes=U+0020-007E,U+00A0,U+00B7,U+2013-2014,U+2019,U+2022,U+2197","--layout-features=*","--name-IDs=*"],check=True)
        print("Prepared",name)
