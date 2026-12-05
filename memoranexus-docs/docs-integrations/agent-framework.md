---
sidebar_position: 8
title: "Microsoft Agent Framework Persistent Memory with MemoraNexus | Integration Guide"
description: "Add persistent memory to Microsoft Agent Framework agents with MemoraNexus via a context provider. Recalls relevant context before each run and retains the conversation after — no MCP, no tools to call."
---

> **Package availability:** MemoraNexus-branded packages are not currently published. Package-manager installation commands on this page are historical examples and should not be run until a trusted release is configured. Use the source in this repository; on supported Linux systems, start the server from the repository root with `./app.sh start`. Individual integrations require separate validation.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


# Microsoft Agent Framework

[View Changelog →](/changelog/integrations/agent-framework)

Persistent memory for [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) — the successor to Semantic Kernel — using [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). The integration plugs in as a **context provider**, so every agent run automatically recalls relevant memories into the agent's context and retains the conversation afterward. No MCP, and no tools the model has to remember to call.

## Quick Start

:::note Deployment
No MemoraNexus hosted service or signup is configured. Use a server you operate and its explicitly configured credentials.
:::

```bash
pip install memoranexus-agent-framework
export MEMORANEXUS_API_KEY=your-memoranexus-key
```

```python
from agent_framework.openai import OpenAIChatClient
from memoranexus_agent_framework import MemoraNexusProvider

agent = OpenAIChatClient().as_agent(
    name="assistant",
    instructions="You are a helpful assistant.",
    context_providers=[MemoraNexusProvider(bank_id="user-123")],
)

session = agent.create_session()
await agent.run("Remember that I prefer vegetarian food.", session=session)
await agent.run("Suggest a recipe.", session=session)  # recalls the preference
```

## How It Works

| Hook | Behavior |
| --- | --- |
| `before_run` | Recall memories relevant to the user's message and inject them as a `## Memories` block in the agent's instructions. |
| `after_run` | Retain the user input + agent response so future runs build on them. |

Memories live in a MemoraNexus **bank** — one per user, agent, or session (you choose via `bank_id`). Recall and retain are best-effort: a memory hiccup never blocks the agent.

## Configuration

`MemoraNexusProvider(bank_id, ...)` accepts `memoranexus_api_url`, `api_key`, `budget` (low/mid/high), `max_tokens`, `tags`, `recall_tags`, `mission`, `auto_recall`, `auto_retain`, and more. Process-wide defaults can be set with `configure(...)`.

## Self-Hosting

```bash
pip install memoranexus-all
export MEMORANEXUS_API_LLM_API_KEY=your-openai-key
memoranexus-api  # http://localhost:8888
```

```python
MemoraNexusProvider(bank_id="user-123", memoranexus_api_url="http://localhost:8888")
```

See the [integration source](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/agent-framework) for full details.
