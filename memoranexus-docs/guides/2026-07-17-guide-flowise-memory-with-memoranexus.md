---
title: "Guide: Add Flowise Memory with MemoraNexus"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, flowise, agents, memory]
description: "Add Flowise memory with MemoraNexus using three Tool nodes — Retain, Recall, Reflect — so any chatflow or agent can store, recall, and reason over long-term memory."
image: /img/guides/guide-flowise-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


![Guide: Add Flowise Memory with MemoraNexus](/img/guides/guide-flowise-memory-with-memoranexus.svg)

If you want **Flowise memory with MemoraNexus**, the setup is three Tool nodes — **MemoraNexus Retain**, **MemoraNexus Recall**, and **MemoraNexus Reflect** — that drop into any chatflow or agent flow alongside your other LangChain tools. Each node returns a LangChain `DynamicStructuredTool`, so it slots into any agent that accepts tools, and together they give a flow long-term memory across sessions instead of staying stateless.

This is a good fit for Flowise because Flowise is the LangChain-derived visual builder, and its agents already know how to call tools. You attach the memory nodes, share one MemoraNexus credential across them, and the agent learns to recall context before answering and retain it after meaningful exchanges. A Default Bank ID selects a memory bank; enforce user or session access separately in your deployment.

This guide walks through copying the nodes into a Flowise checkout, creating the MemoraNexus credential, wiring the three tools into a conversational agent, and a quick verification flow so you can confirm memory is actually being used. Keep the [docs home](/) and the [quickstart guide](/developer/api/quickstart) nearby while you work.

<!-- truncate -->

> **Quick answer**
>
> 1. Copy the MemoraNexus Retain, Recall, and Reflect nodes plus the credential class into a Flowise checkout, then `pnpm add memoranexus-sdk`, `pnpm install`, `pnpm build`, `pnpm start`.
> 2. Create a **MemoraNexus API** credential with your server URL and, if required by the operator, a bearer token.
> 3. Attach the three tool nodes to a Conversational Agent, all sharing that credential.
> 4. Set a Default Bank ID like `user-${sessionId}` on each node so memory is per user.
> 5. Verify that a later turn recalls what an earlier one stored.

## Prerequisites

Before you start, make sure you have:

- A Flowise checkout you can build and run locally (`git clone` of `FlowiseAI/Flowise`)
- `pnpm` available to build and run Flowise
- A reachable MemoraNexus server you operate
- A bearer token from your server operator if your deployment requires authentication

## Step 1: Copy the nodes into a Flowise checkout

Flowise distributes nodes only inside its main monorepo, so installation today means using a Flowise checkout with the MemoraNexus nodes copied in. The user-facing distribution will be the upstream PR to `FlowiseAI/Flowise`.

```bash
git clone https://github.com/FlowiseAI/Flowise.git
cd Flowise

# Copy the three tool nodes
cp -r /path/to/memoranexus/memoranexus-integrations/flowise/nodes/tools/MemoraNexus* \
  packages/components/nodes/tools/

# Copy the credential class
cp /path/to/memoranexus/memoranexus-integrations/flowise/credentials/MemoraNexusApi.credential.ts \
  packages/components/credentials/

# Add the client dep
cd packages/components && pnpm add memoranexus-sdk
cd ../.. && pnpm install && pnpm build
pnpm start  # opens http://localhost:3000
```

Once Flowise starts, the three MemoraNexus tool nodes are available in the node palette alongside your other tools.

## Step 2: Create the MemoraNexus credential

In Flowise, create a new credential of type **MemoraNexus API**:

- **API URL** — use the server address reachable from Flowise; `http://localhost:8888` is only a local example.
- **API Key** — provide a token only if your server operator requires authentication.

Configure the endpoint of a MemoraNexus server you operate. Supply credentials only if that server requires them.

## Step 3: Attach the three tools to an agent

