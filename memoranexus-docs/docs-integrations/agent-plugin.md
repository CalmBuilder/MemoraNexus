---
sidebar_position: 2
title: "Agent Plugins Persistent Memory with MemoraNexus | Integration Guide"
description: "Give any Agent Plugins client — Codex, Cursor, GitHub Copilot, Kiro, VS Code — long-term memory with MemoraNexus. One portable, standards-based plugin bundles the MemoraNexus MCP server and a memory skill for recall, retain, and reflect."
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.



# Agent Plugins

Portable long-term memory for any [Agent Plugins](https://agent-plugins.org) client, powered by [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus).

[Agent Plugins](https://agent-plugins.org) is the vendor-neutral open standard (developed with Amazon, Cursor, Microsoft, OpenAI, and Vercel) for packaging **Agent Skills + MCP servers** into a single distributable plugin. Instead of a separate integration per tool, MemoraNexus ships **one** plugin that every compatible client can load — at launch: **ChatGPT / Codex, Cursor, GitHub Copilot, Kiro, and VS Code**.

:::warning Codex
Codex's Agent Plugins loader drops this plugin's `Authorization` header, so the plugin cannot authenticate from Codex. Use the [Coding Agents](/sdks/integrations/coding-agents) integration instead — see [Codex](#codex) below.
:::

## Quick Start

The hosted service is not configured. Start a MemoraNexus server you operate, then configure the MCP endpoint in the plugin's `mcp.json` and your client. A local server started with `./app.sh start` uses `http://localhost:8888`; the exact endpoint and authentication must match your deployment.

Set `MEMORANEXUS_API_KEY` only if your server requires a bearer token, and optionally set `MEMORANEXUS_BANK_ID`. Install the plugin from this checkout using the instructions for your compatible client. Validate retain and recall before relying on automatic memory capture.


## What's in the plugin

The plugin is a thin, transport-only wrapper — all memory logic stays server-side in MemoraNexus. It follows the Agent Plugins `1.0.0` layout:

```
agent-plugin/
├── plugin.json                       # manifest ($schema + name + metadata)
├── mcp.json                          # MemoraNexus MCP server (Streamable HTTP)
└── skills/
    └── memoranexus-memory/
        └── SKILL.md                  # teaches the agent when to recall / retain / reflect
```

- **`mcp.json`** connects the client to MemoraNexus's built-in [MCP server](/developer/mcp-server) over Streamable HTTP.
- **`skills/memoranexus-memory/SKILL.md`** is loaded into the agent's context so it knows *when* to reach for memory, not just that the tools exist.

## Memory tools

Via the MCP server, the agent gets MemoraNexus's full memory surface. The three it reaches for most:

| Tool | When | What it does |
|------|------|--------------|
| `recall` | Before answering, when past context could help | Semantic + keyword + graph + temporal retrieval over the bank |
| `retain` | After learning a durable, reusable fact | Stores the fact for future sessions |
| `reflect` | When a lookup is too shallow and you need synthesized reasoning | Disposition-aware reasoning over everything remembered |

Additional tools (pages, mental models, documents, tags) are exposed too — see the [MCP Server reference](/developer/mcp-server).

## Configuration

The plugin reads two environment variables, interpolated into `mcp.json`:

| Setting | Env Var | Default | Description |
|---------|---------|---------|-------------|
| API key | `MEMORANEXUS_API_KEY` | — | Optional token provided by your server operator, sent as `Authorization: Bearer` if configured. |
| Memory bank | `MEMORANEXUS_BANK_ID` | see below | Bank to read from and write to (sent as `X-Bank-Id`). Use one bank per user, project, or team for isolation. |

:::note Env-var syntax varies by client
Most clients substitute `${VAR}`; some (VS Code, Cursor) use `${env:VAR}`. If your client doesn't interpolate, paste the literal key and bank id into `mcp.json`. This does not work in Codex, which removes the `Authorization` header regardless of its value.
:::

**Bank selection when `MEMORANEXUS_BANK_ID` is unset.** A client that substitutes variables sends an empty `X-Bank-Id`, and the server uses the `default` bank. A client that does *not* substitute sends the literal text `${MEMORANEXUS_BANK_ID}`, which MemoraNexus treats as a bank name: reads fail with bank-not-found, and the first `retain` creates a bank with that name. Set the variable, or paste the bank id literally, to avoid this.

**Self-hosting:** replace the host in `mcp.json` (`http://localhost:8888`) with your deployment's URL. A local server with the MCP endpoint open needs no API key.

## Codex

Codex's Agent Plugins loader treats `Authorization` as a header only the client may set, so it removes the one in this plugin's `mcp.json`. It also copies the other headers verbatim, without expanding `${VAR}` placeholders. The portable plugin therefore cannot authenticate to a server requiring a bearer token from Codex, and pasting a literal key does not help because the header is removed whatever its value.

For Codex, use the [Coding Agents](/sdks/integrations/coding-agents) integration. It writes Codex's native MCP configuration and adds automatic recall/retain hooks:

```bash
npx @memoranexus/coding-agents install codex
```

## Explicit tools vs. automatic capture

Agent Plugins `1.0.0` standardizes **Skills + MCP**, not session lifecycle hooks. This plugin therefore delivers **explicit, tool-driven** memory that works identically across every supported client.

For the fully automatic experience — recall injected before every prompt and transcripts retained on session end — use the hook-based [Coding Agents](/sdks/integrations/coding-agents) integration, which covers Claude Code, Codex and many other coding agents. It shares the same MemoraNexus banks, so memory captured by the hook-based integration is recalled through the Agent Plugin, and vice versa.

## Troubleshooting

**No memories recalled**: `recall` returns results only after something has been retained. Retain a fact first, or seed the bank via the [API](/developer/api/quickstart).

**401 Unauthorized**: Check `MEMORANEXUS_API_KEY` is set and your client is interpolating it into the `Authorization` header (see the env-var syntax note above). In Codex this is expected: the header is removed, so use the [Codex](#codex) path instead.

**A bank named `${MEMORANEXUS_BANK_ID}` appears**: your client sent the placeholder without substituting it. Set the variable or paste the bank id into `mcp.json`, then delete the stray bank.

**Wrong or empty memory**: Confirm `MEMORANEXUS_BANK_ID` points at the bank you expect. Different tools writing to different banks won't share memory.

## Learn more

- [Agent Plugins standard](https://agent-plugins.org)
- [MemoraNexus MCP Server reference](/developer/mcp-server)
- Managed cloud and signup are not configured.
