#!/usr/bin/env python3
"""Package local model files into reproducible, independently verified release assets."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import tarfile
import tempfile
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ModelPackage:
    name: str
    asset: str
    license: str
    weights: str
    required: tuple[str, ...]


PACKAGES = (
    ModelPackage("hs-embed-1", "hs-embed-1-onnx.tar", "MIT", "onnx/model.onnx", ("config.json", "tokenizer.json")),
    ModelPackage("hs-rerank-1", "hs-rerank-1-onnx.tar", "MIT", "onnx/model.onnx", ("config.json", "tokenizer.json")),
    ModelPackage(
        "hs-decide-1-flash",
        "hs-decide-1-flash-transformers.tar",
        "Apache-2.0",
        "model.safetensors",
        ("config.json", "decision.json", "tokenizer.json", "serving/pyproject.toml"),
    ),
)
METADATA_ASSETS = ("MODEL-MANIFEST.json", "MODEL-SHA256SUMS")
EXCLUDED_PARTS = frozenset({".cache", "__pycache__", "build"})
MAX_ASSET_BYTES = 2 * 1024**3


def sha256_file(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def package_model_assets(models_dir: Path, output_dir: Path) -> None:
    """Build three archives and metadata without overwriting an existing asset."""
    models_dir = models_dir.resolve()
    output_dir = output_dir.resolve()
    if output_dir.is_relative_to(models_dir):
        raise ValueError("Output directory must be outside the model directory")
    output_dir.mkdir(parents=True, exist_ok=True)
    expected_names = {package.asset for package in PACKAGES} | set(METADATA_ASSETS)
    existing = sorted(name for name in expected_names if (output_dir / name).exists())
    if existing:
        raise ValueError(f"Output assets already exist: {', '.join(existing)}")

    source = json.loads((models_dir / "MODEL-MANIFEST.json").read_text(encoding="utf-8"))
    revisions = {item["model"]: item["revision"] for item in source["models"]}
    if len(source["models"]) != len(PACKAGES) or set(revisions) != {package.name for package in PACKAGES}:
        raise ValueError("Model manifest must name all three models exactly once")
    if any(
        not isinstance(revision, str) or not re.fullmatch(r"[0-9a-f]{40}", revision) for revision in revisions.values()
    ):
        raise ValueError("Each model revision must be a full hexadecimal identifier")

    records = []
    with tempfile.TemporaryDirectory(prefix="model-assets-", dir=output_dir) as temp_dir:
        staging = Path(temp_dir)
        for package in PACKAGES:
            folder = models_dir / package.name
            for required in ("README.md", "LICENSE.txt", package.weights, *package.required):
                path = folder / required
                if path.is_symlink() or not path.is_file():
                    raise ValueError(f"Required model file missing or is a symlink: {path}")

            paths = []
            for path in folder.rglob("*"):
                relative = path.relative_to(folder)
                if any(
                    part.startswith(".") or part in EXCLUDED_PARTS or part.endswith(".egg-info")
                    for part in relative.parts
                ):
                    continue
                if path.is_symlink():
                    raise ValueError(f"Model package contains a symlink: {path}")
                if path.is_file():
                    paths.append(path)

            asset = staging / package.asset
            with tarfile.open(asset, "w", format=tarfile.PAX_FORMAT) as archive:
                for path in sorted(paths):
                    info = tarfile.TarInfo(f"{package.name}/{path.relative_to(folder).as_posix()}")
                    info.size = path.stat().st_size
                    info.mode = 0o644
                    info.mtime = info.uid = info.gid = 0
                    info.uname = info.gname = ""
                    with path.open("rb") as stream:
                        archive.addfile(info, stream)
            if asset.stat().st_size >= MAX_ASSET_BYTES:
                raise ValueError(f"Model asset is too large: {package.asset}")
            records.append(
                {
                    "model": package.name,
                    "revision": revisions[package.name],
                    "license": package.license,
                    "asset": package.asset,
                    "bytes": asset.stat().st_size,
                    "sha256": sha256_file(asset),
                    "weights_sha256": sha256_file(folder / package.weights),
                }
            )

        (staging / "MODEL-MANIFEST.json").write_text(
            json.dumps({"models": records}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        (staging / "MODEL-SHA256SUMS").write_text(
            "".join(f"{record['sha256']}  {record['asset']}\n" for record in records), encoding="utf-8"
        )
        for name in sorted(expected_names):
            (staging / name).replace(output_dir / name)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--models-dir", type=Path, default=Path("models"))
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    package_model_assets(args.models_dir, args.output_dir)
    print(f"Created {len(PACKAGES)} model packages and checksum metadata in {args.output_dir}")


if __name__ == "__main__":
    main()
