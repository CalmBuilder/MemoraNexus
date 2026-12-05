---
sidebar_position: 7
title: "Zed Persistent Memory with MemoraNexus | Integration"
description: "Add long-term memory to the Zed editor's AI assistant with MemoraNexus via MCP. One command wires up the MemoraNexus MCP server plus a recall/retain rule, so memory works automatically in the Agent Panel."
---

> **Package availability:** MemoraNexus-branded packages are not currently published. Package-manager installation commands on this page are historical examples and should not be run until a trusted release is configured. Use the source in this repository; on supported Linux systems, start the server from the repository root with `./app.sh start`. Individual integrations require separate validation.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


# Zed

Long-term memory for the [Zed](https://zed.dev) editor's AI assistant, powered by [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). One command connects Zed's Agent Panel to the MemoraNexus MCP server and adds a rule telling the agent to use it — so it recalls relevant memory at the start of a task and retains durable facts as it goes. Recall happens at query time against your actual message, and from your seat it's automatic.

[View Changelog →](/changelog/integrations/zed)

## How It Works

Zed has no pre-prompt hook, but it supports two things this integration uses:

- **MCP context servers:** Zed runs MCP servers configured under `context_servers` in `settings.json` and surfaces their tools in the Agent Panel. `memoranexus-zed` registers the MemoraNexus MCP server there, giving the agent `recall` / `retain` / `reflect` tools.
- **A global instructions file** (`~/.config/zed/AGENTS.md`) that Zed includes in every conversation. The integration adds a small rule there telling the agent to recall first and retain what it learns.

Zed connects to the MemoraNexus MCP endpoint natively by URL (with your API key as a Bearer header), so no bridge process runs.

## Setup

`memoranexus-zed` is a zero-dependency Node CLI — Node.js is only needed to run this setup tool. Run it straight from npm with `npx`:

```bash
npx @memoranexus/zed init --api-token YOUR_MEMORANEXUS_API_KEY --bank-id my-memory
```

Or install it globally for a persistent command:

```bash
npm install -g @memoranexus/zed
memoranexus-zed init --api-token YOUR_MEMORANEXUS_API_KEY --bank-id my-memory
```

`init` adds the `memoranexus` MCP server to `~/.config/zed/settings.json` and the recall/retain rule to `~/.config/zed/AGENTS.md`. Restart Zed, open the Agent Panel, and the `memoranexus` server should show a green dot.

Connect to your own server with `--api-url http://localhost:8888` (no token needed for an open local server). If your `settings.json` has comments (JSONC), `init` prints the entry to paste rather than rewriting the file — or run `memoranexus-zed init --print-only` anytime.

## Commands

| Command | Description |
| --- | --- |
| `memoranexus-zed init` | Add the MCP server + recall/retain rule |
| `memoranexus-zed status` | Show whether the server + rule are configured |
| `memoranexus-zed uninstall` | Remove the server + rule |

## Note

Recall and retain run through MCP tools the agent calls, guided by the always-on rule. This makes recall query-time precise (no lag), with the tradeoff that it relies on the agent following the "recall first" instruction rather than the editor enforcing it.

See the [package README](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/zed) for full configuration options.
