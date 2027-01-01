#!/usr/bin/env python3
"""Generate stats, languages and streak SVG cards for a GitHub profile README.

Pulls data from the GitHub GraphQL API and writes three dark-theme SVGs
(stats.svg, langs.svg, streak.svg) into the output directory. Standard library
only, so the workflow needs no `pip install`.

Usage:
    GH_TOKEN=... python generate_cards.py --user Arifcodes11 --out assets
    python generate_cards.py --demo --out /tmp/cards      # fake data, no network
"""
import argparse
import json
import os
import random
import sys
import time
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta, timezone
from html import escape

API = "https://api.github.com/graphql"

# Same palette as the original README cards.
T = dict(
    bg="#080C1C",
    border="#1F2E55",
    title="#FFFFFF",
    text="#96AAC8",
    accent="#50F0FF",
    dim="#6B7FA3",
    fire="#E6EEF8",
)
FONT = "'Fira Code','JetBrains Mono',Consolas,'DejaVu Sans Mono',monospace"


# --------------------------------------------------------------------------- API
def gql(token, query, variables=None):
    body = json.dumps({"query": query, "variables": variables or {}}).encode()
    req = urllib.request.Request(
        API,
        data=body,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "profile-cards-generator",
        },
    )
    last = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.load(resp)
            if data.get("data") is None:
                raise RuntimeError(data.get("errors"))
            return data["data"]
        except (urllib.error.URLError, RuntimeError, TimeoutError) as exc:
            last = exc
            time.sleep(2 * (attempt + 1))
    sys.exit(f"GitHub API request failed after retries: {last}")


PROFILE_Q = """
query($login:String!){ user(login:$login){
  createdAt
  followers{ totalCount }
  pullRequests{ totalCount }
  issues{ totalCount }
  repositoriesContributedTo(first:1, contributionTypes:[COMMIT,ISSUE,PULL_REQUEST,REPOSITORY]){ totalCount }
}}"""

REPOS_Q = """
query($login:String!,$after:String){ user(login:$login){
  repositories(first:100, after:$after, ownerAffiliations:OWNER, isFork:false){
    pageInfo{ hasNextPage endCursor }
    nodes{ stargazerCount
      languages(first:10, orderBy:{field:SIZE, direction:DESC}){ edges{ size node{ name color } } }
    }
  }
}}"""

CAL_Q = """
query($login:String!,$from:DateTime!,$to:DateTime!){ user(login:$login){
  contributionsCollection(from:$from, to:$to){
    totalCommitContributions
    restrictedContributionsCount
    contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount } } }
  }
}}"""


def iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def fetch_live(token, login):
    prof = gql(token, PROFILE_Q, {"login": login})["user"]
    created = datetime.fromisoformat(prof["createdAt"].replace("Z", "+00:00"))

    stars, langs = 0, {}
    after = None
    while True:
        page = gql(token, REPOS_Q, {"login": login, "after": after})["user"]["repositories"]
        for repo in page["nodes"]:
            stars += repo["stargazerCount"]
            edges = repo["languages"]["edges"]
            repo_total = sum(edge["size"] for edge in edges) or 1
            for edge in edges:
                name = edge["node"]["name"]
                entry = langs.setdefault(name, {"size": 0, "color": edge["node"]["color"]})
                # Equal weight per repository: one huge repo cannot drown
                # out languages used across many smaller projects.
                entry["size"] += 1000 * edge["size"] / repo_total
        if not page["pageInfo"]["hasNextPage"]:
            break
        after = page["pageInfo"]["endCursor"]

    now = datetime.now(timezone.utc)
    days, commits = {}, 0
    for year in range(created.year, now.year + 1):
        start = max(created, datetime(year, 1, 1, tzinfo=timezone.utc))
        end = min(now, datetime(year, 12, 31, 23, 59, 59, tzinfo=timezone.utc))
        coll = gql(token, CAL_Q, {"login": login, "from": iso(start), "to": iso(end)})["user"][
            "contributionsCollection"
        ]
        commits += coll["totalCommitContributions"] + coll["restrictedContributionsCount"]
        for week in coll["contributionCalendar"]["weeks"]:
            for day in week["contributionDays"]:
                days[date.fromisoformat(day["date"])] = day["contributionCount"]

    return dict(
        login=login,
        created=created.date(),
        stars=stars,
        commits=commits,
        prs=prs_count(prof),
        issues=prof["issues"]["totalCount"],
        contributed_to=prof["repositoriesContributedTo"]["totalCount"],
        langs=langs,
        days=days,
    )


def prs_count(prof):
    return prof["pullRequests"]["totalCount"]


