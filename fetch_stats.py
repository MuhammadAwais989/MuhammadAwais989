#!/usr/bin/env python3
"""
fetch_stats.py - refresh data/stats.json from GitHub.

    python3 fetch_stats.py [username] [output-dir]

Uses the GraphQL contribution calendar when a token is present (GITHUB_TOKEN
or GH_TOKEN), and falls back to the public contributions page when it is not.
Standard library only.
"""

import datetime
import json
import os
import re
import sys
import urllib.error
import urllib.request

API = "https://api.github.com"
UA = "profile-alive-builder"


def http_json(url, token=None, data=None):
    headers = {"User-Agent": UA, "Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = "bearer " + token
    body = json.dumps(data).encode() if data is not None else None
    request = urllib.request.Request(url, data=body, headers=headers)
    if body:
        request.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode())


def http_text(url):
    request = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8", "replace")


def days_from_graphql(user, token):
    query = """query($login:String!){
      user(login:$login){ contributionsCollection{ contributionCalendar{
        weeks{ contributionDays{ date contributionCount } } } } } }"""
    payload = http_json("https://api.github.com/graphql", token,
                        {"query": query, "variables": {"login": user}})
    weeks = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [{"date": day["date"], "count": day["contributionCount"]}
            for week in weeks for day in week["contributionDays"]]


def days_from_html(user):
    html = http_text("https://github.com/users/%s/contributions" % user)
    tips = dict(re.findall(r'<tool-tip[^>]*?for="([^"]+)"[^>]*?>(.*?)</tool-tip>', html, re.S))
    days = []
    for tag in re.findall(r"<td[^>]*?data-date=\"[^\"]+\"[^>]*?>", html):
        date = re.search(r'data-date="([^"]+)"', tag).group(1)
        node = re.search(r'id="([^"]+)"', tag)
        text = tips.get(node.group(1), "").strip() if node else ""
        head = re.match(r"(\d+|No)\b", text)
        count = 0 if (not head or head.group(1) == "No") else int(head.group(1))
        days.append({"date": date, "count": count})
    days.sort(key=lambda d: d["date"])
    return days


def main():
    user = sys.argv[1] if len(sys.argv) > 1 else json.load(open("profile.json"))["username"]
    out_dir = sys.argv[2] if len(sys.argv) > 2 else "."
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")

    days = []
    if token:
        try:
            days = days_from_graphql(user, token)
        except Exception as error:               # noqa: BLE001 - fall back, never fail the run
            print("graphql failed (%s), falling back to the public page" % error)
    if not days:
        days = days_from_html(user)
    today = datetime.date.today().isoformat()
    days = [d for d in days if d["date"] <= today]

    repos, languages, stars, forks = [], {}, 0, 0
    try:
        repos = http_json("%s/users/%s/repos?per_page=100&type=owner" % (API, user), token)
        for repo in repos:
            if repo.get("fork"):
                continue
            stars += repo.get("stargazers_count", 0)
            forks += repo.get("forks_count", 0)
            try:
                for name, size in http_json(repo["languages_url"], token).items():
                    languages[name] = languages.get(name, 0) + size
            except Exception:                    # noqa: BLE001
                pass
    except Exception as error:                   # noqa: BLE001
        print("repo list failed (%s), keeping previous values" % error)

    path = os.path.join(out_dir, "data", "stats.json")
    previous = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as handle:
            previous = json.load(handle)

    stats = {
        "generated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "username": user,
        "days": days or previous.get("days", []),
        "public_repos": len([r for r in repos if not r.get("fork")]) or previous.get("public_repos", 0),
        "stars": stars,
        "forks": forks,
        "languages": languages or previous.get("languages", {}),
    }
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(stats, handle, indent=1)
    print("stats.json: %d days, %d contributions, %d languages"
          % (len(stats["days"]), sum(d["count"] for d in stats["days"]), len(stats["languages"])))


if __name__ == "__main__":
    main()
