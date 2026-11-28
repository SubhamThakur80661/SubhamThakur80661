#!/usr/bin/env python3
"""Render the live contribution heatmap SVG (blog step 5b).

Reads data/contributions.json (chronological days, start is a Sunday) and
draws the classic 53-week x 7-day calendar of rounded boxes in GitHub's
green ramp. Reveal is a diagonal, line-after-line slide-down (CSS keyframes,
play once, freeze — no looping glow), plus a Less->More legend and a stats
footer. No token, no third-party stats service.

Usage: python scripts/render_heatmap_svg.py [data/contributions.json] [contrib-heatmap.svg]
"""
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PALETTE = ["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"]  # levels 0-4, GitHub light ramp
CELL, GAP = 12, 3
COLS = 53
WIDTH = 860
PAD_LEFT = 30
PAD_TOP = 18
GRID_W = COLS * CELL + (COLS - 1) * GAP  # 792
GRID_H = 7 * CELL + 6 * GAP  # 102
MUTED = "#8b949e"
TEXT = "#24292f"  # dark footer text so it reads on GitHub's white page

CSS = """<style>
.cell { opacity: 0; animation: cellIn .5s ease both; }
@keyframes cellIn { from { opacity: 0; transform: translateY(-6px); } to { opacity: 1; transform: translateY(0); } }
</style>"""


def main() -> int:
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data" / "contributions.json"
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "contrib-heatmap.svg"
    data = json.loads(src.read_text(encoding="utf-8"))
    dates = [date.fromisoformat(d) for d in data["dates"]]
    levels = [int(c) for c in data["levels"]]
    total = data["total"]

    # weeks[col][row]: row 0 = Sunday (start is a Sunday)
    weeks = [[None] * 7 for _ in range(COLS)]
    for d, lv in zip(dates, levels):
        col = (d - dates[0]).days // 7
        row = (d - dates[0]).days % 7
        if 0 <= col < COLS:
            weeks[col][row] = lv

    legend_y = PAD_TOP + GRID_H + 12
    footer_y = legend_y + 18
    height = footer_y + 14

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
        f'viewBox="0 0 {WIDTH} {height}" font-family="\'DejaVu Sans Mono\',monospace">',
        CSS,
    ]
    # month labels
    seen_months = {}
    for col in range(COLS):
        d = dates[col * 7] if col * 7 < len(dates) else None
        if d is not None and d.month not in seen_months:
            seen_months[d.month] = col
    for month, col in seen_months.items():
        x = PAD_LEFT + col * (CELL + GAP)
        label = dates[col * 7].strftime("%b")
        parts.append(f'<text x="{x}" y="{PAD_TOP - 6}" font-size="10" fill="{MUTED}">{label}</text>')
    # day labels Mon / Wed / Fri
    for row, label in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        y = PAD_TOP + row * (CELL + GAP) + CELL - 2
        parts.append(f'<text x="6" y="{y}" font-size="10" fill="{MUTED}">{label}</text>')
    # cells, diagonal reveal
    for col in range(COLS):
        for row in range(7):
            lv = weeks[col][row]
            if lv is None:
                continue
            x = PAD_LEFT + col * (CELL + GAP)
            y = PAD_TOP + row * (CELL + GAP)
            delay = (col + row) * 22
            parts.append(
                f'<rect class="cell" x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2.5" '
                f'fill="{PALETTE[lv]}" style="animation-delay:{delay}ms"/>'
            )
    # footer: total (left) + Less -> More legend (right)
    parts.append(
        f'<text x="{PAD_LEFT}" y="{footer_y}" font-size="12" fill="{TEXT}">'
        f"{total} contributions in the last year</text>"
    )
    lx = WIDTH - PAD_LEFT - 5 * (CELL + 3) - 62
    parts.append(f'<text x="{lx}" y="{footer_y}" font-size="10" fill="{MUTED}">Less</text>')
    for i, colour in enumerate(PALETTE):
        x = lx + 32 + i * (CELL + 3)
        parts.append(
            f'<rect x="{x}" y="{footer_y - 10}" width="{CELL}" height="{CELL}" rx="2.5" fill="{colour}"/>'
        )
    parts.append(
        f'<text x="{lx + 32 + 5 * (CELL + 3) + 4}" y="{footer_y}" font-size="10" fill="{MUTED}">More</text>'
    )
    parts.append("</svg>")
    out.write_text("\n".join(parts), encoding="utf-8")
    print(f"wrote {out} ({WIDTH}x{height}, {sum(1 for c in weeks for v in c if v is not None)} cells, total {total})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
