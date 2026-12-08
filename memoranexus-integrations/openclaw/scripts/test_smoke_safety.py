#!/usr/bin/env python3
"""Offline failure-injection checks; never use the user's OpenClaw directory."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile
import unittest


SCRIPT = Path(__file__).with_name("smoke-test.sh")


class SmokeSafetyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="memoranexus-smoke-test-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.repo = self.root / "project"
        self.plugin = self.repo / "memoranexus-integrations/openclaw"
        (self.plugin / "scripts").mkdir(parents=True)
        (self.repo / "node_modules").mkdir()
        (self.repo / "memoranexus-all-npm").mkdir()
        (self.repo / "memoranexus-clients/typescript").mkdir(parents=True)
        (self.repo / "memoranexus-all-npm/fixture.txt").write_text("local all")
        (self.repo / "memoranexus-clients/typescript/fixture.txt").write_text("local sdk")
        self.script = self.plugin / "scripts/smoke-test.sh"
        shutil.copyfile(SCRIPT, self.script)
        shutil.copyfile(SCRIPT.with_name("pack-manifest.mjs"), self.plugin / "scripts/pack-manifest.mjs")
        shutil.copyfile(SCRIPT.parent.parent / "package.json", self.plugin / "package.json")
        self.original_manifest = (self.plugin / "package.json").read_bytes()
        self.original_pack_backup = self.plugin / "package.json.pack-backup"
        self.original_pack_backup.write_text("prior manifest backup")
        (self.plugin / "README.md").write_text("fixture")
        (self.plugin / "openclaw.plugin.json").write_text("{}")
        (self.plugin / "dist").mkdir()
        (self.plugin / "dist/index.js").write_text("// fixture")
        (self.plugin / "node_modules").mkdir()
        (self.plugin / ".env").write_text("fixture only")
        (self.plugin / "temp.txt").write_text("fixture only")
        self.home = self.root / "isolated-openclaw"
        self.extension = self.home / "extensions/memoranexus-openclaw"
        self.extension.mkdir(parents=True)
        self.config = self.home / "openclaw.json"
        self.config.write_text('{"original":true}')
        (self.extension / "original.txt").write_text("original extension")
        self.old_config_backup = self.home / "openclaw.json.smoke-test-backup"
        self.old_config_backup.write_text("old config backup")
        self.old_extension_backup = self.home / "extensions/memoranexus-openclaw.smoke-test-backup"
        self.old_extension_backup.mkdir()
        (self.old_extension_backup / "backup.txt").write_text("old extension backup")
        self.preexisting_tarball = self.plugin / "memoranexus-openclaw-1.2.3.tgz"
        self.preexisting_tarball.write_text("pre-existing tarball")
        self.tmpdir = self.root / "tmp"
        self.tmpdir.mkdir()
        self.trace = self.root / "trace"
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self._fake("cp", r'''#!/usr/bin/env bash
if [[ "${FAKE_FAILURE:-}" == config_copy ]]; then exit 1; fi
exec /bin/cp "$@"
''')
        self._fake("mv", r'''#!/usr/bin/env bash
src="${@: -2:1}"; dst="${@: -1}"
case "${FAKE_FAILURE:-}" in
  config_save) [[ "$src" == "$FAKE_CONFIG" ]] && exit 1 ;;
  config_work) [[ "$src" == "$FAKE_CONFIG".smoke-test-backup.*/working ]] && exit 1 ;;
  extension_save) [[ "$src" == "$FAKE_EXTENSION" ]] && exit 1 ;;
  config_restore) [[ "$src" == "$FAKE_CONFIG".smoke-test-backup.*/original ]] && exit 1 ;;
  extension_restore) [[ "$src" == "$FAKE_EXTENSION".smoke-test-backup.*/original ]] && exit 1 ;;
esac
exec /bin/mv "$@"
''')
        self._fake("openclaw", r'''#!/usr/bin/env bash
printf '%s\n' "$*" >> "$FAKE_TRACE"
if [[ "$1 $2" == "plugins uninstall" ]]; then
  mkdir -p -- "$FAKE_EXTENSION"
  printf 'temporary config' > "$FAKE_CONFIG"
  printf 'temporary extension' > "$FAKE_EXTENSION/new.txt"
  exit 0
fi
if [[ "$1 $2" == "plugins install" ]]; then
  if [[ "${FAKE_FAILURE:-}" == real_pack ]]; then /bin/cp -- "${@: -1}" "$FAKE_ARTIFACT_COPY"; fi
  printf 'fixture install stopped\n' >&2
  exit 1
fi
exit 1
''')
        self._fake("npm", r'''#!/usr/bin/env bash
printf 'npm %s\n' "$*" >> "$FAKE_TRACE"
[[ "$PWD" != "$FAKE_PLUGIN" ]] || exit 1
if [[ "$1 $2" == "run clean" && "${FAKE_FAILURE:-}" == clean ]]; then exit 1; fi
if [[ "$1 $2" == "run build" && "${FAKE_FAILURE:-}" == build ]]; then exit 1; fi
if [[ "$1 $2" == "run clean" ]]; then /bin/rm -rf -- dist; exit 0; fi
if [[ "$1 $2" == "run build" ]]; then mkdir -p dist; printf '// built fixture' > dist/index.js; exit 0; fi
if [[ "$1" == pack ]]; then
  [[ -f scripts/pack-manifest.mjs && -f dist/index.js && -f README.md && -f openclaw.plugin.json && -L node_modules && ! -e package.json.pack-backup && ! -e .env && ! -e temp.txt ]] || exit 1
  [[ -L ../../node_modules && -f ../../memoranexus-all-npm/fixture.txt && -f ../../memoranexus-clients/typescript/fixture.txt ]] || exit 1
  if [[ "${FAKE_FAILURE:-}" == pack_after_prepack ]]; then
    node scripts/pack-manifest.mjs strip
    exit 1
  fi
  if [[ "${FAKE_FAILURE:-}" == real_pack ]]; then exec "$FAKE_REAL_NPM" "$@"; fi
  [[ "${FAKE_FAILURE:-}" == pack ]] && exit 1
  while [[ $# -gt 0 ]]; do
    if [[ "$1" == --pack-destination ]]; then
      shift
      printf 'new package' > "$1/memoranexus-openclaw-1.2.3.tgz"
      exit 0
    fi
    shift
  done
  exit 1
fi
exit 0
''')

    def _fake(self, name, contents):
        path = self.bin / name
        path.write_text(contents)
        path.chmod(0o755)

    def run_smoke(self, failure="", *args):
        npm = shutil.which("npm")
        self.assertIsNotNone(npm)
        user_config = self.root / "user.npmrc"
        global_config = self.root / "global.npmrc"
        user_config.touch()
        global_config.touch()
        env = {
            "PATH": f"{self.bin}:{Path(npm).parent}:/usr/local/bin:/usr/bin:/bin",
            "OPENCLAW_HOME": str(self.home),
            "TMPDIR": str(self.tmpdir),
            "FAKE_CONFIG": str(self.config),
            "FAKE_EXTENSION": str(self.extension),
            "FAKE_TRACE": str(self.trace),
            "FAKE_FAILURE": failure,
            "FAKE_PLUGIN": str(self.plugin),
            "FAKE_REAL_NPM": npm,
            "FAKE_ARTIFACT_COPY": str(self.root / "packed.tgz"),
            "npm_config_cache": str(self.root / "npm-cache"),
            "npm_config_userconfig": str(user_config),
            "npm_config_globalconfig": str(global_config),
            "npm_config_offline": "true",
            "npm_config_update_notifier": "false",
        }
        return subprocess.run(["bash", str(self.script), *map(str, args)], env=env, capture_output=True, text=True)

    def assert_unchanged(self):
        self.assertEqual(self.config.read_text(), '{"original":true}')
        self.assertEqual((self.extension / "original.txt").read_text(), "original extension")
        self.assertFalse((self.extension / "new.txt").exists())
        self.assertEqual(self.old_config_backup.read_text(), "old config backup")
        self.assertEqual((self.old_extension_backup / "backup.txt").read_text(), "old extension backup")
        self.assertEqual(self.preexisting_tarball.read_text(), "pre-existing tarball")
        self.assertEqual((self.plugin / "package.json").read_bytes(), self.original_manifest)
        self.assertEqual(self.original_pack_backup.read_text(), "prior manifest backup")
        self.assertEqual((self.plugin / "dist/index.js").read_text(), "// fixture")
        self.assertEqual(list(self.home.glob("openclaw.json.smoke-test-backup.*")), [])
        self.assertEqual(list((self.home / "extensions").glob("memoranexus-openclaw.smoke-test-backup.*")), [])
        self.assertEqual(list(self.tmpdir.glob("memoranexus-openclaw-smoke.*")), [])
        self.assertEqual(list(self.tmpdir.glob("tmp.*")), [])

    def test_failures_before_and_after_install_preserve_all_originals(self):
        # Recreate fixtures for each fault: originals, prior backups and a tarball
        # must survive both backup preparation and subsequent smoke-test errors.
        stages = ("config_copy", "config_save", "config_work", "extension_save", "clean", "build", "pack", "pack_after_prepack", "")
        for stage in stages:
            with self.subTest(stage=stage):
                case = SmokeSafetyTests(methodName="runTest")
                case.setUp()
                try:
                    result = case.run_smoke(stage)
                    self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
                    case.assert_unchanged()
                    if stage in ("config_copy", "config_save", "config_work", "extension_save"):
                        self.assertFalse(case.trace.exists(), result.stdout + result.stderr)
                    elif stage == "":
                        self.assertIn("fixture install stopped", result.stderr)
                    elif stage in ("pack", "pack_after_prepack"):
                        self.assertIn("npm pack", case.trace.read_text())
                finally:
                    case.doCleanups()

    def test_given_tarball_is_never_removed(self):
        result = self.run_smoke("", self.preexisting_tarball)
        self.assertNotEqual(result.returncode, 0)
        self.assert_unchanged()
        self.assertNotIn("npm pack", self.trace.read_text())

    def test_missing_originals_remain_absent_after_failure(self):
        self.config.unlink()
        shutil.rmtree(self.extension)
        result = self.run_smoke()
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.config.exists())
        self.assertFalse(self.extension.exists())
        self.assertEqual(self.old_config_backup.read_text(), "old config backup")
        self.assertEqual((self.old_extension_backup / "backup.txt").read_text(), "old extension backup")

    def test_config_symlink_and_its_target_survive(self):
        self.config.unlink()
        target = self.home / "actual-config.json"
        target.write_text('{"original":true}')
        self.config.symlink_to(target.name)
        result = self.run_smoke()
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(self.config.is_symlink())
        self.assertEqual(os.readlink(self.config), target.name)
        self.assertEqual(target.read_text(), '{"original":true}')
        self.assert_unchanged()

    def test_config_hardlink_and_other_link_survive(self):
        target = self.home / "actual-config.json"
        os.link(self.config, target)
        result = self.run_smoke()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.config.stat().st_ino, target.stat().st_ino)
        self.assertEqual(target.read_text(), '{"original":true}')
        self.assert_unchanged()

    def test_extension_symlink_and_its_target_survive(self):
        target = self.home / "actual-extension"
        self.extension.rename(target)
        self.extension.symlink_to(target, target_is_directory=True)
        result = self.run_smoke()
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(self.extension.is_symlink())
        self.assertEqual((target / "original.txt").read_text(), "original extension")
        self.assert_unchanged()

    def test_failed_restore_keeps_private_backup_for_recovery(self):
        for stage, original in (("config_restore", "config"), ("extension_restore", "extension")):
            with self.subTest(stage=stage):
                case = SmokeSafetyTests(methodName="runTest")
                case.setUp()
                try:
                    result = case.run_smoke(stage)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn("original preserved at", result.stderr)
                    if original == "config":
                        backups = list(case.home.glob("openclaw.json.smoke-test-backup.*/original"))
                        self.assertEqual(len(backups), 1)
                        self.assertEqual(backups[0].read_text(), '{"original":true}')
                        self.assertEqual((case.extension / "original.txt").read_text(), "original extension")
                    else:
                        backups = list((case.home / "extensions").glob("memoranexus-openclaw.smoke-test-backup.*/original/original.txt"))
                        self.assertEqual(len(backups), 1)
                        self.assertEqual(backups[0].read_text(), "original extension")
                        self.assertEqual(case.config.read_text(), '{"original":true}')
                finally:
                    case.doCleanups()

    def test_real_npm_scoped_name_offline_in_private_destination(self):
        npm = shutil.which("npm")
        if not npm:
            self.skipTest("npm unavailable")
        (self.plugin / "package.json").write_text(json.dumps({"name": "@memoranexus/openclaw", "version": "1.2.3"}))
        destination = self.tmpdir / "pack"
        destination.mkdir()
        user_config = self.root / "user.npmrc"
        global_config = self.root / "global.npmrc"
        user_config.touch()
        global_config.touch()
        env = {
            "PATH": f"{Path(npm).parent}:/usr/local/bin:/usr/bin:/bin",
            "npm_config_cache": str(self.root / "npm-cache"),
            "npm_config_userconfig": str(user_config),
            "npm_config_globalconfig": str(global_config),
            "npm_config_offline": "true",
            "npm_config_update_notifier": "false",
        }
        result = subprocess.run([npm, "pack", "--offline", "--ignore-scripts", "--silent", "--pack-destination", str(destination)], cwd=self.plugin, env=env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "memoranexus-openclaw-1.2.3.tgz")
        self.assertTrue((destination / result.stdout.strip()).is_file())
        self.assertEqual(self.preexisting_tarball.read_text(), "pre-existing tarball")

    def test_real_npm_staged_package_keeps_dependencies_and_original_files(self):
        result = self.run_smoke("real_pack")
        self.assertNotEqual(result.returncode, 0)  # The isolated install stub stops after packing.
        self.assertIn("fixture install stopped", result.stderr)
        self.assert_unchanged()
        with tarfile.open(self.root / "packed.tgz", "r:gz") as archive:
            names = set(archive.getnames())
            self.assertTrue({"package/package.json", "package/README.md", "package/openclaw.plugin.json", "package/dist/index.js"} <= names)
            packed_manifest = json.load(archive.extractfile("package/package.json"))
        original = json.loads(self.original_manifest)
        self.assertEqual(packed_manifest["dependencies"], original["dependencies"])
        self.assertNotIn("devDependencies", packed_manifest)
        self.assertNotIn("overrides", packed_manifest)


if __name__ == "__main__":
    unittest.main()
