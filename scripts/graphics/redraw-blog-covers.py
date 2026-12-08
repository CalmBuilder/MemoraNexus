#!/usr/bin/env python3
"""Render reviewed historical blog title covers as new SVG illustrations.

The JSON inventory records the original picture and article for each cover.
These SVGs are newly drawn and do not edit or incorporate the old bitmaps.
"""

from __future__ import annotations

import argparse
import json
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = Path(__file__).with_name("historical-blog-covers.json")
render = runpy.run_path(str(Path(__file__).with_name("redraw-social-covers.py")))["render"]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--output-root", type=Path, default=ROOT)
    args = parser.parse_args()
    items = json.loads(DATA.read_text())
    stale = []
    for index, item in enumerate(items):
        path = args.output_root / item["file"]
        value = render(item, index + 60)
        if args.check:
            if not path.is_file() or path.read_text() != value:
                stale.append(item["file"])
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(value)
    print(f"{len(items)} historical title covers {'checked' if args.check else 'rendered'}")
    if stale:
        print("Out of date:", *stale, sep="\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
