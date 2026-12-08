---
sidebar_position: 23
title: "Flowise Persistent Memory with MemoraNexus | Integration"
description: "Add persistent long-term memory to any Flowise chatflow or agent with MemoraNexus. Three Tool nodes — Retain, Recall, Reflect — drop into any flow alongside your other LangChain tools."
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

# Flowise

Persistent memory for [Flowise](https://flowiseai.com) chatflows and agents via [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). Three Tool nodes — **MemoraNexus Retain**, **MemoraNexus Recall**, **MemoraNexus Reflect** — drop into any flow alongside your other LangChain tools.

[View Changelog →](/changelog/integrations/flowise)

## Why this matters

Flowise is the LangChain-derived visual builder for non-developers and developers alike. Until now, Flowise chatflows have been **stateless across sessions**. With MemoraNexus tool nodes you can:

- **Retain** every closed conversation, support ticket, or form submission into a memory bank
- **Recall** relevant context before an LLM step so the model sees prior history
- **Reflect** to ask synthesizing questions ("What do we know about this customer?") inside a flow

## Installation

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

## Setup

1. Start your own MemoraNexus server, for example with `./app.sh start` from the repository root.
2. In Flowise create a credential of type **MemoraNexus API** and enter the server URL, such as `http://localhost:8888` when Flowise and MemoraNexus share the same host.
3. Supply an API key only if your deployment requires one. The default local setup has no managed cloud signup or key-creation service.


## Tools

Each MemoraNexus tool node returns a LangChain `DynamicStructuredTool`, so it slots into any agent that accepts tools.

### MemoraNexus Retain

Stores content in a memory bank. MemoraNexus extracts facts asynchronously after the call returns.

| Field | Description |
|---|---|
| Default Bank ID | Memory bank to retain into when the agent doesn't pass one |

Tool input schema (the agent passes these): `bankId`, `content`, optional `tags`.

### MemoraNexus Recall

Searches a bank for memories relevant to a query. Returns ranked results.

| Field | Description |
|---|---|
| Default Bank ID | Memory bank to search when the agent doesn't pass one |
| Default Budget | `low` / `mid` / `high` |

Tool input schema: `bankId`, `query`, optional `budget`, `maxTokens`, `tags`.

### MemoraNexus Reflect

Returns an LLM-synthesized answer over the bank.

| Field | Description |
|---|---|
| Default Bank ID | Memory bank to reflect on when the agent doesn't pass one |
| Default Budget | `low` / `mid` / `high` |

Tool input schema: `bankId`, `query`, optional `budget`.

## Example chatflow

**Conversational support agent**

1. **ChatOpenAI** (or any chat LLM)
2. **Conversational Agent** with three tools attached: MemoraNexus Retain + MemoraNexus Recall + MemoraNexus Reflect, all sharing the same `memoranexusApi` credential
3. Set Default Bank ID to something like `user-${sessionId}` on each tool
4. The agent learns to call Recall before answering and Retain after meaningful exchanges. Use Reflect for "what do we know about this user?" prompts.

## Source

- GitHub: [`memoranexus-integrations/flowise`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/flowise)
