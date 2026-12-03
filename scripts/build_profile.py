"""Build public-data SVG cards for the profile README."""

from __future__ import annotations

import argparse
import json
import math
import os
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape


PALETTES = {
    "dark": {
        "background": "#0d1117",
        "panel": "#151b23",
        "border": "#30363d",
        "text": "#f0f6fc",
        "muted": "#9198a1",
        "track": "#30363d",
        "accent": "#3fb950",
        "blue": "#58a6ff",
        "orange": "#f0883e",
    },
    "light": {
        "background": "#ffffff",
        "panel": "#f6f8fa",
        "border": "#d1d9e0",
        "text": "#1f2328",
        "muted": "#59636e",
        "track": "#d1d9e0",
        "accent": "#1a7f37",
        "blue": "#0969da",
        "orange": "#bc4c00",
    },
}

LANGUAGE_COLORS = {
    "PHP": "#777bb4",
    "Blade": "#f7523f",
    "TypeScript": "#3178c6",
    "JavaScript": "#e2bc30",
    "Python": "#3572a5",
}


def api(path: str, **params: object) -> object:
    url = f"https://api.github.com{path}"
    if params:
        url += "?" + urlencode(params)
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "Lutpiuuww-profile-cards",
    }
    if token := os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    with urlopen(Request(url, headers=headers), timeout=25) as response:
        return json.load(response)


def t(x: int, y: int, value: object, color: str, size: int = 14,
      weight: int = 400, anchor: str = "start", mono: bool = False) -> str:
    family = "ui-monospace,Consolas,monospace" if mono else "-apple-system,BlinkMacSystemFont,Segoe UI,Arial,sans-serif"
    return (f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
            f'font-weight="{weight}" text-anchor="{anchor}" font-family="{family}">'
            f'{escape(str(value))}</text>')


def rect(x: int, y: int, width: int, height: int, fill: str,
         radius: int = 0, stroke: str | None = None) -> str:
    outline = f' stroke="{stroke}"' if stroke else ""
    return (f'<rect x="{x}" y="{y}" width="{width}" height="{height}" '
            f'rx="{radius}" fill="{fill}"{outline}/>')


def wrap(parts: list[str], palette: dict[str, str], width: int = 450,
         height: int = 220, title: str | None = None, subtitle: str | None = None) -> str:
    body = [rect(0.5, 0.5, width - 1, height - 1, palette["background"], 10, palette["border"])]
    if title:
        body.append(t(24, 34, title, palette["muted"], 11, 700))
    if subtitle:
        body.append(t(24, 53, subtitle, palette["muted"], 10))
    body.extend(parts)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img">' + "".join(body) + "</svg>\n")


def terminal(p: dict[str, str]) -> str:
    rows = [
        ("Name", "Muhammad Luthfi Fadil"),
        ("Handle", "Lutpiuuww"),
        ("Study", "Information Systems"),
        ("Campus", "Universitas Malikussaleh"),
        ("Based", "South Sumatra, Indonesia"),
        ("Focus", "Web applications + AI projects"),
        ("Stack", "TypeScript / JavaScript / Python / PHP"),
        ("Learning", "Backend systems + cloud"),
    ]
    parts = [rect(18, 18, 538, 304, p["panel"], 10, p["border"]),
             t(36, 52, "lutpiuuww@github ~", p["accent"], 16, 700, mono=True),
             f'<line x1="36" y1="67" x2="538" y2="67" stroke="{p["border"]}"/>']
    for index, (key, value) in enumerate(rows):
        y = 96 + index * 26
        parts.extend((
            t(36, y, key, p["orange"], 13, mono=True),
            f'<line x1="116" y1="{y-4}" x2="158" y2="{y-4}" stroke="{p["muted"]}" stroke-dasharray="2 5"/>',
            t(170, y, value, p["text"], 13, mono=True),
        ))
    parts.extend((
        t(36, 300, "~/building-things-that-work", p["blue"], 13, mono=True),
        t(590, 61, "~ whoami", p["text"], 21, 700, mono=True),
        rect(590, 83, 288, 94, p["panel"], 7),
        t(607, 111, "Muhammad Luthfi Fadil", p["text"], 14, mono=True),
        t(607, 136, "Information Systems student", p["muted"], 12, mono=True),
        t(607, 158, "Developer · South Sumatra", p["muted"], 12, mono=True),
        t(590, 217, "TypeScript   JavaScript", p["blue"], 13, mono=True),
        t(590, 244, "Python       PHP", p["accent"], 13, mono=True),
        t(590, 298, "github.com/Lutpiuuww", p["muted"], 12, mono=True),
    ))
    return wrap(parts, p, 900, 340)


