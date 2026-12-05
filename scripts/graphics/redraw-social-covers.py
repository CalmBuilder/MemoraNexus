#!/usr/bin/env python3
"""Create topic-specific brand covers for historical articles as editable SVG.

These covers are new vector artwork, not edits of the historical raster files.
The source labels intentionally describe the article, not a tested integration.
"""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = Path(__file__).with_name("historical-social-covers.json")
PALETTES = [
    ("#43d3c4", "#59a4ff"),
    ("#65c6fc", "#8f8bff"),
    ("#5ddaba", "#28a1dc"),
    ("#b1a6ff", "#48c8ce"),
]


def render(item: dict, index: int) -> str:
    accent, accent2 = PALETTES[index % len(PALETTES)]
    title = " ".join(item["lines"])
    lines = "\n".join(
        f'<text x="76" y="{260 + i * 72}" class="heading">{html.escape(line)}</text>'
        for i, line in enumerate(item["lines"])
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630" role="img" aria-labelledby="title desc">
<title id="title">{html.escape(title)}</title>
<desc id="desc">MemoraNexus branded cover for historical upstream material. Check the article for current availability.</desc>
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#071527"/><stop offset="1" stop-color="#113454"/></linearGradient>
  <linearGradient id="accent" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{accent}"/><stop offset="1" stop-color="{accent2}"/></linearGradient>
  <style>
    .brand {{ font: 700 27px system-ui, sans-serif; fill: #f4faff; }}
    .eyebrow {{ font: 700 15px system-ui, sans-serif; letter-spacing: 2px; fill: {accent}; }}
    .heading {{ font: 700 53px system-ui, sans-serif; letter-spacing: -1px; fill: #f5f9ff; }}
    .foot {{ font: 500 16px system-ui, sans-serif; fill: #b5c9dc; }}
  </style>
</defs>
<rect width="1200" height="630" fill="url(#bg)"/>
<path d="M0 470 C250 382 430 585 700 470 S1000 270 1200 335 V630 H0Z" fill="{accent}" opacity=".055"/>
<circle cx="1018" cy="314" r="211" fill="none" stroke="{accent}" opacity=".12"/>
<circle cx="1018" cy="314" r="154" fill="none" stroke="{accent2}" opacity=".17"/>
<g transform="translate(78 57)" fill="none" stroke="url(#accent)" stroke-width="5" stroke-linecap="round" stroke-linejoin="round">
  <path d="M2 22 C2 2 26 1 38 22 C50 43 74 42 74 22 C74 2 50 1 38 22 C26 43 2 42 2 22Z"/>
  <circle cx="38" cy="3" r="4" fill="{accent}" stroke="none"/><circle cx="38" cy="41" r="4" fill="{accent2}" stroke="none"/>
</g>
<text x="173" y="88" class="brand">MemoraNexus</text>
<text x="76" y="177" class="eyebrow">{html.escape(item["kind"])}</text>
{lines}
<rect x="76" y="444" width="5" height="52" rx="2" fill="url(#accent)"/>
<text x="96" y="465" class="eyebrow">{html.escape(item["tag"])}</text>
<text x="96" y="493" class="foot">Historical source · availability depends on your deployment</text>
<path d="M76 540 H1124" stroke="#cce8ff" opacity=".15"/>
<text x="76" y="581" class="foot">Remember. Reflect. Evolve.</text>
<text x="1124" y="581" text-anchor="end" class="foot">UNIFIED MEMORY ENGINE</text>
<g transform="translate(908 230)" fill="none" stroke="url(#accent)" stroke-width="10" stroke-linecap="round" stroke-linejoin="round">
  <path d="M-18 75 C-18 8 52 3 95 75 C138 147 208 142 208 75 C208 8 138 3 95 75 C52 147 -18 142 -18 75Z"/>
  <path d="M95 0 V150 M35 18 L155 132 M35 132 L155 18" stroke-width="3" opacity=".38"/>
  <circle cx="95" cy="0" r="8" fill="{accent}" stroke="none"/><circle cx="95" cy="150" r="8" fill="{accent2}" stroke="none"/>
  <circle cx="35" cy="18" r="7" fill="{accent2}" stroke="none"/><circle cx="155" cy="18" r="7" fill="{accent}" stroke="none"/>
  <circle cx="35" cy="132" r="7" fill="{accent}" stroke="none"/><circle cx="155" cy="132" r="7" fill="{accent2}" stroke="none"/>
</g>
</svg>
'''


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    items = json.loads(DATA.read_text())
    stale = []
    for index, item in enumerate(items):
        path = ROOT / item["file"]
        value = render(item, index)
        if args.check:
            if not path.is_file() or path.read_text() != value:
                stale.append(item["file"])
        else:
            path.write_text(value)
    print(f"{len(items)} topic-specific historical covers {'checked' if args.check else 'created'}.")
    if stale:
        print("Out of date:", *stale, sep="\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
