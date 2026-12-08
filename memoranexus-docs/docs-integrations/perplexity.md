---
sidebar_position: 3
title: "Perplexity Persistent Memory with MemoraNexus | Integration"
description: "Explore a possible MCP connection between Perplexity and a MemoraNexus server you operate."
---

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


# Perplexity

> **Verification:** Connector availability, client settings and automatic tool use have not been verified for this release. The examples below describe a possible integration; test it with your own endpoint and client.

Connect [Perplexity](https://www.perplexity.ai) to a [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) server you operate to test persistent, searchable research memory. Connector availability, authentication, and tool use depend on the client and your deployment.

## Overview

A compatible MCP connection can provide:

- **Research knowledge base** — Discoveries, findings, and sources persist across searches
- **Memory recall** — a compatible client can request relevant research from your history
- **Authentication** — configure access controls appropriate for your deployed endpoint
- **Custom instructions** — instructions can encourage the client to use memory tools
- **Web search + memory** — Combine Perplexity's web research with your accumulated knowledge

## Quick Start

### 1. Configure a MemoraNexus server

Start a MemoraNexus server you operate and configure its endpoint and required credentials. The default MCP deployment has no authentication; configure and verify access control before exposing it. A bearer token alone does not provide OAuth discovery. If your client requires OAuth, supply and validate a compatible authentication layer separately.

### 2. Add MemoraNexus as a Connector in Perplexity

Connector availability, account requirements and interface labels have not been verified for this release. Check the current client and your account before following this example.

1. Go to [Perplexity Settings](https://www.perplexity.ai/settings)
2. Navigate to **Connectors → + Custom Connector**
3. Fill in:
   - **Name:** `MemoraNexus`
   - **MCP server URL:** `https://YOUR_PUBLIC_MCP_ENDPOINT/mcp/default/` (a reachable endpoint you operate)
4. Click **Add** and complete authentication provided by your server if required.
5. Return to Perplexity and verify that the connector is active.

Authentication depends on how your MCP endpoint is deployed; configure it before exposing the server.

### 3. Configure Custom Instructions for Automatic Retention

If your client supports custom instructions, you can encourage it to use the connector. Tool calls are client-controlled and are not guaranteed:

1. Go to **Settings → Personalization → Custom instructions**
2. Copy and paste this instruction:

```
When I ask you to save something, use MemoraNexus to retain the research findings and sources we agree to keep. Avoid storing secrets.

When relevant and available, use MemoraNexus to recall prior research before answering. Tell me if a tool call fails or you cannot verify that a memory was saved or found.
```

3. Save and close settings

Custom instructions can encourage tool use, but do not guarantee it. Verify retain and recall in your client before relying on automatic behavior.

:::tip
Feel free to experiment with the instructions to ensure proper behavior.
:::

## Features

- **Retention** — a compatible client may request research memory writes
- **Recall** — a compatible client may request relevant research context
- **Authentication** — configure it for your deployed endpoint and client
- **Memory banks** — Organize research by project or domain; enforce access separately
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
"Research note:
- Question: [the problem being evaluated]
- Sources: [links and access dates]
- Criteria: [your evaluation criteria]
- Findings and remaining uncertainties: [your notes]"
```

Later, ask a related research question and verify whether the client calls the memory tool and returns relevant context. Results depend on the client, model, and stored data.

## Best Practices

**Be intentional about what you store.** Not every search needs retention. Focus on storing insights that will be useful later: research findings, source collections, methodologies, and personal preferences. Storing trivial facts clutters your memory bank and makes retrieval less useful.

**Use consistent terminology.** If you call a topic "machine learning" in one search and "deep learning" in another, MemoraNexus's semantic search may miss the connection. Establish naming conventions and stick to them.

**Review and refine.** The console for your MemoraNexus deployment lets you browse your memory bank. Periodically review what you've stored. Delete outdated information (e.g., last year's benchmark data) and consolidate similar insights. A curated memory bank is more valuable than an exhaustive one.

**Structure multi-part findings.** When storing complex research (like technology comparisons), include context: what you were evaluating, the criteria, alternatives considered, and your conclusions. Future-you will thank present-you for the context.

**Cross-reference with other tools.** If using both ChatGPT and Perplexity on related tasks, store research context in a shared MemoraNexus bank (multi-bank mode) so both tools access the same knowledge base. This creates unified context across your workflow.

## Comparison with ChatGPT

Both clients may be used for research or conversation when they support the necessary connection. Their available features, account requirements, and limits can change; verify them in the current clients. A shared bank requires appropriate server-side authentication and authorization.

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
- Check whether your current client and account support the connector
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
- In Perplexity, explicitly ask MemoraNexus to store a specific research note
- Inspect server logs and the client tool response for authentication or processing errors

## Next Steps

1. Check whether your current client and account support the connector
2. Start and secure a MemoraNexus server you operate
3. Add the MemoraNexus connector to Perplexity
4. Set up your custom instructions
5. Store your first research finding
6. Start a related search and verify whether the client invokes recall and returns the stored research
7. Build the habit of storing meaningful research insights over time

Memory can help provide context across sessions when the client actually calls the tools and retrieves relevant information; validate the result for your deployment.
