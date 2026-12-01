
import os
import json
import urllib.request
from datetime import datetime, timedelta, timezone
from html import escape

USERNAME = "viveksanap04"

TOKEN = os.environ.get("GH_TOKEN")

if not TOKEN:
    raise ValueError("GitHub token is missing!")

# Fetch GitHub contribution history.
query = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
  }
}
"""

payload = json.dumps({
    "query": query,
    "variables": {"login": USERNAME}
}).encode()

request = urllib.request.Request(
    "https://api.github.com/graphql",
    data=payload,
    headers={
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json"
    }
)

with urllib.request.urlopen(request) as response:
    result = json.loads(response.read())

calendar = result["data"]["user"]["contributionsCollection"]["contributionCalendar"]

days = [
    day
    for week in calendar["weeks"]
    for day in week["contributionDays"]
]

# SVG dimensions.
CELL = 17
GAP = 5
MARGIN = 35

WIDTH = MARGIN * 2 + 53 * (CELL + GAP)
HEIGHT = MARGIN * 2 + 7 * (CELL + GAP) + 75

svg = [
    f'<svg xmlns="http://www.w3.org/2000/svg" '
    f'width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}">',
    '<rect width="100%" height="100%" rx="18" fill="#10251c"/>',
    '<text x="35" y="35" fill="#a7edb5" '
    'font-size="21" font-weight="bold">Vivek\'s Contribution Garden 🌳</text>'
]

total_trees = 0

# Each contribution day becomes a garden tile.
for index, day in enumerate(days):

    row = index % 7
    col = index // 7

    x = MARGIN + col * (CELL + GAP)
    y = MARGIN + 35 + row * (CELL + GAP)

    count = day["contributionCount"]

    if count == 0:
        emoji = "🕳️"
        color = "#49382b"
    elif count <= 2:
        emoji = "🌱"
        color = "#315c38"
        total_trees += 1
    elif count <= 5:
        emoji = "🌲"
        color = "#28613b"
        total_trees += 1
    else:
        emoji = "🌳"
        color = "#174b30"
        total_trees += 1

    svg.append(
        f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" '
        f'rx="4" fill="{color}"/>'
    )

    svg.append(
        f'<text x="{x + CELL/2}" y="{y + CELL - 3}" '
        f'font-size="12" text-anchor="middle">{emoji}</text>'
    )

    svg.append(
        f'<title>{escape(day["date"])}: {count} contributions</title>'
    )

# Footer statistics.
svg.append(
    f'<text x="{MARGIN}" y="{HEIGHT - 25}" '
    f'fill="#a7edb5" font-size="14">'
    f'Total contributions: {calendar["totalContributions"]} '
    f'| Growing trees: {total_trees}</text>'
)

svg.append("</svg>")

os.makedirs("dist", exist_ok=True)

with open(
    "dist/contribution-garden.svg",
    "w",
    encoding="utf-8"
) as file:
    file.write("\n".join(svg))

print("Contribution garden generated successfully!")