Each MemoraNexus tool node returns a LangChain `DynamicStructuredTool`, so it slots into any Flowise agent that accepts tools. A typical conversational support agent recipe:

1. **ChatOpenAI** (or any chat LLM)
2. A **Conversational Agent** with three tools attached: MemoraNexus Retain + MemoraNexus Recall + MemoraNexus Reflect, all sharing the same MemoraNexus API credential
3. Set the **Default Bank ID** to something like `user-${sessionId}` on each tool
4. The agent learns to call Recall before answering and Retain after meaningful exchanges. Use Reflect for "what do we know about this user?" prompts.

## What each tool does

The three nodes map to MemoraNexus's core memory operations, and the agent passes the input fields at call time:

- **MemoraNexus Retain** stores free-text content in a memory bank; MemoraNexus extracts facts asynchronously after the call returns. The node has a **Default Bank ID** field, and the agent passes `bankId`, `content`, and optional `tags`.
- **MemoraNexus Recall** searches a bank for memories relevant to a query and returns ranked results. It has **Default Bank ID** and **Default Budget** (`low` / `mid` / `high`) fields, and the agent passes `bankId`, `query`, and optional `budget`, `maxTokens`, `tags`.
- **MemoraNexus Reflect** returns an LLM-synthesized answer over the bank. It has **Default Bank ID** and **Default Budget** fields, and the agent passes `bankId`, `query`, and optional `budget`.

The Default Bank ID on each node is used when the agent doesn't pass its own `bankId`. For lower-level behavior, read [MemoraNexus's recall API](/developer/api/recall) and [MemoraNexus's retain API](/developer/api/retain).

## Verify that memory is working

A good test sequence is:

1. run a chatflow with all three MemoraNexus tools attached and a Default Bank ID set
2. tell the agent something it should remember (a preference, a decision, a fact)
3. let the agent call Retain on that exchange
4. start a new turn or session against the same bank
5. ask about the earlier detail so the agent calls Recall

For example:

- turn one tells the agent the user prefers concise answers in Rust
- a later turn asks the agent how it should format code for this user

If the agent surfaces the earlier preference through Recall, the setup is working. You can also use Reflect to ask a synthesizing question like "what do we know about this user?"

## Common mistakes

### Nodes not sharing a credential

All three tool nodes should point at the same MemoraNexus API credential. If one uses a different credential or URL, it may write to or read from a different backend.

### Bank IDs that don't line up

Retain and Recall have to target the same bank for memory to carry over. If Retain writes to one Default Bank ID and Recall reads from another, the earlier context won't surface.

### Testing recall before retain runs

MemoraNexus extracts facts asynchronously after Retain returns. If you recall immediately, the newest content may not be fully processed yet.

### Expecting memory without attaching the tools

Flowise chatflows are stateless across sessions on their own. The memory only exists once the MemoraNexus tool nodes are attached and the agent actually calls them.

## FAQ

### Do I need MemoraNexus Cloud?

No. A self-hosted MemoraNexus server works too — set the credential's API URL to your self-hosted URL. The API Key is optional for self-hosted unauthenticated instances.

### How is memory scoped?

Per bank. Set a Default Bank ID on each node — a bank ID selects the data; configure access controls separately.

### What's the difference between Recall and Reflect?

Recall searches the bank and returns ranked results for the agent to read. Reflect returns a single LLM-synthesized answer over the bank, which is better for questions like "what do we know about this customer?"

### Why copy the nodes instead of installing a package?

Flowise distributes nodes only inside its main monorepo, so today you copy the nodes into a Flowise checkout. The user-facing distribution will be an upstream PR to `FlowiseAI/Flowise`.

## Next Steps

- Start and secure a server you operate
- Read the [full MemoraNexus docs](/)
- Follow the [quickstart guide](/developer/api/quickstart)
- Review [MemoraNexus's recall API](/developer/api/recall)
- Review [MemoraNexus's retain API](/developer/api/retain)
- Read the [Flowise integration docs](/sdks/integrations/flowise)
