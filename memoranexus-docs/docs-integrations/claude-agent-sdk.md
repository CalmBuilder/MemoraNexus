---
title: "Claude Agent SDK Persistent Memory with MemoraNexus | Integration"
description: "Add persistent long-term memory to Anthropic's Claude Agent SDK with MemoraNexus. Drop-in MCP memory tools let agents retain, recall, and reflect, while hooks inject relevant memories automatically every turn."
---

> **Package availability:** MemoraNexus-branded packages are not currently published. Package-manager installation commands on this page are historical examples and should not be run until a trusted release is configured. Use the source in this repository; on supported Linux systems, start the server from the repository root with `./app.sh start`. Individual integrations require separate validation.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


# Claude Agent SDK

Persistent long-term memory for Anthropic's [Claude Agent SDK](https://pypi.org/project/claude-agent-sdk/) via [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). Expose retain/recall/reflect as MCP tools so the agent decides when to use memory, or wire up hooks to inject relevant memories automatically before every turn.

[View Changelog →](/changelog/integrations/claude-agent-sdk)

## Quick Start

:::note Deployment
No MemoraNexus hosted service or signup is configured. Use a server you operate and its explicitly configured credentials.
:::

```bash
pip install memoranexus-claude-agent-sdk
```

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

## Features

- **Memory Tools** — retain, recall, and reflect exposed as MCP tools the agent can call on its own
- **Automatic Hooks** — inject relevant memories into context before each turn and retain conversation content after, with no explicit tool calls
- **Per-Agent Banks** — isolate memory per agent or user with a `bank_id`
- **Cloud or Self-Hosted** — point at a MemoraNexus deployment you operate

## Learn More

- [Claude Agent SDK cookbook recipe](/cookbook/recipes/claude-agent-sdk)
- [Source on GitHub](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/claude-agent-sdk)
