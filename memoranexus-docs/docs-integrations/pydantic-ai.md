---
sidebar_position: 6
title: "Pydantic AI Persistent Memory with MemoraNexus | Integration"
description: "Add long-term memory to Pydantic AI agents with MemoraNexus. Async-native retain, recall, and reflect tools — persistent memory across all agent runs with no thread-pool hacks."
---

> **Package availability:** MemoraNexus-branded packages are not currently published. Package-manager installation commands on this page are historical examples and should not be run until a trusted release is configured. Use the source in this repository; on supported Linux systems, start the server from the repository root with `./app.sh start`. Individual integrations require separate validation.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


> **API token examples:** Replace `YOUR_API_TOKEN` with a token from your deployment operator only when authentication is required. The default local server has no account authentication.

# Pydantic AI

Persistent memory tools for [Pydantic AI](https://ai.pydantic.dev/) agents via MemoraNexus. Give your agents long-term memory with retain, recall, and reflect — all async-native with no thread-pool hacks.

[View Changelog →](/changelog/integrations/pydantic-ai)

## Features

- **One Capability** — `MemoraNexusMemory` adds memory tools and auto-recalled memories to an agent in one object
- **Async-Native Tools** — Uses Pydantic AI's async tool interface directly (`aretain`, `arecall`, `areflect`)
- **Memory Instructions** — Auto-inject relevant memories into every agent run via `instructions=[...]`
- **Three Memory Tools** — Retain (store), Recall (search), Reflect (synthesize) — include any combination
- **Simple Configuration** — Configure once globally, or pass a client directly
- **Lightweight** — Depends on `pydantic-ai-slim` to avoid pulling in all model providers
- **Pydantic AI 1.x and 2.x** — Works with `pydantic-ai-slim` 1.71.0 and later, including 2.x

## Installation

```bash
pip install memoranexus-pydantic-ai
```

## Quick Start

:::note Deployment
No MemoraNexus hosted service or signup is configured. Use a server you operate and its explicitly configured credentials.
:::

```python
from memoranexus_client import MemoraNexus
from memoranexus_pydantic_ai import MemoraNexusMemory
from pydantic_ai import Agent

client = MemoraNexus(base_url="http://localhost:8888", api_key="YOUR_API_TOKEN")

agent = Agent(
    "openai:gpt-4o",
    capabilities=[MemoraNexusMemory(client=client, bank_id="user-123")],
)

result = await agent.run("What do you remember about my preferences?")
print(result.output)
```

`MemoraNexusMemory` is a Pydantic AI [capability](https://ai.pydantic.dev/capabilities/): one object that gives the agent its memory tools and, on every run, recalls relevant memories into its instructions. By default the agent gets two tools:

- **`memoranexus_retain`** — Store information to long-term memory
- **`memoranexus_recall`** — Search long-term memory for relevant facts

Pass `reflect=True` to add **`memoranexus_reflect`**, which synthesizes a reasoned answer from memories.

### Self-hosting (local development)

If you're running MemoraNexus locally with `./scripts/dev/start-api.sh`, swap the URL:

```python
client = MemoraNexus(base_url="http://localhost:8888")
```

See the [installation guide](/developer/installation) for self-hosting setup.

## Choosing What Memory Does

Flags on `MemoraNexusMemory` pick the tools and turn auto-recall on or off. Bank, client, tags and budget are given once and apply to the tools and auto-recall alike:

```python
memory = MemoraNexusMemory(
    client=client,
    bank_id="user-123",
    retain=True,          # memoranexus_retain tool
    recall=True,          # memoranexus_recall tool
    reflect=False,        # memoranexus_reflect tool
    auto_recall=True,     # recall memories into the instructions on every run
    recall_query="relevant context about the user",
    tags=["env:prod"],    # tags for stored memories
    recall_tags=["scope:global"],  # filter for recall and auto-recall
    budget="mid",
    max_tokens=4096,
)
agent = Agent("openai:gpt-4o", capabilities=[memory])
```

## Building Blocks: Tools and Instructions

`MemoraNexusMemory` is built from two functions you can also use on their own.

### Tools Only (No Auto-Injection)

If you want the agent to decide when to use memory rather than always injecting context:

```python
agent = Agent(
    "openai:gpt-4o",
    tools=create_memoranexus_tools(client=client, bank_id="user-123"),
)
```

### Instructions Only (No Tools)

If you just want memories auto-injected without giving the agent explicit memory tools:

```python
agent = Agent(
    "openai:gpt-4o",
    instructions=[memory_instructions(client=client, bank_id="user-123")],
)
```

### Selecting Tools

Include only the tools you need:

```python
tools = create_memoranexus_tools(
    client=client,
    bank_id="user-123",
    include_retain=True,
    include_recall=True,
    include_reflect=False,  # Omit reflect
)
```

## Global Configuration

Instead of passing a client to every call, configure once:

```python
from memoranexus_pydantic_ai import configure, create_memoranexus_tools

configure(
    memoranexus_api_url="http://localhost:8888",  # local example; use an address reachable by this process
    api_key="your-api-key",       # Or set MEMORANEXUS_API_KEY env var
    budget="mid",                  # Recall budget: low/mid/high
    max_tokens=4096,               # Max tokens for recall results
    tags=["env:prod"],             # Tags for stored memories
    recall_tags=["scope:global"],  # Tags to filter recall
    recall_tags_match="any",       # Tag match mode: any/all/any_strict/all_strict
)

# Now create tools without passing client — uses global config
tools = create_memoranexus_tools(bank_id="user-123")
```

## Per-Tool Overrides

Constructor arguments override global configuration:

```python
tools = create_memoranexus_tools(
    bank_id="user-123",
    budget="high",             # Override global budget
    max_tokens=8192,           # Override global max_tokens
    tags=["session:abc"],      # Override global tags
)
```

## Memory Instructions Options

Customize what memories get injected and how:

```python
instructions_fn = memory_instructions(
    client=client,
    bank_id="user-123",
    query="relevant context about the user",  # What to search for
    budget="low",                              # Keep it fast
    max_results=5,                             # Limit injected memories
    max_tokens=4096,                           # Max recall tokens
    prefix="Relevant memories:\n",             # Text before the memory list
    tags=["scope:global"],                     # Filter by tags
    tags_match="any",                          # Tag match mode
)
```

## API Reference

### `MemoraNexusMemory`

| Parameter | Default | Description |
|---|---|---|
| `bank_id` | *required* | MemoraNexus memory bank ID |
| `client` | `None` | Pre-configured MemoraNexus client |
| `memoranexus_api_url` | `None` | API URL (used if no client provided) |
| `api_key` | `None` | API key (used if no client provided) |
| `retain` | `True` | Add the retain (store) tool |
| `recall` | `True` | Add the recall (search) tool |
| `reflect` | `False` | Add the reflect (synthesize) tool |
| `auto_recall` | `True` | Recall memories into the instructions on every run |
| `recall_query` | `"relevant context about the user"` | Query auto-recall searches with |
| `max_results` | `5` | Maximum memories auto-recall adds |
| `budget` | `"mid"` | Recall/reflect budget level (low/mid/high) |
| `max_tokens` | `4096` | Maximum tokens for recall results |
| `tags` | `None` | Tags applied when storing memories |
| `recall_tags` | `None` | Tags to filter recall and auto-recall |
| `recall_tags_match` | `"any"` | Tag matching mode |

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
| `include_retain` | `True` | Include the retain (store) tool |
| `include_recall` | `True` | Include the recall (search) tool |
| `include_reflect` | `True` | Include the reflect (synthesize) tool |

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
