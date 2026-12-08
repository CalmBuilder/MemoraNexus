---
title: "Guide: Add Cursor Memory with MemoraNexus"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, cursor, coding-agents, memory]
description: "Add Cursor memory with MemoraNexus using the memoranexus-cursor plugin, so each session recalls relevant project context at start and retains the conversation after each task."
image: /img/guides/guide-cursor-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


![Guide: Add Cursor Memory with MemoraNexus](/img/guides/guide-cursor-memory-with-memoranexus.svg)

If you want **Cursor memory with MemoraNexus**, the cleanest setup is the `memoranexus-cursor` plugin. A single `memoranexus-cursor init` command installs plugin hooks that recall relevant project memory at session start and retain the conversation after each task, plus an MCP integration that gives the agent explicit `recall`, `retain`, and `reflect` tools mid-session. That gives Cursor long-term memory across coding sessions instead of forcing every new session to rediscover the same project context.

This is a good fit for Cursor because Cursor exposes both a hook system and native MCP support. The plugin uses both: the `sessionStart` hook injects recalled memory as context automatically, the `stop` hook retains the transcript when a task completes, and the MCP tools handle targeted, on-demand lookups. Ambient memory needs no user intervention, while the tools stay available when the agent wants to reach for memory explicitly.

This guide walks through installing the plugin, pointing it at your MemoraNexus backend, understanding how session memory reaches the agent, and a quick verification flow so you can confirm memory is actually being used. Keep the [docs home](/) and the [quickstart guide](/developer/api/quickstart) nearby while you work.

<!-- truncate -->

> **Quick answer**
>
> 1. `pip install memoranexus-cursor` from inside your project directory.
> 2. Configure a server you operate and a bearer token only if its operator requires one. `http://localhost:8888` is a local example.
> 3. Fully quit and reopen Cursor — plugins load at startup.
> 4. Session recall injects project memory automatically; auto-retain saves the conversation after each task.
> 5. Verify that a later session remembers what an earlier one stored.

## Prerequisites

Before you start, make sure you have:

- Cursor installed and working
- A reachable MemoraNexus server you operate
- A project directory, since `init` installs plugin files into the project

## Step 1: Install the plugin

From inside the project you want memory for, install the plugin.

```bash
cd /path/to/your-project
pip install memoranexus-cursor
```

If you would rather not install the package permanently, you can run it with `uvx memoranexus-cursor init` instead of `pip install` plus `memoranexus-cursor init`.

## Step 2: Point the plugin at MemoraNexus

For MemoraNexus Cloud, pass your API URL and token to `init`:

```bash
memoranexus-cursor init --api-url http://localhost:8888 --api-token YOUR_MEMORANEXUS_API_TOKEN
```

For a self-hosted MemoraNexus server:

```bash
memoranexus-cursor init --api-url http://localhost:8888
```

If you do not have a Cloud token yet, sign up at MemoraNexus Cloud (managed service not configured) and create an API key, or start MemoraNexus locally with Docker:

```bash
export OPENAI_API_KEY=your-key
# Requires a locally built memoranexus:local image; no public image is configured.
docker run --rm -it --pull never -p 8888:8888 \
  -e MEMORANEXUS_API_LLM_API_KEY=$OPENAI_API_KEY \
  -e MEMORANEXUS_API_LLM_MODEL=gpt-4o-mini \
  -v $HOME/.memoranexus-docker:/home/memoranexus/.pg0 \
  memoranexus:local
```

`init` sets up both mechanisms at once. Use `--no-mcp` to skip the MCP configuration if you only want the hooks, and `--force` to overwrite an existing installation.

## Step 3: Fully quit and reopen Cursor

Plugins are loaded at startup, so **fully quit Cursor and reopen it** after installing. A simple window reload is not enough. If you add the plugin to an already-open workspace and skip this step, the plugin will not activate.

## What `init` does

The `init` command:

- Copies plugin files into `.cursor-plugin/memoranexus-memory/`
- Creates `~/.memoranexus/cursor.json` with your connection settings, if that file does not already exist
- Writes `.cursor/mcp.json` with the MemoraNexus MCP endpoint for on-demand `recall`, `retain`, and `reflect` tools

