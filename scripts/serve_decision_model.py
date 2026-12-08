#!/usr/bin/env python3
"""Start the serving entry point shipped with a local decision-model package."""

from __future__ import annotations

import argparse
import sys
import tomllib
from importlib import metadata
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model_dir", type=Path, help="Directory containing the model and its serving package")
    parser.add_argument("serving_args", nargs=argparse.REMAINDER, help="Options passed to the model server")
    args = parser.parse_args()

    model_dir = args.model_dir.expanduser().resolve()
    try:
        project = tomllib.loads((model_dir / "serving" / "pyproject.toml").read_text())["project"]
        package_name = project["name"]
    except (OSError, KeyError, tomllib.TOMLDecodeError) as exc:
        parser.error(f"Cannot read the model serving package metadata in {model_dir}: {exc}")
    if not isinstance(package_name, str) or not package_name.strip():
        parser.error("Model serving package name must be a non-empty string")

    try:
        package = metadata.distribution(package_name)
    except metadata.PackageNotFoundError:
        parser.error("Model serving package is not installed in this Python environment")

    entries = [
        entry for entry in package.entry_points if entry.group == "console_scripts" and entry.name == package_name
    ]
    if len(entries) != 1:
        parser.error("Model serving package does not provide exactly one matching command")

    sys.argv = [parser.prog, "serve", str(model_dir), *args.serving_args]
    entries[0].load()()


if __name__ == "__main__":
    main()
