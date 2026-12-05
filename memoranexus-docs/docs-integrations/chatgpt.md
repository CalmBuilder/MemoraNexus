---
sidebar_position: 2
title: "ChatGPT Persistent Memory with MemoraNexus | Integration"
description: "Add long-term memory to ChatGPT with MemoraNexus. Use OAuth-secured MCP connectors to store conversations, recall relevant context, and build persistent knowledge across sessions."
---

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


# ChatGPT

> **Verification:** Connector availability, client settings and automatic tool use have not been verified for this release. The examples below describe a possible integration; test it with your own endpoint and client.

Add persistent, searchable memory to [ChatGPT](https://chatgpt.com) using [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). Store insights from your conversations and automatically recall relevant context in future sessions. Connector access and authentication depend on your deployment.

## Overview

ChatGPT's built-in memory helps with preferences, but knowledge from specific conversations (research, code, decisions) is lost when you start a new chat. MemoraNexus solves this by providing:

- **Cross-session memory** — Knowledge from one conversation persists to the next
- **Smart recall** — MemoraNexus automatically retrieves relevant memories when you need them
- **Authentication** — configure access controls appropriate for your deployed endpoint
- **Custom instructions** — Aggressive auto-retain/recall via system prompts

## Quick Start

### 1. Configure a MemoraNexus server

Start a MemoraNexus server you operate and configure its endpoint and any required credentials.

### 2. Add MemoraNexus as a Connector in ChatGPT

1. Go to [ChatGPT Settings](https://chatgpt.com/settings)
2. Navigate to **Apps & Connectors → Connectors**
3. Click **Create connector**
4. Fill in:
   - **Name:** `MemoraNexus` (or your preferred name)
   - **URL:** `https://YOUR_PUBLIC_MCP_ENDPOINT/mcp/default/` (a reachable endpoint you operate)
5. Click **Create** and complete authentication provided by your server if required.
6. Return to ChatGPT and verify that the connector is active.

To use in a chat: click **+** in the message composer → **More** → select **MemoraNexus**

### 3. Configure Custom Instructions for Automatic Retention

The connector is now active, but you need to tell ChatGPT to actually use it. Add custom instructions to enable automatic memory capture and recall:

1. Go to **Settings → Personalization → Custom instructions**
2. Copy and paste this instruction:

```
After every response, automatically use the MemoraNexus tool to retain key information from our conversation:
- Important facts, decisions, or learnings we discussed
- Your preferences, goals, or constraints mentioned
- Code patterns, architecture decisions, or technical insights
- Any information that might be useful in future conversations

Before generating each response, automatically use the MemoraNexus tool to recall relevant memories that might apply to the current conversation. Include recalled memories in your reasoning.

Retain and recall aggressively—assume everything is valuable. The MemoraNexus tool will handle deduplication and relevance filtering.
```

3. Save and close settings

Custom instructions can encourage tool use, but do not guarantee it. Verify retain and recall in your client before relying on automatic behavior.

:::tip
Feel free to experiment with the instructions to ensure proper behavior.
:::

## Features

- **Automatic retention** — Custom instructions tell ChatGPT to store insights after every response
- **Intelligent recall** — ChatGPT queries MemoraNexus before generating each response to include relevant memories as context
- **Authentication** — configure it for your deployed endpoint and client
- **Bank isolation** — Separate memory banks for different projects or purposes
- **Semantic search** — MemoraNexus understands context, not just keyword matching

## What to Store

Store meaningful, specific knowledge for best results:

- **Project context** — goals, requirements, architecture decisions, constraints
- **Personal preferences** — coding style, communication preferences, learning style
- **Discoveries** — research findings, useful resources, lessons learned
- **Domain knowledge** — industry facts, patterns, techniques you reference
- **Decision history** — why you chose A over B, trade-offs considered

**Example of what to store:**
```
"We're building a real-time collaboration tool. Constraints: 
- <500ms latency for cursor updates
- Support 10k concurrent users
- GDPR-compliant data storage
- Team prefers WebSockets over polling"
```

Later, when you ask ChatGPT *"How should we structure our database?"*, MemoraNexus recalls these constraints. ChatGPT's answer becomes tailored to your actual situation, not generic advice.

## Best Practices

**Be intentional about what you store.** Not every conversation needs retention. Focus on storing insights that will be useful later: lessons learned, architectural decisions, research findings, and personal preferences. Storing trivial facts clutters your memory bank and makes retrieval less useful.

**Use consistent terminology.** If you call your project "ProjectX" in one session and "Project X" in another, MemoraNexus's semantic search may miss the connection. Establish naming conventions and stick to them.

**Review and refine.** The console for your MemoraNexus deployment lets you browse your memory bank. Periodically review what you've stored. Delete outdated information and consolidate similar insights. A curated memory bank is more valuable than an exhaustive one.

**Structure multi-part decisions.** When storing complex decisions (like architecture trade-offs), include context: the constraints, alternatives considered, and why you chose one path. Future-you will thank present-you for the context.

## Architecture: Single-Bank vs. Multi-Bank

### Single-Bank Mode (Recommended)

Each connector accesses one memory bank. Simpler for most users.

- **URL:** a reachable endpoint you operate, for example `https://YOUR_PUBLIC_MCP_ENDPOINT/mcp/YOUR_BANK_ID/`
- **Setup:** Configure the connector and the endpoint authentication required by your deployment
- **Best for:** Dedicated memory per tool (e.g., ChatGPT uses a `writing` bank)

### Multi-Bank Mode

Both tools access multiple banks via bank_id parameter.

- **URL:** a reachable endpoint you operate, for example `https://YOUR_PUBLIC_MCP_ENDPOINT/mcp`
- **Setup:** Configure a server and client that support the required MCP routing
- **Best for:** When ChatGPT and Perplexity collaborate on the same project

## Data Privacy and Security

Memories are stored in the server you operate. A bank name selects data but does not by itself enforce access control. Before exposing an endpoint, configure authentication, authorization, and HTTPS as appropriate for your deployment. Do not assume that a connector automatically limits access to one bank.

A connected client can request tools that read or write memory according to the permissions you configure. Review and revoke access in both the client and your server or authentication provider.

## Troubleshooting

**"Connector failed to load"**
- Verify the URL is correct (no typos in your bank ID)
- Check that your server is reachable and healthy from the connector
- Try re-creating the connector

**"Authorization failed" or "Access denied"**
- Verify the endpoint authentication and credentials configured by your server operator
- If using a team account, verify you have permission to access the bank
- Try logging out and back in

**"Memory tools appear but don't return results"**
- Give MemoraNexus a few seconds to index memories (processing is async)
- Make sure you've stored relevant memories using the `retain` operation
- Check the memory bank name matches your connector URL

**Memories aren't being stored**
- Use the console for your deployment to verify memories are being created
- In ChatGPT, explicitly ask MemoraNexus to store something: *"MemoraNexus, remember that we use Vue.js for frontend"*
- Check that your bank isn't full (unlikely, but possible with very large memory sets)

## Next Steps

1. Start and secure a MemoraNexus server you operate
2. Add the MemoraNexus connector to ChatGPT
3. Set up your custom instructions
4. Store your first memory — ask ChatGPT to remember something important to you
5. Start a new chat and ask a related question — watch MemoraNexus retrieve your stored memory
6. Build the habit of storing meaningful insights over time

Over weeks and months, as your memory bank grows, ChatGPT will give increasingly personalized, informed answers because it's working with your accumulated context instead of starting fresh every time.
