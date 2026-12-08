---
sidebar_position: 36
title: "Zapier Persistent Memory with MemoraNexus | Integration"
description: "Integrate Zapier workflows with MemoraNexus memory actions and event triggers; deployment and platform compatibility require verification."
---

> **Deployment and verification:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Use a server and credentials you operate. This repository includes Zapier app source, but its publication status and end-to-end compatibility with this release and the real Zapier platform have not been verified.


# Zapier

The repository contains a [Zapier](https://zapier.com) app implementation for [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). Its source defines **Retain**, **Recall**, and **Reflect** actions plus event triggers. Deployment and end-to-end operation with the real Zapier platform still need verification.

## Why this matters

Zapier can connect services such as Gmail, Slack, Sheets, HubSpot, Notion, and forms. With a correctly configured and verified MemoraNexus integration, possible workflows include:

- **Retain** every closed ticket, form submission, or call summary into a memory bank
- **Recall** relevant context before an AI step so the model sees prior history
- **Reflect** to get a synthesized, memory-grounded answer right inside a Zap
- **Trigger** a Zap after the corresponding memory event is delivered, subject to the integration, network, and platform behavior (e.g. notify a team after consolidation)

## Setup

:::note Deployment
No MemoraNexus hosted service or signup is configured. Use a server you operate and its explicitly configured credentials.
:::

1. Start a MemoraNexus server you operate and configure an API endpoint reachable from Zapier.
2. If the server requires authentication, obtain a bearer token from its operator. The default server has no account authentication; configure authentication and network access controls before exposing it.
3. Configure an available LLM for fact extraction and Reflect. The first `app.sh` configuration uses `none`, forcing Retain into `chunks` mode; Reflect returns HTTP 400 if its effective provider is also `none`.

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

Hosted Zapier cannot reach a server on your own computer through `localhost`. Supply a reachable HTTPS endpoint and configure authentication and network access controls before exposing the server. Memory-event triggers also require the server to reach Zapier's callback URL and satisfy the deployment's outbound and webhook destination policies.

## Actions

### Retain

Store content in a bank. The integration defaults to synchronous processing; enable **Process asynchronously** to queue work and track the returned operation ID. Acceptance of an asynchronous request does not mean processing has finished. Current source, not yet released, accepts Boolean `true` or the exact string `"true"` for this option; v1.0.0 accepts only Boolean `true`. The value type delivered by real Zapier remains unverified.

| Field     | Description                                                           |
| --------- | --------------------------------------------------------------------- |
| Bank      | Memory bank to store in; a new bank may be created on first retain when the deployment permits it |
| Content   | Free text to retain                                                   |
| Context   | Optional context for the content                                      |
| Tags      | Comma-separated tags                                                  |
| Timestamp | When the content occurred (defaults to now)                           |
| Process asynchronously | Optional background processing; defaults to off |

### Recall (search)

Search a bank for memories relevant to a query.

| Field             | Description            |
| ----------------- | ---------------------- |
| Bank              | Memory bank to search  |
| Query             | Natural-language query |
| Budget            | `low` / `mid` / `high` |
| Tags / Tags Match | Optional tag filter    |
| Max Tokens | Optional target budget for returned fact text; a positive budget may be exceeded when no fact fits. It is not a hard cap on the full response. The wrapper does not forward numeric `0`, so the server default applies. |

This integration sends `tags_match` only for nonempty tags, and exposes `any`, `all`, `any_strict`, and `all_strict`. The default `any` also includes untagged memories; use nonempty tags with a strict mode when they must be excluded. Filtering is not authorization; enforce access on the server.

### Reflect (search)

Get an LLM-synthesized answer grounded in the bank's memories.

| Field  | Description            |
| ------ | ---------------------- |
| Bank   | Memory bank            |
| Query  | Question to answer     |
| Budget | `low` / `mid` / `high` |

The wrapper maps the API response `text` to Zapier `answer`. It does not request `include.facts`, so `based_on` must not be assumed present.

## Triggers

Instant triggers (REST Hooks) that fire when a memory event completes in a bank:

| Trigger                      | Fires when                                                    |
| ---------------------------- | ------------------------------------------------------------- |
| **Retain Completed**         | A `retain.completed` event is emitted for a document after synchronous or asynchronous Retain processing |
| **Consolidation Completed**  | A `consolidation.completed` event is emitted; inspect `status` and do not assume the mental model has refreshed |

:::warning Signature fix not yet released
The current source rejects deliveries with a missing subscription secret, missing raw body, or invalid HMAC signature. After verification it parses the verified raw body as a JSON object and rejects invalid or non-object JSON. This fix has only been tested offline and is not in the published v1.0.0 source; the earlier implementation can accept events when the secret is absent. Neither platform delivery of the raw body and subscription secret nor end-to-end operation has been verified against real Zapier. The v1 HMAC alone does not provide freshness or replay protection; implement and verify durable idempotency using event IDs downstream. Validate the deployed app before trusting its triggers.
:::

## Example Zaps

**Support assistant** — a closed-ticket trigger (Zendesk) → MemoraNexus **Retain** the resolution. New ticket → MemoraNexus **Recall** similar past issues → OpenAI drafts the first reply.

**Memory digest** — receive **Consolidation Completed**, check the event status, fetch observations separately if needed, then format and post them to Slack. The event includes status and may include counts or an error message; it does not contain the full observation content.

**Daily prep** — a calendar trigger → MemoraNexus **Reflect** ("What do we know about this prospect?") → append the answer to the prep doc.

## Source

- GitHub: [`memoranexus-integrations/zapier`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/zapier)
