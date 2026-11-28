#!/usr/bin/env python3
"""Prep the profile photo for ASCII conversion (blog step 3a).

Blog pipeline: rembg background removal -> OpenCV CLAHE -> composite on white.
This script does the same with OpenCV GrabCut instead of rembg (rembg's model
is a ~1GB download at ~2.5MB/s, killed at 59% on 2026-11-28): GrabCut with a
centre rectangle, composite the subject on white, then CLAHE. That works on a
well-lit headshot with a distinct background — the LinkedIn photo
(~/workspace/user/files/linkedin-image.png, 1807x1536) separates cleanly
(foreground share ~43%). It FAILS on the old reference photo, a 150x150 night
shot of a rider on a motorcycle, face in shadow (median brightness 13/255):
GrabCut's mask collapsed to 3% there, and luminance thresholding segments the
bright palm canopy instead of the rider — so that photo stays CLAHE-only
(see source-prepped-motorcycle.png / subham-ascii-motorcycle.svg backups).

Usage: python scripts/prep_photo.py [photo.jpg] [output.png] [--no-bgcut]
Defaults: ~/workspace/user/files/linkedin-image.png -> source-prepped.png
"""
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SRC = Path.home() / "workspace" / "user" / "files" / "linkedin-image.png"


def bgcut(img):
    """GrabCut the central subject onto white. Returns None if it fails."""
    h, w = img.shape[:2]
    mask = np.zeros((h, w), np.uint8)
    bgd = np.zeros((1, 65), np.float64)
    fgd = np.zeros((1, 65), np.float64)
    rect = (int(w * 0.10), 0, int(w * 0.80), h)
    cv2.grabCut(img, mask, rect, bgd, fgd, 5, cv2.GC_INIT_WITH_RECT)
    fg = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    share = float((fg > 0).mean())
    if share < 0.15 or share > 0.85:
        return None, share
    white = np.full_like(img, 255)
    return np.where(fg[:, :, None] > 0, img, white), share


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    src = Path(args[0]) if len(args) > 0 else DEFAULT_SRC
    out = Path(args[1]) if len(args) > 1 else ROOT / "source-prepped.png"
    no_bgcut = "--no-bgcut" in sys.argv
    img = cv2.imread(str(src))
    if img is None:
        print(f"ERROR: could not read image: {src}")
        return 1
    if not no_bgcut:
        cut, share = bgcut(img)
        if cut is not None:
            img = cut
            print(f"background removed (foreground share {share:.2f})")
        else:
            print(f"background removal failed (share {share:.2f}) — CLAHE only")
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    boosted = clahe.apply(gray)
    cv2.imwrite(str(out), boosted)
    print(f"wrote {out} ({boosted.shape[1]}x{boosted.shape[0]} grayscale, CLAHE)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
