#!/usr/bin/env python3
"""Build the neofetch-style info card SVG (blog step 4).

Hand-authored SVG: title bar, then colored key/value rows that fade and
slide in on a short stagger (CSS keyframes, play once, freeze). Content is
true only — no invented metrics, clients, or numbers.

Usage: python scripts/make_info_card.py [info-card.svg]
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

WIDTH = 490
FONT = 13
LINE_H = 22
PAD_TOP = 16
PAD_X = 18
BG = "#161b22"
BORDER = "#30363d"
TITLE = "#58a6ff"
VALUE = "#c9d1d9"
MUTED = "#8b949e"

# (key, key colour, value) — every fact verified true for Subham Thakur.
ROWS = [
    ("Now", "#39d353", "AI Engineer @ Drytis  (Aug 2026 – Present)"),
    ("Focus", "#d2a8ff", "Full-Stack · AI Engineering · Generative AI"),
    ("Stack", "#58a6ff", "Python · JavaScript · React · Next.js · Node.js"),
    ("Stack", "#58a6ff", "FastAPI · LangChain · RAG · PostgreSQL · MongoDB"),
    ("Stack", "#58a6ff", "Docker · AWS · GCP"),
    ("Projects", "#ff7b72", "OpCit · agent-anywhere · RankVista · ReachInbox"),
    ("Drytis", "#e3b341", "10+ projects with international clients"),
]

CSS = """<style>
.line { opacity: 0; animation: fadeSlide .45s ease both; }
@keyframes fadeSlide { from { opacity: 0; transform: translateY(4px); } to { opacity: 1; transform: translateY(0); } }
</style>"""


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def main() -> int:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "info-card.svg"
    title_y = PAD_TOP + FONT
    rule_y = title_y + 10
    first_row_y = rule_y + LINE_H
    height = first_row_y + (len(ROWS) - 1) * LINE_H + PAD_TOP

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
        f'viewBox="0 0 {WIDTH} {height}" font-family="\'DejaVu Sans Mono\',monospace" font-size="{FONT}">',
        CSS,
        f'<rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{height - 1}" rx="6" fill="{BG}" stroke="{BORDER}"/>',
        f'<text x="{PAD_X}" y="{title_y}" fill="{TITLE}" font-weight="bold">subham@github</text>',
        f'<text x="{WIDTH - PAD_X}" y="{title_y}" fill="{MUTED}" text-anchor="end">~ $ neofetch</text>',
        f'<line x1="{PAD_X}" y1="{rule_y}" x2="{WIDTH - PAD_X}" y2="{rule_y}" stroke="{BORDER}"/>',
    ]
    key_w = max(len(k) for k, _, _ in ROWS) * 8 + 6  # "Projects" is the longest key
    for i, (key, colour, value) in enumerate(ROWS):
        y = first_row_y + i * LINE_H
        delay = 0.15 + i * 0.15
        parts.append(
            f'<g class="line" style="animation-delay:{delay:.2f}s">'
            f'<text x="{PAD_X}" y="{y}" fill="{colour}" font-weight="bold">{esc(key)}</text>'
            f'<text x="{PAD_X + key_w}" y="{y}" fill="{VALUE}">{esc(value)}</text></g>'
        )
    parts.append("</svg>")
    out.write_text("\n".join(parts), encoding="utf-8")
    print(f"wrote {out} ({WIDTH}x{height}, {len(ROWS)} rows)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
