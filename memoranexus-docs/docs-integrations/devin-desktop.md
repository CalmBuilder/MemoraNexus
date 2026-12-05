---
sidebar_position: 7
title: "Devin Desktop Persistent Memory with MemoraNexus | Integration"
description: "Add long-term memory to Devin Desktop (formerly Windsurf) with MemoraNexus via MCP. One command wires the MemoraNexus MCP server into mcp_config.json plus an always-on recall/retain rule, so memory works automatically in Devin."
---

> **Package availability:** MemoraNexus-branded packages are not currently published. Package-manager installation commands on this page are historical examples and should not be run until a trusted release is configured. Use the source in this repository; on supported Linux systems, start the server from the repository root with `./app.sh start`. Individual integrations require separate validation.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


# Devin Desktop

Long-term memory for [Devin Desktop](https://devin.ai) — the editor formerly known as Windsurf (Codeium) — powered by [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). One command connects Devin to the MemoraNexus MCP server and adds a rule telling the agent to use it — so it recalls relevant memory at the start of a task and retains durable facts as it goes. Recall happens at query time against your actual message, and from your seat it's automatic.

:::note
Cognition rebranded Windsurf to Devin Desktop in June 2026. The MCP config still lives under `~/.codeium/windsurf/` — that's Devin Desktop's on-disk data directory and is unchanged by the rebrand. The workspace rule now lives under `.devin/rules/` (with `.windsurf/rules/` kept as a legacy fallback).
:::

[View Changelog →](/changelog/integrations/devin-desktop)

## How It Works

Devin Desktop supports two things this integration uses:

- **MCP servers:** Devin Desktop runs MCP servers configured under `mcpServers` in `~/.codeium/windsurf/mcp_config.json` and surfaces their tools to the agent. Remote servers connect via a `serverUrl` field with optional headers, so the MemoraNexus MCP endpoint connects directly — no bridge needed — giving the agent `recall` / `retain` / `reflect` tools.
- **Workspace rules** in `.devin/rules/`. A rule file with `trigger: always_on` frontmatter is included in every Devin request in the workspace. The integration writes a small rule there telling the agent to recall first and retain what it learns.

## Setup

```bash
pip install memoranexus-devin-desktop
cd your-project
memoranexus-devin-desktop init --api-token YOUR_MEMORANEXUS_API_KEY --bank-id my-memory
```

`init` adds the `memoranexus` MCP server to `~/.codeium/windsurf/mcp_config.json` (Devin Desktop's single global MCP config) and writes the recall/retain rule to `./.devin/rules/memoranexus.md`. Reload Devin Desktop (or refresh MCP servers), and the `memoranexus` server's tools become available.

Connect to your own server with `--api-url http://localhost:8888` (no token needed for an open local server). If your `mcp_config.json` isn't plain JSON, `init` prints the entry to paste rather than rewriting the file — or run `memoranexus-devin-desktop init --print-only` anytime.

## Commands

| Command | Description |
| --- | --- |
| `memoranexus-devin-desktop init` | Add the MCP server + recall/retain rule |
| `memoranexus-devin-desktop status` | Show whether the server + rule are configured |
| `memoranexus-devin-desktop uninstall` | Remove the server + rule |

## Note

Recall and retain run through MCP tools the agent calls, guided by the always-on rule. This makes recall query-time precise (no lag), with the tradeoff that it relies on the agent following the "recall first" instruction rather than the editor enforcing it.

See the [package README](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/devin-desktop) for full configuration options.
