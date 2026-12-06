"""If GraphQL is unavailable, retain the verified public calendar source.
Repository metadata is public; pinned data is never guessed.
"""
import json, os, urllib.request
from pathlib import Path
import refresh_contributions as legacy
ROOT=Path(__file__).resolve().parents[1]
data=legacy.fetch()
days=[{"date":k,"contributionCount":v} for k,v in sorted(data.items())]
if len(days)!=365:
    raise SystemExit("Incomplete public calendar; retaining last complete data")
req=urllib.request.Request(f"https://api.github.com/users/{legacy.USER}",headers={"User-Agent":"profile-cards","Authorization":"Bearer "+os.environ["GH_TOKEN"]})
with urllib.request.urlopen(req,timeout=30) as res:
    user=json.load(res)
out={"total":sum(data.values()),"days":days,"repos":user["public_repos"],"followers":user["followers"],"source":"public-calendar"}
(ROOT/"data"/"contributions.json").write_text(json.dumps(out,indent=2)+"\n")
p=ROOT/"data"/"pinned.json"
pinned = json.loads(p.read_text()) if p.exists() else []
if not pinned or any(x.get("featured") for x in pinned):
    # Previously featured public projects, not presented as actual profile pins.
    featured=[]
    for name in ["RepoMind","Marginalia","aml-dl-project","DreamSignal","smart-resume-analyzer","Ops-Pilot"]:
        url=f"https://api.github.com/repos/{legacy.USER}/{name}"
        req=urllib.request.Request(url,headers={"User-Agent":"profile-cards","Authorization":"Bearer "+os.environ["GH_TOKEN"]})
        try:
            with urllib.request.urlopen(req,timeout=20) as res:
                r=json.load(res)
            if r.get("private"):
                continue
            featured.append({"name":r["name"],"description":r["description"],"url":r["html_url"],"stargazerCount":r["stargazers_count"],"forkCount":r["forks_count"],"primaryLanguage":{"name":r["language"],"color":"#d4425f"} if r.get("language") else None,"featured":True})
        except OSError as exc:
            print(f"Could not refresh featured repository {name}: {exc}")
    if featured:
        p.write_text(json.dumps(featured,indent=2)+"\n")
    elif not p.exists():
        p.write_text("[]\n")
print("Public calendar fallback:",out["total"])
