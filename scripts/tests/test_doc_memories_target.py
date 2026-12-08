"""Run the guarded memory CLI example with synthetic commands only.

The test checks target/auth propagation, not real service behavior. The example
still uses a fixed bank and must run only against a disposable environment.
"""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
EXAMPLE = ROOT / "memoranexus-docs/examples/api/memories.sh"

# Shell functions replace every CLI, curl and sleep call. Only credential
# categories are logged, and no profile, database or network is contacted.
HARNESS = r'''curl() {
  local arg url='' auth=none method=GET prev='' fail_on_http=0
  for arg in "$@"; do
    if [[ "$prev" == -X ]]; then method="$arg"; fi
    case "$arg" in
      http://*|https://*) url="$arg" ;;
      -fsS) fail_on_http=1 ;;
      'Authorization: Bearer synthetic-api-key') [[ "$auth" == none ]] && auth=api || auth=duplicate ;;
      'Authorization:'*) auth=unexpected ;;
    esac
    prev="$arg"
  done
  printf 'curl|%s|%s|%s\n' "$url" "$auth" "$method" >> "$AUDIT_LOG"
  if [[ "$fail_on_http" != 1 ]]; then printf '%s\n' 'fake curl requires -f' >&2; return 93; fi
  if [[ "${MN_FAIL_CURL:-}" == 1 && "$url" == *'/memories/list?state=invalidated' ]]; then return 22; fi
  printf '%s\n' '{}'
}
memoranexus() {
  local auth=none
  [[ "${MEMORANEXUS_API_KEY:-}" == synthetic-api-key ]] && auth=api
  [[ -n "${MEMORANEXUS_API_KEY:-}" && "$auth" == none ]] && auth=unexpected
  printf 'cli|%s|%s|%s\n' "${MEMORANEXUS_API_URL:-}" "$auth" "$*" >> "$AUDIT_LOG"
  if [[ "$*" == *'-o json'* ]]; then
    if [[ "${MN_FAIL_CLI_SCAN:-}" == 1 ]]; then printf '%s\n' '{}'; return 23; fi
    printf '%s\n' '{"items":[{"id":"synthetic-fact","fact_type":"world"},{"id":"synthetic-observation","fact_type":"observation"}]}'
  else
    printf '%s\n' '{}'
  fi
}
sleep() { :; }
export -f curl memoranexus sleep
exec bash "$1"
'''


class MemoryExampleTargetTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="memoranexus-memory-example-")
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.log = self.folder / "audit.log"

    def invoke(self, *, enabled=True, url=None, key=None, failure=None):
        self.log.unlink(missing_ok=True)
        # Explicitly exclude inherited credentials and runtime config.
        env = {"PATH": os.defpath, "AUDIT_LOG": str(self.log), "MEMORANEXUS_PROFILE": "synthetic-decoy-profile"}
        if enabled:
            env["MEMORANEXUS_DOCS_DISPOSABLE_SERVER"] = "1"
        if url is not None:
            env["MEMORANEXUS_API_URL"] = url
        if key is not None:
            env["MEMORANEXUS_API_KEY"] = key
        if failure:
            env[failure] = "1"
        proc = subprocess.run(["bash", "-c", HARNESS, "offline-test", str(EXAMPLE)], cwd=self.folder,
                              env=env, text=True, capture_output=True, timeout=20, check=False)
        calls = self.log.read_text().splitlines() if self.log.exists() else []
        return proc, calls

    def test_guard_prevents_calls(self):
        proc, calls = self.invoke(enabled=False)
        self.assertEqual(proc.returncode, 2, proc.stderr)
        self.assertEqual(calls, [])

    def test_cli_and_curl_share_explicit_target_and_auth(self):
        cases = (
            (None, None, "http://localhost:8888", "none"),
            ("http://127.0.0.1:20101/base/", "synthetic-api-key", "http://127.0.0.1:20101/base", "api"),
            ("http://127.0.0.1:20101/base", "", "http://127.0.0.1:20101/base", "none"),
        )
        for url, key, target, auth in cases:
            with self.subTest(url=url, auth=auth):
                proc, lines = self.invoke(url=url, key=key)
                self.assertEqual(proc.returncode, 0, proc.stderr)
                calls = [line.split("|", 3) for line in lines]
                cli = [call for call in calls if call[0] == "cli"]
                curl = [call for call in calls if call[0] == "curl"]
                self.assertEqual((len(cli), len(curl)), (6, 8))
                self.assertTrue(all(c[1] == target and c[2] == auth for c in cli), cli)
                self.assertTrue(all(c[1].startswith(target + "/") and c[2] == auth for c in curl), curl)
                deletes = [c for c in curl if c[3] == "DELETE"]
                self.assertEqual([c[1] for c in deletes], [target + "/v1/default/banks/memories-demo-bank"])
                self.assertTrue(all("synthetic-api-key" not in line for line in lines))

    def test_http_failure_stops_before_cleanup(self):
        proc, calls = self.invoke(url="http://127.0.0.1:20101", key="synthetic-api-key", failure="MN_FAIL_CURL")
        self.assertNotEqual(proc.returncode, 0)
        self.assertFalse(any(line.endswith("|DELETE") for line in calls))

    def test_cli_pipeline_failure_stops_before_cleanup(self):
        proc, calls = self.invoke(url="http://127.0.0.1:20101", key="synthetic-api-key", failure="MN_FAIL_CLI_SCAN")
        self.assertNotEqual(proc.returncode, 0)
        self.assertFalse(any(line.endswith("|DELETE") for line in calls))


if __name__ == "__main__":
    unittest.main()