The plugin also ships an on-demand `memoranexus-recall` skill for manual lookups and an always-on rule (`memoranexus-memory.mdc`) that instructs the agent to use recalled memories and the MCP tools.

## How the plugin uses memory

The plugin works through two complementary mechanisms, both configured by `init`:

- **Plugin hooks (automatic):** the `sessionStart` hook fires when a new session begins. It performs a broad project-level recall and surfaces those memories to the agent as context. The `stop` hook fires when a task completes, extracts the conversation transcript, and retains it to MemoraNexus for future recall.
- **MCP tools (on-demand):** `.cursor/mcp.json` connects Cursor's native MCP support to MemoraNexus's MCP endpoint, giving the agent explicit `recall`, `retain`, and `reflect` tools for targeted mid-session use.

Session recall is silent — it injects memory into the agent's context rather than showing a visible tool call. If you see an explicit "Ran Recall in memoranexus" message in the agent window, that is the MCP path, not the plugin hook. Both can work together.

For lower-level behavior, read [MemoraNexus's recall API](/developer/api/recall) and [MemoraNexus's retain API](/developer/api/retain).

## Memory banks

By default the bank is `cursor`, set via the `bankId` setting in `~/.memoranexus/cursor.json`. A bank is an isolated memory store — like a separate "brain" — so memories from one bank never leak into another.

If you want per-agent, per-project, or per-session isolation, set `dynamicBankId` to `true`. The bank ID is then derived from the fields listed in `dynamicBankGranularity`, which defaults to `["agent", "project"]`. Every setting in `~/.memoranexus/cursor.json` can also be overridden with an environment variable, with later entries in the loading order winning. See the [Cursor integration docs](/sdks/integrations/cursor) for the full configuration reference.

## Verify that memory is working

The plugin writes a status file on every hook invocation — even when no memories are found or retain is skipped. Check them to confirm hooks are firing:

```bash
cat ~/.memoranexus/cursor-state/state/last_recall.json
cat ~/.memoranexus/cursor-state/state/last_retain.json
```

Each file records a `saved_at` timestamp, a `status` of `success`, `empty`, `skipped`, or `error`, the `bank_id` used, and a `result_count` (recall) or `message_count` (retain). If `saved_at` updates when you use Cursor, the hooks are firing; check `status` to understand what happened.

A good end-to-end test sequence is:

1. use Cursor in a project and let the agent record a decision or convention
2. finish the task so the transcript is retained
3. start a new session in the same project
4. ask about the earlier decision

If the new session surfaces the earlier decision, the setup is working.

## Common mistakes

### Not fully restarting Cursor

Plugins load at startup. A window reload is not enough — fully quit and reopen Cursor after installing.

### Confusing MCP recall with plugin recall

Plugin-based recall is silent. A visible "Ran Recall in memoranexus" message means MCP is doing the work, not the hook. Both can run together.

### Testing retain too early

Auto-retain runs when a task completes. If you check before the task stops, the conversation may not have been stored yet.

### Expecting memories with an empty bank

Recall can only surface what has been retained. A brand-new bank needs at least one retain cycle before recall returns anything.

## FAQ

### Do I need MemoraNexus Cloud?

No. A self-hosted MemoraNexus server works too — pass its URL with `--api-url http://localhost:8888`, or run MemoraNexus locally with Docker.

### Do I have to use MCP?

No. MCP tools are optional. Pass `--no-mcp` to `init` if you only want the automatic plugin hooks.

### How is memory scoped?

By default all sessions share the `cursor` bank. Set `dynamicBankId` to `true` for per-agent, per-project, or per-session isolation.

### Is this similar to other coding-agent integrations?

Yes in spirit. Cursor uses plugin hooks plus MCP instead of a wrapper command, but the recall-before / retain-after pattern is the same as the other MemoraNexus editor integrations.

## Next Steps

- Start and secure a server you operate
- Read the [full MemoraNexus docs](/)
- Follow the [quickstart guide](/developer/api/quickstart)
- Review [MemoraNexus's recall API](/developer/api/recall)
- Review [MemoraNexus's retain API](/developer/api/retain)
- Read the [Cursor integration docs](/sdks/integrations/cursor)
