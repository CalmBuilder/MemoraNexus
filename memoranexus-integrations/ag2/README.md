> **Package availability:** MemoraNexus-branded packages are not currently published. Package-manager installation commands on this page are historical examples and should not be run until a trusted release is configured. Use the source in this repository; on supported Linux systems, start the server from the repository root with `./app.sh start`. Individual integrations require separate validation.

# memoranexus-ag2

AG2 integration for [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) — persistent long-term memory for AI agents.

Provides MemoraNexus-backed tool functions that give [AG2](https://ag2.ai) agents long-term memory across conversations via retain/recall/reflect operations.

## Prerequisites

- Python 3.10+
- Running MemoraNexus instance ([quickstart](https://github.com/CalmBuilder/MemoraNexus#quick-start))

## Installation

```bash
pip install memoranexus-ag2
```

## Quick Start

```python
from autogen import AssistantAgent, UserProxyAgent, LLMConfig
from memoranexus_ag2 import register_memoranexus_tools

llm_config = LLMConfig(api_type="openai", model="gpt-4o-mini")

with llm_config:
    assistant = AssistantAgent(
        name="assistant",
        system_message="You are a helpful assistant with long-term memory.",
    )
    user_proxy = UserProxyAgent(
        name="user",
        human_input_mode="NEVER",
    )

# Register MemoraNexus memory tools on both agents
register_memoranexus_tools(
    assistant, user_proxy,
    bank_id="my-bank",
    memoranexus_api_url="http://localhost:8888",
)

# The assistant can now use memoranexus_retain, memoranexus_recall, memoranexus_reflect
result = user_proxy.initiate_chat(
    assistant,
    message="Remember that I prefer Python over JavaScript.",
)
```

## Tools

| Tool | Operation | Description |
|------|-----------|-------------|
| `memoranexus_retain` | Retain | Store facts, preferences, decisions to long-term memory |
| `memoranexus_recall` | Recall | Multi-strategy search across stored memories |
| `memoranexus_reflect` | Reflect | Synthesize reasoned answers from memories |

## Configuration

### Global config

```python
from memoranexus_ag2 import configure

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key="your-key",       # or set MEMORANEXUS_API_KEY env var
    budget="mid",              # low / mid / high
    max_tokens=4096,
    tags=["source:ag2"],       # default tags for retain
)
```

### Per-call overrides

All global settings can be overridden per `create_memoranexus_tools()` call:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `bank_id` | Memory bank ID (required) | — |
| `client` | Pre-configured `MemoraNexus` client | — |
| `memoranexus_api_url` | API URL | Global config or production |
| `api_key` | API key | Global config or env var |
| `budget` | Recall/reflect budget | `"mid"` |
| `max_tokens` | Max tokens for recall | `4096` |
| `tags` | Tags for retain operations | `None` |
| `recall_tags` | Tags to filter recall | `None` |
| `recall_tags_match` | Tag match mode | `"any"` |
| `retain_metadata` | Metadata dict for retain | `None` |
| `retain_document_id` | Document ID for retain | `None` |
| `recall_types` | Fact types to filter | `None` |
| `recall_include_entities` | Include entities in recall | `False` |
| `reflect_context` | Additional context for reflect | `None` |
| `reflect_max_tokens` | Max tokens for reflect | `max_tokens` |
| `reflect_response_schema` | JSON schema for reflect output | `None` |
| `reflect_tags` | Tags for reflect (fallback: `recall_tags`) | `None` |
| `reflect_tags_match` | Tag match for reflect | `recall_tags_match` |

## Advanced: Manual Registration

```python
from memoranexus_ag2 import create_memoranexus_tools

tools = create_memoranexus_tools(
    bank_id="my-bank",
    memoranexus_api_url="http://localhost:8888",
)
for tool_fn in tools:
    assistant.register_for_llm(description=tool_fn.__doc__)(tool_fn)
    user_proxy.register_for_execution()(tool_fn)
```

## Advanced: GroupChat with Shared Memory

```python
from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager, LLMConfig
from memoranexus_ag2 import register_memoranexus_tools

llm_config = LLMConfig(api_type="openai", model="gpt-4o-mini")

with llm_config:
    researcher = AssistantAgent(name="researcher", system_message="You research topics.")
    writer = AssistantAgent(name="writer", system_message="You write content.")
    executor = UserProxyAgent(name="executor", human_input_mode="NEVER")

# All agents share the same memory bank
for agent in [researcher, writer]:
    register_memoranexus_tools(agent, executor, bank_id="team-memory")

group_chat = GroupChat(agents=[researcher, writer, executor], messages=[])
manager = GroupChatManager(groupchat=group_chat)
```

## Requirements

- `ag2>=0.9.0`
- `memoranexus-sdk>=0.4.0`

## Documentation

- [MemoraNexus Documentation](../../memoranexus-docs/)
- [AG2 Documentation](https://docs.ag2.ai)
- [API Reference](../../memoranexus-docs/docs/developer/api/quickstart.mdx)
