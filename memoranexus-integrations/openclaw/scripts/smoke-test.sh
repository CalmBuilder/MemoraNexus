#!/usr/bin/env bash
#
# End-to-end smoke test for the MemoraNexus OpenClaw plugin.
#
# What it verifies:
#   1. The plugin tarball installs cleanly via `openclaw plugins install`
#      WITHOUT --dangerously-force-unsafe-install (install scanner reports
#      zero findings).
#   2. Workspace deps (@memoranexus/all, memoranexus-sdk) resolve
#      from the npm registry into the extracted extension's node_modules.
#   3. The non-interactive `memoranexus-openclaw-setup` wizard writes a valid
#      openclaw.json plugin config for each of the three modes.
#   4. `openclaw config validate` + `openclaw plugins doctor` pass after each
#      setup run.
#   5. The wizard rejects invalid flag combinations with a non-zero exit code.
#
# What it does NOT do:
#   - Start an openclaw gateway or run agent turns. Those are covered by the
#     existing integration tests (`npm run test:integration`) which exercise
#     the plugin's hook handlers directly against a real MemoraNexus API via a
#     mock MoltbotPluginAPI. This script targets the install / config path
#     that integration tests can't cover (because they bypass the CLI).
#
# Safety:
#   - Saves the existing config and plugin in private, adjacent backup directories
#     before installation and restores them on exit (success or failure).
#   - Leaves pre-existing backup files and user-supplied tarballs untouched.
#   - Intended for CI and local dev. In CI the backup/restore is effectively
#     a no-op because there's no prior state.
#
# Usage:
#   ./scripts/smoke-test.sh                # packs a fresh tarball
#   ./scripts/smoke-test.sh <tarball-path> # uses an existing tarball
#
# Requirements: openclaw CLI on PATH, node, npm.
#

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PLUGIN_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
OPENCLAW_HOME="${OPENCLAW_HOME:-$HOME/.openclaw}"
CONFIG_PATH="$OPENCLAW_HOME/openclaw.json"
EXT_DIR="$OPENCLAW_HOME/extensions/memoranexus-openclaw"
MEMORANEXUS_API_URL="${MEMORANEXUS_API_URL:-http://127.0.0.1:7777}"
CONFIG_BACKUP=""
CONFIG_BACKUP_DIR=""
CONFIG_WAS_ABSENT=0
EXT_BACKUP=""
EXT_BACKUP_DIR=""
TEST_INSTALL_STARTED=0
TARBALL=""
PACK_DIR=""
INSTALL_LOG=""

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

log() { printf "${GREEN}[smoke-test]${NC} %s\n" "$*"; }
warn() { printf "${YELLOW}[smoke-test]${NC} %s\n" "$*" >&2; }
fail() { printf "${RED}[smoke-test FAIL]${NC} %s\n" "$*" >&2; exit 1; }

require() {
  command -v "$1" >/dev/null 2>&1 || fail "required command not found: $1"
}

