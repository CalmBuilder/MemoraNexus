---
sidebar_position: 34
title: "Haystack Persistent Memory with MemoraNexus | Integration"
description: "Add persistent long-term memory to Haystack agents with MemoraNexus. Provides retain/recall/reflect Tools plus a MemoraNexusMemoryWrapper with optional auto-recall and auto-retain."
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


# Haystack

Persistent long-term memory for [Haystack](https://haystack.deepset.ai/) agents via MemoraNexus. The `memoranexus-haystack` package gives you two complementary patterns:

- **`create_memoranexus_tools(...)`** — Returns a list of Haystack `Tool`s (`retain_memory`, `recall_memory`, `reflect_on_memory`) the model can call directly inside a turn.
- **`MemoraNexusMemoryWrapper`** — A Haystack `Toolset` that bundles the same tools and adds optional **auto-recall** (inject relevant memories into the system prompt before each turn) and **auto-retain** (store user + assistant messages after each turn).

[View Changelog →](/changelog/integrations/haystack)

## Installation

```bash
pip install memoranexus-haystack
```

## Quick Start

```python
from memoranexus_client import MemoraNexus
from memoranexus_haystack import create_memoranexus_tools
from haystack.components.agents import Agent
from haystack.components.generators.chat import OpenAIChatGenerator
from haystack.dataclasses import ChatMessage

client = MemoraNexus(base_url="http://localhost:8888")

tools = create_memoranexus_tools(
    client=client,
    bank_id="user-123",
    mission="Track user preferences",
)

agent = Agent(
    chat_generator=OpenAIChatGenerator(model="gpt-4o-mini"),
    tools=tools,
    system_prompt=(
        "You are a helpful assistant with long-term memory. "
        "Use retain_memory to store important facts. "
        "Use recall_memory to search memory before answering."
    ),
)

result = agent.run(messages=[ChatMessage.from_user("Remember that I prefer dark mode")])
print(result["messages"][-1].text)
```

## Automatic Memory with MemoraNexusMemoryWrapper

For automatic recall and retain without relying on the agent to call tools:

```python
from memoranexus_haystack import MemoraNexusMemoryWrapper

toolset = MemoraNexusMemoryWrapper(
    client=client,
    bank_id="user-123",
    mission="Track user preferences",
    auto_recall=True,   # Inject memories into the system prompt before each turn
    auto_retain=True,   # Store user + assistant messages after each turn
)

agent = Agent(
    chat_generator=OpenAIChatGenerator(model="gpt-4o-mini"),
    tools=toolset,
    system_prompt="You are a helpful assistant with long-term memory.",
)

# Use toolset.run() for automatic memory behavior
result = toolset.run(agent, messages=[ChatMessage.from_user("I prefer dark mode")])
```

## Selective Tools

```python
# Only retain + recall (no reflect)
tools = create_memoranexus_tools(
    client=client,
    bank_id="user-123",
    include_reflect=False,
)
```

## Configuration

Call `configure()` once to set connection defaults so you can omit `client=`/`memoranexus_api_url=` on every call:

```python
from memoranexus_haystack import configure

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key="your-api-key",
    budget="mid",
    tags=["source:haystack"],
    context="my-app",
    mission="Track user preferences",
)

tools = create_memoranexus_tools(bank_id="user-123")
```

The API URL defaults to `http://localhost:8888`, a local example. Set an address reachable by your process; the optional API key falls back to the `MEMORANEXUS_API_KEY` environment variable.

## Requirements

- Python 3.10+
- `haystack-ai >= 2.12.0`
- `memoranexus-sdk >= 0.4.0`

## Prerequisites

A running MemoraNexus instance:

**Hosted service:** Not configured. Use a server you operate.

**Self-hosted:**

```bash
pip install memoranexus-all
export MEMORANEXUS_API_LLM_API_KEY=your-api-key
memoranexus-api  # starts on http://localhost:8888
```
