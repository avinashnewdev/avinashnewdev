#!/usr/bin/env python3
"""Build an animated red/black/white GitHub contribution calendar with a moving cat."""
import json
import urllib.request
from datetime import date, timedelta
from pathlib import Path

USERNAME = "avinashnewdev"
API_URL = f"https://github-contributions-api.jogruber.de/v4/{USERNAME}?y=last"
OUT = Path("assets/contribution-cat.svg")

CELL = 10
GAP = 3
STEP = CELL + GAP
COLS = 53
ROWS = 7
LEFT = 28
TOP = 42
WIDTH = 760
HEIGHT = 154

PALETTE = ["#171717", "#4b1018", "#851522", "#c51f32", "#f04455"]

def fetch_contributions():
    request = urllib.request.Request(API_URL, headers={"User-Agent": "Avinash-REDLINE-Profile/1.0"})
    with urllib.request.urlopen(request, timeout=25) as response:
        payload = json.loads(response.read().decode("utf-8"))
    entries = payload.get("contributions", [])
    if not entries:
        raise RuntimeError("Contribution API returned no calendar entries.")
    return {entry["date"]: max(0, min(4, int(entry.get("level", 0)))) for entry in entries}

def cat_svg():
    # The cat walks vertically: top-to-bottom in one column, then bottom-to-top in the next.
    # This makes the visible movement predominantly up/down rather than left/right.
    points = []
    for col in range(COLS):
        rows = range(ROWS) if col % 2 == 0 else range(ROWS - 1, -1, -1)
        for row in rows:
            x = LEFT + col * STEP + CELL / 2
            y = TOP + row * STEP + CELL / 2
            points.append((x, y))
    path = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    duration = max(28, min(55, len(points) * 0.12))
    return f"""
  <path d="{path}" fill="none" stroke="#e32636" stroke-width="1.2" stroke-dasharray="2 5" opacity=".18"/>
  <g>
    <animateMotion dur="{duration:.1f}s" repeatCount="indefinite" rotate="auto" path="{path}"/>
    <g transform="translate(-9,-8)">
      <!-- compact custom pixel-cat mascot -->
      <path d="M3 11 C1 8 1 5 4 4 C6 3 8 4 9 6 C12 4 16 5 17 8 C19 12 16 15 12 15 L7 15 C4 15 2 14 3 11Z"
            fill="#ffffff" stroke="#090909" stroke-width="1.2"/>
      <path d="M4 6 L3 1 L8 4 M13 5 L17 2 L17 8" fill="#ffffff" stroke="#090909" stroke-width="1.2" stroke-linejoin="round"/>
      <path d="M7 9h1 M13 9h1" stroke="#111111" stroke-width="1.3" stroke-linecap="round"/>
      <path d="M9 11h2" stroke="#e32636" stroke-width="1.4" stroke-linecap="round"/>
      <path d="M4 14l-1 3 M8 15l-1 3 M14 14l1 3" stroke="#ffffff" stroke-width="2" stroke-linecap="round">
        <animate attributeName="d" dur=".42s" repeatCount="indefinite"
          values="M4 14l-1 3 M8 15l-1 3 M14 14l1 3;M4 14l1 3 M8 15l1 3 M14 14l-1 3;M4 14l-1 3 M8 15l-1 3 M14 14l1 3"/>
      </path>
      <path d="M17 10 C22 8 22 4 19 3" fill="none" stroke="#e32636" stroke-width="2" stroke-linecap="round">
        <animate attributeName="d" dur=".8s" repeatCount="indefinite"
          values="M17 10 C22 8 22 4 19 3;M17 10 C22 12 23 7 21 5;M17 10 C22 8 22 4 19 3"/>
      </path>
      <path d="M5 7h10" stroke="#e32636" stroke-width="1.4"/>
    </g>
  </g>"""

def render(levels):
    today = date.today()
    start = today - timedelta(days=364)
    # Align the first displayed day to Sunday and retain the 53-column GitHub calendar shape.
    start -= timedelta(days=(start.weekday() + 1) % 7)
    cells = []
    for col in range(COLS):
        for row in range(ROWS):
            day = start + timedelta(days=col * 7 + row)
            level = levels.get(day.isoformat(), 0)
            x = LEFT + col * STEP
            y = TOP + row * STEP
            # Active contribution cells gently pulse in their own red shade.
            # Different delays keep the fading soft and unsynchronized, not like a flash.
            pulse = (
                f'<animate attributeName="opacity" values="0.62;1;0.62" '
                f'dur="{4.2 + ((col * 7 + row) % 9) * 0.22:.2f}s" '
                f'begin="-{((col * 7 + row) % 13) * 0.31:.2f}s" repeatCount="indefinite"/>'
                if level > 0 else ""
            )
            cells.append(
                f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2" '
                f'fill="{PALETTE[level]}" stroke="#2a2a2a" stroke-width=".35">'
                f'{pulse}<title>{day.isoformat()}: contribution level {level}</title></rect>'
            )
    active = sum(1 for value in levels.values() if value > 0)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
      width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img"
      aria-labelledby="title desc">
      <title id="title">Avinash Jadhav — REDLINE Cat Contribution Activity</title>
      <desc id="desc">A white cat walks across a red and black contribution calendar based on GitHub activity.</desc>
      <rect width="100%" height="100%" rx="10" fill="#080808"/>
      <text x="28" y="23" fill="#ffffff" font-family="Arial, sans-serif" font-size="13" font-weight="700" letter-spacing="2">CONTRIBUTION ACTIVITY</text>
      <text x="732" y="23" fill="#e32636" text-anchor="end" font-family="monospace" font-size="9" letter-spacing="1">REDLINE / CAT MODE</text>
      <g>{''.join(cells)}</g>
      {cat_svg()}
      <g transform="translate(28,139)" font-family="monospace" font-size="8" fill="#888888">
        <text x="0" y="0">LESS</text>
        {''.join(f'<rect x="{34+i*13}" y="-8" width="9" height="9" rx="2" fill="{color}"/>' for i, color in enumerate(PALETTE))}
        <text x="104" y="0">MORE</text>
        <text x="704" y="0" text-anchor="end" fill="#666666">{active} ACTIVE DAYS · LAST 12 MONTHS</text>
      </g>
      <rect x=".5" y=".5" width="{WIDTH-1}" height="{HEIGHT-1}" rx="10" fill="none" stroke="#333333"/>
    </svg>'''

def main():
    levels = fetch_contributions()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(render(levels), encoding="utf-8")
    print(f"Generated {OUT} from {len(levels)} contribution dates.")

if __name__ == "__main__":
    main()
