#!/usr/bin/env python3
"""Redraw newly discovered historical branded covers as editable SVG."""
from __future__ import annotations
import argparse
import json
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = Path(__file__).with_name("recovered-cover-inventory.json")
render = runpy.run_path(str(Path(__file__).with_name("redraw-social-covers.py")))["render"]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    stale = []
    for index, entry in enumerate(json.loads(DATA.read_text())):
        output = ROOT / "memoranexus-docs/static/img/blog" / (Path(entry["old"]).stem + "-brand.svg")
        value = render({**entry, "kind": "HISTORICAL UPSTREAM"}, index + 130)
        if args.check:
            if not output.is_file() or output.read_text() != value:
                stale.append(str(output.relative_to(ROOT)))
        else:
            output.write_text(value)
    print(f"15 recovered historical covers {'checked' if args.check else 'created'}.")
    if stale:
        print("Out of date:", *stale, sep="\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
