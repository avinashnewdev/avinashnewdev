#!/usr/bin/env python3
"""Render Avinash's live GitHub contribution calendar with a moving cat."""
from datetime import date, timedelta
from html import escape
from urllib.request import Request, urlopen
import re

USERNAME = "avinashnewdev"
OUTPUT = "assets/cat-contribution.svg"
COLORS = ["#171717", "#4B1017", "#8B1725", "#C51E32", "#FF3348"]
CELL = 11
GAP = 4
STEP = CELL + GAP
LEFT = 34
TOP = 43
WEEKS = 53
DAYS = 7
WIDTH = 1000
HEIGHT = 190

def fetch_levels():
    url = f"https://github.com/users/{USERNAME}/contributions"
    req = Request(url, headers={"User-Agent": "Mozilla/5.0 REDLINE-Cat-Activity"})
    with urlopen(req, timeout=30) as response:
        html = response.read().decode("utf-8", "replace")
    found = re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="(\d)"|data-level="(\d)"[^>]*data-date="(\d{4}-\d{2}-\d{2})"', html)
    by_date = {}
    for item in found:
        if item[0]:
            by_date[item[0]] = int(item[1])
        else:
            by_date[item[3]] = int(item[2])
    end = date.today()
    start = end - timedelta(days=370)
    levels = []
    day = start
    while day <= end:
        levels.append(by_date.get(day.isoformat(), 0))
        day += timedelta(days=1)
    # Align the first date to Sunday and keep a 53-column calendar.
    leading = (start.weekday() + 1) % 7
    levels = [0] * leading + levels
    levels = (levels + [0] * (WEEKS * DAYS))[:WEEKS * DAYS]
    return levels

def build_svg(levels):
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title desc">',
        '<title id="title">Avinash Jadhav GitHub contribution activity with a moving cat</title>',
        '<desc id="desc">A red, black and white contribution calendar. A small animated cat runs across the real contribution cells.</desc>',
        '<rect width="100%" height="100%" rx="12" fill="#080808"/>',
        '<text x="34" y="23" fill="#FFFFFF" font-family="Arial,sans-serif" font-size="13" font-weight="700" letter-spacing="2">CONTRIBUTION ACTIVITY</text>',
        '<text x="966" y="23" text-anchor="end" fill="#E32636" font-family="monospace" font-size="10" letter-spacing="1">REDLINE / CAT RUN</text>',
    ]
    for col in range(WEEKS):
        for row in range(DAYS):
            idx = col * DAYS + row
            x = LEFT + col * STEP
            y = TOP + row * STEP
            level = max(0, min(4, int(levels[idx])))
            parts.append(f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2" fill="{COLORS[level]}" stroke="#252525" stroke-width=".35"/>')
    # Cat follows the calendar in a continuous left-right zig-zag.
    coords = []
    for row in range(DAYS):
        cols = range(WEEKS) if row % 2 == 0 else range(WEEKS - 1, -1, -1)
        for col in cols:
            coords.append((LEFT + col * STEP + CELL / 2, TOP + row * STEP + CELL / 2))
    d = f"M {coords[0][0]} {coords[0][1]} " + " ".join(f"L {x} {y}" for x, y in coords[1:])
    # Stylized cat head, drawn in white with red details.
    parts.extend([
        f'<path d="{d}" fill="none" stroke="none" id="cat-route"/>',
        '<g id="running-cat" transform="translate(-12,-12)">',
        '<path d="M -10 -3 L -10 -11 L -3 -7 Q 0 -9 3 -7 L 10 -11 L 10 -3 Q 12 7 0 10 Q -12 7 -10 -3Z" fill="#FFFFFF" stroke="#E32636" stroke-width="1.3"/>',
        '<path d="M -6 -2 L -3 -2 M 3 -2 L 6 -2" stroke="#080808" stroke-width="1.8" stroke-linecap="round"/>',
        '<path d="M -1 2 L 1 2 L 0 4Z" fill="#E32636"/>',
        '<path d="M -7 3 L -12 2 M -7 5 L -12 6 M 7 3 L 12 2 M 7 5 L 12 6" stroke="#E32636" stroke-width=".8" stroke-linecap="round"/>',
        '<animateMotion dur="34s" repeatCount="indefinite" rotate="auto" path="' + escape(d, quote=True) + '"/>',
        '</g>',
        '<text x="34" y="174" fill="#888888" font-family="monospace" font-size="10">LESS</text>',
    ])
    for i, color in enumerate(COLORS):
        parts.append(f'<rect x="{82 + i * 17}" y="165" width="11" height="11" rx="2" fill="{color}"/>')
    parts.extend([
        '<text x="180" y="174" fill="#888888" font-family="monospace" font-size="10">MORE</text>',
        '<text x="966" y="174" text-anchor="end" fill="#777777" font-family="monospace" font-size="9">github.com/avinashnewdev</text>',
        '<rect x=".5" y=".5" width="999" height="189" rx="12" fill="none" stroke="#303030"/>',
        '</svg>'
    ])
    return "\n".join(parts)

if __name__ == "__main__":
    try:
        levels = fetch_levels()
    except Exception as exc:
        print(f"Contribution fetch failed: {exc}")
        levels = [0] * (WEEKS * DAYS)
    with open(OUTPUT, "w", encoding="utf-8") as file:
        file.write(build_svg(levels))
    print(f"Wrote {OUTPUT} with {len(levels)} calendar cells.")
