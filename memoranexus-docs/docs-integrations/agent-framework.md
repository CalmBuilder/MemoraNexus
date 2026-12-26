---
sidebar_position: 8
title: "Microsoft Agent Framework Persistent Memory with MemoraNexus | Integration Guide"
description: "Add persistent memory to Microsoft Agent Framework agents with MemoraNexus via a context provider. Attempts to recall context before each run and retain the conversation after — no MCP, no tools to call."
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


# Microsoft Agent Framework

[View Changelog →](/changelog/integrations/agent-framework)

Persistent memory for [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) — the successor to Semantic Kernel — using [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). The integration plugs in as a **context provider**. When the framework invokes its enabled hooks, it attempts to recall context before a run and retain the conversation afterward. This path does not depend on MCP tool selection; empty input and errors can prevent either operation.

:::warning Verification and data scope
This page describes the current source; a real Microsoft Agent Framework and model have not been validated end to end here. Model calls may incur charges. Replace the fixed `user-123` bank with a disposable bank you are authorized to use. Bank IDs and tags are not authentication or authorization.
:::

## Quick Start

:::note Deployment
No MemoraNexus hosted service or signup is configured. Use a server you operate and its explicitly configured credentials.
:::

The following historical install example requires a trusted source that actually provides the package.

```bash
pip install memoranexus-agent-framework
export MEMORANEXUS_API_KEY=your-memoranexus-key
```

The following is a usage example: run `await` inside an async function and configure your own model endpoint and credentials. Results depend on your framework and service.

```python
from agent_framework.openai import OpenAIChatClient
from memoranexus_agent_framework import MemoraNexusProvider

agent = OpenAIChatClient().as_agent(
    name="assistant",
    instructions="You are a helpful assistant.",
    context_providers=[MemoraNexusProvider(bank_id="user-123", retain_async=False)],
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

Memories live in a MemoraNexus **bank** selected via `bank_id`. The hooks can be disabled independently. Bank, Recall and Retain request failures caught by the hooks are logged at debug level for bank setup and recall, and at warning level for retention; other failures while constructing input or injecting context can still propagate. A normal reply alone does not prove a memory was retained or recalled; inspect the bank, documents and request logs. Recalled text is injected into agent instructions: treat memory as untrusted data, restrict who can write it, and apply your application’s authorization and prompt-injection defenses.

Automatic retention derives a stable document ID from the session ID and turn text. Replaying the same turn reuses that document. By default, `retain_async=True` queues the write. Set it to `False` for back-to-back runs that need to recall the preceding turn.

## One bank per user

Use an authenticated user ID that stays stable throughout the turn. Pass a function instead of a string to pick the bank on each run. It receives the `AgentSession` (or `None`) and the session state:

```python
MemoraNexusProvider(bank_id=lambda session, state: f"user-{state['user_id']}")
```

Add `session_tag=True` to tag retained memories `session:<session_id>`, which you can filter on with `recall_tags`.

## Memory tools

Set `enable_tools=True` to give the agent `memoranexus_retain`, `memoranexus_recall` and `memoranexus_reflect` tools, bound to the run's bank. They work alongside automatic recall and retain. If a tool call fails (server unreachable, reflect timeout), the run keeps going: the model gets an `Error: Function failed.` result and Agent Framework logs the exception.

## Configuration

`MemoraNexusProvider(bank_id, ...)` accepts `memoranexus_api_url`, `api_key`, `budget` (low/mid/high), `max_tokens`, `tags`, `recall_tags`, `mission`, `auto_recall`, `auto_retain`, and more. Process-wide defaults can be set with `configure(...)`. With `mission` set, the first operation may create or update the bank; the provider marks initialization complete even if that attempt fails, so the same instance will not retry that bank automatically. Check logs and the target bank before retrying.

:::warning Endpoint and credentials
Unless a prebuilt client is passed, the URL comes from the explicit argument, `configure(...)`, or `http://localhost:8888`; this integration does not read `MEMORANEXUS_API_URL`. The current resolver chooses URL and API key separately: an explicit new URL may still use a key from global configuration or the `MEMORANEXUS_API_KEY` environment variable. Confirm that the key belongs to that server. To control credentials explicitly, construct a client and pass it as `client=`. Default tag matching may include untagged memories; filtering is not authorization.
:::

## Self-Hosting

On supported Linux systems, run `./app.sh start` from this repository. The package commands below are historical and require a trusted package source.

```bash
pip install memoranexus-all
export MEMORANEXUS_API_LLM_API_KEY=your-openai-key
memoranexus-api  # http://localhost:8888
```

```python
MemoraNexusProvider(bank_id="user-123", memoranexus_api_url="http://localhost:8888")
```

See the [integration source](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/agent-framework) for full details.
