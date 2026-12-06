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
if not p.exists():
    p.write_text("[]\n")
print("Public calendar fallback:",out["total"])
