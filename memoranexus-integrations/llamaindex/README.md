> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

# memoranexus-llamaindex

LlamaIndex integration for [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) — persistent long-term memory for AI agents.

Provides two complementary patterns:

- **Tools** (`MemoraNexusToolSpec`) — Agent-driven memory via LlamaIndex's `BaseToolSpec`. The agent decides when to retain/recall/reflect.
- **Memory** (`MemoraNexusMemory`) — Automatic memory via LlamaIndex's `BaseMemory` interface. Messages are stored on every turn and recalled as context.

## Installation

```bash
pip install memoranexus-llamaindex
```

## Quick Start: Agent Tools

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

## Quick Start: Automatic Memory

```python
from memoranexus_client import MemoraNexus
from memoranexus_llamaindex import MemoraNexusMemory

client = MemoraNexus(base_url="http://localhost:8888")
memory = MemoraNexusMemory.from_client(
    client=client,
    bank_id="user-123",
    mission="Track user preferences",
)

agent = ReActAgent(tools=tools, llm=llm, memory=memory)
```

## Configuration

```python
from memoranexus_llamaindex import configure

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key="your-api-key",
    budget="mid",
    tags=["source:llamaindex"],
    context="my-app",
    mission="Track user preferences",
)
```

## Requirements

- Python 3.10+
- `llama-index-core >= 0.11.0`
- `memoranexus-sdk >= 0.4.0`

## Documentation

- [Integration docs](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-docs/docs-integrations/llamaindex.md)
- MemoraNexus API docs
