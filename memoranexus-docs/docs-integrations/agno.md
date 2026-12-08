---
sidebar_position: 9
title: "Agno Agent Persistent Memory with MemoraNexus | Integration Guide"
description: "Add persistent memory to Agno agents using MemoraNexus's retain, recall, and reflect tools. Plug into Agno's native Toolkit pattern for long-term memory across sessions."
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


> **API token examples:** Replace `YOUR_API_TOKEN` with a token from your deployment operator only when authentication is required. The default local server has no account authentication.

# Agno

Persistent memory tools for [Agno](https://github.com/agno-agi/agno) agents via MemoraNexus. Give your agents long-term memory with retain, recall, and reflect — using Agno's native Toolkit pattern.

[View Changelog →](/changelog/integrations/agno)

## Features

- **Native Toolkit** - Extends Agno's `Toolkit` base class, just like `Mem0Tools`
- **Memory Instructions** - Recall a snapshot for injection into `Agent(instructions=[...])` at construction time
- **Three Memory Tools** - Retain (store), Recall (search), Reflect (synthesize) — include any combination
- **Flexible Bank Resolution** - Static bank ID, `RunContext.user_id`, or custom resolver
- **Simple Configuration** - Configure once globally, or pass a client directly

## Installation

```bash
pip install memoranexus-agno
```

## Quick Start

The fixed `user-123` ID is illustrative. Use a unique bank on an isolated test service, and verify authentication and authorization separately. Calls may incur model charges.

:::note Deployment
No MemoraNexus hosted service or signup is configured. Use a server you operate and its explicitly configured credentials.
:::

```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from memoranexus_agno import MemoraNexusTools

agent = Agent(
    model=OpenAIChat(id="gpt-4o-mini"),
    tools=[MemoraNexusTools(
        bank_id="user-123",
        memoranexus_api_url="http://localhost:8888",
        api_key="YOUR_API_TOKEN",  # pass a token when your server requires authentication
    )],
)

agent.print_response("Remember that I prefer dark mode")
agent.print_response("What are my preferences?")
```

### Self-hosting (local development)

For a local source checkout started with `./app.sh start`, configure an API URL reachable from your process, such as `http://localhost:8888`. See the [installation guide](/developer/installation) for setup.

The agent now has three tools it can call:

- **`retain_memory`** — Store information to long-term memory
- **`recall_memory`** — Search long-term memory for relevant facts
- **`reflect_on_memory`** — Synthesize a reasoned answer from memories

## With Memory Instructions

`memory_instructions()` performs a synchronous recall when called and returns a string. The example injects that snapshot into the agent instructions; it does not automatically refresh on later turns. Recompute it when fresh context is needed and verify the result:

```python
from memoranexus_agno import MemoraNexusTools, memory_instructions

agent = Agent(
    model=OpenAIChat(id="gpt-4o-mini"),
    tools=[MemoraNexusTools(
        bank_id="user-123",
        memoranexus_api_url="http://localhost:8888",
    )],
    instructions=[memory_instructions(
        bank_id="user-123",
        memoranexus_api_url="http://localhost:8888",
    )],
)
```

## Selecting Tools

Include only the tools you need:

```python
tools = [MemoraNexusTools(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
    enable_retain=True,
    enable_recall=True,
    enable_reflect=False,  # Omit reflect
)]
```

## Bank Resolution

The bank ID is resolved in order:

1. **`bank_resolver`** — Custom callable `(RunContext) -> str`
2. **`bank_id`** — Static bank ID passed to constructor
3. **`run_context.user_id`** — Use the user ID supplied by the application

```python
# Per-user banks from RunContext
agent = Agent(
    model=OpenAIChat(id="gpt-4o-mini"),
    tools=[MemoraNexusTools(memoranexus_api_url="http://localhost:8888")],
    user_id="user-123",  # Used as bank_id
)

# Custom resolver
def resolve_bank(ctx):
    return f"team-{ctx.user_id}"

agent = Agent(
    model=OpenAIChat(id="gpt-4o-mini"),
    tools=[MemoraNexusTools(
        bank_resolver=resolve_bank,
        memoranexus_api_url="http://localhost:8888",
    )],
)
```

The bank ID selects data; it does not authenticate the caller or authorize access. Validate the user and selected bank on the server before building the run context. On first use the toolkit attempts to create or update the selected bank; initialization errors are swallowed without logging and the attempt is marked complete, so verify the bank state and subsequent tool results directly.

## Global Configuration

Instead of passing connection details to every toolkit, configure once. `configure()` defaults to `http://localhost:8888` and reads `MEMORANEXUS_API_KEY` when no `api_key` is passed. Without a prior `configure()` call, a toolkit requires an explicit client or API URL; directly supplying only `memoranexus_api_url` does not read the key environment variable. Pass a client or `api_key`, or call `configure()` first.

Toolkit constructor defaults for `budget`, `max_tokens`, and `recall_tags_match` take precedence over corresponding global values unless explicitly overridden in the constructor:

```python
from memoranexus_agno import configure, MemoraNexusTools

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key="your-api-key",       # Or set MEMORANEXUS_API_KEY env var
    budget="mid",                  # Recall budget: low/mid/high
    max_tokens=4096,               # Max tokens for recall results
    tags=["env:prod"],             # Tags for stored memories
    recall_tags=["scope:global"],  # Tags to filter recall
    recall_tags_match="any",       # Tag match mode: any/all/any_strict/all_strict
)

# Now create toolkit without passing connection details
tools = [MemoraNexusTools(bank_id="user-123")]
```

## Configuration Reference

### `MemoraNexusTools()`

| Parameter | Default | Description |
|---|---|---|
| `bank_id` | `None` | Static MemoraNexus memory bank ID |
| `bank_resolver` | `None` | Callable `(RunContext) -> str` for dynamic bank ID |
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
- agno
- memoranexus-sdk >= 0.4.0
- A running MemoraNexus API server
