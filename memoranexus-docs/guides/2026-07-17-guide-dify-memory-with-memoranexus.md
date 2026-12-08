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

The MemoraNexus Dify plugin provides three tools — Retain, Recall, and Reflect — intended to connect Dify workflows to a memory server you operate. Marketplace publication and end-to-end compatibility with this project have not been verified; validate the integration in your own environment.

Dify provides a visual workflow builder and a tool and plugin ecosystem. The intended use is to place a Retain node to store content, a Recall node to retrieve potentially relevant context before an LLM step, or a Reflect node to ask a synthesizing question over a bank.

This guide walks through installing the plugin, adding your MemoraNexus credentials, wiring the three tools into a workflow, and a quick verification flow so you can confirm memory is actually being used. Keep the [docs home](/) and the [quickstart guide](/developer/api/quickstart) nearby while you work.

<!-- truncate -->

> **Quick answer**
>
> 1. Build and validate the plugin source in `memoranexus-integrations/dify` for your Dify environment.
> 2. Open the MemoraNexus plugin and add your **API URL** and, if required by your deployment, an **API Key**.
> 3. Add a **Recall** node before an LLM step to pull relevant context.
> 4. Add a **Retain** node to store new content into a bank.
> 5. Verify that a later run recalls what an earlier one stored.

## Prerequisites

Before you start, make sure you have:

- A Dify instance where you can install plugins and build workflows
- A reachable MemoraNexus server you operate
- A bearer token from your server operator if your deployment requires authentication

## Step 1: Install the plugin

The source is in `memoranexus-integrations/dify`. Its `requirements.txt` names `memoranexus-sdk>=0.4.0`; this project has not configured a trusted public PyPI index, so prepare the dependencies through a trusted source available to your Dify environment. Build and install it for that environment. The packaging script creates an archive, but that alone does not establish installability. Marketplace publication, a downloadable `.difypkg`, and end-to-end compatibility with this release have not been verified.

## Step 2: Add your MemoraNexus credentials

Open the MemoraNexus plugin and add credentials:

- **API URL** — use the server address reachable from Dify; `http://localhost:8888` is a local example and refers to Dify’s container when Dify runs in one.
- **API Key** — provide a token only if your server operator requires authentication.

No managed account or key service is configured. The default local server has no account authentication; configure network access controls appropriate to your deployment.

The plugin checks `GET /health` with the configured bearer token, if any. A successful health check does not prove the token is authorized for memory operations; verify those operations with your deployed access controls.

## Step 3: Wire the tools into a workflow

The plugin defines three tools for use in Dify workflows:

- **Retain** — store free-text content in a bank. Fields are **Bank ID**, **Content**, and optional comma-separated **Tags**. A missing bank may be created on the first retain if its ID is valid and configured creation authorization permits it. With the current repository SDK, the plugin calls synchronous retain and waits for the server's response; it does not return an asynchronous operation ID. Observation consolidation may run separately in the background when enabled.
- **Recall** — search a bank for memories relevant to a query. Fields are **Bank ID**, **Query**, **Budget** (`low` / `mid` / `high`, default `mid`), **Max Tokens** (fact-text budget, default `4096`), and optional comma-separated **Tags**. The plugin treats `0` as the default token budget. Its default `any` tag matching may also return untagged memories. It returns `results` and `count`.
- **Reflect** — get an LLM-synthesized answer over the bank. Fields are **Bank ID**, **Query**, and **Budget** (`low` / `mid` / `high`, default `low`). It returns a `text` field.

The SDK request timeout configured by the plugin is 30 seconds. Check whether a write was committed before retrying a timed-out or failed Retain; bank IDs and tags select data but do not enforce authorization. Retain and Reflect may incur model-provider charges. Depending on deployment configuration, Recall may also use billed remote embedding, reranking, or decision-model services.

For Retain, the server must use `MEMORANEXUS_API_RETAIN_BATCH_ENABLED=false` (the default). The server rejects synchronous Retain with HTTP 400 when that setting is `true`. Coordinate any change to this server-wide setting with its operator.

If a required field is missing or an SDK call raises an exception caught by a tool, the plugin returns error text instead of its usual JSON result. Inspect Retain's `success` and `bank_id`, Recall's `results` and `count`, or Reflect's `text` (which may be empty), and handle errors in the workflow. Test whether your Dify version marks the node as failed; do not rely on node status alone.

A typical shape is a **Recall** node before an LLM step to surface prior history, then a **Retain** node after the run to store the new content back into the same bank.

For lower-level behavior, read [MemoraNexus's recall API](/developer/api/recall) and [MemoraNexus's retain API](/developer/api/retain).

## What you get

The following are illustrative examples requiring separate services and configuration; they have not been verified end to end for this project:

- **Customer-support assistant** — retain a resolved ticket, then recall potentially relevant prior issues for an LLM node drafting a new reply.
- **Sales-call coach** — retain a call summary and recall relevant results when preparing for a later call.
- **Knowledge-base agent** — retain selected document text and use Recall to provide potentially relevant memories; evaluate coverage and accuracy for the application.

## Verify that memory is working

A good test sequence is:

1. run a workflow that ends with a **Retain** node writing to a bank
2. store a distinctive fact — for example a decision or a customer detail
3. run a second workflow with a **Recall** node reading the same **Bank ID**
4. query for the earlier fact
5. confirm the earlier fact appears in the `results` array

If the Recall node surfaces what the earlier run stored, this verifies that example's write/read path in your environment. Test permissions and other application scenarios separately.

## Common mistakes

### Mismatched Bank IDs

Recall and Retain must use the same reachable server and **Bank ID**, with credentials authorized for both operations. If a later Recall returns nothing, check its server, bank and access settings.

### Testing Recall immediately after Retain

The current plugin waits for its synchronous Retain response; observation consolidation may continue separately when enabled. Successful Retain does not guarantee a particular Recall query will return every relevant fact. Inspect the Retain result, bank, query and Recall settings. If a request times out, check whether the write committed before retrying.

### Missing or wrong credentials

If the tools error, confirm that the **API URL** is reachable from Dify and any token required by your deployment is set.

### Treating Reflect like Recall

Recall returns a `results` array of memories; Reflect returns a synthesized `text` answer. Use Recall to feed an LLM step and Reflect when you want the synthesized answer directly.

## FAQ

### Do I need MemoraNexus Cloud?

No managed cloud is configured. Use a self-hosted MemoraNexus server reachable at the plugin's **API URL**; the API key is optional when that deployment does not require a bearer token. Validate the integration in your own environment.

### Where does the plugin appear in Dify?

If your Dify environment accepts the plugin, look for **MemoraNexus** under **Tools** in its workflow editor. The exact installation and interface have not been verified for this project.

### How is memory scoped?

The **Bank ID** selects the memory store each tool reads or writes. A bank ID or tag is not an authorization boundary; configure access restrictions separately.

### Which tool should I use?

Use **Retain** to store content, **Recall** to pull relevant memories before an LLM step, and **Reflect** to get an LLM-synthesized answer over a bank.

## Next Steps

- Start and secure a server you operate
- Read the [full MemoraNexus docs](/)
- Follow the [quickstart guide](/developer/api/quickstart)
- Review [MemoraNexus's recall API](/developer/api/recall)
- Review [MemoraNexus's retain API](/developer/api/retain)
- Read the [Dify integration docs](/sdks/integrations/dify)
