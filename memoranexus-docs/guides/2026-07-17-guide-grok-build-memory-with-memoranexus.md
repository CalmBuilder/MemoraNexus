---
title: "Guide: Add Grok Build Memory with MemoraNexus"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, grok-build, coding-agents, memory]
description: "Add Grok Build memory with MemoraNexus using the memoranexus-memory plugin, so Grok Build recalls relevant context on every prompt and retains each conversation for later sessions."
image: /img/guides/guide-grok-build-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


![Guide: Add Grok Build Memory with MemoraNexus](/img/guides/guide-grok-build-memory-with-memoranexus.svg)

If you want **Grok Build memory with MemoraNexus**, the setup is the `memoranexus-memory` plugin. Grok Build natively reads the Claude Code plugin format, so the same plugin that powers Claude Code installs and runs in Grok Build without modification. On every user prompt it recalls relevant memories and injects them as context, and after each response it extracts and retains the conversation for long-term storage.

This works because Grok Build reads Claude Code plugins natively — hooks, MCP servers, skills, and marketplace metadata all work as-is. The plugin hooks into Grok Build's lifecycle events: a `UserPromptSubmit` hook drives auto-recall, and a `Stop` hook drives auto-retain. That gives Grok Build long-term memory across sessions instead of forcing every new session to rediscover the same context.

This guide walks through adding the marketplace, installing the plugin, configuring an LLM provider for memory extraction, understanding how memory is scoped, and a quick verification flow so you can confirm memory is actually being used. Keep the [docs home](/) and the [quickstart guide](/developer/api/quickstart) nearby while you work.

<!-- truncate -->

> **Quick answer**
>
> 1. `npx @memoranexus/coding-agents install grok-build`.
> 2. Set an LLM provider key for extraction (`OPENAI_API_KEY` or `ANTHROPIC_API_KEY`).
> 3. Run `grok` — the plugin activates automatically.
> 4. Verify that a later session remembers what an earlier one stored.

## Prerequisites

Before you start, make sure you have:

- Grok Build installed and working (the `grok` command)
- Node.js with `npx` available to run the installer
- An LLM provider key for memory extraction, or a reachable external MemoraNexus server
- Optionally, MemoraNexus Cloud (managed service not configured) or a self-hosted server if you don't want the plugin to run MemoraNexus locally

## Step 1: Add the marketplace and install the plugin

Grok Build reads Claude Code plugins natively, so one installer command sets it up. Grok Build will discover and activate the plugin automatically.

```bash
npx @memoranexus/coding-agents install grok-build
```

The `memoranexus-memory` plugin is the same one that powers Claude Code — all features, configuration options, and knowledge tools are fully available in Grok Build.

## Step 2: Configure a provider for memory extraction

The plugin needs an LLM provider to extract facts from your conversations. Set one of the auto-detected provider keys:

```bash
# Option A: OpenAI (auto-detected)
export OPENAI_API_KEY="sk-your-key"

# Option B: Anthropic (auto-detected)
export ANTHROPIC_API_KEY="your-key"
```

Or connect to an external MemoraNexus server instead of running MemoraNexus locally:

```bash
mkdir -p ~/.memoranexus
echo '{"memoranexusApiUrl": "https://your-memoranexus-server.com"}' > ~/.memoranexus/claude-code.json
```

## Step 3: Start Grok Build

Start Grok Build normally — the plugin activates automatically:

```bash
grok
```

From here on the plugin captures and recalls memories in the background with no changes to your workflow.

## How the plugin uses memory

The plugin hooks into Grok Build's lifecycle events:

- **Auto-recall (before):** on every user prompt, the `UserPromptSubmit` hook queries MemoraNexus for relevant memories and injects them as `additionalContext` — invisible to the chat transcript, visible to Grok.
- **Auto-retain (after):** after every response (or every N turns), the `Stop` hook extracts the conversation content and retains it to MemoraNexus for long-term storage.
- **Knowledge tools:** Grok can read, write, and search its own memory directly through MCP tools such as `agent_knowledge_recall` and `agent_knowledge_ingest`.
- **Daemon management:** the plugin can auto-start and stop a local `memoranexus-embed` daemon, or connect to an external MemoraNexus server.

For lower-level behavior, read [MemoraNexus's recall API](/developer/api/recall) and [MemoraNexus's retain API](/developer/api/retain).

## Per-project and per-tool memory

By default Grok Build and Claude Code share `~/.memoranexus/claude-code.json`, so they share memory. To give each project its own isolated memory bank, set this in `~/.memoranexus/claude-code.json`:

```json
{
  "dynamicBankId": true,
  "dynamicBankGranularity": ["agent", "project"]
}
```

With this config, running Grok Build in `~/projects/api` and `~/projects/frontend` stores and recalls memories separately. Git worktrees of the same repo share a bank by default.

If you want Grok Build and Claude Code to keep separate memory instead of sharing, override the agent name in your Grok Build shell:

```bash
export MEMORANEXUS_AGENT_NAME=grok-build
export MEMORANEXUS_BANK_ID=grok_build
grok
```

For the full configuration reference, see the [Claude Code configuration docs](/sdks/integrations/coding-agents#configuration).

## Verify that memory is working

A good test sequence is:

1. run `grok` in a project
2. tell it a decision or convention worth remembering
3. exit so the transcript is retained
4. run `grok` again in the same project
5. ask about the earlier decision

Memories need at least one retain cycle before they're available, so complete a full session first — say something, exit, then start a new session. If the new session surfaces the earlier decision, the setup is working. You can also enable `"debug": true` in your config to see `[MemoraNexus]` messages in stderr confirming recall and retain.

## Common mistakes

### Checking recall before the first retain cycle

Memories need at least one retain cycle before they can be recalled. If you check on the very first session, there is nothing stored yet — complete a full session and start a new one.

### Forgetting the extraction provider

The plugin needs an LLM provider to extract facts. If you skip setting `OPENAI_API_KEY` or `ANTHROPIC_API_KEY` (and aren't pointing at an external server), memory extraction won't run.

### Assuming Grok Build and Claude Code memory are separate

By default both tools share `~/.memoranexus/claude-code.json` and the same memory. If you want isolation, override the agent name and bank ID as shown above.

### Expecting projects to be isolated automatically

Without `dynamicBankId`, all projects share one bank. Enable it with `dynamicBankGranularity` if you want per-project memory.

## FAQ

### Do I need MemoraNexus Cloud?

No. The plugin can run MemoraNexus locally via the `memoranexus-embed` daemon, or you can point it at a self-hosted server with `memoranexusApiUrl`. MemoraNexus Cloud is one option, not a requirement.

### Does this change how I use Grok Build?

No. The plugin activates automatically and captures and recalls memories in the background — no changes to your workflow are required.

### How is memory scoped?

Shared across tools by default. Enable `dynamicBankId` with `dynamicBankGranularity` for per-project isolation, or set `MEMORANEXUS_AGENT_NAME` and `MEMORANEXUS_BANK_ID` to separate Grok Build from Claude Code.

### The plugin isn't listed or hooks aren't firing — what do I check?

Run `grok plugin list` to confirm `memoranexus-memory` is installed, and `grok inspect` to check the Hooks section. Enable `"debug": true` in your config to see `[MemoraNexus]` messages in stderr.

## Next Steps

- Start and secure a server you operate
- Read the [full MemoraNexus docs](/)
- Follow the [quickstart guide](/developer/api/quickstart)
- Review [MemoraNexus's recall API](/developer/api/recall)
- Review [MemoraNexus's retain API](/developer/api/retain)
- Read the [Coding Agents integration](/sdks/integrations/coding-agents)
