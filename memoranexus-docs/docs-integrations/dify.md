---
sidebar_position: 33
title: "Dify Persistent Memory with MemoraNexus | Integration"
description: "Add persistent long-term memory to any Dify workflow with MemoraNexus. A plugin provides Retain, Recall, and Reflect tools — drop them into any chatflow or workflow alongside your other LLM, search, and tool nodes."
---

> **Deployment notice:** No MemoraNexus managed cloud, signup page, trusted public PyPI or npm registry, or hosted inference endpoint is configured. Use a server and credentials you operate. Marketplace publication and end-to-end Dify compatibility have not been verified.


# Dify

The [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) Dify plugin provides three tools — **Retain**, **Recall**, and **Reflect** — intended for use in [Dify](https://dify.ai) workflows, chatflows, and agent apps. Validate the integration in your own environment.

[View Changelog →](/changelog/integrations/dify)

## Why this matters

Dify provides a visual workflow builder and a tool/plugin ecosystem. MemoraNexus tools are intended to let a workflow:

- **Retain** selected support tickets, sales-call transcripts, or form submissions in a memory bank
- **Recall** relevant context before an LLM step so the model sees prior history
- **Reflect** to ask synthesizing questions ("What do we know about this customer?") inside a workflow

## Installation

The plugin source is in `memoranexus-integrations/dify`. Its `requirements.txt` names `memoranexus-sdk>=0.4.0`; because this project has no configured trusted public PyPI index, prepare that dependency and the other dependencies through a trusted source available to your Dify environment. The local packaging script creates an archive, but an archive alone does not establish installability. Marketplace publication, a downloadable `.difypkg`, and end-to-end compatibility with this MemoraNexus release have not been verified.

## Setup

:::note Deployment
No MemoraNexus hosted service or signup is configured. Use a server you operate and its explicitly configured credentials.
:::

1. Start a MemoraNexus server you operate and determine an API URL reachable from the Dify plugin. If Dify runs in a container, `localhost` refers to that container, not the host.
2. In Dify, configure **API URL** to that reachable server address. The plugin's `http://localhost:8888` default is only a local example; no hosted MemoraNexus cloud is configured.
3. Supply an **API Key** only if your deployment requires a bearer token. The default self-hosted server does not provide account authentication; configure appropriate access controls for your network.

The plugin checks `GET /health`, sending the bearer token when supplied. A successful health check alone does not prove the token is authorized for memory operations; verify those operations with the credentials and access controls used in your deployment.

## Tools

When a required field is missing or an SDK call raises an exception caught by the plugin, the tool returns an error text message instead of its usual JSON result. Inspect Retain's `success` and `bank_id`, Recall's `results` and `count`, or Reflect's `text` (which may be empty), and handle error text in the workflow. Whether Dify marks the node as failed must be verified with your Dify version; do not rely on node status alone.

### Retain

Store content in a bank. With the current repository SDK, this plugin calls synchronous `retain` and waits for the server's response; it does not set `retain_async` or return an asynchronous operation ID. When observations and automatic consolidation are enabled, their separate consolidation can run in the background after retain. The plugin's JSON response contains `success` and `bank_id`; its text message refers to one submitted item, not a count of extracted facts.

For this plugin, the server must use `MEMORANEXUS_API_RETAIN_BATCH_ENABLED=false` (the default). With `MEMORANEXUS_API_RETAIN_BATCH_ENABLED=true`, the server rejects synchronous Retain with HTTP 400. Coordinate any change to this server-wide setting with its operator.

The plugin configures a 30-second SDK request timeout. A timeout or error alone does not prove whether a write was committed; check the bank before retrying to avoid duplicate submissions.

| Field | Description |
|---|---|
| Bank ID | Required memory bank to store in. A missing bank may be created on the first retain if its ID is valid and any configured creation authorization permits it. |
| Content | Required free-text content to retain |
| Tags | Optional comma-separated tags |

### Recall

Search a bank for memories relevant to a query. The JSON response contains a `results` array and `count`, and the plugin also returns a text message.

| Field | Description |
|---|---|
| Bank ID | Required memory bank to search |
| Query | Required natural-language query |
| Budget | Optional `low` / `mid` / `high`; defaults to `mid` |
| Max Tokens | Optional fact-text token budget; defaults to `4096`. The plugin also treats `0` as `4096`. Other response fields are not counted, and a top fact may exceed the budget. |
| Tags | Optional comma-separated tag filter; the default `any` matching can also return untagged memories |

Tags and bank IDs select data; they are not an authorization boundary. Enforce access restrictions in the server or its surrounding infrastructure.

### Reflect

Get an LLM-synthesized answer over the bank. Returns `text`.

| Field | Description |
|---|---|
| Bank ID | Required memory bank |
| Query | Required question to answer |
| Budget | Optional `low` / `mid` / `high`; defaults to `low` |

Retain and Reflect may call a configured model and incur provider charges. Depending on deployment configuration, Recall may also use billed remote embedding, reranking, or decision-model services. Review generated results against their source data.

## Example workflows

The following are illustrative workflows. They require separately configured services and have not been verified end to end for this project.

**Customer-support assistant** — retain a resolved Zendesk ticket; for a new ticket, recall potentially relevant past issues and pass the context to an LLM node to draft a reply.

**Sales-call coach** — use a Gong webhook to send a call summary to Retain. Before a later call, Recall using the prospect's name and format relevant results into a preparation document.

**Knowledge-base agent** — retain selected document text, then use Recall in a Dify chatflow to provide potentially relevant memories. Evaluate coverage and accuracy for the application.

## Source

- GitHub: [`memoranexus-integrations/dify`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/dify)
