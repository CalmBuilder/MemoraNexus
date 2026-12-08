---
title: "Guide: Add ZCode Memory with MemoraNexus"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, zcode, coding-agents, memory]
description: "Add ZCode memory with MemoraNexus using the memoranexus-zcode hooks, so ZCode recalls relevant context before each prompt and retains each turn automatically."
image: /img/guides/guide-zcode-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


![Guide: Add ZCode Memory with MemoraNexus](/img/guides/guide-zcode-memory-with-memoranexus.svg)

If you want **ZCode memory with MemoraNexus**, the cleanest setup is the `memoranexus-zcode` hooks. ZCode — Z.ai's GLM desktop coding agent — embeds the Claude Code agent runtime, so Python hook scripts can recall relevant memory before each prompt and retain each turn after the agent responds. That gives ZCode long-term memory across sessions instead of forcing every new conversation to rediscover the same project context.

This works well for ZCode because it ships a native process-hook system and reads the standard Claude Code hook schema from its own config namespace. The hooks use two points ZCode exposes: `UserPromptSubmit` to inject recalled memory before the model sees the turn, and `Stop` to store the turn once the agent finishes. There is no MCP server to run alongside ZCode — the hook scripts call MemoraNexus's REST API directly.

This guide walks through installing the hooks, pointing them at your MemoraNexus backend, understanding how bank scoping works, and a quick verification flow so you can confirm memory is actually being used. Keep the [docs home](/) and the [quickstart guide](/developer/api/quickstart) nearby while you work.

<!-- truncate -->

> **Quick answer**
>
> 1. `pip install memoranexus-zcode`.
> 2. Configure a reachable server you operate and provide a bearer token only if its operator requires one.
> 3. Restart ZCode so it loads the new hooks.
> 4. The bank defaults to `zcode`, shared across your MemoraNexus integrations; enable `dynamicBankId` for per-project isolation.
> 5. Verify that a later prompt recalls what an earlier turn stored.

## Prerequisites

Before you start, make sure you have:

- ZCode installed with config-hooks support (`~/.zcode/cli/config.json`)
- Python 3.9+ for the hook scripts (stdlib only — no runtime dependencies)
- A reachable MemoraNexus server you operate

## Step 1: Install the CLI

Install the `memoranexus-zcode` package. The `pip install` only ships the one-time installer; the hook scripts themselves are pure Python stdlib.

```bash
pip install memoranexus-zcode
```

## Step 2: Run the installer

For MemoraNexus Cloud, pass your API URL and token:

```bash
memoranexus-zcode install --api-url http://localhost:8888 --api-token your-api-key
```

For a local `memoranexus-embed` daemon, omit the flags:

```bash
memoranexus-zcode install
```

The installer copies the hook scripts to `~/.zcode/hooks/memoranexus/`, merges MemoraNexus's hooks into `~/.zcode/cli/config.json` under `hooks.events` (preserving any existing keys and foreign hooks), sets `hooks.enabled` to `true`, and seeds `~/.memoranexus/zcode.json` for your personal config. It never touches your Claude Code config at `~/.claude/settings.json`.

Restart ZCode to load the hooks — memory is then live.

To uninstall, which removes the scripts and strips only MemoraNexus's entries from the config:

```bash
memoranexus-zcode uninstall
```

## Step 3: Configure the connection (optional)

The installer seeds `~/.memoranexus/zcode.json` for personal overrides that survive updates. A typical Cloud config:

```json
{
  "memoranexusApiUrl": "http://localhost:8888",
  "memoranexusApiToken": "your-api-key",
  "bankId": "my-zcode-memory"
}
```

To connect to a local daemon instead, run `memoranexus-embed` separately (for example `uvx memoranexus-embed`), leave `memoranexusApiUrl` empty, and the plugin connects to the daemon on `apiPort` (default `9077`). Every setting also has an environment-variable override — for example `MEMORANEXUS_API_URL`, `MEMORANEXUS_API_TOKEN`, and `MEMORANEXUS_BANK_ID`.

