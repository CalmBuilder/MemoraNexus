---
title: "Guide: Add Dify Memory with MemoraNexus"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, dify, agents, memory]
description: "Add Dify memory with MemoraNexus using a plugin that adds Retain, Recall, and Reflect tools you can drop into any Dify workflow, chatflow, or agent app."
image: /img/guides/guide-dify-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


![Guide: Add Dify Memory with MemoraNexus](/img/guides/guide-dify-memory-with-memoranexus.svg)

If you want **Dify memory with MemoraNexus**, the cleanest setup is the MemoraNexus Dify plugin. It adds three tools — Retain, Recall, and Reflect — that drop into any Dify workflow alongside your other LLM, search, and tool nodes. That gives Dify long-term memory across runs instead of forcing every workflow execution to start stateless.

This is a good fit for Dify because Dify is a visual workflow builder with a growing tool and plugin ecosystem, but its workflows are stateless across runs by default. The plugin uses the same node model as everything else in Dify: you place a Retain node to store content, a Recall node to pull relevant context before an LLM step, or a Reflect node to ask a synthesizing question over a bank.

This guide walks through installing the plugin, adding your MemoraNexus credentials, wiring the three tools into a workflow, and a quick verification flow so you can confirm memory is actually being used. Keep the [docs home](/) and the [quickstart guide](/developer/api/quickstart) nearby while you work.

<!-- truncate -->

> **Quick answer**
>
> 1. Build and validate the plugin source in `memoranexus-integrations/dify` for your Dify environment.
> 2. Open the MemoraNexus plugin and add your **API URL** and **API Key** credentials.
> 3. Add a **Recall** node before an LLM step to pull relevant context.
> 4. Add a **Retain** node to store new content into a bank.
> 5. Verify that a later run recalls what an earlier one stored.

## Prerequisites

Before you start, make sure you have:

- A Dify instance where you can install plugins and build workflows
- A reachable MemoraNexus server you operate
- A bearer token from your server operator if your deployment requires authentication

## Step 1: Install the plugin

The source is in `memoranexus-integrations/dify`. Build and install it for your Dify environment. Marketplace publication, a downloadable `.difypkg`, and end-to-end compatibility with this release have not been verified.

## Step 2: Add your MemoraNexus credentials

Open the MemoraNexus plugin and add credentials:

- **API URL** — use the server address reachable from Dify; `http://localhost:8888` is a local example and refers to Dify’s container when Dify runs in one.
- **API Key** — provide a token only if your server operator requires authentication.

No managed account or key service is configured. The default local server has no account authentication; configure network access controls appropriate to your deployment.

## Step 3: Wire the tools into a workflow

The plugin gives you three tools you place like any other Dify node.

- **Retain** — store free-text content in a bank. Fields are **Bank ID** (the memory bank to store in, auto-created on first use), **Content** (the free-text to retain), and optional **Tags** (comma-separated). MemoraNexus extracts facts asynchronously after the call returns.
- **Recall** — search a bank for memories relevant to a query. Fields are **Bank ID**, **Query** (natural language), **Budget** (`low` / `mid` / `high`), **Max Tokens** (cap on returned tokens), and optional **Tags**. It returns a `results` array.
- **Reflect** — get an LLM-synthesized answer over the bank. Fields are **Bank ID**, **Query** (the question to answer), and **Budget** (`low` / `mid` / `high`). It returns a `text` field.

A typical shape is a **Recall** node before an LLM step to surface prior history, then a **Retain** node after the run to store the new content back into the same bank.

For lower-level behavior, read [MemoraNexus's recall API](/developer/api/recall) and [MemoraNexus's retain API](/developer/api/retain).

## What you get

Because the tools are ordinary Dify nodes, you can drop memory into chatflows, workflows, and agent apps without leaving the visual builder:

- **Customer-support assistant** — every closed ticket retains the resolution. Every new ticket starts with a Recall against the bank to surface similar past issues, then passes that context to your LLM node to draft the first reply.
- **Sales-call coach** — a call summary is retained after each call. Before the next prep call, a Recall on the prospect's name pulls every prior touchpoint into the daily prep doc.
- **Knowledge-base agent** — uploaded documents are retained, and the chatflow uses Recall instead of vector-DB-only retrieval to get fact-extracted, deduplicated, time-aware results.

## Verify that memory is working

A good test sequence is:

1. run a workflow that ends with a **Retain** node writing to a bank
2. store a distinctive fact — for example a decision or a customer detail
3. run a second workflow with a **Recall** node reading the same **Bank ID**
4. query for the earlier fact
5. confirm the earlier fact appears in the `results` array

If the Recall node surfaces what the earlier run stored, the setup is working.

## Common mistakes

### Mismatched Bank IDs

Recall and Retain only share memory when they use the same **Bank ID**. If a later Recall returns nothing, check that it points at the bank the earlier Retain wrote to.

### Testing Recall immediately after Retain

Retain extracts facts asynchronously after the call returns. If you Recall the instant a Retain finishes, the facts may not be searchable yet.

### Missing or wrong credentials

If the tools error, confirm that the **API URL** is reachable from Dify and any token required by your deployment is set.

### Treating Reflect like Recall

Recall returns a `results` array of memories; Reflect returns a synthesized `text` answer. Use Recall to feed an LLM step and Reflect when you want the synthesized answer directly.

## FAQ

### Do I need MemoraNexus Cloud?

No. A self-hosted MemoraNexus server works too — point the plugin's **API URL** at it, and the API key is optional for unauthenticated instances.

### Where does the plugin appear in Dify?

After install, the **MemoraNexus** plugin shows up under **Tools** in the workflow editor.

### How is memory scoped?

By **Bank ID**. Each bank is an isolated memory store, and you choose which bank each tool node reads from or writes to.

### Which tool should I use?

Use **Retain** to store content, **Recall** to pull relevant memories before an LLM step, and **Reflect** to get an LLM-synthesized answer over a bank.

## Next Steps

- Start and secure a server you operate
- Read the [full MemoraNexus docs](/)
- Follow the [quickstart guide](/developer/api/quickstart)
- Review [MemoraNexus's recall API](/developer/api/recall)
- Review [MemoraNexus's retain API](/developer/api/retain)
- Read the [Dify integration docs](/sdks/integrations/dify)
