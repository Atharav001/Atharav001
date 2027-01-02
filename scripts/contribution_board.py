"""Draw a looping snake on the public GitHub contribution calendar."""

import json
import math
import sys
from pathlib import Path

LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
PALETTES = {
    "snake.svg": ["#eff2f4", "#c3e7dc", "#84cdba", "#43a58f", "#19735f", "#192e38", "#72808c"],
    "snake-dark.svg": ["#1b222b", "#193f3a", "#216358", "#328c7a", "#58b49d", "#e2fff5", "#84939e"],
}
STEP = 16


def ladder(start, end):
    x, y = start
    dx, dy = end[0] - x, end[1] - y
    length = math.hypot(dx, dy)
    angle = math.degrees(math.atan2(dy, dx))
    rungs = "".join(f"M{offset} -4v8" for offset in range(4, int(length), 9))
    return (f'<path transform="translate({x} {y}) rotate({angle:.2f})" '
            f'd="M0 -4h{length:.2f}M0 4h{length:.2f}{rungs}"/>')


def board(weeks, palette):
    width = STEP * len(weeks)
    tiles = []
    for column, week in enumerate(weeks):
        for day in week["contributionDays"]:
            x = column * STEP + 2
            y = day["weekday"] * STEP + 2
            color = palette[LEVELS.index(day["contributionLevel"])]
            tiles.append(f'<rect x="{x}" y="{y}" width="12" height="12" rx="3" fill="{color}"/>')

    # The path starts and ends off the board so the tail clears before it loops.
    route = [(-12, 88), (120, 88), (168, 24), (328, 24), (328, 56),
             (280, 56), (280, 104), (456, 104), (520, 8), (648, 8),
             (648, 40), (600, 40), (600, 88), (712, 88), (744, 40), (width + 100, 40)]
    ladders = "".join(ladder(route[i], route[i + 1]) for i in (1, 7, 13))
    distance = [0.0]
    for start, end in zip(route, route[1:]):
        distance.append(distance[-1] + math.dist(start, end))
    frames = []
    for (x, y), offset in zip(route, distance):
        frames.append(f"  {100 * offset / distance[-1]:.3f}% {{ transform: translate({x}px, {y}px) }}")
    duration = distance[-1] / 65
    snake = []
    for index in reversed(range(8)):
        radius = 6.6 - index * .43
        eyes = '<circle cx="2" cy="-2" r="1"/><circle cx="2" cy="2" r="1"/>' if index == 0 else ""
        snake.append(f'<g class="segment" transform="translate({240 - index * 10} 24)" style="animation-delay:{index * .15 - 5:.2f}s">'
                     f'<circle r="{radius:.1f}" fill="{palette[5]}"/>{eyes}</g>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="120" viewBox="0 -4 {width} 120">
<title>Snakes and ladders on the GitHub contribution calendar</title>
<style>
.segment {{ animation: crawl {duration:.3f}s linear infinite both }}
@keyframes crawl {{
{chr(10).join(frames)}
}}
@media (prefers-reduced-motion: reduce) {{ .segment {{ animation: none !important }} }}
</style>
{''.join(tiles)}
<g fill="none" stroke="{palette[6]}" stroke-width="1.6" stroke-linecap="round">{ladders}</g>
<g fill="{palette[0]}">{''.join(snake)}</g>
</svg>
"""


if __name__ == "__main__":
    calendar = json.load(sys.stdin)
    if not 52 <= len(calendar) <= 54:
        raise ValueError("Expected a full year of contributions")
    output = Path("dist")
    output.mkdir(exist_ok=True)
    for filename, colors in PALETTES.items():
        (output / filename).write_text(board(calendar, colors))
