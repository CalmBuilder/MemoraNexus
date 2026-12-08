#!/usr/bin/env python3
"""Recreate an upstream annual-summary example as an attributed SVG diagram."""
from __future__ import annotations

import argparse
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("memory_diagrams", Path(__file__).with_name("redraw-memory-diagrams.py"))
assert SPEC and SPEC.loader
diagrams = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(diagrams)
box, text, frame = diagrams.box, diagrams.text, diagrams.frame
DESTINATION = Path("memoranexus-docs/static/img/blog/v1-3-1/wrapped-brand.svg")


def draw() -> str:
    body = box(95, 222, 450, 182, "Example: 24 memories", "13 facts + 11 observations, from 6 documents")
    body += box(95, 432, 450, 92, "Annual summary", "Historical upstream example", "#69aef4")
    nodes = [(704, 248), (798, 282), (897, 247), (1011, 300), (754, 367), (868, 354), (976, 408), (827, 472), (1042, 503)]
    edges = [(0, 1), (1, 2), (2, 3), (0, 4), (1, 4), (1, 5), (2, 5), (3, 5), (3, 6), (4, 5), (4, 7), (5, 6), (5, 7), (6, 8), (7, 8)]
    for first, second in edges:
        x1, y1 = nodes[first]
        x2, y2 = nodes[second]
        body += f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#5a9bd4" stroke-opacity=".7" stroke-width="2"/>'
    for x, y in nodes:
        body += f'<circle cx="{x}" cy="{y}" r="6" fill="#8cd7f4"/>'
    body += text(882, 551, "Illustrative constellation", "small")
    return frame(
        "A historical year in memory",
        "Upstream annual-summary example · illustration, not a screenshot",
        body,
        "Historical example values; not current MemoraNexus usage or a live account.",
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--output-root", type=Path, default=ROOT)
    args = parser.parse_args()
    path, content = args.output_root / DESTINATION, draw()
    if args.check:
        ok = path.is_file() and path.read_text() == content
        print("Historical annual-summary diagram " + ("checked." if ok else "is out of date."))
        return 0 if ok else 1
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    print("Historical annual-summary diagram created.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
