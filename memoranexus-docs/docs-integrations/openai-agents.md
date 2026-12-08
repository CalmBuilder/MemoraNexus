---
sidebar_position: 13
title: "OpenAI Agents SDK Persistent Memory with MemoraNexus | Integration"
description: "Add long-term memory to OpenAI Agents SDK agents with MemoraNexus. Provides FunctionTool instances for retain, recall, and reflect that plug directly into the Agents SDK async runtime."
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

# OpenAI Agents SDK

Persistent long-term memory for [OpenAI Agents SDK](https://github.com/openai/openai-agents-python) agents via MemoraNexus. Provides `FunctionTool` instances that plug directly into the OpenAI Agents SDK `Agent`.

[View Changelog →](/changelog/integrations/openai-agents)

## Features

- **Memory Tools** — retain, recall, and reflect as OpenAI Agents SDK `FunctionTool` instances compatible with `Agent(tools=[...])`
- **Async-Native** — Uses `aretain`, `arecall`, `areflect` directly — works seamlessly in the Agents SDK async runtime
- **Auto-Inject Memories** — Use `memory_instructions()` to automatically inject relevant memories into the agent's system prompt every turn
- **Selective Tools** — Include only the tools you need with `include_retain/recall/reflect` flags
- **Tag-Based Scoping** — Partition memories by topic, session, or user with tags
- **Global Configuration** — Configure once with `configure()`, create tools anywhere

## Installation

```bash
pip install memoranexus-openai-agents openai-agents
```

`memoranexus-openai-agents` pulls in `openai-agents` and `memoranexus-sdk`.

## Quick Start

The example creates and prints a unique bank ID, keeps the bank for inspection, and does not automatically delete it. Configure the agent's model and the MemoraNexus LLM first; calls may incur model charges. Check the tool calls and recall results in your deployment: a fixed wait does not guarantee that a particular memory will be retrieved. Replace fixed IDs in later snippets with your own isolated test bank, and authenticate and authorize access to it.

```python
import asyncio
import os
import uuid
from agents import Agent, Runner
from memoranexus_client import MemoraNexus
from memoranexus_openai_agents import create_memoranexus_tools

async def main():
    bank_id = f"openai-agents-example-{uuid.uuid4().hex}"
    print(f"Example bank: {bank_id}")
    client = MemoraNexus(
        base_url=os.getenv("MEMORANEXUS_API_URL", "http://localhost:8888"),
        api_key=os.getenv("MEMORANEXUS_API_KEY"),
    )
    try:
        await client.acreate_bank(bank_id=bank_id)
        tools = create_memoranexus_tools(client=client, bank_id=bank_id)
        agent = Agent(
            name="assistant",
            instructions="You are a helpful assistant with long-term memory. Use memoranexus_retain to store important facts. Use memoranexus_recall to search memory before answering.",
            tools=tools,
        )
        result = await Runner.run(agent, "Remember that I prefer dark mode")
        print(result.final_output)
        result = await Runner.run(agent, "What are my UI preferences?")
        print(result.final_output)
    finally:
        await client.aclose()

asyncio.run(main())
```

:::tip Jupyter Notebooks
If you're running in a Jupyter notebook, you don't need `asyncio.run()` — just use `await` directly in cells since the notebook already has an active event loop.
:::

The agent gets three tools it can call:

- **`memoranexus_retain`** — Store information to long-term memory
- **`memoranexus_recall`** — Search long-term memory for relevant facts
- **`memoranexus_reflect`** — Synthesize a reasoned answer from memories

## Auto-Inject Memories with `memory_instructions()`

Instead of relying on the agent to call `memoranexus_recall` explicitly, you can auto-inject relevant memories into the system prompt on every turn:

```python
from memoranexus_openai_agents import create_memoranexus_tools, memory_instructions

agent = Agent(
    name="assistant",
    instructions=memory_instructions(
        client=client,
        bank_id="user-123",
        base_instructions="You are a helpful assistant with long-term memory.",
    ),
    tools=create_memoranexus_tools(
        client=client,
        bank_id="user-123",
        include_recall=False,  # recall handled by memory_instructions
    ),
)
```

`memory_instructions()` returns an async callable compatible with `Agent(instructions=...)`. On each turn it recalls relevant memories and appends them to your base instructions. If recall fails or returns nothing, it gracefully falls back to `base_instructions` alone.

## Selecting Tools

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
from memoranexus_openai_agents import configure, create_memoranexus_tools

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key="your-api-key",       # Or set MEMORANEXUS_API_KEY env var
    budget="mid",                  # Recall budget: low/mid/high
    max_tokens=4096,               # Max tokens for recall results
    tags=["env:prod"],             # Tags for stored memories
    recall_tags=["scope:global"],  # Tags to filter recall
    recall_tags_match="any",       # Tag match mode
)

