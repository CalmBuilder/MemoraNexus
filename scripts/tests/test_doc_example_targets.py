"""Test documentation examples with synthetic commands and no real service.

These checks do not prove the examples are safe for existing data: explicit
opt-in still allows some scripts to use fixed bank IDs and delete resources.
"""

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
API = ROOT / "memoranexus-docs/examples/api"
TARGET = "http://127.0.0.1:20101"
OPT_IN = "MEMORANEXUS_DOCS_DISPOSABLE_SERVER"

# curl, jq and memoranexus are shell functions: the examples cannot contact a
# server through these commands. Only synthetic credential categories are logged.
HARNESS = r'''curl() {
  local arg url='' auth=none
  for arg in "$@"; do
    case "$arg" in
      http://*|https://*) url="$arg" ;;
      'Authorization: Bearer synthetic-api-key') [ "$auth" = none ] && auth=api || auth=duplicate ;;
      'Authorization: Bearer synthetic-mcp-key') [ "$auth" = none ] && auth=mcp || auth=duplicate ;;
      'Authorization:'*) auth=unexpected ;;
    esac
  done
  printf '%s|%s\n' "$url" "$auth" >> "$AUDIT_CURL_LOG"
  printf '%s\n' '{}'
}
jq() { cat >/dev/null; printf '%s\n' 'synthetic-id'; }
memoranexus() { printf '%s\n' "$*" >> "$AUDIT_CLI_LOG"; printf '%s\n' '{}'; }
export -f curl jq memoranexus
exec bash "$1"
'''


def execute(args, *, cwd, env):
    return subprocess.run(args, cwd=cwd, env=env, text=True, capture_output=True, timeout=30)


class DocumentationExampleTargetTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="memoranexus-example-targets-")
        self.addCleanup(temp.cleanup)
        self.temp = Path(temp.name)
        self.curl_log = self.temp / "curl.log"
        self.cli_log = self.temp / "cli.log"
        # Minimal environment prevents inherited credentials, profiles and hooks
        # from affecting this check. Do not change the caller's HOME on disk.
        self.env = {
            "PATH": os.environ.get("PATH", ""),
            "TMPDIR": str(self.temp),
            "MEMORANEXUS_API_URL": TARGET,
            "AUDIT_CURL_LOG": str(self.curl_log),
            "AUDIT_CLI_LOG": str(self.cli_log),
        }

    def shell(self, script, *, enabled=True, auth="both"):
        env = dict(self.env)
        if enabled:
            env[OPT_IN] = "1"
        if auth in ("both", "fallback"):
            env["MEMORANEXUS_API_KEY"] = "synthetic-api-key"
        if auth == "both":
            env["MEMORANEXUS_MCP_TOKEN"] = "synthetic-mcp-key"
        return execute(["bash", "-c", HARNESS, "example-test", str(script)], cwd=self.temp, env=env)

    def calls(self):
        return [line.rsplit("|", 1) for line in self.curl_log.read_text().splitlines()]

    @unittest.skipUnless(shutil.which("bash"), "bash is not installed")
    def test_configuration_uses_selected_url_and_separate_credentials(self):
        refused = self.shell(API / "configuration.sh", enabled=False)
        self.assertEqual(refused.returncode, 2, refused.stderr)
        self.assertFalse(self.curl_log.exists())
        for mode in ("both", "fallback", "none"):
            with self.subTest(mode=mode):
                self.curl_log.unlink(missing_ok=True)
                result = self.shell(API / "configuration.sh", auth=mode)
                self.assertEqual(result.returncode, 0, result.stderr)
                calls = self.calls()
                self.assertEqual(len(calls), 12)
                self.assertEqual(sum("/mcp/" in url for url, _ in calls), 1)
                for url, auth in calls:
                    self.assertTrue(url.startswith(TARGET + "/"), url)
                    expected = "none" if mode == "none" else "mcp" if mode == "both" and "/mcp/" in url else "api"
                    self.assertEqual(auth, expected, (mode, url))

    @unittest.skipUnless(shutil.which("bash"), "bash is not installed")
    def test_configuration_documentation_fragments_use_their_own_api_auth(self):
        source = (API / "configuration.sh").read_text()
        sections = ("plain-retrieval-bank", "mcp-tools-per-bank", "mcp-server-instructions-per-bank", "bank-config-examples")
        for section in sections:
            with self.subTest(section=section):
                start = "# [docs:" + section + "]"
                end = "# [/docs:" + section + "]"
                self.assertEqual(source.count(start), 1)
                self.assertEqual(source.count(end), 1)
                snippet = source.split(start, 1)[1].split(end, 1)[0]
                copied = self.temp / "snippet.sh"
                copied.write_text("#!/bin/bash\nset -e\n" + snippet)
                self.curl_log.unlink(missing_ok=True)
                result = self.shell(copied)
                self.assertEqual(result.returncode, 0, result.stderr)
                calls = self.calls()
                self.assertTrue(calls)
                self.assertTrue(all(url.startswith(TARGET + "/") and auth == "api" for url, auth in calls), calls)

    @unittest.skipUnless(shutil.which("node"), "Node.js is not installed")
    def test_node_clients_and_cleanup_share_the_target_and_credentials(self):
        stage = self.temp / "node"
        sdk = stage / "node_modules/memoranexus-sdk"
        sdk.mkdir(parents=True)
        (sdk / "package.json").write_text('{"name":"memoranexus-sdk","type":"module","exports":"./index.mjs"}')
        (sdk / "index.mjs").write_text('''import {appendFileSync} from 'node:fs';
const log=(x)=>appendFileSync(process.env.AUDIT_NODE_LOG,JSON.stringify(x)+'\\n');
export class MemoraNexusClient {
 constructor(opts){log({kind:'client',url:opts.baseUrl,authenticated:opts.apiKey === 'synthetic-api-key'});}
 async retain(bank){log({kind:'operation',bank});return {}} async retainBatch(bank){log({kind:'operation',bank});return {}}
 async recall(bank){log({kind:'operation',bank});return {results:[]}} async reflect(bank){log({kind:'operation',bank});return {text:'fake'}}
 async getVersion(){return {api_version:'fake',features:{mcp:true}}} async createBank(bank){log({kind:'operation',bank});return {}}
 async listMemories(bank){log({kind:'operation',bank});return {}} async getDocument(bank){log({kind:'operation',bank});return {id:'fake'}}
 async listDocuments(bank){log({kind:'operation',bank});return {}} async updateDocument(bank){log({kind:'operation',bank});return {}}
 async deleteDocument(bank){log({kind:'operation',bank});return {}}
}
''')
        intercept = stage / "intercept.mjs"
        intercept.write_text('''import {appendFileSync} from 'node:fs';
import http from 'node:http'; import https from 'node:https';
for (const m of [http,https]) { m.request=()=>{throw Error('Unexpected network')}; m.get=m.request; }
globalThis.fetch=async(url,opts={})=>{
 appendFileSync(process.env.AUDIT_NODE_LOG,JSON.stringify({kind:'fetch',url:String(url),method:opts.method,authenticated:opts.headers?.Authorization === 'Bearer synthetic-api-key'})+'\\n');
 return {ok:true,status:200,json:async()=>({})};
};
''')
        shutil.copyfile(API / "nodejs-sdk.mjs", stage / "nodejs-sdk.mjs")
        log = stage / "node.log"
        env = dict(self.env, AUDIT_NODE_LOG=str(log), MEMORANEXUS_API_KEY="synthetic-api-key")
        command = [shutil.which("node"), "--import", str(intercept), "nodejs-sdk.mjs"]
        refused = execute(command, cwd=stage, env=env)
        self.assertEqual(refused.returncode, 2, refused.stderr)
        self.assertFalse(log.exists())
        result = execute(command, cwd=stage, env=dict(env, **{OPT_IN: "1"}))
        self.assertEqual(result.returncode, 0, result.stderr)
        calls = [json.loads(line) for line in log.read_text().splitlines()]
        clients = [call for call in calls if call["kind"] == "client"]
        fetches = [call for call in calls if call["kind"] == "fetch"]
        operations = [call for call in calls if call["kind"] == "operation"]
        self.assertEqual(len(clients), 2)
        self.assertEqual(len(fetches), 1)
        for client in clients:
            self.assertEqual(client["url"], TARGET)
            self.assertTrue(client["authenticated"])
        self.assertTrue(operations)
        banks = {operation["bank"] for operation in operations}
        self.assertEqual(len(banks), 1)
        bank = banks.pop()
        self.assertEqual(fetches[0]["url"], TARGET + "/v1/default/banks/" + bank)
        self.assertEqual(fetches[0]["method"], "DELETE")
        self.assertTrue(fetches[0]["authenticated"])

    @unittest.skipUnless(shutil.which("bash"), "bash is not installed")
    def test_cli_does_not_call_external_webhook_examples(self):
        source = (API / "cli-reference.sh").read_text()
        self.assertIn("# [docs:cli-webhooks]", source)
        self.assertIn("# [/docs:cli-webhooks]", source)
        # Execute the full script with fake CLI/curl/jq. Its work directory is
        # created beneath our own temporary directory and cleaned by the script.
        result = self.shell(API / "cli-reference.sh")
        self.assertEqual(result.returncode, 0, result.stderr)
        calls = self.cli_log.read_text().splitlines()
        self.assertGreater(len(calls), 10)
        self.assertFalse(any(re.match(r"webhook\s", call) for call in calls), calls)
        self.assertFalse(any(re.match(r"(?:configure|profile)\s", call) for call in calls), calls)
        self.assertEqual(len(self.calls()), 1)
        self.assertTrue(self.calls()[0][0].startswith(TARGET + "/"))
        self.assertEqual(self.calls()[0][1], "api")


if __name__ == "__main__":
    unittest.main()
