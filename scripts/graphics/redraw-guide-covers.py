#!/usr/bin/env python3
"""Render new, article-specific guide covers from their reviewed title data.

These are vector illustrations created from text and geometry, not edits to
the old raster graphics. The original guide links and SVG paths are retained.
"""

from __future__ import annotations

import argparse
import json
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = Path(__file__).with_name("historical-guide-covers.json")
render = runpy.run_path(str(Path(__file__).with_name("redraw-social-covers.py")))["render"]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--output-root", type=Path, default=ROOT)
    args = parser.parse_args()
    entries = json.loads(DATA.read_text())
    stale = []
    for index, item in enumerate(entries):
        target = args.output_root / item["file"]
        value = render(item, index + 18)
        if args.check:
            if not target.exists() or target.read_text() != value:
                stale.append(item["file"])
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(value)
    print(f"{len(entries)} article-specific guide covers {'checked' if args.check else 'rendered'}")
    if stale:
        print("Out of date:", *stale, sep="\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