def demo_data(login):
    rnd = random.Random(7)
    today = datetime.now(timezone.utc).date()
    start = today - timedelta(days=500)
    days = {}
    for i in range(501):
        d = start + timedelta(days=i)
        days[d] = rnd.choice([0, 0, 1, 2, 3, 5]) if i < 480 else rnd.choice([1, 2, 4])
    return dict(
        login=login,
        created=start,
        stars=12,
        commits=sum(days.values()),
        prs=34,
        issues=5,
        contributed_to=9,
        langs={
            "Java": {"size": 52000, "color": "#b07219"},
            "JavaScript": {"size": 21000, "color": "#f1e05a"},
            "Python": {"size": 9000, "color": "#3572A5"},
            "HTML": {"size": 7000, "color": "#e34c26"},
            "CSS": {"size": 4000, "color": "#563d7c"},
            "TypeScript": {"size": 3000, "color": "#3178c6"},
            "Shell": {"size": 1500, "color": "#89e051"},
            "C++": {"size": 900, "color": "#f34b7d"},
        },
        days=days,
    )


# ------------------------------------------------------------------------ streaks
def streaks(days):
    """Return (current, cur_start, cur_end), (longest, long_start, long_end)."""
    items = sorted(days.items())
    longest = (0, None, None)
    run, run_start = 0, None
    for d, count in items:
        if count > 0:
            if run == 0:
                run_start = d
            run += 1
            if run > longest[0]:
                longest = (run, run_start, d)
        else:
            run = 0

    idx = len(items) - 1
    if idx >= 0 and items[idx][1] == 0:  # today has no contribution yet: streak is still alive
        idx -= 1
    cur, cur_start, cur_end = 0, None, None
    while idx >= 0 and items[idx][1] > 0:
        cur_end = cur_end or items[idx][0]
        cur_start = items[idx][0]
        cur += 1
        idx -= 1
    return (cur, cur_start, cur_end), longest


# ------------------------------------------------------------------------ drawing
def fmt_date(d):
    return f"{d:%b} {d.day}, {d.year}"


