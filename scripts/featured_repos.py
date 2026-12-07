"""Public projects to display when the profile has no public pins."""
import json
import os
import urllib.error
import urllib.request

FEATURED = ["RepoMind", "Marginalia", "aml-dl-project", "DreamSignal", "smart-resume-analyzer", "Ops-Pilot"]


def public_featured(login):
    projects = []
    for name in FEATURED:
        request = urllib.request.Request(
            f"https://api.github.com/repos/{login}/{name}",
            headers={"User-Agent": "profile-cards", "Authorization": "Bearer " + os.environ["GH_TOKEN"]},
        )
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                repo = json.load(response)
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                continue
            raise
        if not repo["private"]:
            projects.append({
                "name": repo["name"], "description": repo["description"], "url": repo["html_url"],
                "stargazerCount": repo["stargazers_count"], "forkCount": repo["forks_count"],
                "primaryLanguage": {"name": repo["language"], "color": "#d4425f"} if repo["language"] else None,
                "featured": True,
            })
    return projects
