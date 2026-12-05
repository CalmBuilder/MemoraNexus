---
sidebar_position: 37
title: "OpenHands Persistent Memory with MemoraNexus | Integration"
description: "Add long-term memory to OpenHands (formerly OpenDevin) with MemoraNexus via its native MCP support. One command wires up the MemoraNexus MCP server plus a recall/retain rule."
---

> **Package availability:** MemoraNexus-branded packages are not currently published. Package-manager installation commands on this page are historical examples and should not be run until a trusted release is configured. Use the source in this repository; on supported Linux systems, start the server from the repository root with `./app.sh start`. Individual integrations require separate validation.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


> **API token examples:** Replace `YOUR_API_TOKEN` with a token from your deployment operator only when authentication is required. The default local server has no account authentication.

# OpenHands

Long-term memory for [OpenHands](https://github.com/OpenHands/OpenHands) (formerly OpenDevin), powered by [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). One command connects OpenHands to the MemoraNexus MCP server and adds a recall/retain rule — so the agent recalls relevant memory at the start of a task and retains durable facts as it works.

[View Changelog →](/changelog/integrations/openhands)

## How It Works

OpenHands has **native Streamable-HTTP MCP support**, so the MemoraNexus MCP endpoint connects directly (no bridge):

```toml
[mcp]
shttp_servers = [
    {url = "http://localhost:8888/mcp/my-project/", api_key = "YOUR_API_TOKEN"}
]
```

OpenHands also loads `AGENTS.md` (and repo microagents) into the agent's context on every task — that's where the recall/retain rule lives, telling the agent to `recall` first and `retain` durable facts.

## Setup

```bash
pip install memoranexus-openhands
cd your-project
memoranexus-openhands init --api-token YOUR_MEMORANEXUS_API_KEY --bank-id my-project
```

`init` merges the `[mcp]` entry into `./config.toml` and writes the rule into `./AGENTS.md`. Connect to your own server with `--api-url http://localhost:8888` (no token needed for an open local server). If `config.toml` can't be parsed safely, `init` prints the snippet to paste instead — or run `memoranexus-openhands init --print-only` anytime.

## Commands

| Command | Description |
| --- | --- |
| `memoranexus-openhands init` | Add the MCP server + recall/retain rule |
| `memoranexus-openhands status` | Show whether the server + rule are configured |
| `memoranexus-openhands uninstall` | Remove the server + rule |

See the [package README](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/openhands) for full configuration options.
