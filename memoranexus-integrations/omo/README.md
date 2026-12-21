# MemoraNexus × OMO (oh-my-openagent)

The repository contains hook scripts intended for [oh-my-openagent](https://github.com/code-yeongyu/oh-my-openagent). Installation, host event compatibility and the complete workflow with a real OMO client have not been verified by this project. Use a MemoraNexus server you operate; no managed cloud or public registry is configured.

> **Native `omo` CLI (oh-my-openagent 5.x)?** This integration targets the OpenCode-plugin edition
> (hooks in `~/.omo/hooks`, MCP env in `~/.config/opencode`). The native `omo` CLI does not read those
> files: use `npx @memoranexus/coding-agents install omo` instead.

## Setup

Inspect `hooks/hooks.json`, the scripts and the hook mechanism of the OMO version you actually use before making changes. The manifest expects `PLUGIN_ROOT` to contain `scripts/`, but this project has not verified that the host supplies it. The old copy commands could create a nested `scripts/scripts/` directory; they were removed rather than presented as a working installer. Back up existing host and user configuration first.

The following fragment is an example for deliberate merging into `~/.memoranexus/omo.json`, not an install command. Pick a unique authorized test bank. When environment variables do not override these fields, automatic recall and retention are disabled, and the empty mission avoids the hook's bank-mission update:

```json
{
  "memoranexusApiUrl": "http://127.0.0.1:8888",
  "bankId": "omo-example-bank",
  "bankMission": "",
  "autoRecall": false,
  "autoRetain": false
}
```

Start and verify your own API separately. Supply a token securely only when your server requires it. Before enabling either automatic behavior, verify host invocation, event payloads, network access and server-side authorization with synthetic data. Starting an OMO session does not prove integration.

## How It Works

The manifest describes `SessionStart`, `UserPromptSubmit`, `Stop`, `SubagentStop` and `SessionEnd` hooks. Eligible prompts can trigger recall; prompts shorter than five characters are skipped. Retain attempts use the provided transcript and default to every ten counted Stop/SubagentStop calls; SessionEnd attempts a final retain only when enabled and a transcript path is provided. Writes are asynchronous and can fail after acceptance. Host compatibility remains unverified.

## Configuration

Built-in defaults, plugin `settings.json`, `~/.memoranexus/omo.json` and recognized environment variables are merged in that order. Bundled settings include `autoRecall=true`, `autoRetain=true`, `retainEveryNTurns=10`, `bankId=omo` and `dynamicBankId=false`. A nonempty `bankMission` may PATCH a bank's configuration; its local cache is keyed by bank ID and not server URL. An empty mission prevents that particular update. The initial `app.sh` LLM provider is `none`, so Retain uses chunks mode and a retain mission does not trigger model-based fact extraction.

## Dynamic Bank IDs

Dynamic names are disabled by default. When enabled, names can derive from the agent and project basename; different directories with the same basename may collide, and Git worktrees may resolve to a common repository name. A bank name is not authentication or authorization. Explicit `directoryBankMap` entries match normalized directories exactly.

## Multi-Bank Recall

`recallAdditionalBanks` can query additional banks after primary recall succeeds. Confirm authorization for each bank; the source does not guarantee that every bank responds or that combined results are deduplicated.

## Privacy and Testing

Recall writes the last injected context to `PLUGIN_DATA/state/last_recall.json`, or `~/.memoranexus/omo/state/last_recall.json` when `PLUGIN_DATA` is absent. It may contain sensitive text. Transcript filtering strips known injected-memory tags but is not general secret redaction. Review what your deployment sends, retains and logs, protect the state directory, and use synthetic data until permissions have been verified.

Unit tests under `tests/` use mocked HTTP in relevant hook cases; they do not establish a real OMO client integration. Review and isolate test configuration before running them. The repository's `demo.py` contacts an API and sets `omo-demo` plus a nonempty mission in its sample settings. User configuration and environment variables take precedence and can select another server or bank, regardless of the printed default. It can modify an existing bank, create persistent data and incur model-provider charges. Do not run it against a real server without inspecting the effective target and its contents.

See the [OMO integration notes](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-docs/docs-integrations/omo.md) for configuration details and verification boundaries.
