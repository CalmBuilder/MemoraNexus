---
sidebar_position: 32
title: "n8n Persistent Memory with MemoraNexus | Integration"
description: "Add persistent long-term memory to any n8n workflow with MemoraNexus. A community node provides Retain, Recall, and Reflect operations — drop them into any workflow alongside Slack, Sheets, OpenAI, and 400+ other integrations."
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.



# n8n

Persistent memory for [n8n](https://n8n.io) workflows via [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). The `@memoranexus/n8n-nodes-memoranexus` community node package adds three operations — **Retain**, **Recall**, **Reflect** — that work alongside any other n8n node.

[View Changelog →](/changelog/integrations/n8n)

## Why this matters

n8n is the connective tissue of automation: triggers from Gmail, Slack, Sheets, Stripe, Notion; actions across 400+ apps. Until now it has been **stateless** — every workflow run starts fresh. With MemoraNexus nodes you can:

- **Retain** every closed support ticket, sales-call summary, or form submission into a memory bank
- **Recall** relevant context before an OpenAI / Anthropic / Cohere step so the LLM sees prior history
- **Reflect** to ask synthesizing questions ("What do we know about this customer?") right inside a workflow

## Installation

The integration source is in `memoranexus-integrations/n8n`. The MemoraNexus-branded npm package is not published, and installing or running this integration has not yet been validated for this release. Build and validate the source in your own n8n environment before use.

## Setup

:::note Deployment
No MemoraNexus hosted service or signup is configured. Use a server you operate and its explicitly configured credentials.
:::

1. Start a MemoraNexus server you operate and determine an API URL reachable from n8n. If n8n runs in a container, `localhost` means that container.
2. Create a **MemoraNexus API** credential in n8n with that URL and, if your deployment requires one, a bearer token provided by its operator. The default server has no account authentication; configure appropriate access controls.

## Operations

### Retain

Store content in a bank. The node does not set `async`, so the API uses its synchronous default and waits for the retain operation. When `MEMORANEXUS_API_RETAIN_BATCH_ENABLED=true`, the API requires asynchronous requests and rejects this node's Retain request with HTTP 400. Whether facts are extracted depends on the server's configured extraction mode and model.

| Field | Description |
|---|---|
| Bank ID | Memory bank to store in; creation on first retain requires a valid ID and permission |
| Content | Free text to retain |
| Tags | Comma-separated tags |

### Recall

Search a bank for memories relevant to a query. Returns a `results` array.

| Field | Description |
|---|---|
| Bank ID | Memory bank to search |
| Query | Natural-language query |
| Budget | `low` / `mid` / `high` |
| Max Tokens | Target budget for returned memory tokens; a first result may exceed it |
| Tags Filter | Optional tag filter; the API's default `any` mode can also return untagged memories, and this node exposes no strict mode |

### Reflect

Get an LLM-synthesized answer over the bank. Returns `text`. A working model is required; Reflect fails when its effective provider is `none`.

| Field | Description |
|---|---|
| Bank ID | Memory bank |
| Query | Question to answer |
| Budget | `low` / `mid` / `high`; controls retrieval and reflection work, default `mid` |

If n8n's **Continue On Fail** option is enabled, a failed item can contain an `error` field instead of a successful API response. Handle that branch before using `results` or `text`.

## Example workflows

**Customer-support assistant** — every closed Zendesk ticket retains the resolution. Every new ticket starts with a recall against the bank to surface similar past issues, then passes that context to OpenAI to draft the first reply.

**Sales-call coach** — Gong webhook → MemoraNexus Retain (call summary). Before each next prep call, recall on the prospect's name to pull every prior touchpoint, then format into the daily prep doc.

**Personal Slack bot** — Slack DM trigger → MemoraNexus Recall on the user's question → OpenAI for the answer → Slack reply. Add a Retain step if the conversation should be saved, and configure user isolation and access controls.

## Source

- npm: `@memoranexus/n8n-nodes-memoranexus` (not configured)
- GitHub: [`memoranexus-integrations/n8n`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/n8n)
