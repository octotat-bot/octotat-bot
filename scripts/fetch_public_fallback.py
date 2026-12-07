"""If GraphQL is unavailable, retain the verified public calendar source.
Repository metadata is public; pinned data is never guessed.
"""
import json, os, urllib.request
from pathlib import Path
import refresh_contributions as legacy
from featured_repos import public_featured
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
    p.write_text(json.dumps(public_featured(legacy.USER), indent=2) + "\n")
print(f"Public calendar fallback: {out['total']} contributions through {days[-1]['date']}")