## How the hooks use memory

ZCode reads the standard Claude Code hook schema, so the plugin wires three hook events:

- **Session start (`SessionStart`):** confirms MemoraNexus is reachable and pre-warms the local daemon if needed.
- **Recall (`UserPromptSubmit`):** queries MemoraNexus for the most relevant memories and injects them via `hookSpecificOutput.additionalContext`, so the model sees them but they stay out of the transcript. It also stashes the prompt for the next retain.
- **Retain (`Stop`):** pairs the stashed prompt with the agent's reply and POSTs the turn to MemoraNexus.

ZCode does not provide a `SessionEnd` event, so retention rides `Stop`. With the default `retainEveryNTurns`, turns are stored as they complete, each as its own memory.

For lower-level behavior, read [MemoraNexus's recall API](/developer/api/recall) and [MemoraNexus's retain API](/developer/api/retain).

## Bank scoping and cross-tool memory

The bank defaults to `zcode`, and all sessions share that bank unless you enable dynamic bank IDs. Because the same MemoraNexus bank is shared across Claude Code, Cursor, and other MemoraNexus integrations, memory follows you between tools — a convention learned in one tool is available in the others.

For per-project isolation, set `dynamicBankId` to `true`. That derives a unique bank ID from the configured granularity fields, producing banks like `zcode::my-project` automatically. See the [package README](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/zcode) for the full configuration options.

ZCode also ships its own local, per-project memory. MemoraNexus is complementary: it stores memory in a cloud or self-hosted bank that is shared across tools and machines, rather than staying local to one ZCode project.

## Verify that memory is working

A good test sequence is:

1. start ZCode after installing the hooks
2. state a decision or convention in a prompt and let the turn complete so it is retained
3. start a new session or ask a follow-up
4. ask about the earlier decision

For example:

- one turn establishes that the project uses FastAPI with asyncpg, not SQLAlchemy
- a later prompt asks what the project's database stack is

If the recalled context surfaces the earlier decision, the setup is working. Enable debug mode (`"debug": true`, or `MEMORANEXUS_DEBUG=true`) if you want to see what the hooks are doing.

## Common mistakes

### Not restarting ZCode

ZCode picks up new hooks on session restart. If memory is not recalled or retained right after install, restart ZCode first.

### `hooks.enabled` left off

The installer sets `hooks.enabled` to `true`, but if hooks are not firing, confirm `~/.zcode/cli/config.json` is valid JSON with `"hooks": {"enabled": true, ...}` and the MemoraNexus entries present under `hooks.events`.

### `python3` not on PATH

The hook scripts run via `python3`. If they do not execute, confirm `python3` is on `$PATH` from your shell.

### Expecting per-project memory by default

By default every ZCode session shares the `zcode` bank. If you want project isolation, enable `dynamicBankId`.

## FAQ

### Do I need MemoraNexus Cloud?

No. A self-hosted MemoraNexus server works too — run `memoranexus-embed` locally, install without the flags, and leave `memoranexusApiUrl` empty so the plugin connects to the local daemon.

### Does this change how I use ZCode?

No. The hooks run in the background; you use ZCode exactly as before. Memory is recalled before each prompt and retained after each turn.

### Is an MCP server required?

No. The integration is plain Python hook scripts that call MemoraNexus's REST API. There is nothing to run alongside ZCode.

### Does this touch my Claude Code config?

No. The installer writes to ZCode's config namespace (`~/.zcode/cli/config.json`) and never modifies `~/.claude/settings.json`.

## Next Steps

- Start and secure a server you operate
- Read the [full MemoraNexus docs](/)
- Follow the [quickstart guide](/developer/api/quickstart)
- Review [MemoraNexus's recall API](/developer/api/recall)
- Review [MemoraNexus's retain API](/developer/api/retain)
- Read the [ZCode integration docs](/sdks/integrations/zcode)
