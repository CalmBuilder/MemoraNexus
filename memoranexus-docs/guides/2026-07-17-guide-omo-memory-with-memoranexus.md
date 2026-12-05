---
title: "Guide: Add OMO (oh-my-openagent) Memory with MemoraNexus"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, omo, agents, memory]
description: "Add OMO (oh-my-openagent) memory with MemoraNexus using five lifecycle hooks that recall context before each prompt and retain conversations after each turn."
image: /img/guides/guide-omo-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **API token examples:** `YOUR_API_TOKEN` is a placeholder for a token provided by your server operator only if authentication is required; the default local server has no account authentication.


> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


![Guide: Add OMO (oh-my-openagent) Memory with MemoraNexus](/img/guides/guide-omo-memory-with-memoranexus.svg)

If you want **OMO (oh-my-openagent) memory with MemoraNexus**, the cleanest setup is the five-hook plugin. It installs into OMO's hook system, recalls relevant memories before each prompt, and retains the conversation transcript after each turn. That gives OMO long-term memory across sessions instead of starting every new session from scratch.

This is a good fit for OMO because OMO exposes lifecycle hook events — `SessionStart`, `UserPromptSubmit`, `Stop`, `SubagentStop`, and `SessionEnd`. The plugin uses all five: it queries MemoraNexus on every user prompt and injects results as `additionalContext`, then reads the session transcript on stop and POSTs it to MemoraNexus. Because OMO delegates to sub-agents, the `SubagentStop` hook also captures what those delegated sub-agents learned.

This guide walks through installing the hooks, pointing OMO at your MemoraNexus backend, understanding per-project bank isolation, and a quick verification flow so you can confirm memory is actually being used. Keep the [docs home](/) and the [quickstart guide](/developer/api/quickstart) nearby while you work.

<!-- truncate -->

> **Quick answer**
>
> 1. From `memoranexus-integrations/omo/`, copy `hooks/hooks.json`, the `scripts/` directory, and `settings.json` into `~/.omo/`, and copy `rules/memoranexus-memory.md` into your project's `.omo/rules/`.
> 2. Set `MEMORANEXUS_API_TOKEN` (Cloud) or `MEMORANEXUS_API_URL` (self-hosted).
> 3. Add `MEMORANEXUS_API_URL`, `MEMORANEXUS_API_TOKEN`, and `MEMORANEXUS_BANK_ID` to `mcp_env_allowlist` in `~/.config/opencode/oh-my-openagent.jsonc`.
> 4. The bank defaults to `omo`; enable `dynamicBankId` for per-project isolation.
> 5. Verify that a later session remembers what an earlier one stored.

## Prerequisites

Before you start, make sure you have:

