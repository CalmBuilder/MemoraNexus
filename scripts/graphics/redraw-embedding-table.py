#!/usr/bin/env python3
"""Rebuild an accessible SVG table from reviewed upstream historical values."""

import argparse
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = Path(__file__).with_name("historical-embedding-table.json")
FOOTER = "Historical upstream results · not a measurement of MemoraNexus"


def render(data: dict) -> str:
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1180" viewBox="0 0 1920 1180" role="img" aria-labelledby="chart-title chart-desc">',
        f'<title id="chart-title">{html.escape(data["title"])}</title>',
        f'<desc id="chart-desc">{html.escape(FOOTER)}</desc>',
        '<rect width="1920" height="1180" fill="#101d32"/>',
        '<style>.brand{font:700 19px sans-serif;letter-spacing:2px;fill:#39cbbd}.title{font:700 40px sans-serif;fill:#f1f6fd}.head{font:700 19px sans-serif;fill:#e5eef8}.sub{font:16px sans-serif;fill:#b3c6d9}.group{font:700 14px sans-serif;letter-spacing:1.2px;fill:#64c9c3}.name{font:600 21px sans-serif;fill:#e8f0f9}.num{font:600 21px sans-serif;fill:#dce8f5}.hi{fill:#4dc9c1}.foot{font:18px sans-serif;fill:#b3c6d9}</style>',
        '<text x="42" y="54" class="brand">MEMORANEXUS / HISTORICAL BENCHMARKS</text>',
        f'<text x="42" y="115" class="title">{html.escape(data["title"])}</text>',
        '<text x="42" y="150" class="sub">Historical values from the source figure; see the article for benchmark details</text>',
        '<rect x="342" y="185" width="176" height="845" fill="#122b46" opacity=".85"/>',
        '<text x="42" y="275" class="head">Benchmark</text>',
    ]
    for index, col in enumerate(data["columns"]):
        center = 430 + 184 * index
        for line_index, value in enumerate(col):
            if value:
                cls = "sub" if line_index == 2 else "head"
                out.append(f'<text x="{center}" y="{222 + line_index * 29}" class="{cls}" text-anchor="middle">{html.escape(value)}</text>')
    for row_index, row in enumerate(data["rows"]):
        y = 335 + row_index * 92
        out.append(f'<path d="M32 {y-38} H1888" stroke="#3a4d62" stroke-width="1"/>')
        out.append(f'<text x="42" y="{y-13}" class="group">{html.escape(row["group"])}</text>')
        out.append(f'<text x="42" y="{y+12}" class="name">{html.escape(row["name"])}</text>')
        out.append(f'<text x="42" y="{y+35}" class="sub">{html.escape(row["metric"])}</text>')
        for col_index, value in enumerate(row["values"]):
            cls = "num hi" if col_index == 0 else "num"
            out.append(f'<text x="{430+184*col_index}" y="{y+14}" class="{cls}" text-anchor="middle">{html.escape(value)}</text>')
    out.extend([
        '<path d="M32 1035 H1888" stroke="#3a4d62" stroke-width="1"/>',
        f'<text x="42" y="1105" class="foot">{html.escape(FOOTER)}</text>',
        '</svg>',
    ])
    return "\n".join(out) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--output-root", type=Path, default=ROOT)
    args = parser.parse_args()
    data = json.loads(DATA.read_text())
    if any(len(row["values"]) != len(data["columns"]) for row in data["rows"]):
        raise ValueError("Every benchmark row must have one result per model")
    target = args.output_root / data["file"]
    output = render(data)
    if args.check:
        ok = target.is_file() and target.read_text() == output
        print(f"{'checked' if ok else 'out of date'} {target}")
        return 0 if ok else 1
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(output)
    print(f"rendered {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
