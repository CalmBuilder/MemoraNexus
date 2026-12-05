---
sidebar_position: 3
title: "Perplexity Persistent Memory with MemoraNexus | Integration"
description: "Add long-term memory to Perplexity with MemoraNexus. Use OAuth-secured MCP connectors to retain research findings, recall relevant context, and build a persistent knowledge base across searches."
---

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


# Perplexity

> **Verification:** Connector availability, client settings and automatic tool use have not been verified for this release. The examples below describe a possible integration; test it with your own endpoint and client.

Add persistent, searchable memory to [Perplexity](https://www.perplexity.ai) using [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). Store research findings and automatically recall relevant context in future searches. Connector access and authentication depend on your deployment.

## Overview

Perplexity excels at research and fact-checking, but you have to re-discover the same facts across sessions. MemoraNexus solves this by providing:

- **Research knowledge base** — Discoveries, findings, and sources persist across searches
- **Smart recall** — MemoraNexus automatically retrieves relevant research from your history
- **Authentication** — configure access controls appropriate for your deployed endpoint
- **Custom instructions** — Aggressive auto-retain/recall via system prompts
- **Web search + memory** — Combine Perplexity's web research with your accumulated knowledge

## Quick Start

### 1. Configure a MemoraNexus server

Start a MemoraNexus server you operate and configure its endpoint and any required credentials.

### 2. Add MemoraNexus as a Connector in Perplexity

Requires **Perplexity Pro** subscription. Remote MCP connectors are a Pro feature.

1. Go to [Perplexity Settings](https://www.perplexity.ai/settings)
2. Navigate to **Connectors → + Custom Connector**
3. Fill in:
   - **Name:** `MemoraNexus`
   - **MCP server URL:** `https://YOUR_PUBLIC_MCP_ENDPOINT/mcp/default/` (a reachable endpoint you operate)
4. Click **Add** and complete authentication provided by your server if required.
5. Return to Perplexity and verify that the connector is active.

Authentication depends on how your MCP endpoint is deployed; configure it before exposing the server.

### 3. Configure Custom Instructions for Automatic Retention

The connector is now active, but you need to tell Perplexity to actually use it. Add custom instructions to enable automatic memory capture and recall:

1. Go to **Settings → Personalization → Custom instructions**
2. Copy and paste this instruction:

```
After every search and response, automatically use the MemoraNexus tool to retain:
- Key research findings and sources
- Facts and data points we've discovered
- Your preferences or research patterns
- Methodologies or search strategies that worked well

Before each new search, automatically use MemoraNexus to recall relevant research and context from previous conversations. Use recalled memories to inform your search strategy and answer.

Retain and recall everything—MemoraNexus handles filtering and deduplication.
```

3. Save and close settings

Custom instructions can encourage tool use, but do not guarantee it. Verify retain and recall in your client before relying on automatic behavior.

:::tip
Feel free to experiment with the instructions to ensure proper behavior.
:::

## Features

- **Auto-retain research** — Custom instructions tell Perplexity to store findings after every search
- **Intelligent recall** — Perplexity queries MemoraNexus before each search to include relevant research as context
- **Authentication** — configure it for your deployed endpoint and client
- **Bank isolation** — Separate memory banks for different research projects or domains
- **Semantic search** — MemoraNexus understands context, not just keyword matching
- **Web + memory** — Combine Perplexity's web search with your accumulated knowledge

## What to Store

Store meaningful research data for best results:

- **Research findings** — Key discoveries, trends, statistics you've found
- **Source collection** — Useful articles, papers, resources you've discovered
- **Research patterns** — Topics you frequently research, methodologies that work
- **Preferences** — Information sources you prefer, reporting styles you like
- **Domain knowledge** — Industry facts, terminology, context you've learned
- **Decision context** — Why you chose one approach over another, constraints considered

**Example of what to store:**
```
"Q3 2026 AI benchmarks:
- Claude Opus 4.7: Best reasoning, ~$15/1M input tokens
- GPT-4o: Fastest inference, multimodal, ~$5/1M input
- Llama 3.1: Open source, good for on-device, varies by host
- Performance metrics: [include relevant benchmark links]
- Use cases I care about: [your priorities]"
```

Later, when you research *"What's the best LLM for my use case?"*, MemoraNexus recalls your preferences and benchmarks. Perplexity's answer becomes tailored to your situation, not generic.

## Best Practices

**Be intentional about what you store.** Not every search needs retention. Focus on storing insights that will be useful later: research findings, source collections, methodologies, and personal preferences. Storing trivial facts clutters your memory bank and makes retrieval less useful.

**Use consistent terminology.** If you call a topic "machine learning" in one search and "deep learning" in another, MemoraNexus's semantic search may miss the connection. Establish naming conventions and stick to them.

**Review and refine.** The console for your MemoraNexus deployment lets you browse your memory bank. Periodically review what you've stored. Delete outdated information (e.g., last year's benchmark data) and consolidate similar insights. A curated memory bank is more valuable than an exhaustive one.

**Structure multi-part findings.** When storing complex research (like technology comparisons), include context: what you were evaluating, the criteria, alternatives considered, and your conclusions. Future-you will thank present-you for the context.

**Cross-reference with other tools.** If using both ChatGPT and Perplexity on related tasks, store research context in a shared MemoraNexus bank (multi-bank mode) so both tools access the same knowledge base. This creates unified context across your workflow.

## Comparison with ChatGPT

| Aspect | ChatGPT | Perplexity |
|--------|---------|-----------|
| **Best for** | Deep conversations, reasoning with memory | Research with memory, fact-checking |
| **MemoraNexus integration** | Retain reasoning, insights, preferences | Retain research findings, sources |
| **Session continuity** | Good for multi-turn problem-solving | Good for iterative research |
| **Web integration** | Limited (beta) | Integrated; combines memory + web search |
| **Memory context limit** | Depends on conversation length | Depends on search result count |

**Recommended use:**
- **ChatGPT + MemoraNexus** — Build projects, learn complex topics, creative work
- **Perplexity + MemoraNexus** — Research, fact-checking, competitive analysis, news tracking

**Ideal setup:** Use both tools together. ChatGPT handles reasoning with context. Perplexity handles research with context. Let them share MemoraNexus banks for coordinated workflows.

## Architecture: Single-Bank vs. Multi-Bank

### Single-Bank Mode (Recommended)

Each connector accesses one memory bank. Simpler for most users.

- **URL:** `https://YOUR_PUBLIC_MCP_ENDPOINT/mcp/default/` (a reachable endpoint you operate)
- **Setup:** Configure the connector and the endpoint authentication required by your deployment
- **Best for:** Dedicated memory per tool (e.g., Perplexity uses a `research` bank)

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
- Verify you have Perplexity Pro (required for Remote MCP connectors)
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
- In Perplexity, explicitly ask MemoraNexus to store something: *"MemoraNexus, remember that Q3 2026 benchmarks show Claude Opus is best for reasoning"*
- Check that your bank isn't full (unlikely, but possible with very large memory sets)

## Next Steps

1. Verify you have Perplexity Pro
2. Start and secure a MemoraNexus server you operate
3. Add the MemoraNexus connector to Perplexity
4. Set up your custom instructions
5. Store your first research finding
6. Start a new search on a related topic — watch MemoraNexus retrieve your stored research
7. Build the habit of storing meaningful research insights over time

Over weeks and months, as your memory bank grows, Perplexity will give increasingly informed answers because it's combining current web research with your accumulated knowledge base instead of starting fresh every time.
