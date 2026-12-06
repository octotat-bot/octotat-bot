"""Pull contribution calendar, pinned repos and counts via GitHub GraphQL -> data/*.json"""
import json, os, urllib.request

LOGIN = os.environ.get("GH_USER") or json.load(open("scripts/profile.json"))["username"]
TOKEN = os.environ["GH_TOKEN"]

QUERY = """
query($login:String!){
  user(login:$login){
    login
    repositories(privacy:PUBLIC, ownerAffiliation:OWNER){ totalCount }
    followers{ totalCount }
    pinnedItems(first:6, types:REPOSITORY){
      nodes{ ... on Repository{
        name description url stargazerCount forkCount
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
if not days or len({d["date"] for d in days}) != len(days) or sum(d["contributionCount"] for d in days) != cal["totalContributions"]:
    raise SystemExit("GraphQL calendar total does not match daily counts")

os.makedirs("data", exist_ok=True)
json.dump({"total": cal["totalContributions"], "days": days,
           "repos": u["repositories"]["totalCount"],
           "followers": u["followers"]["totalCount"]},
          open("data/contributions.json", "w"), indent=1)
json.dump(u["pinnedItems"]["nodes"], open("data/pinned.json", "w"), indent=1)
print("ok", cal["totalContributions"], "contributions,", len(u["pinnedItems"]["nodes"]), "pinned")
