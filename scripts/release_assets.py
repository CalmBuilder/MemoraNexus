#!/usr/bin/env python3
"""Validate source versions and release files without publishing to registries."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import struct
import subprocess
import tarfile
import tempfile
import tomllib
import zipfile
from email.parser import BytesParser
from pathlib import Path

PYTHON_PACKAGES = {
    "memoranexus-sdk": "memoranexus-clients/python",
    "memoranexus-core": "memoranexus-core",
    "memoranexus-api": "memoranexus-api",
    "memoranexus-all": "memoranexus-all",
    "memoranexus-all-slim": "memoranexus-all-slim",
    "memoranexus-embed": "memoranexus-embed",
}
NPM_PACKAGES = {
    "memoranexus-sdk": "memoranexus-clients/typescript",
    "@memoranexus/all": "memoranexus-all-npm",
    "memoranexus-console": "memoranexus-console",
}
CLI_ASSETS = {
    "memoranexus-linux-amd64": ("elf", 62),
    "memoranexus-linux-arm64": ("elf", 183),
    "memoranexus-darwin-amd64": ("macho", 0x01000007),
    "memoranexus-darwin-arm64": ("macho", 0x0100000C),
    "memoranexus-windows-amd64.exe": ("pe", 0x8664),
}
TAG = re.compile(r"v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\Z")
MODEL_ASSET_SHA256 = {
    "hs-embed-1-onnx.tar": "e0f05571aa69ebd3ef5daa7f01b6e2af9c08461c53fe35fe49c6a88c27a4f2b4",
    "hs-rerank-1-onnx.tar": "39908c67a4a1410a81332aa37b55719066fb44dd5cbe4be67feeb2a2360f8a09",
    "hs-decide-1-flash-transformers.tar": "c14e9bb9c5aefdb538cf03a2a42b39393709455d95582aac427c79a07d316ae0",
    "MODEL-MANIFEST.json": "7952dda00c4839e006cb2289db2b357a036b70194b49f6bf0bdf0b3a89373508",
    "MODEL-SHA256SUMS": "c2dcb53c2f706e8b554bd10adf03986df914e0bbc8b4c46834a2569e77f25399",
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def version_from_tag(tag: str) -> str:
    require(TAG.fullmatch(tag) is not None, f"Invalid release tag: {tag!r}")
    return tag[1:]


def normalized(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def check_versions(root: Path, tag: str) -> None:
    version = version_from_tag(tag)
    for name, directory in PYTHON_PACKAGES.items():
        data = tomllib.loads((root / directory / "pyproject.toml").read_text())
        project = data["project"]
        require(
            project["name"] == name and project["version"] == version, f"Python package version mismatch: {directory}"
        )
        require(project.get("license") == "MIT", f"Python package license mismatch: {directory}")
        groups = [project.get("dependencies", [])]
        groups.extend(project.get("optional-dependencies", {}).values())
        for requirement in (item for group in groups for item in group):
            match = re.match(r"memoranexus-(?:core|api|embed)(?:\[[^]]+\])?==([^;\s]+)", requirement)
            if match:
                require(match.group(1) == version, f"Internal dependency version mismatch: {directory}: {requirement}")
    dev = tomllib.loads((root / "memoranexus-dev/pyproject.toml").read_text())["project"]
    require(dev["version"] == version, "Developer package version mismatch")
    for name, directory in NPM_PACKAGES.items():
        package = json.loads((root / directory / "package.json").read_text())
        require(package["name"] == name and package["version"] == version, f"npm package version mismatch: {directory}")
        require(package.get("license") == "MIT", f"npm package license mismatch: {directory}")
    cli = tomllib.loads((root / "memoranexus-cli/Cargo.toml").read_text())["package"]
    require(cli["version"] == version and cli.get("license") == "MIT", "CLI version or license mismatch")
    rust_sdk = tomllib.loads((root / "memoranexus-clients/rust/Cargo.toml").read_text())["package"]
    require(rust_sdk["version"] == version and rust_sdk.get("license") == "MIT", "Rust SDK version or license mismatch")
    for path in ("memoranexus-cli/Cargo.lock", "memoranexus-clients/rust/Cargo.lock"):
        lock = tomllib.loads((root / path).read_text())
        sdk = [p for p in lock["package"] if p["name"] == "memoranexus-sdk"]
        require(len(sdk) == 1 and sdk[0]["version"] == version, f"Rust SDK lock version mismatch: {path}")
    chart = (root / "helm/memoranexus/Chart.yaml").read_text()
    require(re.search(rf"(?m)^version:\s*{re.escape(version)}\s*$", chart) is not None, "Helm chart version mismatch")
    require(
        re.search(rf'(?m)^appVersion:\s*["\']?{re.escape(version)}["\']?\s*$', chart) is not None,
        "Helm app version mismatch",
    )
    for path in ("memoranexus-docs/static/openapi.json", "skills/memoranexus-docs/references/openapi.json"):
        info = json.loads((root / path).read_text())["info"]
        require(
            info["version"] == version and info["license"]["name"] == "MIT",
            f"OpenAPI version or license mismatch: {path}",
        )
    require((root / "LICENSE").read_text().startswith("MIT License"), "Root MIT license is missing")
    print(f"Version and license checks passed for {tag}.")


def metadata(data: bytes) -> tuple[str, str, str]:
    message = BytesParser().parsebytes(data)
    return normalized(message.get("Name", "")), message.get("Version", ""), message.get("License-Expression", "")


def check_python(directory: Path, version: str) -> set[str]:
    wheels = sorted(directory.glob("*.whl"))
    sdists = sorted(directory.glob("*.tar.gz"))
    require(len(wheels) == len(PYTHON_PACKAGES), f"Expected {len(PYTHON_PACKAGES)} wheels, found {len(wheels)}")
    require(
        len(sdists) == len(PYTHON_PACKAGES), f"Expected {len(PYTHON_PACKAGES)} source archives, found {len(sdists)}"
    )
    found_wheels: set[str] = set()
    found_sdists: set[str] = set()
    for wheel in wheels:
        with zipfile.ZipFile(wheel) as archive:
            require(archive.testzip() is None, f"Invalid wheel: {wheel.name}")
            metas = [x for x in archive.namelist() if x.endswith(".dist-info/METADATA")]
            licenses = [x for x in archive.namelist() if x.endswith(".dist-info/licenses/LICENSE")]
            require(len(metas) == 1 and len(licenses) == 1, f"Wheel metadata or MIT license missing: {wheel.name}")
            name, actual_version, license_name = metadata(archive.read(metas[0]))
        require(name in PYTHON_PACKAGES and name not in found_wheels, f"Unexpected or duplicate wheel: {wheel.name}")
        require(actual_version == version and license_name == "MIT", f"Wheel version or license mismatch: {wheel.name}")
        found_wheels.add(name)
    for sdist in sdists:
        with tarfile.open(sdist, "r:gz") as archive:
            names = archive.getnames()
            metas = [x for x in names if x.count("/") == 1 and x.endswith("/PKG-INFO")]
            licenses = [x for x in names if x.count("/") == 1 and x.endswith("/LICENSE")]
            require(len(metas) == 1 and len(licenses) == 1, f"Source metadata or MIT license missing: {sdist.name}")
            entry = archive.extractfile(metas[0])
            require(entry is not None, f"Source metadata unreadable: {sdist.name}")
            name, actual_version, license_name = metadata(entry.read())
        require(
            name in PYTHON_PACKAGES and name not in found_sdists,
            f"Unexpected or duplicate source archive: {sdist.name}",
        )
        require(
            actual_version == version and license_name == "MIT", f"Source version or license mismatch: {sdist.name}"
        )
        found_sdists.add(name)
    require(found_wheels == found_sdists == set(PYTHON_PACKAGES), "Python package set is incomplete")
    return {x.name for x in wheels + sdists}


def check_npm(directory: Path, version: str) -> set[str]:
    filenames = {
        f"memoranexus-sdk-{version}.tgz": "memoranexus-sdk",
        f"memoranexus-all-{version}.tgz": "@memoranexus/all",
        f"memoranexus-console-{version}.tgz": "memoranexus-console",
    }
    npm_licenses = directory / "THIRD_PARTY_LICENSES.npm.txt"
    require(npm_licenses.is_file() and npm_licenses.stat().st_size > 0, "npm third-party license artifact missing")
    for filename, expected_name in filenames.items():
        path = directory / filename
        require(path.is_file(), f"Missing npm package: {filename}")
        with tarfile.open(path, "r:gz") as archive:
            names = archive.getnames()
            manifest = archive.extractfile("package/package.json")
            require(manifest is not None, f"npm manifest missing: {filename}")
            data = json.load(manifest)
            require(
                data.get("name") == expected_name and data.get("version") == version,
                f"npm package mismatch: {filename}",
            )
            require(data.get("license") == "MIT" and "package/LICENSE" in names, f"npm MIT license missing: {filename}")
            if expected_name == "memoranexus-console":
                require("package/standalone/server.js" in names, "Console standalone server missing")
                require(
                    any(x.startswith("package/standalone/.next/static/") and x.endswith(".js") for x in names),
                    "Console static JavaScript missing",
                )
                require(
                    "package/standalone/THIRD_PARTY_LICENSES.npm.txt" in names,
                    "Console npm third-party licenses missing",
                )
                embedded_licenses = archive.extractfile("package/standalone/THIRD_PARTY_LICENSES.npm.txt")
                require(
                    embedded_licenses is not None and embedded_licenses.read() == npm_licenses.read_bytes(),
                    "Console npm third-party licenses differ from release attachment",
                )
            else:
                require("package/dist/index.js" in names, f"Built npm entrypoint missing: {filename}")
    return set(filenames) | {npm_licenses.name}


def check_helm(directory: Path, version: str) -> str:
    filename = f"memoranexus-{version}.tgz"
    path = directory / filename
    require(path.is_file(), f"Missing Helm chart: {filename}")
    with tarfile.open(path, "r:gz") as archive:
        names = archive.getnames()
        require("memoranexus/LICENSE" in names, "Helm chart MIT license missing")
        manifest = archive.extractfile("memoranexus/Chart.yaml")
        require(manifest is not None, "Helm chart metadata missing")
        text = manifest.read().decode()
    require(
        re.search(rf"(?m)^version:\s*{re.escape(version)}\s*$", text) is not None,
        "Packaged Helm chart version mismatch",
    )
    require(
        re.search(rf'(?m)^appVersion:\s*["\']?{re.escape(version)}["\']?\s*$', text) is not None,
        "Packaged Helm app version mismatch",
    )
    return filename


def check_cli(path: Path, kind: str, architecture: int) -> None:
    require(path.is_file() and path.stat().st_size > 128, f"Missing or empty CLI: {path.name}")
    with path.open("rb") as stream:
        header = stream.read(128)
        if kind == "elf":
            require(
                header[:6] == b"\x7fELF\x02\x01" and struct.unpack_from("<H", header, 18)[0] == architecture,
                f"Wrong ELF architecture: {path.name}",
            )
        elif kind == "macho":
            require(
                header[:4] == b"\xcf\xfa\xed\xfe" and struct.unpack_from("<I", header, 4)[0] == architecture,
                f"Wrong Mach-O architecture: {path.name}",
            )
        else:
            require(header[:2] == b"MZ", f"Wrong PE header: {path.name}")
            offset = struct.unpack_from("<I", header, 60)[0]
            stream.seek(offset)
            pe = stream.read(6)
            require(
                len(pe) == 6 and pe[:4] == b"PE\0\0" and struct.unpack_from("<H", pe, 4)[0] == architecture,
                f"Wrong PE architecture: {path.name}",
            )


def check_model_assets(directory: Path) -> set[str]:
    """Verify the exact model archives and their metadata before publication."""
    for name, expected in MODEL_ASSET_SHA256.items():
        path = directory / name
        require(path.is_file(), f"Missing model asset: {name}")
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        require(digest == expected, f"Model asset checksum mismatch: {name}")
    return set(MODEL_ASSET_SHA256)


def download_model_assets(directory: Path, repository: str) -> None:
    """Copy the pinned assets from a release in this repository, verifying every byte."""
    require(re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository) is not None, "Invalid repository name")
    releases = json.loads(
        subprocess.check_output(["gh", "api", f"repos/{repository}/releases?per_page=100"], text=True)
    )
    selected = None
    for release in releases:
        assets = {asset["name"]: asset for asset in release.get("assets", [])}
        if all(
            name in assets and assets[name].get("state") == "uploaded" and assets[name].get("digest") == f"sha256:{sha}"
            for name, sha in MODEL_ASSET_SHA256.items()
        ):
            selected = release["tag_name"]
            break
    require(selected is not None, "No release contains the pinned model assets")
    directory.mkdir(parents=True, exist_ok=True)
    require(not any((directory / name).exists() for name in MODEL_ASSET_SHA256), "Model assets already exist")
    with tempfile.TemporaryDirectory(prefix="model-release-", dir=directory.parent) as temporary:
        command = ["gh", "release", "download", selected, "--repo", repository, "--dir", temporary]
        for name in MODEL_ASSET_SHA256:
            command.extend(["--pattern", name])
        subprocess.run(command, check=True)
        staging = Path(temporary)
        check_model_assets(staging)
        for name in MODEL_ASSET_SHA256:
            (staging / name).replace(directory / name)
    print(f"Downloaded and verified {len(MODEL_ASSET_SHA256)} model assets from {selected}.")


def check_all(directory: Path, version: str, *, provenance: bool = False) -> None:
    expected = check_python(directory, version) | check_npm(directory, version)
    expected.update(check_model_assets(directory))
    expected.add(check_helm(directory, version))
    expected.update(CLI_ASSETS)
    for name, (kind, architecture) in CLI_ASSETS.items():
        check_cli(directory / name, kind, architecture)
    for name in ("LICENSE", "THIRD_PARTY_LICENSES.txt"):
        require(
            (directory / name).is_file() and (directory / name).stat().st_size > 0, f"Missing license artifact: {name}"
        )
        expected.add(name)
    if provenance:
        path = directory / "PROVENANCE.intoto.json"
        require(path.is_file(), "Missing GitHub provenance bundle")
        json.loads(path.read_text())
        expected.add(path.name)
    actual = {p.name for p in directory.iterdir() if p.is_file()}
    require(actual == expected, f"Unexpected or missing assets: {sorted(actual ^ expected)}")
    print(f"Verified {len(expected)} release assets for v{version}.")


def write_checksums(directory: Path) -> None:
    target = directory / "SHA256SUMS"
    require(not target.exists(), "Checksum file already exists")
    files = sorted(p for p in directory.iterdir() if p.is_file())
    require(files, "No release files to checksum")
    lines = []
    for path in files:
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        lines.append(f"{digest.hexdigest()}  {path.name}\n")
    target.write_text("".join(lines), encoding="utf-8")
    print(f"Wrote SHA256SUMS for {len(files)} assets.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action",
        choices=("versions", "python", "npm", "helm", "models-download", "all", "all-with-provenance", "checksums"),
    )
    parser.add_argument("--tag", required=True)
    parser.add_argument("--dir", type=Path, default=Path("."))
    args = parser.parse_args()
    version = version_from_tag(args.tag)
    if args.action == "versions":
        check_versions(args.dir, args.tag)
    elif args.action == "python":
        print(f"Verified {len(check_python(args.dir, version))} Python distributions.")
    elif args.action == "npm":
        check_npm(args.dir, version)
        print(f"Verified {len(NPM_PACKAGES)} npm packages and third-party license material.")
    elif args.action == "helm":
        print(f"Verified Helm chart: {check_helm(args.dir, version)}")
    elif args.action == "models-download":
        download_model_assets(args.dir, os.environ.get("GITHUB_REPOSITORY", ""))
    elif args.action == "all":
        check_all(args.dir, version)
    elif args.action == "all-with-provenance":
        check_all(args.dir, version, provenance=True)
    else:
        write_checksums(args.dir)


if __name__ == "__main__":
    main()
