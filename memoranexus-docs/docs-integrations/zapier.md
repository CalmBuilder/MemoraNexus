---
sidebar_position: 36
title: "Zapier Persistent Memory with MemoraNexus | Integration"
description: "Add long-term memory to your Zaps with MemoraNexus. Retain, Recall, and Reflect actions plus instant memory-event triggers connect MemoraNexus to 7,000+ apps."
---

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


# Zapier

Long-term agent memory for [Zapier](https://zapier.com) via [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). The MemoraNexus Zapier app adds three actions — **Retain**, **Recall**, **Reflect** — plus instant **triggers** that start a Zap when a memory event fires, so memory flows between MemoraNexus and 7,000+ apps.

## Why this matters

Zapier connects everything: Gmail, Slack, Sheets, HubSpot, Notion, forms, and thousands more. On its own, those Zaps are **stateless**. With MemoraNexus you can:

- **Retain** every closed ticket, form submission, or call summary into a memory bank
- **Recall** relevant context before an AI step so the model sees prior history
- **Reflect** to get a synthesized, memory-grounded answer right inside a Zap
- **Trigger** a Zap the moment a memory operation completes (e.g. notify Slack when consolidation finishes)

## Setup

:::note Deployment
No MemoraNexus hosted service or signup is configured. Use a server you operate and its explicitly configured credentials.
:::

1. Start a MemoraNexus server you operate and configure its API endpoint.
2. If the server requires authentication, obtain a bearer token from its operator. The default server has no account authentication.

:::note Availability
The source for a native Zapier app is included in this repository. Its publication and compatibility with this release have not been verified. The webhook example below requires separate validation in your Zapier environment.
:::

### Webhooks by Zapier

Every MemoraNexus operation is a plain REST call, so you can drive it from Zapier's built-in
**Webhooks by Zapier** action (or **API Request**) with nothing to install:

- **Method:** `POST`
- **URL:** use your reachable server URL followed by the operation path:
  - Retain — `/v1/default/banks/<bank>/memories`
  - Recall — `/v1/default/banks/<bank>/memories/recall`
  - Reflect — `/v1/default/banks/<bank>/reflect`
- **Headers:** `Content-Type: application/json`; add `Authorization: Bearer YOUR_API_TOKEN` only if your deployment requires it.
- **Body:** the JSON payload for the operation — see the [API Reference](/api-reference) for the exact fields.

Hosted Zapier cannot reach a server on your own computer through `localhost`. Supply a reachable HTTPS endpoint and configure authentication and network access controls before exposing the server.

## Actions

### Retain

Store content in a bank. MemoraNexus extracts facts asynchronously after the call returns.

| Field     | Description                                                           |
| --------- | --------------------------------------------------------------------- |
| Bank      | Memory bank to store in (dynamic dropdown; auto-created on first use) |
| Content   | Free text to retain                                                   |
| Context   | Optional context for the content                                      |
| Tags      | Comma-separated tags                                                  |
| Timestamp | When the content occurred (defaults to now)                           |

### Recall (search)

Search a bank for memories relevant to a query.

| Field             | Description            |
| ----------------- | ---------------------- |
| Bank              | Memory bank to search  |
| Query             | Natural-language query |
| Budget            | `low` / `mid` / `high` |
| Tags / Tags Match | Optional tag filter    |

### Reflect (search)

Get an LLM-synthesized answer grounded in the bank's memories.

| Field  | Description            |
| ------ | ---------------------- |
| Bank   | Memory bank            |
| Query  | Question to answer     |
| Budget | `low` / `mid` / `high` |

## Triggers

Instant triggers (REST Hooks) that fire when a memory event completes in a bank:

| Trigger                      | Fires when                                                    |
| ---------------------------- | ------------------------------------------------------------- |
| **Retain Completed**         | An asynchronous retain finishes processing                    |
| **Consolidation Completed**  | Memory consolidation synthesizes observations / mental models |

## Example Zaps

**Support assistant** — a closed-ticket trigger (Zendesk) → MemoraNexus **Retain** the resolution. New ticket → MemoraNexus **Recall** similar past issues → OpenAI drafts the first reply.

**Memory digest** — MemoraNexus **Consolidation Completed** trigger → format the new observations → post to Slack so the team sees what the agent learned.

**Daily prep** — a calendar trigger → MemoraNexus **Reflect** ("What do we know about this prospect?") → append the answer to the prep doc.

## Source

- GitHub: [`memoranexus-integrations/zapier`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/zapier)