# Now create tools without passing client — uses global config
tools = create_memoranexus_tools(bank_id="user-123")
```

## Memory Scoping with Tags

Use tags to filter memories by topic, session, or user. Tags are not an authorization boundary: authenticate callers and verify their access to the selected bank separately.

```python
# Store memories tagged by source
tools = create_memoranexus_tools(
    client=client,
    bank_id="user-123",
    tags=["source:chat", "session:abc"],
    recall_tags=["source:chat"],
    recall_tags_match="any",
)
```

## Production Patterns

### Error Handling

The integration wraps tool failures in `MemoraNexusError`. Handle failures in your application and check the tool error behavior of your installed Agents SDK version:

```python
from memoranexus_openai_agents.errors import MemoraNexusError

# The agent will see error messages and can decide how to proceed
result = await Runner.run(agent, "What do you remember about me?")
print(result.final_output)
```

### Bank Lifecycle

Create a unique example bank before first use. After inspecting its printed ID, explicitly delete that bank with an authenticated client if you no longer need it; do not run cleanup against an existing business bank.

```python
import os
import uuid
from memoranexus_client import MemoraNexus
from memoranexus_openai_agents import create_memoranexus_tools

async def main():
    bank_id = f"openai-agents-example-{uuid.uuid4().hex}"
    print(f"Example bank: {bank_id}")
    client = MemoraNexus(
        base_url=os.getenv("MEMORANEXUS_API_URL", "http://localhost:8888"),
        api_key=os.getenv("MEMORANEXUS_API_KEY"),
    )
    try:
        await client.acreate_bank(bank_id=bank_id)
        tools = create_memoranexus_tools(client=client, bank_id=bank_id)
        # ... use tools ...
        # After checking the ID, optionally run: await client.adelete_bank(bank_id=bank_id)
    finally:
        await client.aclose()
```

### Multi-Agent Workflows

Give each agent its own memory bank, or share a bank across agents:

```python
# Per-agent memory
researcher_tools = create_memoranexus_tools(client=client, bank_id="researcher-memory")
writer_tools = create_memoranexus_tools(client=client, bank_id="writer-memory")

# Shared memory
shared_tools = create_memoranexus_tools(
    client=client,
    bank_id="team-shared",
    tags=["team:content"],
)
```

## API Reference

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
| `recall_tags_match` | `"any"` | Tag matching mode (any/all/any\_strict/all\_strict) |
| `retain_metadata` | `None` | Default metadata dict for retain operations |
| `retain_document_id` | `None` | Default document\_id for retain (groups/upserts memories) |
| `recall_types` | `None` | Fact types to filter (world, experience, observation) |
| `recall_include_entities` | `False` | Include entity information in recall results |
| `reflect_context` | `None` | Additional context for reflect operations |
| `reflect_max_tokens` | `None` | Max tokens for reflect results (defaults to `max_tokens`) |
| `reflect_response_schema` | `None` | JSON schema to constrain reflect output format |
| `reflect_tags` | `None` | Tags to filter memories used in reflect (defaults to `recall_tags`) |
| `reflect_tags_match` | `None` | Tag matching for reflect (defaults to `recall_tags_match`) |
| `include_retain` | `True` | Include the retain (store) tool |
| `include_recall` | `True` | Include the recall (search) tool |
| `include_reflect` | `True` | Include the reflect (synthesize) tool |

### `memory_instructions()`

| Parameter | Default | Description |
|---|---|---|
| `bank_id` | *required* | MemoraNexus memory bank to recall from |
| `base_instructions` | `""` | Static instructions prepended before memories |
| `client` | `None` | Pre-configured MemoraNexus client |
| `memoranexus_api_url` | `None` | API URL (used if no client provided) |
| `api_key` | `None` | API key (used if no client provided) |
| `query` | `"relevant context about the user"` | The recall query to find relevant memories |
| `budget` | `"mid"` | Recall budget level (low/mid/high) |
| `max_results` | `5` | Maximum number of memories to include |
| `max_tokens` | `4096` | Maximum tokens for recall results |
| `prefix` | `"\n\nRelevant memories:\n"` | Text prepended before the memory list |
| `tags` | `None` | Tags to filter when searching |
| `tags_match` | `"any"` | Tag matching mode |

### `configure()`

| Parameter | Default | Description |
|---|---|---|
| `memoranexus_api_url` | `http://localhost:8888` | MemoraNexus API URL |
| `api_key` | `MEMORANEXUS_API_KEY` env | API key for authentication |
| `budget` | `"mid"` | Default recall budget level |
| `max_tokens` | `4096` | Default max tokens for recall |
| `tags` | `None` | Default tags for retain operations |
| `recall_tags` | `None` | Default tags to filter recall |
| `recall_tags_match` | `"any"` | Default tag matching mode |

## Requirements

- Python >= 3.10
- openai-agents >= 0.7.0
- memoranexus-sdk >= 0.4.0
