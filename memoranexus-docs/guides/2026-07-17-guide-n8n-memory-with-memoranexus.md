---
title: "Guide: Add n8n Memory with MemoraNexus"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, n8n, automation, memory]
description: "Add n8n memory with MemoraNexus using the @memoranexus/n8n-nodes-memoranexus community node, so any workflow can retain, recall, and reflect on long-term memory alongside your other n8n integrations."
image: /img/guides/guide-n8n-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


![Guide: Add n8n Memory with MemoraNexus](/img/guides/guide-n8n-memory-with-memoranexus.svg)

If you want **n8n memory with MemoraNexus**, the cleanest setup is the `@memoranexus/n8n-nodes-memoranexus` community node. It adds a single **MemoraNexus** node with three operations — **Retain**, **Recall**, and **Reflect** — that you drop into any workflow next to your existing Slack, Sheets, OpenAI, and other nodes. That gives your automations long-term memory instead of starting every run stateless.

This is a good fit for n8n because n8n is the connective tissue of automation: triggers from Gmail, Slack, Sheets, Stripe, and Notion, with actions across hundreds of apps. Until now each workflow run has been stateless. With the MemoraNexus node you retain facts as they emerge in a workflow, recall relevant context before an LLM step, and reflect to get a synthesized answer over everything a bank has learned.

This guide walks through installing the community node, creating a MemoraNexus API credential, using each operation, and a quick verification flow so you can confirm memory is actually being used. Keep the [docs home](/) and the [quickstart guide](/developer/api/quickstart) nearby while you work.

<!-- truncate -->

> **Quick answer**
>
> 1. Build and validate the integration source in `memoranexus-integrations/n8n`; the branded package is not published.
> 2. Configure a server you operate and ensure n8n can reach it.
> 3. Create a **MemoraNexus API** credential with that URL and an operator-provided token only if required.
> 4. Add a **MemoraNexus** node and pick an operation — Retain, Recall, or Reflect — with a Bank ID.
> 5. Verify that a later run recalls what an earlier run retained.

## Prerequisites

Before you start, make sure you have:

- A running n8n instance (Cloud or self-hosted)
- A reachable MemoraNexus server you operate
- A bearer token from your server operator if your deployment requires authentication

## Step 1: Install the community node

The integration source is in `memoranexus-integrations/n8n`. The branded npm package is not published, and installation with n8n has not been validated for this release. Build and verify the source in your own n8n environment before proceeding.

## Step 2: Create a MemoraNexus API credential

In n8n, create a new **MemoraNexus API** credential:

- **API URL**: the address of your server, reachable from n8n. `http://localhost:8888` is only a local example; inside a container it points to that container.
- **API Key**: leave blank unless your server operator provides a token for authentication.

The credential uses the bearer token if configured and can be tested against the server’s `/health` endpoint.

No managed account or key service is configured. The default local server has no account authentication; configure network access controls appropriate to your deployment.

## Step 3: Add a MemoraNexus node and pick an operation

Add a **MemoraNexus** node to your workflow, select the credential you created, and choose one of the three operations. Every operation takes a **Bank ID** — a bank is created on first use if it does not exist, so you can name it after a user, a customer, or a workflow.

### Retain

Store content in a bank. MemoraNexus extracts structured facts asynchronously after the call returns.

| Field | Description |
|---|---|
| Bank ID | The memory bank to store in (auto-created on first use) |
| Content | Free text to retain |
| Tags | Comma-separated tags applied to the stored memory (for example `user:alex,scope:profile`) |

### Recall

Search a bank for memories relevant to a query. Returns a `results` array.

| Field | Description |
|---|---|
| Bank ID | Memory bank to search |
| Query | Natural-language query |
| Budget | `low` / `mid` / `high` — controls how exhaustive the retrieval is (defaults to `mid`) |
| Max Tokens | Maximum tokens of memory to return (defaults to `4096`) |
| Tags Filter | Comma-separated tags to filter recall (leave blank for no filter) |

### Reflect

Get an LLM-synthesized answer over the bank's accumulated knowledge. Returns `text`.

| Field | Description |
|---|---|
| Bank ID | Memory bank to reflect on |
| Query | Question to answer using the bank's memories |
| Budget | `low` / `mid` / `high` (defaults to `mid`) |

## What you get

The historical integration uses n8n’s HTTP helper; compatibility with your n8n environment must be validated. Because the three operations are ordinary n8n nodes, you can wire them anywhere in a workflow:

- **Retain** every closed support ticket, sales-call summary, or form submission into a bank
- **Recall** relevant context before an OpenAI, Anthropic, or Cohere step so the LLM sees prior history
- **Reflect** to ask a synthesizing question ("What do we know about this customer?") right inside a workflow

For lower-level behavior, read [MemoraNexus's recall API](/developer/api/recall) and [MemoraNexus's retain API](/developer/api/retain).

## Verify that memory is working

A good test sequence is:

1. add a **MemoraNexus** node set to **Retain**, with a Bank ID like `demo-bank` and some Content
2. run the workflow so the content is retained
3. add a second **MemoraNexus** node set to **Recall**, pointed at the same Bank ID
4. give it a Query that relates to what you retained
5. run it and check the `results` array

For example, retain a note about a customer's plan, then recall on the customer's name in a later run. If the recall surfaces the earlier note, the setup is working.

## Common mistakes

### Forgetting to restart n8n after install

The **MemoraNexus** node only appears in the node panel after you restart n8n following the community-node install.

### Mismatched Bank IDs

Retain and Recall must use the same Bank ID to see the same memory. A typo creates a new, empty bank on first use rather than erroring.

### Testing recall too early

MemoraNexus extracts facts asynchronously after a Retain call returns. If you recall immediately, the just-retained content may not be fully processed yet.

### Wrong API URL for self-hosted

Set the API URL to your reachable deployment and leave the API Key blank only if that deployment does not require authentication.

## FAQ

### Do I need MemoraNexus Cloud?

No. A self-hosted MemoraNexus server works too — set the credential's API URL to your deployment, and leave the API Key blank if it is unauthenticated.

### Where do I install the node?

The source is in `memoranexus-integrations/n8n`. A branded package has not been published; integration installation must be validated in your environment.

### How is memory scoped?

By Bank ID. Each operation takes a Bank ID, and a bank is created on first use, so you can isolate memory per user, customer, or workflow.

### What can I build with it?

Anything that benefits from persistent context — a customer-support assistant that recalls similar past tickets, a sales-call coach that pulls prior touchpoints, or a Slack bot that remembers conversations across sessions.

## Next Steps

- Start and secure a server you operate
- Read the [full MemoraNexus docs](/)
- Follow the [quickstart guide](/developer/api/quickstart)
- Review [MemoraNexus's recall API](/developer/api/recall)
- Review [MemoraNexus's retain API](/developer/api/retain)
- Read the [n8n integration docs](/sdks/integrations/n8n)
