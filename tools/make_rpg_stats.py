"""Draw the GitHub stats cards in the retro RPG style.

Fetches public data from the GitHub GraphQL API and writes
profile-assets/stats.svg, profile-assets/languages.svg and
profile-assets/streak.svg. Run by .github/workflows/rpg-stats.yml.

    GITHUB_TOKEN=... GITHUB_LOGIN=CasperNg-2004 python3 tools/make_rpg_stats.py

Pass --placeholder to write "awaiting first run" cards without calling the API.
"""
import datetime as dt
import json
import os
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_rpg_assets import (  # noqa: E402
    BG, CREAM, CYAN, DEEP, FONT, GOLD, LINE, MUTED, OUT, PANEL, PINK, ROYAL,
    pixel_text, svg, text_width, window,
)

API = "https://api.github.com/graphql"

PROFILE_QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    followers { totalCount }
    pullRequests { totalCount }
    issues { totalCount }
    contributionsCollection { contributionYears totalCommitContributions }
    repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
  }
}
"""

CALENDAR_QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
  }
}
"""


def graphql(token, query, **variables):
    req = urllib.request.Request(
        API,
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"Bearer {token}", "User-Agent": "rpg-stats"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = json.load(resp)
    if body.get("errors"):
        raise SystemExit(f"GitHub API error: {body['errors']}")
    return body["data"]["user"]


def fetch(token, login):
    user = graphql(token, PROFILE_QUERY, login=login)
    repos = user["repositories"]["nodes"]
    langs = {}
    for repo in repos:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            entry = langs.setdefault(name, {"size": 0, "color": edge["node"]["color"] or CYAN})
            entry["size"] += edge["size"]

    days = {}
    for year in sorted(user["contributionsCollection"]["contributionYears"]):
        cal = graphql(token, CALENDAR_QUERY, login=login,
                      **{"from": f"{year}-01-01T00:00:00Z", "to": f"{year}-12-31T23:59:59Z"})
        for week in cal["contributionsCollection"]["contributionCalendar"]["weeks"]:
            for day in week["contributionDays"]:
                days[day["date"]] = day["contributionCount"]

    return {
        "stars": sum(r["stargazerCount"] for r in repos),
        "commits": user["contributionsCollection"]["totalCommitContributions"],
        "prs": user["pullRequests"]["totalCount"],
        "issues": user["issues"]["totalCount"],
        "repos": user["repositories"]["totalCount"],
        "followers": user["followers"]["totalCount"],
        "languages": langs,
        "days": days,
    }


def streaks(days, today):
    """Total, current and longest streaks as (count, start, end)."""
    dates = sorted(d for d in days if d <= today.isoformat())
    total = sum(days[d] for d in dates)
    longest, run_start, best = 0, None, (0, None, None)
    prev = None
    for d in dates:
        if days[d] > 0:
            day = dt.date.fromisoformat(d)
            if prev is not None and (day - prev).days == 1 and run_start:
                longest += 1
            else:
                longest, run_start = 1, day
            prev = day
            if longest > best[0]:
                best = (longest, run_start, day)
        else:
            prev, run_start = None, None
    # current streak: count back from today, or from yesterday if today is still empty
    cur, day = 0, today
    if days.get(day.isoformat(), 0) == 0:
        day -= dt.timedelta(days=1)
    end = day
    while days.get(day.isoformat(), 0) > 0:
        cur += 1
        day -= dt.timedelta(days=1)
    current = (cur, day + dt.timedelta(days=1), end) if cur else (0, None, None)
    first = dt.date.fromisoformat(dates[0]) if dates else today
    return total, first, current, best


SHORT_NAMES = {"Jupyter Notebook": "Jupyter", "Dockerfile": "Docker", "Visual Basic .NET": "VB.NET"}


def clean(text):
    """Upper-case and drop characters the pixel font cannot draw."""
    return "".join(ch if ch in FONT else "?" for ch in text.upper())


def fmt_date(day):
    return day.isoformat() if day else "-"


def card_title(icon, label, x=26, y=26):
    return pixel_text(icon, x, y, 3, CYAN) + pixel_text(label, x + 30, y, 3, GOLD)


def updated_line(w, h, today):
    label = f"UPDATED {fmt_date(today)}"
    return pixel_text(label, w - 28 - text_width(label, 2), h - 34, 2, MUTED)


def stats_card(data, today):
    w, h = 480, 250
    rows = [
        ("*", "STARS EARNED", data["stars"]),
        ("$", "COMMITS (LAST YEAR)", data["commits"]),
        (">", "PULL REQUESTS", data["prs"]),
        ("=", "ISSUES OPENED", data["issues"]),
        ("^", "PUBLIC REPOS", data["repos"]),
    ]
    body = [window(0, 0, w, h), card_title("*", "PLAYER STATS")]
    for i, (icon, label, value) in enumerate(rows):
        y = 74 + i * 28
        body.append(pixel_text(icon, 30, y, 2, CYAN))
        body.append(pixel_text(label, 52, y, 2, CREAM))
        val = clean(f"{value:,}")
        body.append(pixel_text(val, w - 30 - text_width(val, 2), y, 2, GOLD))
    body.append(updated_line(w, h, today))
    return svg(w, h, "Player stats: " + ", ".join(f"{lab.title()} {v}" for _, lab, v in rows), "".join(body))


def languages_card(data, today):
    w, h = 480, 250
    langs = sorted(data["languages"].items(), key=lambda kv: kv[1]["size"], reverse=True)[:6]
    total = sum(v["size"] for _, v in langs) or 1
    body = [window(0, 0, w, h), card_title("^", "SKILL TREE")]
    # stacked bar
    x0, bw = 30, w - 60
    body.append(f'<rect x="{x0 - 3}" y="69" width="{bw + 6}" height="20" fill="{LINE}"/>'
                f'<rect x="{x0}" y="72" width="{bw}" height="14" fill="{DEEP}"/>')
    x = x0
    for i, (name, v) in enumerate(langs):
        seg = bw * v["size"] / total if i < len(langs) - 1 else x0 + bw - x
        body.append(f'<rect x="{x:.1f}" y="72" width="{seg:.1f}" height="14" fill="{v["color"]}"/>')
        x += seg
    for i, (name, v) in enumerate(langs):
        col, row = divmod(i, 3)
        lx, ly = 30 + col * 216, 108 + row * 28
        pct = f"{100 * v['size'] / total:.1f}%"
        body.append(f'<rect x="{lx}" y="{ly}" width="14" height="14" fill="{v["color"]}"/>')
        short = clean(SHORT_NAMES.get(name, name))[:10]
        body.append(pixel_text(short, lx + 22, ly, 2, CREAM))
        body.append(pixel_text(pct, lx + 206 - text_width(pct, 2), ly, 2, GOLD))
    if not langs:
        body.append(pixel_text("NO LANGUAGES YET", 30, 120, 2, MUTED))
    body.append(updated_line(w, h, today))
    title = "Skill tree — most-used languages: " + ", ".join(
        f"{n} {100 * v['size'] / total:.1f}%" for n, v in langs)
    return svg(w, h, title, "".join(body))


def streak_card(data, today):
    w, h = 980, 220
    total, first, current, best = streaks(data["days"], today)
    panels = [
        ("*", "CONTRIBUTIONS", f"{total:,}", f"{fmt_date(first)} - PRESENT", GOLD),
        ("~", "CURRENT STREAK", f"{current[0]} DAYS",
         f"{fmt_date(current[1])} - {fmt_date(current[2])}" if current[0] else "START A NEW ONE TODAY", PINK),
        ("^", "LONGEST STREAK", f"{best[0]} DAYS",
         f"{fmt_date(best[1])} - {fmt_date(best[2])}" if best[0] else "-", CYAN),
    ]
    body = [window(0, 0, w, h)]
    pw = (w - 48 - 2 * 16) // 3
    for i, (icon, label, value, sub, color) in enumerate(panels):
        px = 24 + i * (pw + 16)
        body.append(window(px, 24, pw, h - 76, fill=DEEP, outer=PANEL))
        lw = text_width(f"{icon} {label}", 2)
        lx = px + (pw - lw) // 2
        body.append(pixel_text(icon, lx, 46, 2, color))
        body.append(pixel_text(label, lx + text_width(icon + " ", 2) + 2, 46, 2, CREAM))
        val = clean(value)
        body.append(pixel_text(val, px + (pw - text_width(val, 4)) // 2, 74, 4, color))
        sub = clean(sub)
        ss = 2 if text_width(sub, 2) <= pw - 30 else 1
        body.append(pixel_text(sub, px + (pw - text_width(sub, ss)) // 2, 118, ss, MUTED))
    body.append(updated_line(w, h, today))
    title = (f"Quest streak: {total} total contributions, current streak {current[0]} days, "
             f"longest streak {best[0]} days")
    return svg(w, h, title, "".join(body))


def placeholder(name, w, h, icon, label):
    msg = "AWAITING FIRST QUEST RUN"
    body = (window(0, 0, w, h) + card_title(icon, label)
            + pixel_text(msg, (w - text_width(msg, 2)) // 2, h // 2 + 6, 2, MUTED))
    (OUT / name).write_text(svg(w, h, f"{label.title()} — waiting for the stats workflow to run", body))


def main():
    if "--placeholder" in sys.argv:
        placeholder("stats.svg", 480, 250, "*", "PLAYER STATS")
        placeholder("languages.svg", 480, 250, "^", "SKILL TREE")
        placeholder("streak.svg", 980, 220, "~", "QUEST STREAK")
        return
    token = os.environ.get("GITHUB_TOKEN")
    login = os.environ.get("GITHUB_LOGIN", "CasperNg-2004")
    if not token:
        raise SystemExit("Set GITHUB_TOKEN to call the GitHub API.")
    data = fetch(token, login)
    today = dt.datetime.now(dt.timezone.utc).date()
    (OUT / "stats.svg").write_text(stats_card(data, today))
    (OUT / "languages.svg").write_text(languages_card(data, today))
    (OUT / "streak.svg").write_text(streak_card(data, today))


if __name__ == "__main__":
    main()
