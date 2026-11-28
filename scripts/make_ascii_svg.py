#!/usr/bin/env python3
"""Convert the prepped photo to a self-typing ASCII SVG (blog step 3b).

Downsamples to a character grid (~100x50), maps each pixel's brightness to a
glyph from the density ramp (bright -> sparse, dark -> dense), monochrome
single fill. Each row wipes in left-to-right behind a horizontal clip, a
small block cursor rides the wipe edge, staggered top to bottom. Prints once
and freezes — no looping. SMIL inside the SVG, so GitHub plays it.

Usage: python scripts/make_ascii_svg.py [source-prepped.png] [subham-ascii.svg]
"""
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
RAMP = " .`:-=+*cs#%@"  # bright (sparse) -> dark (dense)
COLS, ROWS = 100, 50
FONT_SIZE = 6.2
WIDTH = 370
HEIGHT = int(ROWS * FONT_SIZE)  # 310
FILL = "#c9d1d9"
BG = "#161b22"  # dark card so the light chars read on GitHub's white page
CURSOR = "#39d353"


def row_text(img: Image.Image, y: int) -> str:
    px = img.load()
    chars = []
    for x in range(COLS):
        v = px[x, y]  # 0..255
        idx = min(len(RAMP) - 1, int((255 - v) / 256 * len(RAMP)))
        chars.append(RAMP[idx])
    return "".join(chars).rstrip() or " "


def main() -> int:
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "source-prepped.png"
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "subham-ascii.svg"
    img = Image.open(src).convert("L").resize((COLS, ROWS), Image.LANCZOS)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
        f'viewBox="0 0 {WIDTH} {HEIGHT}" font-family="\'DejaVu Sans Mono\',monospace" '
        f'font-size="{FONT_SIZE}" fill="{FILL}">',
        f'<rect x="0" y="0" width="{WIDTH}" height="{HEIGHT}" rx="6" fill="{BG}"/>',
    ]
    row_h = FONT_SIZE
    for i in range(ROWS):
        begin = i * 0.06
        y = (i + 1) * row_h - 1.0
        text = row_text(img, i).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        parts.append(
            f'<clipPath id="clip{i}"><rect x="0" y="{i * row_h:.1f}" width="0" height="{row_h:.1f}">'
            f'<animate attributeName="width" from="0" to="{WIDTH}" dur="0.3s" '
            f'begin="{begin:.2f}s" fill="freeze"/></rect></clipPath>'
        )
        parts.append(
            f'<text x="0" y="{y:.1f}" textLength="{WIDTH}" lengthAdjust="spacingAndGlyphs" '
            f'clip-path="url(#clip{i})">{text}</text>'
        )
        parts.append(
            f'<rect x="0" y="{i * row_h:.1f}" width="4" height="{row_h:.1f}" fill="{CURSOR}" opacity="0">'
            f'<animate attributeName="x" from="0" to="{WIDTH - 4}" dur="0.3s" '
            f'begin="{begin:.2f}s" fill="freeze"/>'
            f'<animate attributeName="opacity" from="0" to="1" begin="{begin:.2f}s" '
            f'dur="0.01s" fill="freeze"/>'
            f'<animate attributeName="opacity" from="1" to="0" begin="{begin + 0.3:.2f}s" '
            f'dur="0.15s" fill="freeze"/></rect>'
        )
    parts.append("</svg>")
    out.write_text("\n".join(parts), encoding="utf-8")
    print(f"wrote {out} ({COLS}x{ROWS} grid, ~{ROWS * 0.06 + 0.3:.1f}s print)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
