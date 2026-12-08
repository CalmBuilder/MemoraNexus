"""Tests for reproducible model bundles and their checksums."""

import hashlib
import json
import tarfile
import tempfile
import unittest
from pathlib import Path

from scripts import package_model_assets as packaging


class PackageModelAssetsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="model-assets-test-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.models = self.root / "models"
        self.models.mkdir()
        records = []
        for index, package in enumerate(packaging.PACKAGES):
            folder = self.models / package.name
            folder.mkdir()
            records.append({"model": package.name, "revision": f"{index:040x}"})
            for name in ("README.md", "LICENSE.txt", package.weights, *package.required):
                file = folder / name
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_bytes(f"{package.name}/{name}".encode())
        (self.models / "MODEL-MANIFEST.json").write_text(json.dumps({"models": records}))

    def test_archives_are_reproducible_and_record_real_hashes(self) -> None:
        first, second = self.root / "first", self.root / "second"
        packaging.package_model_assets(self.models, first)
        packaging.package_model_assets(self.models, second)
        manifest = json.loads((first / "MODEL-MANIFEST.json").read_text())
        self.assertEqual(len(manifest["models"]), 3)
        for record in manifest["models"]:
            asset = first / record["asset"]
            self.assertEqual(hashlib.sha256(asset.read_bytes()).hexdigest(), record["sha256"])
            self.assertEqual(asset.read_bytes(), (second / record["asset"]).read_bytes())
            with tarfile.open(asset) as archive:
                self.assertIn(f"{record['model']}/LICENSE.txt", archive.getnames())

    def test_rejects_symlinks_without_creating_release_files(self) -> None:
        folder = self.models / packaging.PACKAGES[0].name
        (folder / "unexpected").symlink_to(folder / "README.md")
        output = self.root / "output"
        with self.assertRaisesRegex(ValueError, "symlink"):
            packaging.package_model_assets(self.models, output)
        self.assertEqual(list(output.iterdir()), [])

    def test_will_not_overwrite_existing_assets(self) -> None:
        output = self.root / "output"
        output.mkdir()
        existing = output / packaging.PACKAGES[0].asset
        existing.write_text("keep")
        with self.assertRaisesRegex(ValueError, "already exist"):
            packaging.package_model_assets(self.models, output)
        self.assertEqual(existing.read_text(), "keep")


if __name__ == "__main__":
    unittest.main()
