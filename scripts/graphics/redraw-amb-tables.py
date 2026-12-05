#!/usr/bin/env python3
"""Render accessible historical benchmark tables from reviewed source values."""

import argparse
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = Path(__file__).with_name("historical-amb-results.json")
FOOTER = "Historical upstream results · not a measurement of MemoraNexus"
HEADERS = ["System", "Mode", "Queries", "Correct", "Accuracy", "Ingest/doc", "Recall avg", "Context tokens"]
X = [55, 395, 590, 755, 915, 1080, 1270, 1470]


def render(data: dict) -> str:
    esc = html.escape
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1700" height="800" viewBox="0 0 1700 800" role="img" aria-labelledby="chart-title chart-desc">',
        f'<title id="chart-title">{esc(data["title"])}</title>',
        f'<desc id="chart-desc">{esc(FOOTER)}</desc>',
        '<rect width="1700" height="800" fill="#101d32"/>',
        '<style>.brand{font:700 19px sans-serif;letter-spacing:2px;fill:#39cbbd}.title{font:700 38px sans-serif;fill:#f1f6fd}.sub{font:21px sans-serif;fill:#b3c6d9}.head{font:700 16px sans-serif;letter-spacing:1px;fill:#aebfd2}.cell{font:600 21px sans-serif;fill:#e3edf7}.accent{fill:#4bd3c5}.foot{font:18px sans-serif;fill:#b3c6d9}</style>',
        '<text x="55" y="58" class="brand">MEMORANEXUS / HISTORICAL BENCHMARKS</text>',
        f'<text x="55" y="121" class="title">{esc(data["title"])}</text>',
        f'<text x="55" y="165" class="sub">{esc(data["subtitle"])}</text>',
        '<rect x="40" y="214" width="1620" height="65" rx="8" fill="#1b3049"/>',
    ]
    for x, value in zip(X, HEADERS):
        parts.append(f'<text x="{x}" y="255" class="head">{esc(value.upper())}</text>')
    for index, row in enumerate(data["rows"]):
        y = 318 + index * 90
        parts.append(f'<path d="M40 {y+35} H1660" stroke="#3a4d62" stroke-width="1"/>')
        for column, (x, value) in enumerate(zip(X, row)):
            cls = "cell accent" if index == 0 and column in (0, 4) else "cell"
            parts.append(f'<text x="{x}" y="{y}" class="{cls}">{esc(value)}</text>')
    if data.get("note"):
        parts.append(f'<text x="55" y="620" class="sub">{esc(data["note"])}</text>')
    parts.extend([f'<text x="55" y="735" class="foot">{esc(FOOTER)}</text>', "</svg>"])
    return "\n".join(parts) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--output-root", type=Path, default=ROOT)
    args = parser.parse_args()
    data = json.loads(DATA.read_text())
    stale = []
    for item in data:
        if any(len(row) != len(HEADERS) for row in item["rows"]):
            raise ValueError(f"Invalid row length in {item['file']}")
        target = args.output_root / item["file"]
        output = render(item)
        if args.check:
            if not target.is_file() or target.read_text() != output:
                stale.append(item["file"])
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(output)
        print(f"{'checked' if args.check else 'rendered'} {item['file']}")
    if stale:
        print("Out of date:", *stale, sep="\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
