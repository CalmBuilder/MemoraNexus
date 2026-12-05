> **Package availability:** MemoraNexus-branded packages are not currently published. Package-manager installation commands on this page are historical examples and should not be run until a trusted release is configured. Use the source in this repository; on supported Linux systems, start the server from the repository root with `./app.sh start`. Individual integrations require separate validation.

# memoranexus-haystack

Haystack integration for [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) — persistent long-term memory for AI agents.

Provides Haystack `Tool` instances that give any Haystack `Agent` persistent memory via MemoraNexus's retain/recall/reflect APIs.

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
    auto_recall=True,   # Inject memories into system prompt before each turn
    auto_retain=True,    # Store user + assistant messages after each turn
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

# Now you can skip client= and url= arguments
tools = create_memoranexus_tools(bank_id="user-123")
```

## Requirements

- Python 3.10+
- `haystack-ai >= 2.12.0`
- `memoranexus-sdk >= 0.4.0`

## Documentation

- [Integration docs](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-docs/docs-integrations/haystack.md)
- MemoraNexus API docs

