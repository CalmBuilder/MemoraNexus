---
title: "Guide: Add Vapi Memory with MemoraNexus"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, vapi, voice, memory]
description: "Add Vapi memory with MemoraNexus using the memoranexus-vapi webhook handler, so voice AI calls recall caller context at call start and retain the transcript when the call ends."
image: /img/guides/guide-vapi-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **API token examples:** `YOUR_API_TOKEN` is a placeholder for a token provided by your server operator only if authentication is required; the default local server has no account authentication.


> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


![Guide: Add Vapi Memory with MemoraNexus](/img/guides/guide-vapi-memory-with-memoranexus.svg)

If you want **Vapi memory with MemoraNexus**, the cleanest setup is the `memoranexus-vapi` webhook handler. A single handler recalls relevant memories at call start and injects them as `assistantOverrides`, then retains the full transcript when the call ends. That gives your Vapi voice assistant long-term memory across calls instead of forcing every call to start from scratch.

This is a good fit for Vapi because Vapi doesn't expose a per-turn hook, but it does fire server webhooks around each call. The handler uses both events: it recalls memory on the `assistant-request` webhook and merges it into the assistant config before the call begins, then retains the transcript on the `end-of-call-report` webhook after the call ends. Memory is scoped per bank, so you control whether a caller's history is isolated per user or shared.

This guide walks through installing the package, wiring it into an HTTP server, pointing it at your MemoraNexus backend, understanding the bank scoping options, and a quick verification flow so you can confirm memory is actually being used. Keep the [docs home](/) and the [quickstart guide](/developer/api/quickstart) nearby while you work.

<!-- truncate -->

> **Quick answer**
>
> 1. `pip install memoranexus-vapi`.
> 2. Create a `MemoraNexusVapiWebhook` with a `bank_id`, `memoranexus_api_url`, and `api_key` (Cloud) or a local URL (self-hosted).
> 3. Serve `memory.handle(event)` from a `/webhook` route in your HTTP server.
> 4. Point Vapi's **Server URL** at that endpoint and enable the `assistant-request` and `end-of-call-report` events.
> 5. Verify that a later call remembers what an earlier one stored.

## Prerequisites

Before you start, make sure you have:

- A Vapi account with an assistant and access to the dashboard **Server URL** setting
- A reachable MemoraNexus server you operate
- An HTTP server you can point Vapi at (the examples below use FastAPI)

## Step 1: Install the package

Install `memoranexus-vapi` into the environment that runs your webhook server.

```bash
pip install memoranexus-vapi
```

The package provides a `MemoraNexusVapiWebhook` handler you wire into any HTTP server. It does not run its own server — you serve it from a route you already control.

## Step 2: Wire the handler into your server

Create a webhook handler and serve it from a POST route. A FastAPI example using MemoraNexus Cloud:

```python
from fastapi import FastAPI, Request
from memoranexus_vapi import MemoraNexusVapiWebhook

app = FastAPI()
memory = MemoraNexusVapiWebhook(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",
)

@app.post("/webhook")
async def vapi_webhook(request: Request):
    event = await request.json()
    response = await memory.handle(event)
    return response or {}
```

For a self-hosted MemoraNexus server, point `memoranexus_api_url` at your local instance and omit `api_key`:

```python
memory = MemoraNexusVapiWebhook(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
)
```

If you run many webhooks, you can set connection details once with `configure()` instead of repeating them:

```python
from memoranexus_vapi import configure

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",
    recall_budget="mid",
)

# Now create webhooks without repeating connection details
memory = MemoraNexusVapiWebhook(bank_id="user-123")
```

## Step 3: Point Vapi at your webhook

In the Vapi dashboard:

1. Go to **Settings → Server URL**
2. Point it at your webhook endpoint (for example, `https://your-domain.com/webhook`)
3. Enable the `assistant-request` and `end-of-call-report` event types

See [Vapi's server events docs](https://docs.vapi.ai/server-url) for details. Once the Server URL is set, memory is active for inbound calls.

## How the handler uses memory

Vapi doesn't expose a per-turn hook, so memory is injected **once per call** at call start:

- **Recall (before):** when Vapi fires the `assistant-request` webhook, the handler recalls memories (query = the caller's phone number) and returns them as `assistantOverrides` with a `<memoranexus_memories>` system message. Vapi merges that into the assistant config before the call begins.
- **Retain (after):** when Vapi fires the `end-of-call-report` webhook, the handler retains the full transcript. Retain is fire-and-forget, so the webhook responds immediately.

Memory accumulates across calls. By the second or third call with the same caller, MemoraNexus surfaces relevant history automatically — previous decisions, account details, stated preferences.

For lower-level behavior, read [MemoraNexus's recall API](/developer/api/recall) and [MemoraNexus's retain API](/developer/api/retain).

## Outbound calls

There is no `assistant-request` webhook for outbound calls, so recall can't happen automatically. Build the overrides at call-creation time instead with `build_assistant_overrides()`:

```python
overrides = await memory.build_assistant_overrides("Ben from Acme")
vapi.calls.create(
    assistant_id="...",
    assistant_overrides=overrides,
    customer={"number": "+15555550100"},
)
```

## Bank scoping

You choose how memory is scoped through the `bank_id`. Common patterns:

- **One bank per user** — scope by phone number (`user-+15551234567`) or your own account ID
- **Shared bank** — one bank for all callers, useful for small teams or shared memory
- **Per-assistant** — separate banks if you have multiple Vapi assistants with different personalities or scopes

Pick the pattern that matches how you want history to flow between callers and assistants.

## Verify that memory is working

The package ships an interactive webhook simulator so you can test without a real Vapi account:

```bash
python examples/interactive_webhook.py --bank demo-user
```

It supports commands like `:script` (guided demo), `:end <transcript>`, `:call <number>`, `:memories`, and `:quit`.

A good end-to-end test sequence with a real assistant is:

1. place a call and let the assistant record a decision or preference
2. end the call so the transcript is retained
3. place a second call from the same number
4. ask about the earlier decision

If the second call surfaces what the first one stored, the setup is working.

## Common mistakes

### Forgetting to enable both events

Recall runs on `assistant-request` and retain runs on `end-of-call-report`. If you only enable one, half of the loop is missing.

### Expecting mid-call recall

Memory is injected once per call at call start. Vapi has no per-turn hook, so recall does not refresh during the call.

### Expecting automatic recall on outbound calls

Outbound calls have no `assistant-request` webhook. Use `build_assistant_overrides()` at call-creation time instead.

### Testing retain too early

The transcript is retained on the `end-of-call-report` webhook. If you check before the call ends, it may not have been stored yet.

## FAQ

### Do I need MemoraNexus Cloud?

No. A self-hosted MemoraNexus server works too — set `memoranexus_api_url` to your local instance (for example `http://localhost:8888`) and omit `api_key`.

### Does the package run its own server?

No. `MemoraNexusVapiWebhook` is a handler you serve from your own HTTP route. You call `memory.handle(event)` and return the response.

### How is memory scoped?

By the `bank_id` you set. You can use one bank per user (for example scoped by phone number), a shared bank for all callers, or a bank per assistant.

### How do I test without a real Vapi account?

Use the interactive webhook simulator in the package `examples/` directory: `python examples/interactive_webhook.py --bank demo-user`.

## Next Steps

- Start and secure a server you operate
- Read the [full MemoraNexus docs](/)
- Follow the [quickstart guide](/developer/api/quickstart)
- Review [MemoraNexus's recall API](/developer/api/recall)
- Review [MemoraNexus's retain API](/developer/api/retain)
- Read the [Vapi integration docs](/sdks/integrations/vapi)