def terminal_mobile(p: dict[str, str]) -> str:
    rows = [
        ("NAME", "Muhammad Luthfi Fadil"),
        ("CAMPUS", "Universitas Malikussaleh"),
        ("FOCUS", "Web applications + AI"),
        ("STACK", "TypeScript / JS / Python / PHP"),
        ("LEARNING", "Backend systems + cloud"),
    ]
    parts = [rect(12, 12, 306, 318, p["panel"], 9, p["border"]),
             t(26, 39, "lutpiuuww@github ~", p["accent"], 14, 700, mono=True),
             f'<line x1="26" y1="53" x2="304" y2="53" stroke="{p["border"]}"/>']
    for index, (key, value) in enumerate(rows):
        y = 77 + index * 48
        parts.extend((t(26, y, key, p["orange"], 10, 700, mono=True),
                      t(26, y + 19, value, p["text"], 13, mono=True)))
    parts.extend((
        rect(12, 344, 306, 112, p["panel"], 9, p["border"]),
        t(26, 369, "~ whoami", p["text"], 16, 700, mono=True),
        t(26, 394, "Information Systems student", p["muted"], 12, mono=True),
        t(26, 416, "South Sumatra, Indonesia", p["muted"], 12, mono=True),
        t(26, 440, "github.com/Lutpiuuww", p["blue"], 12, mono=True),
    ))
    return wrap(parts, p, 330, 470)


def summary(user: dict, repos: list[dict], p: dict[str, str]) -> str:
    since = datetime.now(timezone.utc) - timedelta(days=365)
    active = sum(datetime.fromisoformat(repo["pushed_at"].replace("Z", "+00:00")) >= since for repo in repos)
    total = len(repos)
    stats = [
        ("Public repos", total),
        ("Followers", user["followers"]),
        ("Following", user["following"]),
        ("Stars earned", sum(repo["stargazers_count"] for repo in repos)),
    ]
    parts = []
    for index, (label, value) in enumerate(stats):
        y = 88 + index * 34
        parts.extend((t(28, y, label, p["text"], 14),
                      t(245, y, value, p["accent"], 18, 700, "end")))
    ratio = active / total if total else 0
    circumference = 2 * math.pi * 48
    parts.extend((
        f'<circle cx="351" cy="130" r="48" fill="none" stroke="{p["track"]}" stroke-width="10"/>',
        f'<circle cx="351" cy="130" r="48" fill="none" stroke="{p["blue"]}" stroke-width="10" '
        f'stroke-linecap="round" stroke-dasharray="{ratio*circumference:.1f} {circumference:.1f}" '
        'transform="rotate(-90 351 130)"/>',
        t(351, 135, f"{round(ratio*100)}%", p["text"], 25, 700, "middle"),
        t(351, 198, "ACTIVE REPOS · 12M", p["muted"], 10, 600, "middle"),
    ))
    return wrap(parts, p, title="GITHUB AT A GLANCE", subtitle="PUBLIC DATA")


