---
sidebar_position: 24
title: "Gemini Spark Persistent Memory with MemoraNexus | Integration"
description: "Historical MCP integration examples for Gemini Spark and a self-hosted MemoraNexus API; client compatibility and end-to-end behavior require verification."
---

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Use a server and credentials you operate.
>
> **Verification:** These are historical third-party integration examples. Gemini Spark, its MCP configuration, the optional OAuth proxy, and end-to-end retain/recall have not been validated for this project. Check current client documentation and test with synthetic data.



# Gemini Spark

A historical example of connecting [Gemini Spark](https://blog.google/products/gemini/gemini-spark/) to the [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) API's MCP endpoint. Compatibility and automatic behavior require verification in the selected client version.

:::info Hosted service
A hosted service has not been configured. Use your own deployed endpoint.
:::

## How It Works

Historical integration material described Spark as a Google-hosted agent using MCP. The following claims about available hooks and tool use are not verified for current third-party versions:

| Capability | Spark support |
|---|---|
| Hook-based auto-recall (prepend context to the prompt) | Historical material reported no hook; whether a client calls `recall` depends on that client and model. |
| Hook-based auto-retain (save transcripts on turn end) | Historical material reported no hook; whether a client calls `retain` depends on that client and model. |
| MCP tools (`recall`, `retain`, etc.) | Historical material described an MCP client; tool availability and calls require end-to-end validation. |

## Architecture

### With a hosted service (not configured)

Historical illustration only; neither a managed endpoint nor third-party connectivity is configured or verified.

```
Gemini Spark (Google Cloud)
        |
        | HTTPS + MCP (Streamable HTTP)
        v
Operator-configured hosted endpoint (not provided by default)
```

### With self-hosted MemoraNexus

Illustrative configuration only; gateway and client compatibility have not been verified end to end.

```
Gemini Spark / compatible MCP client (not verified)
        |
        | HTTPS + deployment-specific authentication
        v
Authenticated gateway (if needed)
        |
        | MCP (Streamable HTTP)
        v
MemoraNexus API /mcp/{bank_id}/
```

## Setup

### Option 1: Hosted service (not configured)

There is no managed signup configured. Use the self-hosted option below until a compatible service has been deployed and explicitly configured.

### Option 2: Self-hosted

1. Deploy the MemoraNexus API. Its built-in MCP endpoint is `/mcp/{bank_id}/` for a bank or `/mcp/` for multi-bank use; a separate `memoranexus-embed` MCP process is not required. See [MCP server configuration](/developer/mcp-server).
2. Configure and verify server authentication and authorization before enabling remote access. With the default tenant extension and no static MCP token, operation requests are open. Use a reachable HTTPS gateway and appropriate network restrictions if the client is remote; selecting a bank does not itself provide authorization.
3. If the client requires OAuth, [`cloudflare-oauth-proxy`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/cloudflare-oauth-proxy) is an optional single-user example, not a verified Spark setup. Its default browser CORS allowlist covers Claude origins; verify client compatibility, origin access controls, token handling, and the proxy route in your deployment.

### Register MemoraNexus in Spark

Historical examples list the following possible MCP configuration locations. Check whether they apply to your current Spark or Antigravity version:

- **Hosted agent / Spark cloud:** an `antigravity.yaml` manifest — see [`manifest.example.yaml`](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-integrations/gemini-spark/manifest.example.yaml)
- **Antigravity desktop / IDE:** `~/.gemini/antigravity/mcp_config.json` — see [`mcp_config.example.json`](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-integrations/gemini-spark/mcp_config.example.json)

Replace the placeholder URL with the reachable endpoint or OAuth proxy URL that you operate.

## Verifying Setup

With synthetic data in an isolated test bank, ask the client to use the memory tools and inspect the actual tool calls and results. A prompt does not guarantee a tool call or a successful write:

- "What were my open API decisions from last week?" → `recall`
- "Remember that I prefer TypeScript strict mode for new projects." → `retain`

## Example Configs

Both live in the [integration directory](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/gemini-spark):

- [`manifest.example.yaml`](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-integrations/gemini-spark/manifest.example.yaml) — Antigravity 2.0 agent manifest snippet
- [`mcp_config.example.json`](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-integrations/gemini-spark/mcp_config.example.json) — Desktop/IDE MCP config for local development
