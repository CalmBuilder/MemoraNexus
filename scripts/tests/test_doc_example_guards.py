"""Exercise documentation examples without contacting a real MemoraNexus server."""

import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
API = ROOT / "memoranexus-docs/examples/api"
OPT_IN = "MEMORANEXUS_DOCS_DISPOSABLE_SERVER"
MESSAGE = "Documentation examples may overwrite or delete data and files."
SAFE_EXAMPLES = {
    "python-sdk.py", "quickstart.py", "quickstart.mjs", "quickstart.go", "quickstart.sh",
}
# These entrypoints do not need the opt-in because their reviewed versions use
# fresh bank IDs and do not delete them. Any edit needs a new safety review.
REVIEWED_QUICKSTART_SHA256 = {
    "quickstart.py": "ef886d92c4b6b9fdbfe72426535636bb9b7e8c8fb8af594e2670cdc2f614c33d",
    "quickstart.mjs": "3e6ac17d1d1c26241e6fe1d21afcdad1d3caa24fa09ea6caa0f63c5aef2c94f9",
    "quickstart.go": "1493649176edffd241f46de903b2477daf423d8368db3626f749d1c27dd5783f",
    "quickstart.sh": "0267455466d435351c8dbe377ab4a09b86cb0574439c715a1c30f8ff99790896",
}


def execute(args, *, cwd, env):
    return subprocess.run(args, cwd=cwd, env=env, text=True, capture_output=True, timeout=20)


class ExampleGuardTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="memoranexus-example-test-")
        self.addCleanup(self.tmp.cleanup)
        self.temp = Path(self.tmp.name)
        self.work = self.temp / "work"
        self.work.mkdir()
        for filename in ("schema.json", "import.zip", "transfer-py-documents.zip"):
            (self.work / filename).write_text("sentinel-" + filename)
        (self.work / "external").mkdir()
        (self.work / "external/sentinel").write_text("unchanged")

        self.bin = self.temp / "bin"
        self.bin.mkdir()
        for command in ("curl", "memoranexus"):
            stub = self.bin / command
            stub.write_text("#!/bin/sh\nprintf 'Unexpected API command\\n' >&2\nexit 99\n")
            stub.chmod(0o755)
        stubs = self.temp / "python-stubs"
        stubs.mkdir()
        for module in ("requests", "memoranexus_client", "memoranexus_client_api"):
            (stubs / (module + ".py")).write_text("raise RuntimeError('Unexpected import')\n")
        sdk = self.temp / "node_modules/memoranexus-sdk"
        sdk.mkdir(parents=True)
        (sdk / "package.json").write_text('{"type":"module","exports":"./index.mjs"}')
        (sdk / "index.mjs").write_text(
            "export class MemoraNexusClient { constructor() { throw Error('Unexpected SDK'); }}\n"
            "export const sdk={}; export function createClient(){throw Error('Unexpected SDK')}\n"
            "export function createConfig(){throw Error('Unexpected SDK')}\n"
        )
        preload = self.temp / "no-network.cjs"
        preload.write_text(
            "globalThis.fetch=()=>{throw Error('Unexpected fetch')};"
            "for(const n of ['node:http','node:https']){const m=require(n);"
            "m.request=m.get=()=>{throw Error('Unexpected network')}}\n"
        )
        self.env = {"PATH": str(self.bin) + os.pathsep + os.environ.get("PATH", ""),
                    "PYTHONPATH": str(stubs), "NODE_OPTIONS": "--require=" + str(preload),
                    "MEMORANEXUS_API_URL": "http://127.0.0.1:9"}

    def snapshot(self):
        return {str(p.relative_to(self.work)): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in self.work.rglob("*") if p.is_file()}

    def copied(self, source):
        target = self.temp / source.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        return target

    def test_default_and_incorrect_opt_in_do_not_run_example_bodies(self):
        runners = {".py": sys.executable, ".sh": shutil.which("bash"), ".mjs": shutil.which("node")}
        before = self.snapshot()
        checked = 0
        files = [p for p in API.rglob("*") if p.is_file() and p.suffix in runners
                 and p.relative_to(API).as_posix() not in SAFE_EXAMPLES]
        files.append(ROOT / "memoranexus-docs/examples/run-examples.sh")
        for source in sorted(files):
            runner = runners[source.suffix]
            with self.subTest(example=str(source.relative_to(ROOT))):
                if not runner:
                    self.skipTest(f"Runtime unavailable for {source.suffix} examples")
                target = self.copied(source)
                result = execute([runner, str(target)], cwd=self.work, env=self.env)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertIn(MESSAGE, result.stderr)
                checked += 1
        self.assertGreater(checked, 20)
        for bad in ("", "0", "true"):
            for name in ("memory-banks.py", "reflect.sh", "memory-banks.mjs"):
                source = API / name
                runner = runners[source.suffix]
                if not runner:
                    continue
                env = dict(self.env, **{OPT_IN: bad})
                result = execute([runner, str(self.copied(source))], cwd=self.work, env=env)
                with self.subTest(example=name, value=bad):
                    self.assertEqual(result.returncode, 2, result.stderr)
                    self.assertIn(MESSAGE, result.stderr)
        self.assertEqual(before, self.snapshot())

    def test_unguarded_quickstarts_require_safety_review_on_change(self):
        for name, expected in REVIEWED_QUICKSTART_SHA256.items():
            with self.subTest(example=name):
                actual = hashlib.sha256((API / name).read_bytes()).hexdigest()
                self.assertEqual(actual, expected, "Review bank IDs and deletion behavior before updating this hash")
        # python-sdk.py has separate behavior tests in test_python_sdk_example.py.

    @unittest.skipUnless(shutil.which("gofmt"), "gofmt is not installed")
    def test_go_examples_have_syntactically_valid_entrypoint_guard(self):
        for source in sorted(API.rglob("*.go")):
            if source.relative_to(API).as_posix() in SAFE_EXAMPLES:
                continue
            result = execute([shutil.which("gofmt"), "-e", str(source)], cwd=self.work, env=self.env)
            with self.subTest(example=source.name):
                self.assertEqual(result.returncode, 0, result.stderr)
                content = source.read_text()
                main = content.index("func main()")
                first_snippet = content.find("[docs:", main)
                guard = content.index(OPT_IN, main)
                self.assertTrue(first_snippet == -1 or guard < first_snippet)

    @unittest.skipUnless(shutil.which("go"), "Go is not installed")
    def test_go_entrypoint_guards_reject_before_a_synthetic_write(self):
        guards = []
        for source in sorted(API.rglob("*.go")):
            if source.relative_to(API).as_posix() in SAFE_EXAMPLES:
                continue
            content = source.read_text()
            main = content[content.index("func main()"):]
            match = re.search(r'(?ms)^\tif os\.Getenv\("MEMORANEXUS_DOCS_DISPOSABLE_SERVER"\) != "1" \{.*?^\t\}', main)
            self.assertIsNotNone(match, f"Missing recognizable guard in {source}")
            guards.append((source.name, match.group()))
        self.assertTrue(guards)
        functions = []
        for index, (_, guard) in enumerate(guards):
            functions.append(f'func guard{index}() {{\n{guard}\n'
                             'if err := os.WriteFile("marker", []byte("ok"), 0600); err != nil { panic(err) }\n}\n')
        cases = ''.join(f'case "{index}": guard{index}()\n' for index in range(len(guards)))
        generated = self.temp / "guard-check.go"
        generated.write_text('package main\nimport ("fmt"; "os")\n' + ''.join(functions)
                             + 'func main() { switch os.Args[1] {\n' + cases + '} }\n')
        executable = self.temp / "guard-check"
        env = dict(self.env, GOPROXY="off", GOSUMDB="off", GOTOOLCHAIN="local",
                   GO111MODULE="off", GOCACHE=str(self.temp / "go-cache"))
        build = subprocess.run([shutil.which("go"), "build", "-o", str(executable), str(generated)],
                               cwd=self.work, env=env, text=True, capture_output=True, timeout=180)
        self.assertEqual(build.returncode, 0, build.stderr)
        marker = self.work / "marker"
        for index, (name, _) in enumerate(guards):
            with self.subTest(example=name):
                refused = execute([str(executable), str(index)], cwd=self.work, env=env)
                self.assertEqual(refused.returncode, 2, refused.stderr)
                self.assertIn(MESSAGE, refused.stderr)
                self.assertFalse(marker.exists())
                accepted = execute([str(executable), str(index)], cwd=self.work,
                                   env=dict(env, **{OPT_IN: "1"}))
                self.assertEqual(accepted.returncode, 0, accepted.stderr)
                self.assertTrue(marker.exists())
                marker.unlink()

    def test_bulk_runner_counts_more_than_first_result(self):
        source = ROOT / "memoranexus-docs/examples/run-examples.sh"
        runner = self.copied(source)
        examples = runner.parent / "api"
        examples.mkdir()
        (examples / "a.py").write_text("# only the fake python command reads this path\n")
        (examples / "b.py").write_text("# only the fake python command reads this path\n")
        (self.bin / "curl").write_text("#!/bin/sh\nexit 0\n")
        python = self.bin / "python"
        python.write_text("#!/bin/sh\ncase \"$1\" in */a.py) exit 0;; *) exit 1;; esac\n")
        python.chmod(0o755)
        env = dict(self.env, **{OPT_IN: "1"})
        result = execute(["bash", str(runner), "python"], cwd=self.work, env=env)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("1 passed", result.stdout)
        self.assertIn("1 failed", result.stdout)

    def test_test_runner_creates_separate_failure_logs(self):
        source = ROOT / "scripts/test-doc-examples.sh"
        runner = self.copied(source)
        examples = self.temp / "memoranexus-docs/examples/api"
        examples.mkdir(parents=True)
        (examples / "bad.sh").write_text("#!/bin/sh\necho expected-failure\nexit 1\n")
        (examples / "ok.sh").write_text("#!/bin/sh\nexit 0\n")
        sentinel = self.temp / "doc-example-logs/bad.sh.log"
        sentinel.parent.mkdir()
        sentinel.write_text("old log must remain intact")
        env = dict(self.env, TMPDIR=str(self.temp), **{OPT_IN: "1"})
        paths = []
        for _ in range(2):
            result = execute(["bash", str(runner), "--lang", "cli"], cwd=self.work, env=env)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("Passed: 1", result.stdout)
            self.assertIn("Failed: 1", result.stdout)
            line = next(line for line in result.stdout.splitlines() if line.startswith("Failure logs retained at: "))
            log_dir = Path(line.split(": ", 1)[1])
            self.assertEqual(log_dir.parent, self.temp)
            self.assertEqual((log_dir / "bad.sh.log").read_text().strip(), "expected-failure")
            self.assertFalse((log_dir / "ok.sh.log").exists())
            paths.append(log_dir)
        self.assertNotEqual(*paths)
        self.assertEqual(sentinel.read_text(), "old log must remain intact")


if __name__ == "__main__":
    unittest.main()