cleanup() {
  local rc=$?
  local restore_failed=0
  trap - EXIT
  log "cleaning up"
  # A failure while preparing backups must never uninstall the original plugin.
  if [[ "$TEST_INSTALL_STARTED" == 1 ]]; then
    openclaw plugins uninstall --force memoranexus-openclaw >/dev/null 2>&1 || true
    if ! rm -rf -- "$EXT_DIR"; then
      warn "could not remove the smoke-test plugin at $EXT_DIR"
      restore_failed=1
    fi
  fi

  # Backup paths are checked directly: a failed command may have moved an
  # original even if the next state assignment never ran.
  if [[ -n "$EXT_BACKUP" && ( -e "$EXT_BACKUP" || -L "$EXT_BACKUP" ) ]]; then
    if [[ -e "$EXT_DIR" || -L "$EXT_DIR" ]] || ! mv -- "$EXT_BACKUP" "$EXT_DIR"; then
      warn "could not restore $EXT_DIR; original preserved at $EXT_BACKUP"
      restore_failed=1
    else
      log "restored $EXT_DIR from backup"
    fi
  fi
  if [[ -n "$CONFIG_BACKUP" && ( -e "$CONFIG_BACKUP" || -L "$CONFIG_BACKUP" ) ]]; then
    if [[ -d "$CONFIG_PATH" && ! -L "$CONFIG_PATH" ]] || ! mv -f -- "$CONFIG_BACKUP" "$CONFIG_PATH"; then
      warn "could not restore $CONFIG_PATH; original preserved at $CONFIG_BACKUP"
      restore_failed=1
    else
      log "restored $CONFIG_PATH from backup"
    fi
  elif [[ "$TEST_INSTALL_STARTED" == 1 && "$CONFIG_WAS_ABSENT" == 1 ]]; then
    if [[ -d "$CONFIG_PATH" && ! -L "$CONFIG_PATH" ]] || ! rm -f -- "$CONFIG_PATH"; then
      warn "could not remove the smoke-test config at $CONFIG_PATH"
      restore_failed=1
    fi
  fi

  # Never delete a private backup directory if restoration did not succeed.
  if [[ -n "$CONFIG_BACKUP_DIR" && -d "$CONFIG_BACKUP_DIR" && ! -e "$CONFIG_BACKUP" && ! -L "$CONFIG_BACKUP" ]]; then
    rm -rf -- "$CONFIG_BACKUP_DIR" || restore_failed=1
  fi
  if [[ -n "$EXT_BACKUP_DIR" && -d "$EXT_BACKUP_DIR" && ! -e "$EXT_BACKUP" && ! -L "$EXT_BACKUP" ]]; then
    rm -rf -- "$EXT_BACKUP_DIR" || restore_failed=1
  fi

  # Only remove the private temporary directory created by this script.
  if [[ -n "$PACK_DIR" && -d "$PACK_DIR" ]]; then
    rm -rf -- "$PACK_DIR" || restore_failed=1
  fi
  if [[ -n "$INSTALL_LOG" && -f "$INSTALL_LOG" ]]; then
    rm -f -- "$INSTALL_LOG" || restore_failed=1
  fi
  [[ "$restore_failed" == 0 ]] || rc=1
  exit "$rc"
}

# Decide whether a `plugins doctor` run is acceptable.
#   assert_doctor_clean <output> <exit-code> <label>
#
# Diagnostics are the "- <plugin>: <message>" lines under "Diagnostics:".
#
# ANY diagnostic naming this plugin is a failure, whatever its wording. This
# used to match a word list ('fail', 'error', 'not loaded') and that let real
# breakage through: openclaw 2026.9.x blocks a non-bundled plugin's typed hooks
# with
#   - memoranexus-openclaw: typed hook "before_prompt_build" blocked because
#     non-bundled plugins must set ...hooks.allowConversationAccess=true
# which contains none of those words. In that state the plugin still logs
# "agent hooks registered" and doctor still lists it as loaded, so nothing else
# in this script distinguishes it — a build that never recalls or retains would
# have passed as green. Fail closed instead: if a future openclaw release
# starts emitting a genuinely benign memoranexus diagnostic, allowlist that exact
# message here, with a comment saying why it is benign.
assert_doctor_clean() {
  local out="$1" rc="$2" label="$3"
  local diags memoranexus_diags other_diags
  diags="$(printf '%s\n' "$out" | grep -E '^- ' || true)"

  memoranexus_diags="$(printf '%s\n' "$diags" | grep -i 'memoranexus' || true)"
  if [[ -n "$memoranexus_diags" ]]; then
    printf '%s\n' "$out" >&2
    fail "plugins doctor reported memoranexus diagnostics after: $label"
  fi

  # Diagnostics for UNRELATED bundled plugins (e.g. ollama double-registration
  # in clean CI envs) are tolerated while doctor still exits 0. A non-zero exit
  # is only acceptable for the one diagnostic we expect: since openclaw
  # 2026.8.1 the memory "kind" is an exclusive slot, so installing this plugin
  # deselects the bundled `memory-core` and doctor reports that — exiting
  # non-zero even though `plugins.slots.memory = memoranexus-openclaw` is exactly
  # the state we want.
  if [[ $rc -ne 0 ]]; then
    other_diags="$(printf '%s\n' "$diags" \
      | grep -vE '^- memory-core: memory plugin not selected for the memory slot' || true)"
    if [[ -n "$other_diags" ]]; then
      printf '%s\n' "$out" >&2
      fail "openclaw plugins doctor exited non-zero after: $label"
    fi
    warn "  doctor exit $rc is the expected memory-slot deselection notice"
  fi
}

