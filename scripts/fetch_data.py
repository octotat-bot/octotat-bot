"""Pull contribution calendar, pinned repos and counts via GitHub GraphQL -> data/*.json"""
import datetime as dt
import json, os, urllib.request
from pathlib import Path
from featured_repos import public_featured

LOGIN = os.environ.get("GH_USER") or json.load(open("scripts/profile.json"))["username"]
TOKEN = os.environ["GH_TOKEN"]

QUERY = """
query($login:String!){
  user(login:$login){
    login
    repositories(privacy:PUBLIC, ownerAffiliations:[OWNER]){ totalCount }
    followers{ totalCount }
    pinnedItems(first:6, types:REPOSITORY){
      nodes{ ... on Repository{
        name description url stargazerCount forkCount isPrivate
        primaryLanguage{ name color }
      }}
    }
    contributionsCollection{
      contributionCalendar{
        totalContributions
        weeks{ contributionDays{ date contributionCount } }
      }
    }
  }
}"""

req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
    headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json",
             "User-Agent": "profile-cards"},
)
res = json.load(urllib.request.urlopen(req, timeout=40))
if "errors" in res:
    raise SystemExit(json.dumps(res["errors"], indent=2))
u = res["data"]["user"]
cal = u["contributionsCollection"]["contributionCalendar"]
days = sorted([d for w in cal["weeks"] for d in w["contributionDays"]], key=lambda d: d["date"])
dates = [dt.date.fromisoformat(day["date"]) for day in days]
today = dt.datetime.now(dt.timezone.utc).date()
if (len(days) < 365 or not today <= dates[-1] <= today + dt.timedelta(days=1)
        or any(b - a != dt.timedelta(days=1) for a, b in zip(dates, dates[1:]))):
    raise SystemExit("GraphQL returned an incomplete or stale contribution calendar")
if sum(d["contributionCount"] for d in days) != cal["totalContributions"]:
    raise SystemExit("GraphQL calendar total does not match daily counts")

pins = [repo for repo in u["pinnedItems"]["nodes"] if repo and not repo["isPrivate"]]
projects = pins or public_featured(LOGIN)
snapshot = {
    "total": cal["totalContributions"], "days": days, "repos": u["repositories"]["totalCount"],
    "followers": u["followers"]["totalCount"], "source": "graphql",
}
out = Path("data")
out.mkdir(exist_ok=True)
(out / "contributions.json").write_text(json.dumps(snapshot, indent=2) + "\n")
(out / "pinned.json").write_text(json.dumps(projects, indent=2) + "\n")
print(f"GraphQL: {snapshot['total']} contributions through {dates[-1]}, {len(days)} days, {len(pins)} public pins")