- OMO ([oh-my-openagent](https://github.com/code-yeongyu/oh-my-openagent)) installed and working
- A reachable MemoraNexus server you operate
- Python 3 available (the hooks are pure Python stdlib, no `pip install` required)

## Step 1: Install the hooks

From the `memoranexus-integrations/omo/` directory, install the hooks, scripts, and settings globally:

```bash
# Hooks (global)
mkdir -p ~/.omo/hooks
cp hooks/hooks.json ~/.omo/hooks/memoranexus-hooks.json

# Scripts + settings (global)
mkdir -p ~/.omo/plugins/memoranexus/scripts
cp -r scripts/ ~/.omo/plugins/memoranexus/scripts/
cp settings.json ~/.omo/plugins/memoranexus/settings.json
```

Then install the memory rules per project, from your project root:

```bash
# Rules (per-project — run from your project root)
mkdir -p .omo/rules
cp rules/memoranexus-memory.md .omo/rules/memoranexus-memory.md
```

The plugin has zero dependencies — it is pure Python stdlib, so there is no package to install.

## Step 2: Point the plugin at MemoraNexus

For MemoraNexus Cloud, set your API key:

```bash
export MEMORANEXUS_API_TOKEN=YOUR_API_TOKEN
```

For a self-hosted MemoraNexus server, override the API URL:

```bash
export MEMORANEXUS_API_URL=http://localhost:8888
```

No API token is required for local instances. You can also set these persistently in `~/.memoranexus/omo.json`:

```json
{
  "memoranexusApiUrl": "http://localhost:8888",
  "memoranexusApiToken": null
}
```

## Step 3: Allow the env vars in OMO's config

OMO gates which environment variables reach its hooks. Add the MemoraNexus vars to the allowlist in `~/.config/opencode/oh-my-openagent.jsonc`:

```jsonc
{
  "mcp_env_allowlist": [
    "MEMORANEXUS_API_URL",
    "MEMORANEXUS_API_TOKEN",
    "MEMORANEXUS_BANK_ID"
  ]
}
```

Start a new OMO session — memory is live.

## How the plugin uses memory

The plugin wires into five OMO hook events:

| Hook | Event | Purpose |
|------|-------|---------|
| `session_start.py` | `SessionStart` | Warm up — verify MemoraNexus is reachable |
| `recall.py` | `UserPromptSubmit` | Auto-recall — query memories, inject as `additionalContext` |
| `retain.py` | `Stop` | Auto-retain — extract transcript, POST to MemoraNexus (async) |
| `retain.py` | `SubagentStop` | Sub-agent retain — capture delegated sub-agent learnings |
| `session_end.py` | `SessionEnd` | Force final retain for short sessions |

On `UserPromptSubmit`, the hook reads the prompt, queries MemoraNexus for the most relevant memories, and outputs a `hookSpecificOutput.additionalContext` block that OMO prepends to the conversation before sending it to the model. The injected block is invisible to the transcript but visible to OMO.

On `Stop` and `SubagentStop`, the hook reads the session transcript, strips previously injected memory tags (to prevent feedback loops), and POSTs the conversation to MemoraNexus asynchronously. It uses the session ID as the document ID, so re-running the same session updates the stored content rather than duplicating it.

All hooks degrade gracefully: if MemoraNexus is unreachable, OMO keeps working normally without memory.

For lower-level behavior, read [MemoraNexus's recall API](/developer/api/recall) and [MemoraNexus's retain API](/developer/api/retain).

## Per-project memory banks

By default all sessions share the `omo` bank. To give each project its own isolated memory, enable dynamic bank IDs in `~/.memoranexus/omo.json`:

```json
{
  "dynamicBankId": true,
  "dynamicBankGranularity": ["agent", "project"]
}
```

With this config, running OMO in `~/projects/api` and `~/projects/frontend` stores and recalls memories separately. Bank IDs are derived from the working directory path (for example `omo::api`, `omo::frontend`).

You can also query additional banks alongside the primary one with `recallAdditionalBanks`, for example a shared team knowledge bank.

## Verify that memory is working

A good test sequence is:

1. start an OMO session
2. tell OMO a decision or convention worth remembering
3. let the session end so the transcript is retained
4. start a new OMO session in the same context
5. ask about the earlier decision

If the recalled context surfaces the earlier decision, the setup is working.

Because `retainEveryNTurns` defaults to `10`, retain only fires every 10 turns. While testing, add `"retainEveryNTurns": 1` to `~/.memoranexus/omo.json` so retain fires every turn. Add `"debug": true` to see what MemoraNexus is doing on each turn — all log lines are prefixed with `[MemoraNexus]`.

## Common mistakes

### Forgetting the env allowlist

If `MEMORANEXUS_API_URL`, `MEMORANEXUS_API_TOKEN`, and `MEMORANEXUS_BANK_ID` are not in `mcp_env_allowlist`, OMO never passes them to the hooks and memory silently does nothing.

### Cloud mode with no token

If `memoranexusApiUrl` points to MemoraNexus Cloud but no `memoranexusApiToken` is set, the hooks silently skip. Set `MEMORANEXUS_API_TOKEN` or add it to `~/.memoranexus/omo.json`.

### Testing before retain fires

`retainEveryNTurns` defaults to `10`, so a short session may not store anything. Set `"retainEveryNTurns": 1` while testing.

### Expecting memories on the first session

Recall returns results only after something has been retained. Complete one OMO session first, then start a new one to see memories.

## FAQ

### Do I need MemoraNexus Cloud?

No. A self-hosted MemoraNexus server works too — set `MEMORANEXUS_API_URL` and leave the token unset for local instances.

### Does this change how I use OMO?

No. The hooks run automatically around your normal OMO workflow. If MemoraNexus is unreachable, OMO continues working without memory.

### How is memory scoped?

By default all sessions share the `omo` bank. Enable `dynamicBankId` with `dynamicBankGranularity: ["agent", "project"]` for per-project isolation, producing banks like `omo::myproject`.

### Does it capture sub-agent work?

Yes. OMO delegates to sub-agents (Claude Code, Codex, OpenCode), and the `SubagentStop` hook captures learnings from those delegated sub-agents.

## Next Steps

- Start and secure a server you operate
- Read the [full MemoraNexus docs](/)
- Follow the [quickstart guide](/developer/api/quickstart)
- Review [MemoraNexus's recall API](/developer/api/recall)
- Review [MemoraNexus's retain API](/developer/api/retain)
- Read the [OMO integration docs](/sdks/integrations/omo)
