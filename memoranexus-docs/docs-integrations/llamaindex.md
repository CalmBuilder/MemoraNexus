---
sidebar_position: 8
title: "LlamaIndex Persistent Memory with MemoraNexus | Integration"
description: "Add long-term memory to LlamaIndex agents with MemoraNexus. Supports agent-driven tools (MemoraNexusToolSpec) and automatic memory via the BaseMemory interface."
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

# LlamaIndex

Persistent long-term memory for [LlamaIndex](https://docs.llamaindex.ai/) agents via MemoraNexus. The `memoranexus-llamaindex` package provides two complementary patterns:

- **`MemoraNexusToolSpec`** — Agent-driven memory tools (retain/recall/reflect)
- **`MemoraNexusMemory`** — Automatic memory via LlamaIndex's `BaseMemory` interface

[View Changelog →](/changelog/integrations/llamaindex)

## Installation

```bash
pip install memoranexus-llamaindex
```

---

## Automatic Memory (BaseMemory)

This pattern integrates MemoraNexus with LlamaIndex memory. When the installed framework invokes `aget()` or `aput()`, it can recall context and retain messages. Verify the actual agent integration in your environment.

The fixed `user-123` IDs below are illustrative. Use a unique bank on an isolated test service and verify authentication and authorization before use. Calls may incur model charges.

```python
import asyncio
from memoranexus_client import MemoraNexus
from memoranexus_llamaindex import MemoraNexusMemory
from llama_index.core.agent import ReActAgent
from llama_index.llms.openai import OpenAI

async def main():
    client = MemoraNexus(base_url="http://localhost:8888")

    memory = MemoraNexusMemory.from_client(
        client=client,
        bank_id="user-123",
        mission="Track user preferences and project context",
    )

    agent = ReActAgent(tools=[], llm=OpenAI(model="gpt-4o"))
    response = await agent.run("Remember that I prefer dark mode", memory=memory)
    print(response)

asyncio.run(main())
```

### How It Works

| Event | What Happens |
|-------|-------------|
| Agent receives input | `aget(input)` recalls relevant memories from MemoraNexus, prepends as system message |
| Agent produces output | `aput(message)` retains the message to MemoraNexus for future recall |
| New session starts | Previous memories are available via recall; local chat buffer starts empty |

### `MemoraNexusMemory.from_client()`

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `client` | `MemoraNexus` | *required* | MemoraNexus client instance |
| `bank_id` | `str` | *required* | Memory bank ID |
| `mission` | `str` | `None` | When set, attempts to create or update the bank with this mission on first use |
| `context` | `str` | `"llamaindex"` | Source label for retain operations |
| `budget` | `str` | `"mid"` | Recall budget level |
| `max_tokens` | `int` | `4096` | Max recall tokens |
| `tags` | `list[str]` | `None` | Tags for retain operations |
| `recall_tags` | `list[str]` | `None` | Tags to filter recall |
| `recall_tags_match` | `str` | `"any"` | Tag matching mode |
| `system_prompt` | `str` | *(built-in)* | Template for memory system message. Must contain `{memories}` |
| `chat_history_limit` | `int` | `100` | Max messages in local buffer |

Also available: `MemoraNexusMemory.from_url(memoranexus_api_url, bank_id, ...)` for creating without a pre-built client.

---

## Agent-Driven Tools (BaseToolSpec)

For explicit control, expose retain/recall/reflect as tools the agent can choose to call.

### Quick Start: Tool Spec

```python
import asyncio
from memoranexus_client import MemoraNexus
from memoranexus_llamaindex import MemoraNexusToolSpec
from llama_index.llms.openai import OpenAI
from llama_index.core.agent import ReActAgent

async def main():
    client = MemoraNexus(base_url="http://localhost:8888")

    spec = MemoraNexusToolSpec(
        client=client,
        bank_id="user-123",
        mission="Track user preferences",
    )
    tools = spec.to_tool_list()

    agent = ReActAgent(tools=tools, llm=OpenAI(model="gpt-4o"))
    response = await agent.run("Remember that I prefer dark mode")
    print(response)

asyncio.run(main())
```

### Quick Start: Factory Function

```python
from memoranexus_llamaindex import create_memoranexus_tools

tools = create_memoranexus_tools(
    client=client,
    bank_id="user-123",
    mission="Track user preferences",
)
```

### Selecting Tools

```python
# Via to_tool_list()
tools = spec.to_tool_list(spec_functions=["recall_memory", "reflect_on_memory"])

# Via factory flags
tools = create_memoranexus_tools(
    client=client,
    bank_id="user-123",
    include_retain=True,
    include_recall=True,
    include_reflect=False,
)
```

### Configuration

Set defaults via `configure()`, override per-call:

```python
from memoranexus_llamaindex import configure

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key="your-api-key",  # or set MEMORANEXUS_API_KEY env var
    budget="mid",
    tags=["source:llamaindex"],
    context="my-app",
    mission="Track user preferences",
)

# Now create tools without passing client/url
tools = create_memoranexus_tools(bank_id="user-123")
```

### `MemoraNexusToolSpec()`

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `bank_id` | `str` | *required* | MemoraNexus memory bank to operate on |
| `client` | `MemoraNexus` | `None` | Pre-configured MemoraNexus client |
| `memoranexus_api_url` | `str` | `None` | API URL (used if no client provided) |
| `api_key` | `str` | `None` | API key (used if no client provided) |
| `budget` | `str` | `None` → `"mid"` | Recall/reflect budget: `low`, `mid`, `high` |
| `max_tokens` | `int` | `None` → `4096` | Max tokens for recall results |
| `tags` | `list[str]` | `None` | Tags applied when storing memories |
| `recall_tags` | `list[str]` | `None` | Tags to filter recall results |
| `recall_tags_match` | `str` | `None` → `"any"` | Tag matching: `any`, `all`, `any_strict`, `all_strict` |
| `retain_metadata` | `dict[str, str]` | `None` | Default metadata for retain operations |
| `retain_document_id` | `str` | `None` | Document ID for retain. Generates a session ID plus random suffix if not set |
| `retain_context` | `str` | `"llamaindex"` | Source label for retain operations |
| `recall_types` | `list[str]` | `None` | Fact types: `world`, `experience`, `observation` |
| `recall_include_entities` | `bool` | `False` | Include entity info in recall results |
| `reflect_context` | `str` | `None` | Additional context for reflect |
| `reflect_max_tokens` | `int` | `None` | Max tokens for reflect (defaults to `max_tokens`) |
| `reflect_response_schema` | `dict` | `None` | JSON schema to constrain reflect output |
| `reflect_tags` | `list[str]` | `None` | Tags for reflect (defaults to `recall_tags`) |
| `reflect_tags_match` | `str` | `None` | Tag matching for reflect (defaults to `recall_tags_match`) |
| `mission` | `str` | `None` | When set, attempts to create or update the bank with this mission on first use |

---

## Production Patterns

### Bank Mission

Set a mission to give the memory engine context for fact extraction:

```python
# Tools
spec = MemoraNexusToolSpec(
    client=client,
    bank_id="user-123",
    mission="Track user coding preferences, project context, and technical decisions",
)

# Memory
memory = MemoraNexusMemory.from_client(
    client=client,
    bank_id="user-123",
    mission="Track user coding preferences, project context, and technical decisions",
)
```

When `mission` is set, the integration attempts to create or update the bank on first use; an existing bank may therefore be updated. Errors during that initialization are logged and the attempt is marked complete, so inspect the logs and verify the bank configuration. Use a unique test bank when trying the examples.

### Memory Scoping with Tags

```python
spec = MemoraNexusToolSpec(
    client=client,
    bank_id="user-123",
    tags=["source:chat", "session:abc"],        # applied to all retains
    recall_tags=["source:chat"],                 # filter recalls to chat memories
    recall_tags_match="any",
)
```

### Error Handling

The tool methods log errors and return failure text. The memory adapter logs retain or recall failures; failed recall returns no memory context while the local chat buffer can continue. Check logs and results before assuming memory was stored or retrieved.

### Combining Tools + Memory

Use both patterns together for maximum flexibility:

```python
from memoranexus_llamaindex import create_memoranexus_tools, MemoraNexusMemory

# Automatic memory for context enrichment
memory = MemoraNexusMemory.from_client(client=client, bank_id="user-123")

# Explicit tools for agent-driven reflect
tools = create_memoranexus_tools(
    client=client,
    bank_id="user-123",
    include_retain=False,   # memory handles retain automatically
    include_recall=False,   # memory handles recall automatically
    include_reflect=True,   # agent can still explicitly reflect
)

agent = ReActAgent(tools=tools, llm=llm)

# Pass memory to run()
response = await agent.run("What should I prioritize?", memory=memory)
```

## Requirements

- Python 3.10+
- `llama-index-core >= 0.11.0`
- `memoranexus-sdk >= 0.4.0`
