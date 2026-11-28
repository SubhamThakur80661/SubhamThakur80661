#!/usr/bin/env python3
"""Fetch real contribution data — no token (blog step 5a).

GitHub serves the contribution calendar as public HTML at
https://github.com/users/<username>/contributions — the same fragment the
profile page itself uses. Parse the day cells and write
data/contributions.json with raw days plus derived stats. Days are sorted
by date before writing (cell order in the HTML is row-major, so sorting is
what keeps counts/levels aligned to the right dates).

Usage: python scripts/fetch_contributions.py [--out data/contributions.json]
"""
import argparse
import json
import re
from datetime import date
from pathlib import Path

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
USERNAME = "SubhamThakur80661"
URL = f"https://github.com/users/{USERNAME}/contributions"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=ROOT / "data" / "contributions.json")
    args = ap.parse_args()

    html = requests.get(URL, timeout=30, headers={"User-Agent": "Mozilla/5.0"}).text
    soup = BeautifulSoup(html, "html.parser")
    cells = soup.select("td.ContributionCalendar-day")
    tips = re.findall(
        r"(\d+|No) contributions? on ([A-Z][a-z]+ \d+(?:st|nd|rd|th)?)\.?", html
    )
    if not cells or len(tips) != len(cells):
        print(f"ERROR: cells={len(cells)} tips={len(tips)} — page shape changed?")
        return 1

    triples = []
    for cell, (n, _label) in zip(cells, tips):
        d = date.fromisoformat(cell["data-date"])
        lv = int(cell["data-level"])
        count = 0 if n == "No" else int(n)
        triples.append((d, count, lv))
    triples.sort(key=lambda t: t[0])  # chronological — never trust document order

    dates = [t[0].isoformat() for t in triples]
    counts = [t[1] for t in triples]
    levels = "".join(str(t[2]) for t in triples)
    total = sum(counts)
    active = sum(1 for c in counts if c > 0)
    best_i = counts.index(max(counts))
    streak = 0
    for c in reversed(counts):
        if c > 0:
            streak += 1
        else:
            break
    longest, run = 0, 0
    for c in counts:
        run = run + 1 if c > 0 else 0
        longest = max(longest, run)

    out = {
        "start": dates[0],
        "total": total,
        "counts": counts,
        "levels": levels,
        "dates": dates,
        "active_days": active,
        "current_streak": streak,
        "longest_streak": longest,
        "best_day": {"date": dates[best_i], "count": counts[best_i]},
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(
        f"wrote {args.out}: {len(dates)} days {dates[0]} -> {dates[-1]}, "
        f"total {total}, active {active}, streak {streak}, "
        f"best {counts[best_i]} on {dates[best_i]}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
