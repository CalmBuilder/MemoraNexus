> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.

# memoranexus-agno

Persistent memory tools for Agno agents via MemoraNexus. Give your agents long-term memory with retain, recall, and reflect — using Agno's native Toolkit pattern.

## Features

- **Native Toolkit** - Extends Agno's `Toolkit` base class, just like `Mem0Tools`
- **Memory Instructions** - Pre-recall memories for injection into `Agent(instructions=[...])`
- **Three Memory Tools** - Retain (store), Recall (search), Reflect (synthesize) — include any combination
- **Flexible Bank Resolution** - Static bank ID, `RunContext.user_id`, or custom resolver
- **Simple Configuration** - Configure once globally, or pass a client directly

## Installation

```bash
pip install memoranexus-agno
```

## Quick Start

> **Deployment:** No MemoraNexus hosted service or signup is configured. Use a server you operate.

```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from memoranexus_agno import MemoraNexusTools

agent = Agent(
    model=OpenAIChat(id="gpt-4o-mini"),
    tools=[MemoraNexusTools(
        bank_id="user-123",
        memoranexus_api_url="http://localhost:8888",
        api_key="example-api-key",  # or set MEMORANEXUS_API_KEY env var
    )],
)

agent.print_response("Remember that I prefer dark mode")
agent.print_response("What are my preferences?")
```

The agent now has three tools it can call:

- **`retain_memory`** — Store information to long-term memory
- **`recall_memory`** — Search long-term memory for relevant facts
- **`reflect_on_memory`** — Synthesize a reasoned answer from memories

### Self-hosting (local development)

If you're running MemoraNexus locally with `./scripts/dev/start-api.sh`, point at your local server instead:

```python
tools=[MemoraNexusTools(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
)]
```

See the [MemoraNexus installation guide](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-docs/docs/developer/installation.md) for self-hosting setup.

## With Memory Instructions

Pre-recall relevant memories and inject them into the system prompt:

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
3. **`run_context.user_id`** — Automatic per-user banks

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

## Global Configuration

Instead of passing connection details to every toolkit, configure once:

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
| `memoranexus_api_url` | MemoraNexus Cloud (`http://localhost:8888`) | MemoraNexus API URL |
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

## License

MIT
