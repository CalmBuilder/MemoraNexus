#!/usr/bin/env python3
"""Redraw historical upstream milestone illustrations using documented facts.

The two charts use the published same-age sampling points rather than
estimating the daily line from the old bitmap. No original images are edited.
"""

from __future__ import annotations

import argparse
import json
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
base = runpy.run_path(str(Path(__file__).with_name("redraw-memory-diagrams.py")))
text, frame = base["text"], base["frame"]
PREFIX = "memoranexus-docs/static/img/blog/"
FOOT = "Historical upstream figures, not statistics for the MemoraNexus repository or packages."


def card(number: str, unit: str, date: str, note: str) -> str:
    body = f'<text x="600" y="340" text-anchor="middle" style="font:700 104px system-ui,sans-serif;fill:#5fdfcd">{number}</text>'
    body += text(600, 392, unit, "label")
    body += text(600, 459, note, "subtitle")
    return frame("An upstream historical milestone", f"Reported {date}", body, FOOT)


def stars_chart(milestone: str, date: str, with_events: bool) -> str:
    data = json.loads((ROOT / "scripts/rebrand/historical_numeric_figure_data.json").read_text())["growth"]
    series = data["series"][0]["values"]
    samples = list(zip(data["days"], series))
    # The 15K source image identifies April 21 as the 10K milestone. The
    # growth article gives the repository creation date: October 30, 2025.
    samples.append((173, 10000))
    samples.sort()
    limit = 210 if with_events else 173
    samples = [(x,y) for x,y in samples if x <= limit]
    y_max = 16000 if with_events else 11000
    x0, x1, y0, y1 = 110, 800, 424, 222
    px = lambda day: x0 + day / limit * (x1-x0)
    py = lambda value: y0 - value / y_max * (y0-y1)
    body = f'<path d="M{x0} {y1}V{y0}H{x1}" fill="none" stroke="#9fb9cd" stroke-width="2"/>'
    for v in ([0,5000,10000,15000] if with_events else [0,5000,10000]):
        y = py(v)
        body += f'<line x1="{x0}" y1="{y:.1f}" x2="{x1}" y2="{y:.1f}" stroke="#aac5da" opacity=".2"/>'
        body += text(94, round(y)+5, f"{v:,}", "small", "end")
    for day in [30,60,90,120,150] + ([180,210] if with_events else []):
        body += text(round(px(day)), 450, str(day), "small")
    points = " ".join(f"{px(day):.1f},{py(stars):.1f}" for day,stars in samples)
    body += f'<polyline points="{points}" fill="none" stroke="#62d9cc" stroke-width="4"/>'
    for day,stars in samples:
        body += f'<circle cx="{px(day):.1f}" cy="{py(stars):.1f}" r="5" fill="#7bead9"/>'
    body += text(455, 475, "Days since upstream repository creation", "small")
    body += text(978, 290, milestone, "title")
    body += text(978, 322, "GitHub stars", "label")
    body += text(978, 352, "upstream, historical", "small")
    if with_events:
        for x,y,line in [
            (86,514,"Nov 24 · project public"), (432,514,"Mar 03 · integrations"),
            (800,514,"Mar 27 · MCP OAuth"), (86,544,"Apr 02 · BEAM + Hermes"),
            (432,544,"Apr 21 · 10,000 stars"), (800,544,"May 04 · manifesto"),
        ]:
            body += text(x,y,line,"small","start")
        body += text(86, 577, "Historical releases: v0.1–v0.7. Lines connect published sample points.", "small", "start")
    else:
        body += text(86, 532, "Markers are published observations; lines connect those points.", "small", "start")
        body += text(86, 559, "The upstream 10,000-star event was marked April 21, 2026.", "small", "start")
    return frame("Upstream GitHub stars over time", f"Historical article: {date}", body, FOOT)


ART = {
    PREFIX + "memoranexus-40k-stars-brand.svg": lambda: card("40,000", "GitHub stars", "September 28, 2026", "The original article reported a 45-day increase from 20,000."),
    PREFIX + "memoranexus-20k-stars-brand.svg": lambda: card("20,000", "GitHub stars", "August 14, 2026", "The upstream article recorded 67 releases by this milestone."),
    PREFIX + "memoranexus-one-million-downloads-brand.svg": lambda: card("1,000,000", "PyPI downloads of the upstream client", "June 11, 2026", "The article reported 763,365 in the preceding 30 days."),
    PREFIX + "memoranexus-15k-stars-brand.svg": lambda: stars_chart("15,000", "May 29, 2026", True),
    PREFIX + "memoranexus-10k-stars-brand.svg": lambda: stars_chart("10,000", "April 22, 2026", False),
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--output-root", type=Path, default=ROOT)
    args = parser.parse_args()
    stale = []
    for name, draw in ART.items():
        path = args.output_root / name
        svg = draw()
        if args.check:
            if not path.is_file() or path.read_text() != svg:
                stale.append(name)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(svg)
    print(f"{len(ART)} upstream milestone figures {'checked' if args.check else 'created'}")
    if stale:
        print("Out of date:", *stale, sep="\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
