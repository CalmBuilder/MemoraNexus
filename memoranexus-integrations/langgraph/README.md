> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.

# memoranexus-langgraph

LangGraph and LangChain integration for [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) — persistent long-term memory for AI agents.

Provides three integration patterns:
- **Tools** — retain/recall/reflect as LangChain `@tool` functions for agent-driven memory. Works with **both LangChain and LangGraph**.
- **Nodes** *(LangGraph)* — pre-built graph nodes for automatic memory injection and storage
- **Memory Instructions** — pre-fetch memories into a system prompt string. Works with **any LangChain model**, no graph needed.

## Prerequisites

- A [self-hosted](https://github.com/CalmBuilder/MemoraNexus#quick-start) MemoraNexus instance you operate; no managed cloud is configured.
- Python 3.10+

## Installation

```bash
pip install memoranexus-langgraph
```

## Quick Start: Tools

Bind MemoraNexus memory tools to your LangGraph agent so it can store and retrieve memories on demand.

```python
from memoranexus_langgraph import create_memoranexus_tools
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

# Set MEMORANEXUS_API_KEY env var to authenticate
tools = create_memoranexus_tools(bank_id="user-123")

agent = create_react_agent(
    ChatOpenAI(model="gpt-4o"),
    tools=tools,
)

result = await agent.ainvoke(
    {"messages": [{"role": "user", "content": "Remember that I prefer dark mode"}]}
)
```

### Dynamic Bank IDs with Tools

If you build the agent once and serve multiple users, omit the static `bank_id`
and resolve it per request from `config["configurable"]`:

```python
tools = create_memoranexus_tools(bank_id_from_config="user_id")
agent = create_react_agent(ChatOpenAI(model="gpt-4o"), tools=tools)

result = await agent.ainvoke(
    {"messages": [{"role": "user", "content": "Remember that I prefer dark mode"}]},
    config={"configurable": {"user_id": "user-456"}},
)
```

Passing `bank_id="user-123"` still pins all tool calls to that bank and takes
precedence over `bank_id_from_config`.

## Quick Start: Memory Nodes

Add recall and retain nodes to your graph for automatic memory injection before LLM calls and storage after responses.

```python
from memoranexus_langgraph import create_recall_node, create_retain_node
from langgraph.graph import StateGraph, MessagesState, START, END

recall = create_recall_node(bank_id="user-123")
retain = create_retain_node(bank_id="user-123")

builder = StateGraph(MessagesState)
builder.add_node("recall", recall)
builder.add_node("agent", agent_node)  # your LLM node
builder.add_node("retain", retain)

builder.add_edge(START, "recall")
builder.add_edge("recall", "agent")
builder.add_edge("agent", "retain")
builder.add_edge("retain", END)

graph = builder.compile()
```

### Dynamic Bank IDs

Use `bank_id_from_config` to resolve the bank per-request from the graph's config:

```python
recall = create_recall_node(bank_id_from_config="user_id")
retain = create_retain_node(bank_id_from_config="user_id")

# Bank ID resolved at runtime
result = await graph.ainvoke(
    {"messages": [{"role": "user", "content": "hello"}]},
    config={"configurable": {"user_id": "user-456"}},
)
```

## Quick Start: Memory Instructions

Pre-fetch memories and inject them into a system prompt. Works with any LangChain model — no graph needed.

```python
from memoranexus_langgraph import memory_instructions
from langchain_openai import ChatOpenAI

get_instructions = memory_instructions(
    bank_id="user-123",
    base_instructions="You are a helpful assistant.",
)

# Each call re-fetches memories, so it stays up to date
instructions = await get_instructions()
response = await ChatOpenAI(model="gpt-4o").ainvoke([
    {"role": "system", "content": instructions},
    {"role": "user", "content": "What do you know about me?"},
])
```

## Configuration

### Global config

```python
from memoranexus_langgraph import configure

configure(
    api_key="your-api-key",  # or set MEMORANEXUS_API_KEY env var
    budget="mid",
    tags=["source:langgraph"],
)
```

### Self-hosted instance

To connect to a self-hosted MemoraNexus instance instead of MemoraNexus Cloud:

```python
configure(
    memoranexus_api_url="http://localhost:8888",
)
```

Or pass `memoranexus_api_url` directly to any factory function:

```python
tools = create_memoranexus_tools(bank_id="user-123", memoranexus_api_url="http://localhost:8888")
```

### Per-call overrides

All factory functions accept `client`, `memoranexus_api_url`, and `api_key` to override the global config.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `memoranexus_api_url` | MemoraNexus API URL | `http://localhost:8888` |
| `api_key` | API key (or `MEMORANEXUS_API_KEY` env var) | `None` |
| `budget` | Recall budget: `low`, `mid`, `high` | `mid` |
| `max_tokens` | Max tokens for recall results | `4096` |
| `tags` | Tags applied to retain operations | `None` |
| `recall_tags` | Tags to filter recall results | `None` |
| `recall_tags_match` | Tag matching: `any`, `all`, `any_strict`, `all_strict` | `any` |

## Requirements

- Python 3.10+
- `langchain-core >= 0.3.0`
- `memoranexus-sdk >= 0.4.0`
- `langgraph >= 0.3.0` *(only for nodes pattern — install with `pip install memoranexus-langgraph[langgraph]`)*

## Documentation

- [Integration docs](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-docs/docs-integrations/langgraph.md)
- [Cookbook: ReAct agent with memory](/cookbook/recipes/langgraph-react-agent)
- MemoraNexus API docs
