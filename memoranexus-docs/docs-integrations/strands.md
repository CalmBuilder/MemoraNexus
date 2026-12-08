---
sidebar_position: 13
title: "Strands Agents Persistent Memory with MemoraNexus | Integration"
description: "Add long-term memory to Strands Agents SDK agents with MemoraNexus. Retain, recall, and reflect tools using Strands' native @tool pattern for persistent memory across sessions."
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


> **API token examples:** Replace `YOUR_API_TOKEN` with a token from your deployment operator only when authentication is required. The default local server has no account authentication.

# Strands Agents

Persistent memory tools for [Strands Agents SDK](https://github.com/strands-agents/sdk-python) agents via MemoraNexus. Give your agents long-term memory with retain, recall, and reflect — using Strands' native `@tool` pattern.

[View Changelog →](/changelog/integrations/strands)

## Features

- **Native `@tool` Functions** - Tools are plain Python functions, compatible with `Agent(tools=[...])`
- **Memory Instructions** - Pre-recall memories for injection into agent system prompt
- **Three Memory Tools** - Retain (store), Recall (search), Reflect (synthesize) — include any combination
- **Simple Configuration** - Configure once globally, or pass a client directly

## Installation

```bash
pip install memoranexus-strands
```

## Quick Start

:::note Deployment
No MemoraNexus hosted service or signup is configured. Use a server you operate and its explicitly configured credentials.
:::

```python
from strands import Agent
from memoranexus_strands import create_memoranexus_tools

tools = create_memoranexus_tools(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",  # or set MEMORANEXUS_API_KEY env var
)

agent = Agent(tools=tools)
agent("Remember that I prefer dark mode")
agent("What are my preferences?")
```

The agent now has three tools it can call:

- **`memoranexus_retain`** — Store information to long-term memory
- **`memoranexus_recall`** — Search long-term memory for relevant facts
- **`memoranexus_reflect`** — Synthesize a reasoned answer from memories

### Self-hosting (local development)

If you're running MemoraNexus locally with `./scripts/dev/start-api.sh`, swap the URL:

```python
tools = create_memoranexus_tools(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
)
```

See the [installation guide](/developer/installation) for self-hosting setup.

## With Memory Instructions

Pre-recall relevant memories and inject them into the system prompt:

```python
from memoranexus_strands import create_memoranexus_tools, memory_instructions

tools = create_memoranexus_tools(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",
)

memories = memory_instructions(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",
)

agent = Agent(
    tools=tools,
    system_prompt=f"You are a helpful assistant.\n\n{memories}",
)
```

## FastAPI Lifecycle (Recommended)

Prefer creating one shared MemoraNexus client in app lifespan and passing `client=...`.
This gives explicit ownership and clean shutdown via `await client.aclose()`.

```python
from contextlib import asynccontextmanager

from fastapi import FastAPI
from memoranexus_client import MemoraNexus
from memoranexus_strands import create_memoranexus_tools, memory_instructions


@asynccontextmanager
async def lifespan(app: FastAPI):
    client = MemoraNexus(base_url="http://localhost:8888", api_key="YOUR_API_TOKEN")
    app.state.memoranexus_client = client
    try:
        yield
    finally:
        await client.aclose()


app = FastAPI(lifespan=lifespan)


@app.post("/chat")
async def chat():
    client = app.state.memoranexus_client
    tools = create_memoranexus_tools(bank_id="user-123", client=client)
    memories = memory_instructions(bank_id="user-123", client=client)
    ...
```

If you pass `memoranexus_api_url`/`api_key` directly to `create_memoranexus_tools()`,
`memoranexus-strands` creates the client internally. In that case call
`await tools.aclose()` (or `tools.close()`) during shutdown.

## Selecting Tools

Include only the tools you need:

```python
tools = create_memoranexus_tools(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",
    enable_retain=True,
    enable_recall=True,
    enable_reflect=False,  # Omit reflect
)
```

## Global Configuration

Instead of passing connection details to every call, configure once:

```python
from memoranexus_strands import configure, create_memoranexus_tools

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key="your-api-key",       # Or set MEMORANEXUS_API_KEY env var
    budget="mid",                  # Recall budget: low/mid/high
    max_tokens=4096,               # Max tokens for recall results
    tags=["env:prod"],             # Tags for stored memories
    recall_tags=["scope:global"],  # Tags to filter recall
    recall_tags_match="any",       # Tag match mode: any/all/any_strict/all_strict
)

# Now create tools without passing connection details
tools = create_memoranexus_tools(bank_id="user-123")
```

## Configuration Reference

### `create_memoranexus_tools()`

| Parameter | Default | Description |
|---|---|---|
| `bank_id` | *required* | MemoraNexus memory bank ID |
| `client` | `None` | Pre-configured MemoraNexus client |
| `memoranexus_api_url` | `None` | API URL (used if no client provided) |
| `api_key` | `None` | API key (used if no client provided) |
| `budget` | `"mid"` | Recall/reflect budget level (low/mid/high) |
| `max_tokens` | `4096` | Maximum tokens for recall results |
| `tags` | `None` | Tags applied when storing memories |
| `recall_tags` | `None` | Tags to filter when searching |
| `recall_tags_match` | `"any"` | Tag matching mode |
| `enable_retain` | `True` | Include the retain (store) tool |
| `enable_recall` | `True` | Include the recall (search) tool |
| `enable_reflect` | `True` | Include the reflect (synthesize) tool |

### `memory_instructions()`

| Parameter | Default | Description |
|---|---|---|
| `bank_id` | *required* | MemoraNexus memory bank ID |
| `client` | `None` | Pre-configured MemoraNexus client |
| `memoranexus_api_url` | `None` | API URL (used if no client provided) |
| `api_key` | `None` | API key (used if no client provided) |
| `query` | `"relevant context about the user"` | Recall query for memory injection |
| `budget` | `"low"` | Recall budget level |
| `max_results` | `5` | Maximum memories to inject |
| `max_tokens` | `4096` | Maximum tokens for recall results |
| `prefix` | `"Relevant memories:\n"` | Text prepended before memory list |
| `tags` | `None` | Tags to filter recall results |
| `tags_match` | `"any"` | Tag matching mode |

### `configure()`

| Parameter | Default | Description |
|---|---|---|
| `memoranexus_api_url` | `http://localhost:8888` (local example) | MemoraNexus API URL |
| `api_key` | `MEMORANEXUS_API_KEY` env | API key for authentication |
| `budget` | `"mid"` | Default recall budget level |
| `max_tokens` | `4096` | Default max tokens for recall |
| `tags` | `None` | Default tags for retain operations |
| `recall_tags` | `None` | Default tags to filter recall |
| `recall_tags_match` | `"any"` | Default tag matching mode |
| `verbose` | `False` | Enable verbose logging |

## Requirements

- Python >= 3.10
- strands-agents
- memoranexus-sdk >= 0.4.0
- A running MemoraNexus API server