run_setup_mode() {
  local label="$1"
  shift
  log "running setup → $label"
  if ! node "$EXT_DIR/dist/setup.js" --config-path "$CONFIG_PATH" "$@" >/dev/null; then
    fail "memoranexus-openclaw-setup --mode failed for: $label"
  fi
  if ! openclaw config validate >/dev/null 2>&1; then
    openclaw config validate >&2 || true
    fail "openclaw config validate failed after: $label"
  fi
  local doctor_out doctor_rc=0
  doctor_out="$(openclaw plugins doctor 2>&1)" || doctor_rc=$?
  assert_doctor_clean "$doctor_out" "$doctor_rc" "$label"
  log "  ✓ $label → config valid + doctor clean"
}

get_config_value() {
  openclaw config get "$1" 2>/dev/null | tail -1
}

# Read a value directly from the raw openclaw.json. `openclaw config get`
# redacts sensitive fields (renders them as "__OPENCLAW_REDACTED__"), so we
# can't use it to assert the actual token/key value stored inline. This
# helper bypasses the redaction for smoke-test assertions.
get_raw_config_value() {
  python3 -c "
import json, sys
path = sys.argv[1]
dotted = sys.argv[2]
with open(path) as f:
    node = json.load(f)
for part in dotted.split('.'):
    if isinstance(node, dict) and part in node:
        node = node[part]
    else:
        sys.exit(0)
if isinstance(node, (dict, list)):
    print(json.dumps(node))
else:
    print(node)
" "$CONFIG_PATH" "$1"
}

