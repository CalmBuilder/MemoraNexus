---
sidebar_position: 35
title: "OMO and MemoraNexus | Integration Notes"
description: "Understand the OMO hook source, data flow and verification needed for a self-hosted MemoraNexus deployment."
---

# OMO (oh-my-openagent)

[oh-my-openagent](https://github.com/code-yeongyu/oh-my-openagent) (OMO) is a separate project. This repository contains hook scripts intended to connect it to a self-operated MemoraNexus API, but their installation, host event compatibility and end-to-end operation with a real OMO client have not been verified here. No MemoraNexus managed cloud service is configured. The [historical changelog](/changelog/integrations/omo) does not establish current compatibility.

> **Native `omo` CLI (oh-my-openagent 5.x)?** This integration targets the OpenCode-plugin edition
> (hooks in `~/.omo/hooks`, MCP env in `~/.config/opencode`). The native `omo` CLI does not read those
> files: use `npx @memoranexus/coding-agents install omo` instead (see [Coding Agents](/sdks/integrations/coding-agents)).

## Quick Start

1. Start a MemoraNexus API you operate, and verify its address from the environment where OMO will run. A local readiness check such as `curl -fsS http://127.0.0.1:8888/health/ready` checks only the API, not the OMO integration. A remote process or container has its own `localhost`.
2. Review `memoranexus-integrations/omo/hooks/hooks.json` and your actual OMO version's supported hook format, event payloads, environment variables and installation paths. The manifest expects `PLUGIN_ROOT` to point at a directory containing `scripts/`; this project has not verified that the host supplies it. The earlier copy commands could create `scripts/scripts/` and do not establish a working installation, so they are not provided as a recipe.
3. Back up and inspect any existing user or host configuration before editing. The following is an example **configuration fragment**, not an install command. When no environment override changes these fields, it leaves both automatic behaviors disabled and clears `bankMission` to avoid the hook's mission update. Choose a unique authorized test bank and merge deliberately with any existing `~/.memoranexus/omo.json`; do not replace a working file blindly:

```json
{
  "memoranexusApiUrl": "http://127.0.0.1:8888",
  "bankId": "omo-example-bank",
  "bankMission": "",
  "autoRecall": false,
  "autoRetain": false
}
```

4. If authentication is required, supply credentials through a secure mechanism supported by the host and server; do not copy real tokens into this example. After you have validated the host wiring and permissions, you may explicitly enable `autoRecall` or `autoRetain` for an isolated test with synthetic data. Retain creates persistent data and configured models may incur charges. Check the actual hook trace, asynchronous operation status and stored result; starting a session alone proves none of these.

## Features

The source provides optional recall and retention hooks, configurable bank selection and additional-bank recall. Their invocation and output handling depend on the host. Prompts shorter than five characters are skipped by the recall script. By default, the retain hook counts eligible `Stop`/`SubagentStop` calls and submits on every tenth call; a qualifying `SessionEnd` attempts a final retain. An accepted asynchronous write is not proof of completed storage or useful recall.

## Architecture

| Manifest event | Script | Source behavior, if the host invokes it |
|---|---|---|
| `SessionStart` | `session_start.py` | Attempts an API health check when either automatic behavior is enabled |
| `UserPromptSubmit` | `recall.py` | May query memory and emit `hookSpecificOutput.additionalContext` |
| `Stop`, `SubagentStop` | `retain.py` | May read the supplied transcript and submit an asynchronous write, subject to the counter |
| `SessionEnd` | `session_end.py` | Attempts a forced final retain only when auto-retain is enabled and a transcript path is supplied |

The hook processes text from the provided transcript; it does not guarantee that a particular OMO version supplies that file or accepts the output. Errors can be logged and debug-mode failures can return a nonzero status. Check the host's behavior and the server's operation result.

## Connection Modes

### 1. Hosted service (not configured)

No MemoraNexus managed endpoint, signup or hosted API key is configured. A third-party hosted service must be supplied and evaluated by its operator; the example local URL is not a cloud service.

### 2. Self-Hosted

Set `memoranexusApiUrl` to your own API address. An API token is needed only when your deployment's authentication requires it. The default tenant extension without configured authentication is open; being on a local or private network is not itself authorization. See [server extensions and authentication](/developer/extensions). The initial `app.sh` LLM provider is `none`, which forces Retain into chunks mode; a retain mission does not perform model-based fact extraction in that mode. Configure a usable model when needed, accounting for provider charges.

## Configuration

The current source merges built-in defaults, plugin-root `settings.json`, user `~/.memoranexus/omo.json`, and recognized `MEMORANEXUS_*` environment overrides in that order. Later values win. Actual values depend on the files and environment available to the hook process. The sample below describes the bundled `settings.json`; it does not prove the host loaded it.

### Connection

| Setting | Environment variable | Bundled default | Meaning |
|---|---|---|---|
| `memoranexusApiUrl` | `MEMORANEXUS_API_URL` | `http://localhost:8888` | API address |
| `memoranexusApiToken` | `MEMORANEXUS_API_TOKEN` | unset | Optional bearer token, when required by the deployment |
| `requestTimeoutSeconds` | `MEMORANEXUS_REQUEST_TIMEOUT_SECONDS` | unset | Timeout override for recall, retain and mission requests; SessionStart health check does not use it |

### Memory Bank

| Setting | Environment variable | Bundled default | Meaning |
|---|---|---|---|
| `bankId` | `MEMORANEXUS_BANK_ID` | `omo` | Static bank name when dynamic naming is off |
| `dynamicBankId` | `MEMORANEXUS_DYNAMIC_BANK_ID` | `false` | Derive a name from configured fields when enabled |
| `dynamicBankGranularity` | — | `["agent", "project"]` | Fields used for dynamic names |
| `bankMission`, `retainMission` | `MEMORANEXUS_BANK_MISSION` for the first | bundled prompts | A nonempty bank mission can trigger a bank-config update |
| `bankIdPrefix`, `directoryBankMap` | — | `""`, `{}` | Optional prefix and exact-directory mappings |

A hook with a nonempty `bankMission` may PATCH the selected bank's configuration on first use according to local state; it does not first verify the existing server mission. The cache is keyed by bank ID, not server URL. Set `bankMission` to an empty string if this update is not wanted, and enforce server authorization independently.

### Auto-Recall

| Setting | Environment variable | Bundled default | Meaning |
|---|---|---|---|
| `autoRecall` | `MEMORANEXUS_AUTO_RECALL` | `true` | Enable recall attempts for eligible prompts |
| `recallBudget` | `MEMORANEXUS_RECALL_BUDGET` | `mid` | Search budget selection |
| `recallMaxTokens` | `MEMORANEXUS_RECALL_MAX_TOKENS` | `1024` | Per-request token-budget parameter, not a guaranteed hard response-size limit |
| `recallTypes` | — | `["world", "experience"]` | Requested memory types |
| `recallRoles`, `recallPromptPreamble` | — | user/assistant, bundled text | Roles used for multi-turn queries and text prepended to recalled results |
| `recallContextTurns`, `recallMaxQueryChars` | `MEMORANEXUS_RECALL_CONTEXT_TURNS`, `MEMORANEXUS_RECALL_MAX_QUERY_CHARS` | `1`, `800` | Prior context and query-length settings |
| `recallAdditionalBanks` | — | `[]` | Extra banks to query after the primary bank |

### Auto-Retain

| Setting | Environment variable | Bundled default | Meaning |
|---|---|---|---|
| `autoRetain` | `MEMORANEXUS_AUTO_RETAIN` | `true` | Enable retain attempts |
| `retainMode` | `MEMORANEXUS_RETAIN_MODE` | `full-session` | Full session or `chunked` window |
| `retainEveryNTurns` | — | `10` | Submit on every N counted hook calls, unless final retain is forced |
| `retainOverlapTurns` | — | `2` | Overlap for chunked mode |
| `retainRoles`, `retainToolCalls` | — | `["user", "assistant"]`, `false` | Transcript selection settings |
| `retainTags`, `retainMetadata`, `retainContext` | — | session tag, `{}`, `omo` | Document metadata and context |

In full-session mode, the session ID is normally used as document ID; compaction can add a suffix. Chunked mode with `retainEveryNTurns > 1` can create timestamped IDs; with `1`, the source takes the full-session path. These behaviors do not guarantee deduplication. The client submits with `async: true`; inspect the returned operation and server result.

### Debug

`debug` / `MEMORANEXUS_DEBUG` defaults to `false`. Debug logging and saved state may reveal operational details. The source stores the last recalled context in `PLUGIN_DATA/state/last_recall.json`, or `~/.memoranexus/omo/state/last_recall.json` when `PLUGIN_DATA` is absent. It may contain sensitive memory text; protect and manage the actual state directory. Stripping known injected-memory tags is not general secret redaction.

## Per-Project Memory

`dynamicBankId` is off by default. When enabled with the bundled `agent` and `project` fields, the source derives a name from the agent and the project basename; Git worktrees can resolve to the main repository name. Different directories with the same basename can therefore map to the same bank. An explicit directory mapping matches the normalized directory exactly. Bank names and URL paths are not access control; enforce tenant, bank and operation permissions on the server.

## Multi-Bank Recall

`recallAdditionalBanks` can request additional banks after a successful primary recall. This may send the prompt to multiple banks and combine results; ensure the caller is authorized for each bank. The source does not guarantee deduplication or successful recall from every additional bank.

## Troubleshooting

- **No recalled memory:** Check host hook invocation, prompt length, `autoRecall`, bank selection, actual API response and authorized data. A new session does not guarantee a result.
- **No stored memory:** Check `autoRetain`, transcript path, the ten-call default, final event, request errors and asynchronous operation status. Don't test by sending real conversations to an unverified server.
- **Connection or authentication error:** Confirm the address from the hook process and the actual server credentials and permissions. Avoid putting tokens in shared files or logs.
- **State and privacy:** Inspect the actual state directory and retention settings before enabling hooks. Protect backups, transcripts and any persisted recall context.