def languages(repos: list[dict], p: dict[str, str]) -> str:
    counts = Counter(repo["language"] for repo in repos if repo.get("language"))
    total = sum(counts.values())
    entries = counts.most_common(6)
    if len(counts) > 6:
        entries = entries[:5] + [("Other", sum(value for _, value in counts.most_common()[5:]))]
    parts = [rect(24, 78, 402, 14, p["track"], 4)]
    cursor = 24
    for name, count in entries:
        width = round(402 * count / total) if total else 0
        color = LANGUAGE_COLORS.get(name, p["muted"])
        parts.append(rect(cursor, 78, width, 14, color, 1))
        cursor += width
    for index, (name, count) in enumerate(entries):
        col, row = index % 2, index // 2
        x, y = 24 + col * 208, 130 + row * 31
        color = LANGUAGE_COLORS.get(name, p["muted"])
        parts.extend((f'<circle cx="{x+6}" cy="{y-5}" r="5" fill="{color}"/>',
                      t(x + 20, y, name, p["text"], 13),
                      t(x + 190, y, f"{count/total:.0%}" if total else "0%", p["muted"], 12, anchor="end")))
    if not entries:
        parts.append(t(24, 140, "No repository languages yet", p["muted"], 14))
    return wrap(parts, p, title="PRIMARY LANGUAGES", subtitle="BY PUBLIC REPOSITORY")


def shorten(value: str, limit: int) -> str:
    return value if len(value) <= limit else value[:limit - 1] + "…"


def projects(repos: list[dict], p: dict[str, str], username: str) -> str:
    candidates = [repo for repo in repos if repo["name"].lower() not in
                  {username.lower(), f"{username.lower()}.github.io"} and not repo["fork"]]
    candidates.sort(key=lambda repo: repo["pushed_at"], reverse=True)
    parts = []
    for index, repo in enumerate(candidates[:3]):
        y = 86 + index * 52
        when = datetime.fromisoformat(repo["pushed_at"].replace("Z", "+00:00")).strftime("%d %b %Y")
        parts.extend((
            rect(24, y - 24, 402, 44, p["panel"], 5),
            t(36, y - 5, shorten(repo["name"], 37), p["text"], 13, 600),
            t(36, y + 12, f'{repo.get("language") or "Repository"}  ·  Updated {when}', p["muted"], 11),
        ))
    if not candidates:
        parts.append(t(24, 115, "No public projects yet", p["muted"], 14))
    return wrap(parts, p, title="RECENT PROJECTS", subtitle="LATEST REPOSITORY UPDATES")


def activity(events: list[dict], p: dict[str, str]) -> str:
    counts = Counter(datetime.fromisoformat(event["created_at"].replace("Z", "+00:00")).weekday()
                     for event in events)
    peak = max(counts.values(), default=0)
    parts = [f'<line x1="30" y1="174" x2="420" y2="174" stroke="{p["border"]}"/>']
    names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    for day, name in enumerate(names):
        x = 42 + day * 56
        height = round(79 * counts[day] / peak) if peak else 0
        if height:
            parts.append(rect(x, 174 - height, 27, height, p["accent"] if day < 5 else p["blue"], 3))
        parts.append(t(x + 13, 194, name, p["muted"], 12, anchor="middle"))
    parts.append(t(24, 214, f"{len(events)} recent public events available", p["muted"], 11))
    return wrap(parts, p, title="PUBLIC ACTIVITY", subtitle="WEEKDAY MIX · UP TO 100 RECENT EVENTS")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--user", default="Lutpiuuww")
    parser.add_argument("--out", type=Path, default=Path("assets"))
    args = parser.parse_args()

    user = api(f"/users/{args.user}")
    repos = []
    page = 1
    while True:
        batch = api(f"/users/{args.user}/repos", per_page=100, page=page, type="owner")
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    events = api(f"/users/{args.user}/events/public", per_page=100)

    args.out.mkdir(parents=True, exist_ok=True)
    for mode, palette in PALETTES.items():
        cards = {
            "terminal": terminal(palette),
            "terminal-mobile": terminal_mobile(palette),
            "summary": summary(user, repos, palette),
            "languages": languages(repos, palette),
            "projects": projects(repos, palette, args.user),
            "activity": activity(events, palette),
        }
        for name, svg in cards.items():
            (args.out / f"{name}-{mode}.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
