---
title: "Guide: Add Gemini Spark Memory with MemoraNexus"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, gemini-spark, agents, memory]
description: "Add Gemini Spark memory with MemoraNexus by registering MemoraNexus's MCP server, so Spark can recall relevant context and retain what it learns across sessions."
image: /img/guides/guide-gemini-spark-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


![Guide: Add Gemini Spark Memory with MemoraNexus](/img/guides/guide-gemini-spark-memory-with-memoranexus.svg)

If you want **Gemini Spark memory with MemoraNexus**, the setup is to register MemoraNexus's MCP server in Spark's config. Spark runs on Google's cloud infrastructure, so there is no plugin host where MemoraNexus code runs alongside Spark's agent loop. The only third-party extension surface is MCP, and Spark has a built-in MCP client that can call MemoraNexus's `recall` and `retain` tools.

This is a good fit for Spark because its prompt assembly and transcripts are private — third parties don't see them — so hook-based auto-recall and auto-retain aren't available. Instead, Spark's planner calls `recall` when it judges that past context is useful, and calls `retain` when it learns something worth keeping. That gives Spark long-term memory across sessions through the tools it already knows how to invoke.

This guide walks through signing up (or self-hosting), registering MemoraNexus in Spark's MCP config, and a quick verification flow so you can confirm the memory tools are actually being called. Keep the [docs home](/) and the [quickstart guide](/developer/api/quickstart) nearby while you work.

<!-- truncate -->

> **Quick answer**
>
> 1. Start a MemoraNexus server you operate and secure its endpoint.
> 2. Obtain a bearer token from its operator if authentication is required.
> 3. Register MemoraNexus as an MCP server in Spark's config with your endpoint and a Bearer token.
> 4. Replace the placeholder URL with your reachable endpoint or OAuth proxy URL.
> 5. Verify by prompting Spark so its planner calls `recall` or `retain`.

## Prerequisites

Before you start, make sure you have:

- Access to Gemini Spark (via Antigravity 2.0)
- A reachable MemoraNexus server you operate
- A bearer token only if required by your server operator

## Step 1: Get a MemoraNexus backend

No managed signup is configured. Use a server you operate.

For self-hosted MemoraNexus:

1. Deploy a MemoraNexus instance and run the `memoranexus-embed` MCP server pointed at it, exposed on a public HTTPS endpoint.
2. Deploy the [`cloudflare-oauth-proxy`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/cloudflare-oauth-proxy), because Spark only speaks OAuth 2.1 to MCP servers.

## Step 2: Register MemoraNexus in Spark

Spark (via Antigravity 2.0) reads MCP servers from one of two places, depending on where Spark runs.

**Antigravity desktop / IDE** reads `~/.gemini/antigravity/mcp_config.json`. Add MemoraNexus as an MCP server there:

```json
{
  "mcpServers": {
    "memoranexus": {
      "serverUrl": "http://localhost:8888/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_MEMORANEXUS_API_KEY"
      }
    }
  }
}
```

**Hosted agent / Spark cloud** reads an `antigravity.yaml` manifest. Drop the `tools.mcp_servers` block into your existing manifest:

```yaml
tools:
  mcp_servers:
    - name: memoranexus
      endpoint: http://localhost:8888/mcp
      auth: bearer
      description: >
        Long-term memory across sessions. Call recall whenever the user
        references past work, decisions, or preferences from earlier
        conversations. Call retain whenever the user shares a fact,
        preference, or decision worth remembering.
```

Replace the placeholder URL with an endpoint or `cloudflare-oauth-proxy` URL you operate and that your client can reach.

## How Spark uses memory

Unlike editor integrations that hook the prompt directly, Spark's prompt assembly and transcripts are private, so recall and retain happen through Spark's planner rather than through hooks:

- **Recall:** Spark calls MemoraNexus's `recall` tool when its planner judges that past context — decisions, preferences, or earlier work — is useful for the current turn.
- **Retain:** Spark calls MemoraNexus's `retain` tool when it learns something worth keeping, such as a fact, preference, or decision.

Because both are model-driven tool calls rather than automatic hooks, the description text in the MCP config matters — it tells Spark's planner when to reach for each tool.

For lower-level behavior, read [MemoraNexus's recall API](/developer/api/recall) and [MemoraNexus's retain API](/developer/api/retain).

## Verify that memory is working

Prompt Spark with something that should trigger the memory tools:

1. Ask Spark to remember something, for example: "Remember that I prefer TypeScript strict mode for new projects." This should trigger `retain`.
2. In a later turn, ask about it, for example: "What were my open API decisions from last week?" This should trigger `recall`.

If Spark calls the tools and surfaces the earlier information, the setup is working.

## Common mistakes

### Leaving the placeholder URL in place

The example configs use a local placeholder endpoint. Replace it with an endpoint or OAuth proxy URL your client can reach.

### Expecting automatic recall or retain

Spark has no plugin host and its transcripts are private, so there are no auto-recall or auto-retain hooks. Both are model-driven tool calls that Spark's planner decides to make.

### Skipping the OAuth proxy when self-hosting

Spark only speaks OAuth 2.1 to MCP servers. If you self-host, deploy the `cloudflare-oauth-proxy` in front of your `memoranexus-embed` MCP server rather than pointing Spark directly at it.

### Registering in the wrong config location

Desktop/IDE reads `~/.gemini/antigravity/mcp_config.json`, while a hosted agent reads the `antigravity.yaml` manifest. Add MemoraNexus to the one that matches where Spark runs.

## FAQ

### Do I need MemoraNexus Cloud?

No. A self-hosted MemoraNexus server works too — run the `memoranexus-embed` MCP server behind the `cloudflare-oauth-proxy` and point Spark at your proxy URL.

### Why doesn't memory recall automatically?

Spark's prompt assembly and transcripts are private, so third parties can't hook them. Recall and retain are tool calls that Spark's planner makes when it judges them useful.

### How do I authenticate to MemoraNexus Cloud?

With a Bearer token — put your MemoraNexus API key in the `Authorization` header of the MCP config.

### Where do I register the MCP server?

In `~/.gemini/antigravity/mcp_config.json` for the desktop/IDE, or in the `antigravity.yaml` manifest for a hosted agent.

## Next Steps

- Start and secure a server you operate
- Read the [full MemoraNexus docs](/)
- Follow the [quickstart guide](/developer/api/quickstart)
- Review [MemoraNexus's recall API](/developer/api/recall)
- Review [MemoraNexus's retain API](/developer/api/retain)
- Read the [Gemini Spark integration docs](/sdks/integrations/gemini-spark)
