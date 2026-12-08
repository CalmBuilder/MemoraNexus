---
sidebar_position: 2
title: "ChatGPT Persistent Memory with MemoraNexus | Integration"
description: "Explore a possible MCP connection between ChatGPT and a MemoraNexus server you operate."
---

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


# ChatGPT

> **Verification:** Connector availability, client settings and automatic tool use have not been verified for this release. The examples below describe a possible integration; test it with your own endpoint and client.

Connect [ChatGPT](https://chatgpt.com) to a [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) server you operate to test persistent, searchable memory. Connector access, authentication, and tool use depend on your deployment and client.

## Overview

ChatGPT's own memory behavior depends on its settings and capabilities. A compatible MCP connection can provide:

- **Cross-session memory** — Knowledge from one conversation persists to the next
- **Memory recall** — a client can request relevant memories from MemoraNexus
- **Authentication** — configure access controls appropriate for your deployed endpoint
- **Custom instructions** — instructions can encourage the client to use memory tools

## Quick Start

### 1. Configure a MemoraNexus server

Start a MemoraNexus server you operate and configure its endpoint and required credentials. The default MCP deployment has no authentication; configure and verify access control before exposing it. A bearer token alone does not provide OAuth discovery. If your client requires OAuth, supply and validate a compatible authentication layer separately.

### 2. Add MemoraNexus as a Connector in ChatGPT

The following labels are illustrative and have not been verified for this release; client availability and settings can differ.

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

If your client supports custom instructions, you can encourage it to use the connector. Tool calls are client-controlled and are not guaranteed:

1. Go to **Settings → Personalization → Custom instructions**
2. Copy and paste this instruction:

```
When I ask you to save something, use MemoraNexus to retain the important facts or decisions we agree to keep. Avoid storing secrets.

When relevant and available, use MemoraNexus to recall context before answering. Tell me if a tool call fails or you cannot verify that a memory was saved or found.
```

3. Save and close settings

Custom instructions can encourage tool use, but do not guarantee it. Verify retain and recall in your client before relying on automatic behavior.

:::tip
Feel free to experiment with the instructions to ensure proper behavior.
:::

## Features

- **Retention** — a compatible client may request memory writes
- **Recall** — a compatible client may request relevant context
- **Authentication** — configure it for your deployed endpoint and client
- **Memory banks** — Organize memories by project or purpose; enforce access separately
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

Later, ask ChatGPT *"How should we structure our database?"* and verify that it calls the memory tool and returns the relevant constraints. Results depend on the client, model, and stored data.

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
- Check whether the write completed; if it returned an operation ID, inspect the operation status. A fixed wait does not guarantee a result
- Make sure you've stored relevant memories using the `retain` operation
- Check the memory bank name matches your connector URL

**Memories aren't being stored**
- Use the console for your deployment to verify memories are being created
- In ChatGPT, explicitly ask MemoraNexus to store something: *"MemoraNexus, remember that we use Vue.js for frontend"*
- Inspect server logs and the client tool response for authentication or processing errors

## Next Steps

1. Start and secure a MemoraNexus server you operate
2. Add the MemoraNexus connector to ChatGPT
3. Set up your custom instructions
4. Store your first memory — ask ChatGPT to remember something important to you
5. Start a new chat and ask a related question; verify whether the client invokes recall and returns the stored memory
6. Build the habit of storing meaningful insights over time

Memory can help provide context across sessions when the client actually calls the tools and retrieves relevant information; validate the result for your deployment.
