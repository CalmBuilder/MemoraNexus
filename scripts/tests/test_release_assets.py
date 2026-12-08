"""Offline tests for release asset validation; no registries or models are used."""

from __future__ import annotations

import hashlib
import io
import json
import struct
import tarfile
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from scripts import release_assets


def add_file(archive: tarfile.TarFile, name: str, data: bytes) -> None:
    info = tarfile.TarInfo(name)
    info.size = len(data)
    archive.addfile(info, io.BytesIO(data))


def make_python(directory: Path, name: str, version: str, *, license_name: str = "MIT") -> None:
    normalized = name.replace("-", "_")
    meta = f"Metadata-Version: 2.4\nName: {name}\nVersion: {version}\nLicense-Expression: {license_name}\n\n".encode()
    with zipfile.ZipFile(directory / f"{normalized}-{version}-py3-none-any.whl", "w") as archive:
        archive.writestr(f"{normalized}-{version}.dist-info/METADATA", meta)
        archive.writestr(f"{normalized}-{version}.dist-info/licenses/LICENSE", "MIT License")
    with tarfile.open(directory / f"{normalized}-{version}.tar.gz", "w:gz") as archive:
        add_file(archive, f"{normalized}-{version}/PKG-INFO", meta)
        add_file(archive, f"{normalized}-{version}/LICENSE", b"MIT License")


def make_npm(directory: Path, name: str, version: str, *, static: bool = True) -> None:
    filename = name.removeprefix("@").replace("/", "-")
    with tarfile.open(directory / f"{filename}-{version}.tgz", "w:gz") as archive:
        add_file(
            archive, "package/package.json", json.dumps({"name": name, "version": version, "license": "MIT"}).encode()
        )
        add_file(archive, "package/LICENSE", b"MIT License")
        if name == "memoranexus-console":
            add_file(archive, "package/standalone/server.js", b"server")
            add_file(archive, "package/standalone/THIRD_PARTY_LICENSES.npm.txt", b"NPM THIRD-PARTY LICENSE MATERIAL")
            if static:
                add_file(archive, "package/standalone/.next/static/chunks/app.js", b"javascript")
        else:
            add_file(archive, "package/dist/index.js", b"entrypoint")


def make_cli(path: Path, kind: str, architecture: int) -> None:
    data = bytearray(256)
    if kind == "elf":
        data[:6] = b"\x7fELF\x02\x01"
        struct.pack_into("<H", data, 18, architecture)
    elif kind == "macho":
        data[:4] = b"\xcf\xfa\xed\xfe"
        struct.pack_into("<I", data, 4, architecture)
    else:
        data[:2] = b"MZ"
        struct.pack_into("<I", data, 60, 128)
        data[128:132] = b"PE\0\0"
        struct.pack_into("<H", data, 132, architecture)
    path.write_bytes(data)


class ReleaseAssetsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="memoranexus-release-assets-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.version = "1.0.0"
        self.model_data = {name: f"test model asset {name}".encode() for name in release_assets.MODEL_ASSET_SHA256}
        pins = {name: hashlib.sha256(content).hexdigest() for name, content in self.model_data.items()}
        patcher = patch.dict(release_assets.MODEL_ASSET_SHA256, pins, clear=True)
        patcher.start()
        self.addCleanup(patcher.stop)

    def populate(self) -> None:
        for name in release_assets.PYTHON_PACKAGES:
            make_python(self.root, name, self.version)
        for name in release_assets.NPM_PACKAGES:
            make_npm(self.root, name, self.version)
        for name, (kind, architecture) in release_assets.CLI_ASSETS.items():
            make_cli(self.root / name, kind, architecture)
        with tarfile.open(self.root / f"memoranexus-{self.version}.tgz", "w:gz") as archive:
            add_file(archive, "memoranexus/Chart.yaml", b'version: 1.0.0\nappVersion: "1.0.0"\n')
            add_file(archive, "memoranexus/LICENSE", b"MIT License")
        (self.root / "LICENSE").write_text("MIT License")
        (self.root / "THIRD_PARTY_LICENSES.txt").write_text("THIRD-PARTY SOFTWARE LICENSES")
        (self.root / "THIRD_PARTY_LICENSES.npm.txt").write_text("NPM THIRD-PARTY LICENSE MATERIAL")
        for name, content in self.model_data.items():
            (self.root / name).write_bytes(content)

    def test_rejects_malformed_or_unsafe_tags(self) -> None:
        self.assertEqual(release_assets.version_from_tag("v1.0.0"), "1.0.0")
        for tag in ("1.0.0", "v01.0.0", "v1.0", "v1.0.0;echo", "v1.0.0-rc1"):
            with self.subTest(tag=tag), self.assertRaises(ValueError):
                release_assets.version_from_tag(tag)

    def test_complete_assets_and_checksums(self) -> None:
        self.populate()
        release_assets.check_all(self.root, self.version)
        (self.root / "PROVENANCE.intoto.json").write_text('{"mediaType":"application/json"}')
        release_assets.check_all(self.root, self.version, provenance=True)
        release_assets.write_checksums(self.root)
        entries = (self.root / "SHA256SUMS").read_text().splitlines()
        self.assertEqual(len(entries), 30)
        digest = hashlib.sha256((self.root / "LICENSE").read_bytes()).hexdigest()
        self.assertIn(f"{digest}  LICENSE", entries)
        with self.assertRaises(ValueError):
            release_assets.write_checksums(self.root)

    def test_wrong_cli_architecture_is_rejected(self) -> None:
        self.populate()
        make_cli(self.root / "memoranexus-linux-amd64", "elf", 183)
        with self.assertRaisesRegex(ValueError, "Wrong ELF architecture"):
            release_assets.check_all(self.root, self.version)

    def test_missing_console_static_assets_are_rejected(self) -> None:
        self.populate()
        make_npm(self.root, "memoranexus-console", self.version, static=False)
        with self.assertRaisesRegex(ValueError, "Console static JavaScript missing"):
            release_assets.check_all(self.root, self.version)

    def test_incorrect_python_license_is_rejected(self) -> None:
        self.populate()
        make_python(self.root, "memoranexus-core", self.version, license_name="Apache-2.0")
        with self.assertRaisesRegex(ValueError, "version or license mismatch"):
            release_assets.check_all(self.root, self.version)

    def test_different_npm_license_material_is_rejected(self) -> None:
        self.populate()
        (self.root / "THIRD_PARTY_LICENSES.npm.txt").write_text("different license material")
        with self.assertRaisesRegex(ValueError, "differ from release attachment"):
            release_assets.check_all(self.root, self.version)

    def test_missing_or_extra_release_asset_is_rejected(self) -> None:
        self.populate()
        (self.root / "THIRD_PARTY_LICENSES.txt").unlink()
        with self.assertRaisesRegex(ValueError, "Missing license artifact"):
            release_assets.check_all(self.root, self.version)
        (self.root / "THIRD_PARTY_LICENSES.txt").write_text("licenses")
        (self.root / "unreviewed-extra.txt").write_text("extra")
        with self.assertRaisesRegex(ValueError, "Unexpected or missing assets"):
            release_assets.check_all(self.root, self.version)

    def test_modified_model_asset_is_rejected(self) -> None:
        self.populate()
        (self.root / "hs-embed-1-onnx.tar").write_bytes(b"modified")
        with self.assertRaisesRegex(ValueError, "Model asset checksum mismatch"):
            release_assets.check_all(self.root, self.version)

    def test_model_download_selects_matching_release_and_checks_bytes(self) -> None:
        assets = [
            {"name": name, "state": "uploaded", "digest": f"sha256:{digest}"}
            for name, digest in release_assets.MODEL_ASSET_SHA256.items()
        ]
        releases = [
            {"tag_name": "incomplete", "assets": assets[:-1]},
            {"tag_name": "verified", "assets": assets},
        ]

        def download(command: list[str], *, check: bool) -> None:
            self.assertTrue(check)
            self.assertEqual(command[3], "verified")
            target = Path(command[command.index("--dir") + 1])
            for name, content in self.model_data.items():
                (target / name).write_bytes(content)

        with (
            patch.object(release_assets.subprocess, "check_output", return_value=json.dumps(releases)),
            patch.object(release_assets.subprocess, "run", side_effect=download),
        ):
            release_assets.download_model_assets(self.root / "downloaded", "example/repo")
        for name, content in self.model_data.items():
            self.assertEqual((self.root / "downloaded" / name).read_bytes(), content)

    def test_model_download_rejects_wrong_bytes_without_publishing_them(self) -> None:
        assets = [
            {"name": name, "state": "uploaded", "digest": f"sha256:{digest}"}
            for name, digest in release_assets.MODEL_ASSET_SHA256.items()
        ]

        def download(command: list[str], *, check: bool) -> None:
            target = Path(command[command.index("--dir") + 1])
            for name in self.model_data:
                (target / name).write_bytes(b"incorrect")

        with (
            patch.object(
                release_assets.subprocess,
                "check_output",
                return_value=json.dumps([{"tag_name": "corrupted", "assets": assets}]),
            ),
            patch.object(release_assets.subprocess, "run", side_effect=download),
            self.assertRaisesRegex(ValueError, "Model asset checksum mismatch"),
        ):
            release_assets.download_model_assets(self.root / "downloaded", "example/repo")
        self.assertEqual(list((self.root / "downloaded").iterdir()), [])


if __name__ == "__main__":
    unittest.main()
