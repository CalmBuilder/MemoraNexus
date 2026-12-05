---
sidebar_position: 33
title: "Dify Persistent Memory with MemoraNexus | Integration"
description: "Add persistent long-term memory to any Dify workflow with MemoraNexus. A plugin provides Retain, Recall, and Reflect tools — drop them into any chatflow or workflow alongside your other LLM, search, and tool nodes."
---

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


# Dify

Persistent memory for [Dify](https://dify.ai) workflows via [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). The MemoraNexus Dify plugin adds three tools — **Retain**, **Recall**, **Reflect** — that work alongside any other Dify node in workflows, chatflows, and agent apps.

[View Changelog →](/changelog/integrations/dify)

## Why this matters

Dify is one of the most popular open-source LLM app platforms — visual workflow builder, prompt management, and a growing tool/plugin ecosystem. Until now, Dify workflows have been **stateless across runs**. With MemoraNexus tools you can:

- **Retain** every closed support ticket, sales-call transcript, or form submission into a memory bank
- **Recall** relevant context before an LLM step so the model sees prior history
- **Reflect** to ask synthesizing questions ("What do we know about this customer?") inside a workflow

## Installation

The plugin source is in `memoranexus-integrations/dify`. Build and install it according to your Dify environment. Marketplace publication, a downloadable `.difypkg`, and end-to-end compatibility with this MemoraNexus release have not been verified.

## Setup

:::note Deployment
No MemoraNexus hosted service or signup is configured. Use a server you operate and its explicitly configured credentials.
:::

1. Start a MemoraNexus server you operate and determine an API URL reachable from the Dify plugin. If Dify runs in a container, `localhost` refers to that container, not the host.
2. In Dify, configure **API URL** to that reachable server address. The plugin's `http://localhost:8888` default is only a local example; no hosted MemoraNexus cloud is configured.
3. Supply an **API Key** only if your deployment requires a bearer token. The default self-hosted server does not provide account authentication; configure appropriate access controls for your network.

## Tools

### Retain

Store content in a bank. MemoraNexus extracts facts asynchronously after the call returns.

| Field | Description |
|---|---|
| Bank ID | Memory bank to store in (auto-created on first use) |
| Content | Free-text content to retain |
| Tags | Optional comma-separated tags |

### Recall

Search a bank for memories relevant to a query. Returns a `results` array.

| Field | Description |
|---|---|
| Bank ID | Memory bank to search |
| Query | Natural-language query |
| Budget | `low` / `mid` / `high` |
| Max Tokens | Cap on returned tokens |
| Tags | Optional tag filter (comma-separated) |

### Reflect

Get an LLM-synthesized answer over the bank. Returns `text`.

| Field | Description |
|---|---|
| Bank ID | Memory bank |
| Query | Question to answer |
| Budget | `low` / `mid` / `high` |

## Example workflows

**Customer-support assistant** — every closed Zendesk ticket retains the resolution. Every new ticket starts with a Recall against the bank to surface similar past issues, then passes that context to OpenAI/Anthropic to draft the first reply.

**Sales-call coach** — Gong webhook → MemoraNexus Retain (call summary). Before each next prep call, Recall on the prospect's name to pull every prior touchpoint, then format into the daily prep doc.

**Knowledge-base agent** — every uploaded document is chunked and retained. The Dify chatflow uses Recall instead of vector-DB-only retrieval, getting fact-extracted, deduplicated, time-aware results.

## Source

- GitHub: [`memoranexus-integrations/dify`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/dify)
