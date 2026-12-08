#!/usr/bin/env python3
"""Collect installed npm packages' original license material for a release."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import re


LICENSE_FILE = re.compile(r"^(?:licen[cs]e|copying|notice)(?:$|[._-].*)", re.IGNORECASE)


def collect(node_modules: Path, output: Path) -> None:
    if not node_modules.is_dir():
        raise ValueError(f"npm dependencies not installed: {node_modules}")

    files: list[tuple[str, Path]] = []
    for directory, _, filenames in os.walk(node_modules, followlinks=False):
        parent = Path(directory)
        for filename in filenames:
            if LICENSE_FILE.match(filename):
                path = parent / filename
                if path.is_file():
                    files.append((f"node_modules/{path.relative_to(node_modules).as_posix()}", path))

    # The libvips binary npm packages carry their copyright/license notices in
    # README.md, rather than in a file named LICENSE. Keep those exact notices.
    for readme in sorted((node_modules / "@img").glob("sharp-libvips-*/README.md")):
        files.append((f"node_modules/{readme.relative_to(node_modules).as_posix()}", readme))

    required = {
        "node_modules/next/license.md",
        "node_modules/react/LICENSE",
        "node_modules/react-dom/LICENSE",
        "node_modules/sharp/LICENSE",
        "node_modules/@img/sharp-libvips-linux-x64/README.md",
    }
    missing = required - {name for name, _ in files}
    if missing:
        raise ValueError(f"Required npm license material missing: {sorted(missing)}")

    # libvips states LGPL-3.0-or-later; include the unmodified LGPL and GPL
    # texts supplied by the Ubuntu runner in addition to its upstream notices.
    for name in ("LGPL-3", "GPL-3"):
        license_path = Path("/usr/share/common-licenses") / name
        if not license_path.is_file():
            raise ValueError(f"System license text missing: {license_path}")
        files.append((f"common-licenses/{name}", license_path))

    with output.open("w", encoding="utf-8", newline="\n") as stream:
        stream.write("NPM THIRD-PARTY LICENSE MATERIAL\n\n")
        stream.write("Original license and notice files from the locked npm build dependencies.\n")
        stream.write("Paths identify the supplying package; each text retains its original terms.\n")
        for label, path in sorted(files):
            stream.write(f"\n{'=' * 80}\n{label}\n{'=' * 80}\n")
            stream.write(path.read_text(encoding="utf-8", errors="replace"))
            stream.write("\n")
    print(f"Collected {len(files)} original npm license/notice files into {output}.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--node-modules", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    collect(args.node_modules, args.output)


if __name__ == "__main__":
    main()
