---
title: "Guide: Add Haystack Memory with MemoraNexus"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, haystack, agents, memory]
description: "Add Haystack memory with MemoraNexus using the memoranexus-haystack package, so your agent can recall relevant memories and retain new facts across turns."
image: /img/guides/guide-haystack-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


![Guide: Add Haystack Memory with MemoraNexus](/img/guides/guide-haystack-memory-with-memoranexus.svg)

If you want **Haystack memory with MemoraNexus**, the cleanest setup is the `memoranexus-haystack` package. It gives any Haystack `Agent` persistent long-term memory backed by MemoraNexus's retain, recall, and reflect APIs. That means your agent can remember facts across turns and sessions instead of starting cold every time.

The package offers two complementary patterns. `create_memoranexus_tools(...)` returns a list of Haystack `Tool`s — `retain_memory`, `recall_memory`, and `reflect_on_memory` — that the model can call directly inside a turn. `MemoraNexusMemoryWrapper` is a Haystack `Toolset` that bundles the same tools and adds optional auto-recall (inject relevant memories into the system prompt before each turn) and auto-retain (store user and assistant messages after each turn).

This guide walks through installing the package, pointing it at your MemoraNexus backend, wiring the tools into an `Agent`, and a quick verification flow so you can confirm memory is actually being used. Keep the [docs home](/) and the [quickstart guide](/developer/api/quickstart) nearby while you work.

<!-- truncate -->

> **Quick answer**
>
> 1. `pip install memoranexus-haystack`.
> 2. Create a `MemoraNexus` client pointed at your backend (`base_url` or `MEMORANEXUS_API_KEY` for Cloud).
> 3. Build tools with `create_memoranexus_tools(client=client, bank_id="user-123")`.
> 4. Pass the tools to a Haystack `Agent`, or use `MemoraNexusMemoryWrapper` for automatic recall/retain.
> 5. Verify that a later turn recalls what an earlier one stored.

## Prerequisites

Before you start, make sure you have:

- Python 3.10+
- A Haystack project using `haystack-ai >= 2.12.0`
- `memoranexus-sdk >= 0.4.0` (installed as a dependency of `memoranexus-haystack`)
- A reachable MemoraNexus server you operate

## Step 1: Install the package

Install the integration package:

```bash
pip install memoranexus-haystack
```

This pulls in the MemoraNexus client so you can build memory tools for a Haystack `Agent`.

## Step 2: Point it at MemoraNexus

Create a `MemoraNexus` client for your backend. For a self-hosted server, pass the `base_url`:

```python
from memoranexus_client import MemoraNexus

client = MemoraNexus(base_url="http://localhost:8888")
```

The API URL defaults to `http://localhost:8888`, a local example, and the optional API key falls back to the `MEMORANEXUS_API_KEY` environment variable. You can also set connection defaults once with `configure()` so you can omit `client=` / `memoranexus_api_url=` on every call:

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
```

After `configure()`, you can build tools with just a `bank_id`.

## Step 3: Add memory tools to your Agent

Create the MemoraNexus tools and pass them to a Haystack `Agent`:

```python
from memoranexus_haystack import create_memoranexus_tools
from haystack.components.agents import Agent
from haystack.components.generators.chat import OpenAIChatGenerator
from haystack.dataclasses import ChatMessage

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

If you only want retain and recall, drop the reflect tool:

```python
# Only retain + recall (no reflect)
tools = create_memoranexus_tools(
    client=client,
    bank_id="user-123",
    include_reflect=False,
)
```

## How memory works

With `create_memoranexus_tools(...)`, the model decides when to call memory. It calls `retain_memory` to store important facts, `recall_memory` to search memory before answering, and `reflect_on_memory` to reason over what it has stored. The `bank_id` scopes those memories, so a per-user or per-agent bank keeps stores isolated.

If you would rather not rely on the model to call the tools, use `MemoraNexusMemoryWrapper`, a `Toolset` that bundles the same tools plus automatic behavior:

```python
from memoranexus_haystack import MemoraNexusMemoryWrapper

toolset = MemoraNexusMemoryWrapper(
    client=client,
    bank_id="user-123",
    mission="Track user preferences",
    auto_recall=True,   # Inject memories into the system prompt before each turn
    auto_retain=True,   # Store user + assistant messages after each turn
)

agent = Agent(
    chat_generator=OpenAIChatGenerator(model="gpt-4o-mini"),
    tools=toolset,
    system_prompt="You are a helpful assistant with long-term memory.",
)

# Use toolset.run() for automatic memory behavior
result = toolset.run(agent, messages=[ChatMessage.from_user("I prefer dark mode")])
```

With `auto_recall=True`, relevant memories are injected into the system prompt before each turn. With `auto_retain=True`, the user and assistant messages are stored after each turn. To get that automatic behavior, call `toolset.run(agent, ...)` rather than `agent.run(...)`.

For lower-level behavior, read [MemoraNexus's recall API](/developer/api/recall) and [MemoraNexus's retain API](/developer/api/retain).

## Verify that memory is working

A good test sequence is:

1. run the agent and tell it something to remember (for example, "Remember that I prefer dark mode")
2. let the agent retain that fact — either through a `retain_memory` tool call or `auto_retain`
3. start a fresh turn (or a new run) and ask about the earlier fact
4. confirm the agent recalls it

For example:

- turn one stores that the user prefers dark mode
- turn two asks what the user's UI preferences are

If the agent surfaces the earlier preference, the setup is working.

## Common mistakes

### Expecting auto behavior from `agent.run()`

Auto-recall and auto-retain run through `MemoraNexusMemoryWrapper.run()`. If you call `agent.run(...)` directly with the wrapper, you get the tools but not the automatic recall/retain — use `toolset.run(agent, ...)`.

### Reusing one bank for every user

Memories are scoped by `bank_id`. If every user shares a bank, their memories mix. Use a distinct `bank_id` (for example per user or per agent) to keep stores isolated.

### Assuming the model always calls the tools

With `create_memoranexus_tools(...)` alone, memory is model-driven. If the system prompt does not instruct the model to store and search memory, it may skip the calls. Guide it in the prompt, or switch to `MemoraNexusMemoryWrapper` for automatic behavior.

### Forgetting to point at the right backend

The API URL defaults to `http://localhost:8888`, a local example. Pass a reachable server as `base_url` on the client or `memoranexus_api_url` to `configure()`.

## FAQ

### Do I need MemoraNexus Cloud?

No. A self-hosted MemoraNexus server works too — pass its `base_url` to the `MemoraNexus` client (or `memoranexus_api_url` to `configure()`).

### What is the difference between the tools and the wrapper?

`create_memoranexus_tools(...)` gives the model memory tools it can call itself. `MemoraNexusMemoryWrapper` bundles the same tools and adds optional auto-recall and auto-retain so memory happens without the model needing to call the tools.

### How is memory scoped?

By `bank_id`. Each bank is an isolated memory store, so use a distinct bank per user or agent.

### Can I use only retain and recall?

Yes. Pass `include_reflect=False` to `create_memoranexus_tools(...)` to get just `retain_memory` and `recall_memory`.

## Next Steps

- Start and secure a server you operate
- Read the [full MemoraNexus docs](/)
- Follow the [quickstart guide](/developer/api/quickstart)
- Review [MemoraNexus's recall API](/developer/api/recall)
- Review [MemoraNexus's retain API](/developer/api/retain)
- Read the [Haystack integration docs](/sdks/integrations/haystack)
