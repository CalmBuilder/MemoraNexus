---
title: "Guide: Add OpenHands Memory with MemoraNexus"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, openhands, coding-agents, memory]
description: "Add OpenHands memory with MemoraNexus using the memoranexus-openhands package, which wires the MemoraNexus MCP server into OpenHands and adds a recall/retain rule so the agent recalls memory at the start of a task and retains durable facts as it works."
image: /img/guides/guide-openhands-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **API token examples:** `YOUR_API_TOKEN` is a placeholder for a token provided by your server operator only if authentication is required; the default local server has no account authentication.


> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


![Guide: Add OpenHands Memory with MemoraNexus](/img/guides/guide-openhands-memory-with-memoranexus.svg)

If you want **OpenHands memory with MemoraNexus**, the cleanest setup is the `memoranexus-openhands` package. One `init` command wires the MemoraNexus MCP server into OpenHands' `config.toml` and adds a recall/retain rule to your project's `AGENTS.md`. That gives OpenHands long-term memory across tasks instead of forcing every new task to rediscover the same decisions and conventions.

This is a good fit for OpenHands because OpenHands has native Streamable-HTTP MCP support, so the MemoraNexus MCP endpoint connects directly with no bridge. OpenHands also loads `AGENTS.md` into the agent's context on every task, which is exactly where the recall/retain rule belongs. With both in place the agent has `recall`, `retain`, and `reflect` tools and, guided by the rule, recalls relevant memory at the start of a task and retains durable facts as it works.

This guide walks through installing the package, pointing it at your MemoraNexus backend, understanding how the MCP server and rule fit together, and a quick verification flow so you can confirm memory is actually being used. Keep the [docs home](/) and the [quickstart guide](/developer/api/quickstart) nearby while you work.

<!-- truncate -->

> **Quick answer**
>
> 1. `pip install memoranexus-openhands`.
> 2. `cd your-project`.
> 3. Run `memoranexus-openhands init --api-token YOUR_MEMORANEXUS_API_KEY --bank-id my-project`.
> 4. Start OpenHands in that project — the `recall`/`retain`/`reflect` tools are available and used automatically.
> 5. Verify that a later task remembers what an earlier one stored.

## Prerequisites

Before you start, make sure you have:

- OpenHands installed and working
- A reachable MemoraNexus server you operate
- A project directory you want memory scoped to

## Step 1: Install the package

Install the package with pip.

```bash
pip install memoranexus-openhands
```

`memoranexus-openhands` is a small setup CLI. It does not run as a background process — it just writes configuration that OpenHands reads.

## Step 2: Wire up the MCP server and rule

From inside the project you want memory for, run `init`:

```bash
cd your-project
memoranexus-openhands init --api-token YOUR_MEMORANEXUS_API_KEY --bank-id my-project
```

`init` merges the `[mcp]` entry into `./config.toml` and writes the recall/retain rule into `./AGENTS.md`. Use a MemoraNexus Cloud (managed service not configured) key, or point at a self-hosted server with `--api-url http://localhost:8888` (no token needed for an open local server).

If `config.toml` can't be parsed safely, `init` prints the exact `[mcp]` snippet to paste instead of touching the file. You can also run `memoranexus-openhands init --print-only` anytime to see the snippet and rule without writing anything.

Once that's done, start OpenHands in the project. The MemoraNexus MCP tools are available and used automatically.

## How the MCP server and rule work together

OpenHands has native Streamable-HTTP MCP support, so the MemoraNexus MCP endpoint connects directly (no bridge):

```toml
[mcp]
shttp_servers = [
    {url = "http://localhost:8888/mcp/my-project/", api_key = "YOUR_API_TOKEN"}
]
```

That gives the agent the `recall`, `retain`, and `reflect` tools. OpenHands also loads `AGENTS.md` (and repo microagents) into the agent's context on every task — that's where the recall/retain rule lives, telling the agent to recall first and retain durable facts as it works.

- **Recall (start of task):** the rule tells the agent to call `recall` with the user's request to load relevant decisions, preferences, and project context before it acts.
- **Retain (as it works):** when the agent learns a durable fact — an architectural decision, a user preference, a convention — the rule tells it to call `retain` to store it across sessions.

For lower-level behavior, read [MemoraNexus's recall API](/developer/api/recall) and [MemoraNexus's retain API](/developer/api/retain).

## Memory banks

The MCP server is wired to a bank id — the `--bank-id` you pass to `init` (default: `openhands`). A bank is an isolated memory store, so pointing a project at its own bank keeps its memory separate from unrelated work, while pointing multiple tools at the same bank lets them share project memory.

That means if you also use MemoraNexus with another editor or coding agent against the same bank, they draw from the same project memory. A convention learned in one tool is available in the others.

The bank can also come from the `MEMORANEXUS_OPENHANDS_BANK_ID` environment variable. For the full set of configuration options, see the [package README](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/openhands).

## Verify that memory is working

You can check the wiring first, then the round trip.

Check that the server and rule are configured:

```bash
memoranexus-openhands status
```

Then a good test sequence is:

1. start OpenHands in the project and let it record a decision or convention during a task
2. start a new task in the same project
3. ask about the earlier decision

For example:

- one task refactors the auth module and notes why the retry logic changed
- a later task asks what the current auth conventions are

If the agent recalls the earlier decision, the setup is working.

## Common mistakes

### Running init outside the project

`init` writes `./config.toml` and `./AGENTS.md` in the current directory, so `cd` into the project you want memory for before running it.

### Forgetting the Cloud token

MemoraNexus Cloud requires a token. Pass `--api-token` (or set `MEMORANEXUS_API_TOKEN`). A self-hosted open local server needs no token.

### Editing config.toml by hand when init couldn't parse it

If `init` reports it couldn't safely edit `config.toml`, it prints the exact `[mcp]` snippet — paste that in rather than guessing.

### Assuming memory is global across banks

Memory is scoped to the bank the MCP server points at. Do not expect a project on one bank to recall another bank's context.

## FAQ

### Do I need MemoraNexus Cloud?

No. A self-hosted MemoraNexus server works too — point `init` at it with `--api-url` (for example `--api-url http://localhost:8888`), and no token is needed for an open local server.

### Does this run a background process?

No. `memoranexus-openhands` only writes configuration. The `recall`/`retain`/`reflect` tools run through OpenHands' native MCP support.

### How is memory scoped?

By bank id — the `--bank-id` passed to `init` (default `openhands`), which can also come from `MEMORANEXUS_OPENHANDS_BANK_ID`.

### How do I remove it?

Run `memoranexus-openhands uninstall` to remove the MCP server entry and the recall/retain rule.

## Next Steps

- Start and secure a server you operate
- Read the [full MemoraNexus docs](/)
- Follow the [quickstart guide](/developer/api/quickstart)
- Review [MemoraNexus's recall API](/developer/api/recall)
- Review [MemoraNexus's retain API](/developer/api/retain)
- Read the [OpenHands integration docs](/sdks/integrations/openhands)