main() {
  require openclaw
  require node
  require npm

  trap cleanup EXIT

  # Prepare a private working config without modifying an original symlink or
  # hard-linked file. Adjacent backup directories keep each move on the same
  # filesystem and never overwrite an older user backup.
  if [[ -e "$CONFIG_PATH" || -L "$CONFIG_PATH" ]]; then
    [[ -f "$CONFIG_PATH" ]] || fail "config is not a readable regular file: $CONFIG_PATH"
    CONFIG_BACKUP_DIR="$(mktemp -d "${CONFIG_PATH}.smoke-test-backup.XXXXXX")"
    CONFIG_BACKUP="$CONFIG_BACKUP_DIR/original"
    cp -pL -- "$CONFIG_PATH" "$CONFIG_BACKUP_DIR/working"
    mv -- "$CONFIG_PATH" "$CONFIG_BACKUP"
    mv -- "$CONFIG_BACKUP_DIR/working" "$CONFIG_PATH"
    log "backed up $CONFIG_PATH → $CONFIG_BACKUP"
  else
    CONFIG_WAS_ABSENT=1
  fi
  if [[ -e "$EXT_DIR" || -L "$EXT_DIR" ]]; then
    EXT_BACKUP_DIR="$(mktemp -d "${EXT_DIR}.smoke-test-backup.XXXXXX")"
    EXT_BACKUP="$EXT_BACKUP_DIR/original"
    mv -- "$EXT_DIR" "$EXT_BACKUP"
    log "backed up $EXT_DIR → $EXT_BACKUP"
  fi

  # Start from a clean slate after backups are in place.
  TEST_INSTALL_STARTED=1
  log "clearing any pre-existing memoranexus-openclaw install"
  openclaw plugins uninstall --force memoranexus-openclaw >/dev/null 2>&1 || true
  rm -rf "$EXT_DIR"

  # Pack the tarball unless one was provided.
  if [[ $# -gt 0 && -n "$1" ]]; then
    TARBALL="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
    log "using provided tarball: $TARBALL"
  else
    log "packing plugin tarball…"
    PACK_DIR="$(mktemp -d "${TMPDIR:-/tmp}/memoranexus-openclaw-smoke.XXXXXX")"
    # Both the clean/build scripts and npm's prepack can modify files. Run all
    # of them in a private copy, preserving the relative workspace layout.
    local stage_root="$PACK_DIR/workspace"
    local stage_plugin="$stage_root/memoranexus-integrations/openclaw"
    local repo_dir
    repo_dir="$(cd "$PLUGIN_DIR/../.." && pwd)"
    mkdir -p "$stage_root/memoranexus-integrations" "$stage_root/memoranexus-clients"
    node - "$PLUGIN_DIR" "$stage_plugin" <<'NODE'
const fs = require("node:fs");
const path = require("node:path");
const [source, destination] = process.argv.slice(2);
const excluded = new Set(["node_modules", ".git", ".npmrc", "package.json.pack-backup", "temp.txt"]);
fs.cpSync(source, destination, {
  recursive: true,
  filter: (entry) => {
    const relative = path.relative(source, entry);
    if (!relative) return true;
    const top = relative.split(path.sep)[0];
    return !excluded.has(top) && top !== ".env" && !top.startsWith(".env.") && !top.endsWith(".tgz");
  },
});
NODE
    # Reuse installed dependencies without copying or installing them. The
    # workspace links keep the manifest's local file: paths resolvable.
    [[ ! -d "$PLUGIN_DIR/node_modules" ]] || ln -s "$PLUGIN_DIR/node_modules" "$stage_plugin/node_modules"
    [[ ! -d "$repo_dir/node_modules" ]] || ln -s "$repo_dir/node_modules" "$stage_root/node_modules"
    [[ ! -e "$repo_dir/memoranexus-all-npm" ]] || ln -s "$repo_dir/memoranexus-all-npm" "$stage_root/memoranexus-all-npm"
    [[ ! -e "$repo_dir/memoranexus-clients/typescript" ]] || ln -s "$repo_dir/memoranexus-clients/typescript" "$stage_root/memoranexus-clients/typescript"
    (
      cd "$stage_plugin"
      npm run clean --silent
      npm run build --silent
      npm pack --silent --pack-destination "$PACK_DIR" >/dev/null
    )
    TARBALL="$(ls "$PACK_DIR"/memoranexus-openclaw-*.tgz | head -1)"
    log "packed: $TARBALL"
  fi

  # -------------------------------------------------------------------------
  # Phase 1 — tarball install (no --dangerously-force-unsafe-install)
  # -------------------------------------------------------------------------
  log "installing plugin from tarball (no --dangerously-force-unsafe-install)…"
  INSTALL_LOG="$(mktemp)"
  if ! openclaw plugins install --force --accept-capabilities "$TARBALL" >"$INSTALL_LOG" 2>&1; then
    cat "$INSTALL_LOG" >&2
    fail "openclaw plugins install failed"
  fi
  if grep -qi "dangerous code patterns detected" "$INSTALL_LOG"; then
    cat "$INSTALL_LOG" >&2
    fail "install scanner reported dangerous code patterns"
  fi
  if ! grep -q "Installed plugin: memoranexus-openclaw" "$INSTALL_LOG"; then
    cat "$INSTALL_LOG" >&2
    fail "plugin install did not report success"
  fi
  rm -f "$INSTALL_LOG"
  INSTALL_LOG=""
  log "✓ scanner-clean install succeeded"

  # Confirm deps resolved from npm.
  if [[ ! -d "$EXT_DIR/node_modules/@memoranexus/all" ]]; then
    fail "expected @memoranexus/all in installed extension"
  fi
  if [[ ! -d "$EXT_DIR/node_modules/memoranexus-sdk" ]]; then
    fail "expected memoranexus-sdk in installed extension"
  fi
  log "✓ workspace deps resolved from registry"

  [[ -f "$EXT_DIR/dist/setup.js" ]] || fail "setup.js missing in installed extension"

  # -------------------------------------------------------------------------
  # Phase 2 — non-interactive setup for each mode
  # -------------------------------------------------------------------------
  run_setup_mode "cloud (default URL, SecretRef)" \
    --mode cloud --token-env MEMORANEXUS_CLOUD_TOKEN
  [[ "$(get_config_value plugins.entries.memoranexus-openclaw.config.memoranexusApiUrl)" == "http://localhost:8888" ]] \
    || fail "cloud mode: memoranexusApiUrl not set to the default URL"

  run_setup_mode "cloud (inline --token)" \
    --mode cloud --token example-api-key-smoke_test_inline_value
  # Read the raw file — `openclaw config get` redacts sensitive fields.
  [[ "$(get_raw_config_value plugins.entries.memoranexus-openclaw.config.memoranexusApiToken)" == "example-api-key-smoke_test_inline_value" ]] \
    || fail "cloud mode: --token did not roundtrip as inline string"

  run_setup_mode "external API (no auth)" \
    --mode api --api-url "$MEMORANEXUS_API_URL" --no-token
  [[ "$(get_config_value plugins.entries.memoranexus-openclaw.config.memoranexusApiUrl)" == "$MEMORANEXUS_API_URL" ]] \
    || fail "api mode: memoranexusApiUrl did not roundtrip"

  run_setup_mode "external API (inline --token)" \
    --mode api --api-url "$MEMORANEXUS_API_URL" --token api_smoke_test_inline
  [[ "$(get_raw_config_value plugins.entries.memoranexus-openclaw.config.memoranexusApiToken)" == "api_smoke_test_inline" ]] \
    || fail "api mode: --token did not roundtrip as inline string"

  run_setup_mode "embedded (openai --api-key-env + model override)" \
    --mode embedded --provider openai --api-key-env OPENAI_API_KEY --model gpt-4o-mini
  [[ "$(get_config_value plugins.entries.memoranexus-openclaw.config.llmProvider)" == "openai" ]] \
    || fail "embedded mode: llmProvider not set to openai"
  [[ "$(get_config_value plugins.entries.memoranexus-openclaw.config.llmModel)" == "gpt-4o-mini" ]] \
    || fail "embedded mode: llmModel not set to gpt-4o-mini"

  run_setup_mode "embedded (openai --api-key inline)" \
    --mode embedded --provider openai --api-key sk-smoke-test-inline
  [[ "$(get_raw_config_value plugins.entries.memoranexus-openclaw.config.llmApiKey)" == "sk-smoke-test-inline" ]] \
    || fail "embedded mode: --api-key did not roundtrip as inline string"

  run_setup_mode "embedded (claude-code, no key)" \
    --mode embedded --provider claude-code

  # -------------------------------------------------------------------------
  # Phase 3 — negative tests: bad CLI args must fail fast
  # -------------------------------------------------------------------------
  log "verifying setup wizard rejects bad args…"
  if node "$EXT_DIR/dist/setup.js" --config-path "$CONFIG_PATH" --mode cloud 2>/dev/null; then
    fail "cloud mode without --token or --token-env should have failed"
  fi
  if node "$EXT_DIR/dist/setup.js" --config-path "$CONFIG_PATH" --mode cloud --token example-api-key-x --token-env T 2>/dev/null; then
    fail "cloud mode with both --token and --token-env should have failed"
  fi
  if node "$EXT_DIR/dist/setup.js" --config-path "$CONFIG_PATH" --mode api --api-url "$MEMORANEXUS_API_URL" --token-env TOK --no-token 2>/dev/null; then
    fail "--token-env + --no-token together should have failed"
  fi
  if node "$EXT_DIR/dist/setup.js" --config-path "$CONFIG_PATH" --mode embedded --provider openai 2>/dev/null; then
    fail "openai without --api-key or --api-key-env should have failed"
  fi
  if node "$EXT_DIR/dist/setup.js" --config-path "$CONFIG_PATH" --mode embedded --provider openai --api-key sk-x --api-key-env OPENAI_API_KEY 2>/dev/null; then
    fail "embedded with both --api-key and --api-key-env should have failed"
  fi
  log "✓ bad args rejected"

  log "🎉 all smoke tests passed"
}

main "$@"
