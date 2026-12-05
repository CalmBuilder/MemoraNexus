---
sidebar_position: 24
title: "Gemini Spark Persistent Memory with MemoraNexus | Integration"
description: "Add persistent long-term memory to Google's Gemini Spark assistant via MCP — Spark recalls relevant context and retains what it learns across sessions, using a deployment you operate."
---

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.



# Gemini Spark

Long-term memory for [Gemini Spark](https://blog.google/products/gemini/gemini-spark/), Google's always-on agentic assistant, via [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus)'s MCP server.

:::info Hosted service
A hosted service has not been configured. Use your own deployed endpoint.
:::

## How It Works

Spark runs on Google's cloud infrastructure. Unlike OpenClaw or Claude Code, there is **no plugin host** where MemoraNexus code runs alongside Spark's agent loop. The only third-party extension surface is MCP:

| Capability | Spark support |
|---|---|
| Hook-based auto-recall (prepend context to the prompt) | Not available — Spark's prompt assembly is private. The agent calls `recall` when its planner judges it useful. |
| Hook-based auto-retain (save transcripts on turn end) | Not available — third parties don't see Spark's transcripts. The agent calls `retain` when it learns something worth keeping. |
| MCP tools (`recall`, `retain`, etc.) | Yes — Spark calls MemoraNexus's MCP tools via its built-in MCP client. |

## Architecture

### With a hosted service (not configured)

```
Gemini Spark (Google Cloud)
        |
        | HTTPS + MCP (Streamable HTTP)
        v
Operator-configured hosted endpoint (not provided by default)
```

### With self-hosted MemoraNexus

```
Gemini Spark (Google Cloud)
        |
        | HTTPS + OAuth 2.1 (Spark's MCP client)
        v
Cloudflare Worker — cloudflare-oauth-proxy
   - OAuth authorization server
   - Auth bridging to MemoraNexus API token
        |
        | HTTPS + Cloudflare Tunnel
        v
Self-hosted MemoraNexus + memoranexus-embed (MCP server)
```

## Setup

### Option 1: Hosted service (not configured)

There is no managed signup configured. Use the self-hosted option below until a compatible service has been deployed and explicitly configured.

### Option 2: Self-hosted

1. Deploy a MemoraNexus instance and run the `memoranexus-embed` MCP server pointed at it, exposed on a public HTTPS endpoint
2. Deploy the [`cloudflare-oauth-proxy`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/cloudflare-oauth-proxy) — Spark only speaks OAuth 2.1 to MCP servers

### Register MemoraNexus in Spark

Spark (via Antigravity 2.0) reads MCP servers from one of two places:

- **Hosted agent / Spark cloud:** an `antigravity.yaml` manifest — see [`manifest.example.yaml`](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-integrations/gemini-spark/manifest.example.yaml)
- **Antigravity desktop / IDE:** `~/.gemini/antigravity/mcp_config.json` — see [`mcp_config.example.json`](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-integrations/gemini-spark/mcp_config.example.json)

Replace the placeholder URL with the reachable endpoint or OAuth proxy URL that you operate.

## Verifying Setup

Prompt Spark with something that should trigger the memory tools:

- "What were my open API decisions from last week?" → `recall`
- "Remember that I prefer TypeScript strict mode for new projects." → `retain`

## Example Configs

Both live in the [integration directory](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/gemini-spark):

- [`manifest.example.yaml`](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-integrations/gemini-spark/manifest.example.yaml) — Antigravity 2.0 agent manifest snippet
- [`mcp_config.example.json`](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-integrations/gemini-spark/mcp_config.example.json) — Desktop/IDE MCP config for local development
