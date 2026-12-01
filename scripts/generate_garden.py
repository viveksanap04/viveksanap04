import os
import json
import urllib.request
from html import escape

# ==========================================
# 1. GITHUB CONFIGURATION
# ==========================================

USERNAME = "viveksanap04"

TOKEN = os.environ.get("GH_TOKEN")

if not TOKEN:
    raise ValueError("GitHub token is missing!")

# ==========================================
# 2. FETCH GITHUB CONTRIBUTION DATA
# ==========================================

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
    "variables": {
        "login": USERNAME
    }
}).encode("utf-8")

request = urllib.request.Request(
    "https://api.github.com/graphql",
    data=payload,
    headers={
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json",
        "User-Agent": "Contribution-Garden"
    }
)

with urllib.request.urlopen(request, timeout=30) as response:
    result = json.loads(response.read())

if "errors" in result:
    raise RuntimeError(f"GitHub API error: {result['errors']}")

user = result["data"]["user"]

if user is None:
    raise ValueError(f"GitHub user not found: {USERNAME}")

calendar = user["contributionsCollection"]["contributionCalendar"]

days = [
    day
    for week in calendar["weeks"]
    for day in week["contributionDays"]
]

# ==========================================
# 3. GARDEN DESIGN
# ==========================================

CELL = 20
GAP = 7
MARGIN = 35

TOTAL_WEEKS = len(calendar["weeks"])

WIDTH = MARGIN * 2 + TOTAL_WEEKS * (CELL + GAP)

HEIGHT = 375

TITLE_Y = 43
GRID_Y = 90
STATS_Y = 345

svg = [
    f'<svg xmlns="http://www.w3.org/2000/svg" '
    f'width="{WIDTH}" height="{HEIGHT}" '
    f'viewBox="0 0 {WIDTH} {HEIGHT}">',

    '<rect width="100%" height="100%" '
    'rx="20" fill="#10251c"/>',

    f'<text x="{MARGIN}" y="{TITLE_Y}" '
    f'fill="#a7edb5" font-size="23" '
    f'font-weight="bold">'
    f'Vivek\'s Contribution Garden 🌳'
    f'</text>'
]

# ==========================================
# 4. TREE GROWTH RULES
# ==========================================

total_trees = 0

tree_counts = {
    "empty": 0,
    "seedling": 0,
    "growing": 0,
    "mature": 0
}

for index, day in enumerate(days):

    # Calculate tile position
    row = index % 7
    col = index // 7

    x = MARGIN + col * (CELL + GAP)
    y = GRID_Y + row * (CELL + GAP)

    count = day["contributionCount"]

    # --------------------------------------
    # 0 contributions: Empty soil
    # --------------------------------------

    if count == 0:

        emoji = "🕳️"
        color = "#49382b"

        tree_counts["empty"] += 1

    # --------------------------------------
    # 1 to 5 contributions: Seedling
    # --------------------------------------

    elif 1 <= count <= 5:

        emoji = "🌱"
        color = "#315c38"

        tree_counts["seedling"] += 1
        total_trees += 1

    # --------------------------------------
    # 6 to 10 contributions: Growing tree
    # --------------------------------------

    elif 6 <= count <= 10:

        emoji = "🌲"
        color = "#28613b"

        tree_counts["growing"] += 1
        total_trees += 1

    # --------------------------------------
    # 11 or more contributions: Mature tree
    # --------------------------------------

    else:

        emoji = "🌳"
        color = "#174b30"

        tree_counts["mature"] += 1
        total_trees += 1

    # ======================================
    # DRAW CONTRIBUTION TILE AND TREE
    # ======================================

    svg.append(
        f'<g>'
        f'<title>{escape(day["date"])}: '
        f'{count} contributions</title>'

        f'<rect x="{x}" y="{y}" '
        f'width="{CELL}" height="{CELL}" '
        f'rx="5" fill="{color}"/>'

        f'<text x="{x + CELL / 2}" '
        f'y="{y + CELL - 3}" '
        f'font-size="15" '
        f'text-anchor="middle">'
        f'{emoji}'
        f'</text>'

        f'</g>'
    )

# ==========================================
# 5. GARDEN STATISTICS
# ==========================================

svg.append(
    f'<text x="{MARGIN}" y="{STATS_Y}" '
    f'fill="#d0e8d5" font-size="15">'
    f'Total Contributions: {calendar["totalContributions"]}'
    f' | Growing Trees: {total_trees}'
    f'</text>'
)

# ==========================================
# 6. CLOSE SVG
# ==========================================

svg.append("</svg>")

# ==========================================
# 7. SAVE SVG FILE
# ==========================================

os.makedirs("dist", exist_ok=True)

output_path = "dist/contribution-garden.svg"

with open(output_path, "w", encoding="utf-8") as file:
    file.write("\n".join(svg))

# ==========================================
# 8. PRINT RESULTS
# ==========================================

print("🌳 Contribution Garden generated successfully!")

print(f"Total Contributions: {calendar['totalContributions']}")
print(f"Total Growing Trees: {total_trees}")

print(f"Empty Soil: {tree_counts['empty']}")
print(f"Seedlings: {tree_counts['seedling']}")
print(f"Growing Trees: {tree_counts['growing']}")
print(f"Mature Trees: {tree_counts['mature']}")

print(f"SVG saved at: {output_path}")
