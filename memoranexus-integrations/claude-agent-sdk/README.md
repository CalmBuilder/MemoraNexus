> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

# memoranexus-claude-agent-sdk

Persistent memory tools and hooks for the [Claude Agent SDK](https://pypi.org/project/claude-agent-sdk/), powered by [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus).

## Installation

```bash
pip install memoranexus-claude-agent-sdk
```

## Quick Start

### Tools (explicit memory)

Give your Claude agent retain/recall/reflect tools so it can decide when to use memory:

```python
from claude_agent_sdk import query, ClaudeAgentOptions
from memoranexus_claude_agent_sdk import create_memoranexus_server

server = create_memoranexus_server(
    bank_id="my-agent",
    memoranexus_api_url="http://localhost:8888",
)

async for msg in query(
    prompt="Remember that I prefer dark mode. Then check what you know about me.",
    options=ClaudeAgentOptions(
        mcp_servers={"memoranexus": server},
        allowed_tools=["mcp__memoranexus__*"],
    ),
):
    print(msg)
```

### Hooks (automatic memory)

Auto-recall relevant memories before each prompt and auto-retain results after each session:

```python
from claude_agent_sdk import query, ClaudeAgentOptions
from memoranexus_claude_agent_sdk import create_memoranexus_server, create_memory_hooks

server = create_memoranexus_server(bank_id="my-agent", memoranexus_api_url="http://localhost:8888")
hooks = create_memory_hooks(bank_id="my-agent", memoranexus_api_url="http://localhost:8888")

async for msg in query(
    prompt="Help me refactor the auth module.",
    options=ClaudeAgentOptions(
        mcp_servers={"memoranexus": server},
        allowed_tools=["mcp__memoranexus__*"],
        hooks=hooks,
    ),
):
    print(msg)
```

### Global configuration

```python
from memoranexus_claude_agent_sdk import configure

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key="your-api-key",
    budget="mid",
)
```

## Hook Configuration

Fine-tune automatic memory behavior:

```python
from memoranexus_claude_agent_sdk import MemoryHookConfig, create_memory_hooks

hooks = create_memory_hooks(
    bank_id="my-agent",
    hook_config=MemoryHookConfig(
        auto_recall=True,           # inject memories before each prompt
        auto_retain=True,           # save results after each session
        retain_on_tools=["Bash"],   # also retain notable Bash outputs
        recall_max_results=5,       # max memories to inject
        retain_tags=["source:my-app"],
    ),
)
```
