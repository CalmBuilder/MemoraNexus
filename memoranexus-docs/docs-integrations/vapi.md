---
sidebar_position: 21
title: "Vapi Persistent Memory with MemoraNexus | Integration"
description: "Add persistent long-term memory to Vapi voice AI calls via MemoraNexus webhooks. Auto-recalls caller context at call start and retains the transcript when the call ends."
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


> **API token examples:** Replace `YOUR_API_TOKEN` with a token from your deployment operator only when authentication is required. The default local server has no account authentication.

# Vapi

Persistent long-term memory for [Vapi](https://vapi.ai) voice AI calls via [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). A single webhook handler recalls relevant memories at call start (injected as `assistantOverrides`) and retains the full transcript when the call ends.

[View Changelog →](/changelog/integrations/vapi)

## Quick Start

:::info Hosted service
A hosted service has not been configured. Use your own deployed endpoint.
:::

```bash
pip install memoranexus-vapi
```

Wire it into any HTTP server. FastAPI example with a server you operate:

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

Point Vapi's **Server URL** at your webhook endpoint and memory is active.

**Self-hosting alternative:** [install MemoraNexus locally](/developer/installation) and use `memoranexus_api_url="http://localhost:8888"` (omit `api_key`).

## How It Works

Unlike the Pipecat integration (per-turn `FrameProcessor`), Vapi doesn't expose a per-turn hook, so memory is injected **once per call** at call start:

```
Incoming call
  └─ Vapi fires "assistant-request" webhook
       └─ Recall memories (query = caller's phone number)
            └─ Return as assistantOverrides with <memoranexus_memories> system message
                 └─ Vapi merges into assistant config before the call begins

Call ends
  └─ Vapi fires "end-of-call-report" webhook
       └─ Retain full transcript (fire-and-forget — webhook responds immediately)
```

Memory accumulates across calls. By the second or third call with the same caller, MemoraNexus surfaces relevant history automatically — previous decisions, account details, stated preferences.

## Vapi Server URL Setup

In the Vapi dashboard:

1. Go to **Settings → Server URL**
2. Point it at your webhook endpoint (e.g., `https://your-domain.com/webhook`)
3. Enable the `assistant-request` and `end-of-call-report` event types

See [Vapi's server events docs](https://docs.vapi.ai/server-url) for details.

## Outbound Calls

There is no `assistant-request` webhook for outbound calls. Use `build_assistant_overrides()` at call-creation time:

```python
overrides = await memory.build_assistant_overrides("Ben from Acme")
vapi.calls.create(
    assistant_id="...",
    assistant_overrides=overrides,
    customer={"number": "+15555550100"},
)
```

## Configuration

```python
MemoraNexusVapiWebhook(
    bank_id="user-123",              # Required: memory bank to use
    memoranexus_api_url="...",         # MemoraNexus API URL
    api_key="YOUR_API_TOKEN",               # bearer token if the server requires one
    recall_budget="mid",             # "low", "mid", or "high"
    recall_max_tokens=4096,          # Max tokens for recall results
    enable_recall=True,              # Inject memories at call start
    enable_retain=True,              # Store transcript at call end
    memory_prefix="Relevant memories from past conversations:\n",
)
```

### Global Configuration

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

## Bank Scoping

Typical patterns for the `bank_id`:

- **One bank per user** — scope by phone number (`user-+15551234567`) or your own account ID
- **Shared bank** — one bank for all callers (useful for small teams or shared memory)
- **Per-assistant** — if you have multiple Vapi assistants with different personalities or scopes

## Prerequisites

A running MemoraNexus instance:

**Self-hosted:**
```bash
pip install memoranexus-all
export MEMORANEXUS_API_LLM_API_KEY=your-api-key
memoranexus-api  # starts on http://localhost:8888
```

**Hosted service:** Not configured. Use a server you operate.
