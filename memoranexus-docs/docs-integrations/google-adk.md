---
sidebar_position: 9
title: "Google ADK Persistent Memory with MemoraNexus | Integration"
description: "Add long-term memory to Google ADK agents with MemoraNexus. Implements ADK's BaseMemoryService for automatic retain on session end and recall on search_memory, plus explicit FunctionTool wrappers."
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


> **API token examples:** Replace `YOUR_API_TOKEN` with a token from your deployment operator only when authentication is required. The default local server has no account authentication.

# Google ADK

Persistent long-term memory for [Google ADK](https://adk.dev/) agents via MemoraNexus. The `memoranexus-google-adk` package gives you two complementary patterns:

- **`MemoraNexusMemoryService`** — Implements ADK's `BaseMemoryService`. Pass it to `Runner(memory_service=...)` and sessions are automatically retained when they end; agents calling `search_memory` get matching results back from MemoraNexus.
- **`create_memoranexus_tools(...)`** — Returns a list of ADK `FunctionTool`s (`memoranexus_retain`, `memoranexus_recall`, `memoranexus_reflect`) the model can call directly inside a turn.

:::note Deployment
No MemoraNexus hosted service or signup is configured. Use a server you operate and its explicitly configured credentials.
:::

[View Changelog →](/changelog/integrations/google-adk)

## Installation

```bash
pip install memoranexus-google-adk
```

## Automatic Memory (BaseMemoryService)

```python
import asyncio
from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService

from memoranexus_google_adk import MemoraNexusMemoryService

memory = MemoraNexusMemoryService.from_url(
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",
)

agent = LlmAgent(name="assistant", model="gemini-2.0-flash")

runner = Runner(
    app_name="my-app",
    agent=agent,
    session_service=InMemorySessionService(),
    memory_service=memory,
)

# ... use runner.run_async(...) as normal. Memory is automatic.
```

When a session ends, `add_session_to_memory` retains all of its events to a MemoraNexus bank derived from `(app_name, user_id)`. When an agent calls `search_memory`, the integration runs a MemoraNexus recall against the same bank and returns the results as ADK `MemoryEntry` objects.

### Bank ID derivation

By default, each `(app_name, user_id)` pair gets its own bank: `"{app_name}::{user_id}"`. Override with `bank_id_template`:

```python
# Per-user, shared across apps
MemoraNexusMemoryService.from_url(
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",
    bank_id_template="user::{user_id}",
)

# Static bank (shared across all users)
MemoraNexusMemoryService.from_url(
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",
    bank_id_template="my-shared-bank",
)
```

## Explicit Tools (FunctionTool)

Give the agent direct retain / recall / reflect tools when you want it to decide when to call them mid-turn:

```python
from google.adk.agents import LlmAgent
from memoranexus_google_adk import create_memoranexus_tools

tools = create_memoranexus_tools(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",
)

agent = LlmAgent(
    name="assistant",
    model="gemini-2.0-flash",
    tools=tools,
)
```

The agent gets three tools (toggle with `include_retain` / `include_recall` / `include_reflect`):

- **`memoranexus_retain(content)`** — store information to long-term memory
- **`memoranexus_recall(query)`** — search memory and return a numbered list of matches
- **`memoranexus_reflect(query)`** — synthesize a coherent answer from memory

## Global Configuration

For app-wide defaults, call `configure(...)` once at startup. Subsequent `MemoraNexusMemoryService.from_url()` / `create_memoranexus_tools()` calls use it as a fallback:

```python
from memoranexus_google_adk import configure

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key=None,           # falls back to MEMORANEXUS_API_KEY env var
    budget="mid",
    max_tokens=4096,
    bank_id_template="{app_name}::{user_id}",
)
```

## Configuration Reference

| Argument | Default | Description |
|---|---|---|
| `memoranexus_api_url` | `http://localhost:8888` | MemoraNexus API URL. The shown default is a local example. |
| `api_key` | `MEMORANEXUS_API_KEY` env | Bearer token if the server requires one. |
| `bank_id_template` | `"{app_name}::{user_id}"` | Format string used to derive the bank id from ADK's `app_name` / `user_id`. |
| `budget` | `"mid"` | Recall budget level: `low`/`mid`/`high`. |
| `max_tokens` | `4096` | Max tokens for recall results. |
| `tags` | `None` | Tags added to every retained document. `app:<name>` and `user:<id>` are always added. |
| `recall_tags` | `None` | Tags appended to recall queries. `user:<id>` is always added. |
| `recall_tags_match` | `"any"` | Tag match mode: `any` / `all` / `any_strict` / `all_strict`. |
| `mission` | `None` | If set, the bank is created (idempotently) on first use with this fact-extraction mission. |
| `context` | `"google-adk"` | Source label attached to retained content. |

## Production Patterns

### Tagging memories per environment

```python
MemoraNexusMemoryService.from_url(
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",
    tags=["env:prod"],
    recall_tags=["env:prod"],
)
```

`app:` and `user:` tags are always added on top of these.

### Self-hosted MemoraNexus

```python
MemoraNexusMemoryService.from_url(
    memoranexus_api_url="http://localhost:8888",
)
```

No `api_key` needed for unauthenticated local servers.

### Combining memory service + tools

You can use both at once — `Runner(memory_service=MemoraNexusMemoryService(...))` for automatic retain on session end, and `tools=create_memoranexus_tools(...)` for mid-turn agent-driven recall. They share a bank when the bank ids align.

## Requirements

- Python 3.10+
- `google-adk>=2.0`
- `memoranexus-sdk>=0.4.0`