def card(w, h, label, body, updated, title=None):
    title_svg = (
        f'<text x="25" y="35" font-size="17" font-weight="700" fill="{T["title"]}">{escape(title)}</text>'
        if title
        else ""
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">
<title>{escape(label)}</title>
<rect x="0.5" y="0.5" rx="4.5" width="{w - 1}" height="{h - 1}" fill="{T['bg']}" stroke="{T['border']}"/>
<g font-family="{FONT}">
{title_svg}
{body}
<text x="{w - 12}" y="{h - 9}" font-size="9" text-anchor="end" fill="{T['dim']}">updated {updated} UTC</text>
</g>
</svg>
"""


def render_stats(d, updated):
    rows = [
        ("Total Stars Earned", d["stars"]),
        ("Total Commits", d["commits"]),
        ("Total PRs", d["prs"]),
        ("Total Issues", d["issues"]),
        ("Contributed to", d["contributed_to"]),
    ]
    body = []
    for i, (name, value) in enumerate(rows):
        y = 70 + i * 26
        body.append(f'<circle cx="31" cy="{y - 4}" r="3" fill="{T["accent"]}"/>')
        body.append(f'<text x="43" y="{y}" font-size="12" fill="{T["text"]}">{escape(name)}:</text>')
        body.append(
            f'<text x="290" y="{y}" font-size="12" font-weight="700" text-anchor="end" fill="{T["title"]}">{value:,}</text>'
        )
    total = sum(d["days"].values())
    size = 22 if total < 10000 else 17
    body.append(f'<circle cx="400" cy="100" r="46" fill="none" stroke="{T["border"]}" stroke-width="6"/>')
    body.append(
        f'<circle cx="400" cy="100" r="46" fill="none" stroke="{T["accent"]}" stroke-width="6" '
        f'stroke-dasharray="230 60" stroke-linecap="round" transform="rotate(-90 400 100)"/>'
    )
    body.append(
        f'<text x="400" y="{100 + size // 3}" font-size="{size}" font-weight="700" text-anchor="middle" fill="{T["title"]}">{total:,}</text>'
    )
    body.append(f'<text x="400" y="118" font-size="9" text-anchor="middle" fill="{T["text"]}">contributions</text>')
    return card(495, 195, f"{d['login']}'s GitHub stats", "\n".join(body), updated, title=f"{d['login']}'s GitHub Stats")


def render_langs(d, updated, top=8):
    ranked = sorted(d["langs"].items(), key=lambda kv: kv[1]["size"], reverse=True)[:top]
    total = sum(v["size"] for _, v in ranked) or 1
    body = ['<clipPath id="bar"><rect x="25" y="50" width="250" height="8" rx="4"/></clipPath>']
    body.append('<g clip-path="url(#bar)">')
    x = 25.0
    for _, v in ranked:
        width = 250 * v["size"] / total
        body.append(f'<rect x="{x:.2f}" y="50" width="{width:.2f}" height="8" fill="{v["color"] or T["accent"]}"/>')
        x += width
    body.append("</g>")
    for i, (name, v) in enumerate(ranked):
        col, row = i % 2, i // 2
        cx, y = 25 + col * 130, 85 + row * 24
        pct = 100 * v["size"] / total
        short = name if len(name) <= 10 else name[:9] + "…"
        body.append(f'<circle cx="{cx + 5}" cy="{y - 4}" r="5" fill="{v["color"] or T["accent"]}"/>')
        body.append(f'<text x="{cx + 16}" y="{y}" font-size="11" fill="{T["text"]}">{escape(short)}</text>')
        body.append(
            f'<text x="{cx + 118}" y="{y}" font-size="11" text-anchor="end" fill="{T["dim"]}">{pct:.1f}%</text>'
        )
    return card(300, 195, "Most used languages", "\n".join(body), updated, title="Most Used Languages")


def render_streak(d, updated):
    (cur, cs, ce), (lng, ls, le) = streaks(d["days"])
    today = datetime.now(timezone.utc).date()
    total = sum(d["days"].values())
    first = min(d["days"]) if d["days"] else d["created"]

    def rng(a, b):
        if a is None:
            return "no active streak"
        end = "Today" if b == today else fmt_date(b)
        return f"{fmt_date(a)} - {end}"

    body = [
        f'<line x1="165" y1="45" x2="165" y2="150" stroke="{T["border"]}"/>',
        f'<line x1="330" y1="45" x2="330" y2="150" stroke="{T["border"]}"/>',
        # total
        f'<text x="82" y="90" font-size="28" font-weight="700" text-anchor="middle" fill="{T["title"]}">{total:,}</text>',
        f'<text x="82" y="120" font-size="12" text-anchor="middle" fill="{T["text"]}">Total Contributions</text>',
        f'<text x="82" y="140" font-size="9" text-anchor="middle" fill="{T["dim"]}">{fmt_date(first)} - Present</text>',
        # current
        f'<circle cx="247" cy="82" r="36" fill="none" stroke="{T["border"]}" stroke-width="5"/>',
        f'<circle cx="247" cy="82" r="36" fill="none" stroke="{T["fire"]}" stroke-width="5" stroke-dasharray="190 36" stroke-linecap="round" transform="rotate(-90 247 82)"/>',
        f'<text x="247" y="91" font-size="26" font-weight="700" text-anchor="middle" fill="{T["title"]}">{cur:,}</text>',
        f'<text x="247" y="136" font-size="12" font-weight="700" text-anchor="middle" fill="{T["fire"]}">Current Streak</text>',
        f'<text x="247" y="154" font-size="9" text-anchor="middle" fill="{T["dim"]}">{escape(rng(cs, ce))}</text>',
        # longest
        f'<text x="412" y="90" font-size="28" font-weight="700" text-anchor="middle" fill="{T["title"]}">{lng:,}</text>',
        f'<text x="412" y="120" font-size="12" text-anchor="middle" fill="{T["text"]}">Longest Streak</text>',
        f'<text x="412" y="140" font-size="9" text-anchor="middle" fill="{T["dim"]}">{escape(rng(ls, le))}</text>',
    ]
    return card(495, 195, "GitHub contribution streak", "\n".join(body), updated)


# ---------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", default=os.environ.get("GH_USER") or os.environ.get("GITHUB_REPOSITORY_OWNER"))
    ap.add_argument("--out", default="assets")
    ap.add_argument("--demo", action="store_true", help="use fake data (no network)")
    args = ap.parse_args()
    if not args.user:
        sys.exit("No user given: pass --user or set GH_USER")

    if args.demo:
        data = demo_data(args.user)
    else:
        token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
        if not token:
            sys.exit("No token: set GH_TOKEN or GITHUB_TOKEN")
        data = fetch_live(token, args.user)

    updated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
    os.makedirs(args.out, exist_ok=True)
    for name, svg in (
        ("stats.svg", render_stats(data, updated)),
        ("langs.svg", render_langs(data, updated)),
        ("streak.svg", render_streak(data, updated)),
    ):
        path = os.path.join(args.out, name)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(svg)
        print("wrote", path)


if __name__ == "__main__":
    main()
