---
sidebar_position: 5
title: "CrewAI Persistent Memory with MemoraNexus | Integration Guide"
description: "Connect CrewAI agents to MemoraNexus memory through a storage adapter and reflect tool."
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


> **API token examples:** Replace `YOUR_API_TOKEN` with a token from your deployment operator only when authentication is required. The default local server has no account authentication.

# CrewAI

Persistent memory for AI agent crews via [CrewAI](https://github.com/crewAIInc/crewAI). Give your crews long-term memory with fact extraction, entity tracking, and temporal awareness.

[View Changelog →](/changelog/integrations/crewai)

## Features

- **Drop-in Storage Backend** - Implements CrewAI's `Storage` interface for `ExternalMemory`
- **Storage Interface** - CrewAI can call the adapter to store and retrieve memories
- **Per-Agent Banks** - Optionally give each agent its own isolated memory bank
- **Reflect Tool** - Agents can explicitly reason over memories with disposition-aware synthesis
- **Simple Configuration** - Configure once, use everywhere

## Installation

```bash
pip install memoranexus-crewai
```

## Quick Start

:::note Deployment
No MemoraNexus hosted service or signup is configured. Use a server you operate and its explicitly configured credentials.
:::

```python
from memoranexus_crewai import configure, MemoraNexusStorage
from crewai.memory.external.external_memory import ExternalMemory
from crewai import Agent, Crew, Task

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",  # or set MEMORANEXUS_API_KEY env var
)

crew = Crew(
    agents=[Agent(role="Researcher", goal="Find information", backstory="...")],
    tasks=[Task(description="Research AI trends", expected_output="Report")],
    external_memory=ExternalMemory(
        storage=MemoraNexusStorage(bank_id="my-crew")
    ),
)

crew.kickoff()
```

When the installed CrewAI version invokes the storage adapter, `search()` queries memories and `save()` stores content. Verify the actual call flow in your application. Stored data persists according to your MemoraNexus deployment. The fixed IDs in these examples are illustrative: use a unique bank on an isolated test service, and authorize access separately.

### Self-hosting (local development)

For a local source checkout started with `./app.sh start`, configure the API address reachable from your process:

```python
configure(memoranexus_api_url="http://localhost:8888")
```

See the [installation guide](/developer/installation) for self-hosting setup.

## How It Works

The integration maps CrewAI's 3-method `Storage` interface to MemoraNexus's API:

| CrewAI | MemoraNexus | What happens |
|--------|-----------|--------------|
| `save(value, metadata, agent)` | `retain(bank_id, content, ...)` | Task output is stored. MemoraNexus extracts facts, entities, and relationships from the raw text. |
| `search(query, limit)` | `recall(bank_id, query, ...)` | CrewAI constructs a query from the task description. MemoraNexus runs semantic search, BM25, graph traversal, and reranking. |
| `reset()` | `delete_bank(bank_id)` | Wipes the bank and optionally recreates it with its original mission. |

The installed CrewAI version controls when it calls `search()` and `save()`; verify this behavior in your own application. `reset()` deletes the base bank, including its facts and related data. It does not delete per-agent banks, and failures are logged rather than raised; verify the result before assuming cleanup succeeded.

## Configuration Options

```python
from memoranexus_crewai import configure

configure(
    memoranexus_api_url="http://localhost:8888",  # local example; use an address reachable by this process
    api_key="your-api-key",                     # Or set MEMORANEXUS_API_KEY env var
    budget="mid",                               # Recall budget: "low", "mid", "high"
    max_tokens=4096,                            # Max tokens for recall results
    tags=["env:prod"],                          # Tags for stored memories
    recall_tags=["scope:global"],               # Tags to filter recall
    recall_tags_match="any",                    # Tag match: any/all/any_strict/all_strict
    verbose=True,                               # Enable logging
)
```

### Per-Storage Overrides

Constructor arguments override global configuration:

```python
storage = MemoraNexusStorage(
    bank_id="my-crew",
    budget="high",
    max_tokens=8192,
    tags=["team:alpha"],
)
```

## Bank Missions

Set a mission to guide how MemoraNexus processes and organizes memories:

```python
storage = MemoraNexusStorage(
    bank_id="my-crew",
    mission="Track software architecture decisions, technical debt, and team preferences.",
)
```

## Per-Agent Memory Banks

Give each agent its own isolated memory bank:

```python
storage = MemoraNexusStorage(
    bank_id="my-crew",
    per_agent_banks=True,
    # Researcher -> "my-crew-researcher"
    # Writer     -> "my-crew-writer"
)
```

Or use a custom bank resolver for full control:

```python
storage = MemoraNexusStorage(
    bank_id="my-crew",
    bank_resolver=lambda base, agent: f"{base}-{agent.lower()}" if agent else base,
)
```

:::info
When `per_agent_banks=True`, the automatic `search()` at task start queries the base bank (shared context), since CrewAI's `search()` method does not receive the agent parameter. For per-agent search isolation, create separate `MemoraNexusStorage` instances per agent.
:::

## Reflect Tool

CrewAI's storage interface only supports save/search/reset. To give agents access to MemoraNexus's `reflect` (disposition-aware memory synthesis), add it as a tool:

```python
from memoranexus_crewai import MemoraNexusReflectTool

reflect_tool = MemoraNexusReflectTool(
    bank_id="my-crew",
    budget="mid",
    reflect_context="You are helping a software team track decisions.",
)

agent = Agent(
    role="Analyst",
    goal="Analyze project history",
    backstory="...",
    tools=[reflect_tool],
)
```

When the agent calls this tool, it gets a synthesized, contextual answer based on all relevant memories rather than raw fact snippets.

## Full Example

A research crew that remembers findings across runs:

```python
from memoranexus_crewai import configure, MemoraNexusStorage, MemoraNexusReflectTool
from crewai.memory.external.external_memory import ExternalMemory
from crewai import Agent, Crew, Task

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",
)

storage = MemoraNexusStorage(
    bank_id="research-crew",
    mission="Track technology research findings and comparisons.",
)

reflect_tool = MemoraNexusReflectTool(bank_id="research-crew", budget="mid")

researcher = Agent(
    role="Researcher",
    goal="Research topics, building on prior knowledge.",
    backstory="Before starting, use memoranexus_reflect to check what you already know.",
    tools=[reflect_tool],
)

writer = Agent(
    role="Writer",
    goal="Write summaries incorporating prior findings.",
    backstory="Use memoranexus_reflect to recall prior research.",
    tools=[reflect_tool],
)

crew = Crew(
    agents=[researcher, writer],
    tasks=[
        Task(description="Research the benefits of Rust", expected_output="Analysis", agent=researcher),
        Task(description="Write an executive summary", expected_output="Summary", agent=writer),
    ],
    external_memory=ExternalMemory(storage=storage),
)

# Run 1: researches Rust, stores findings
crew.kickoff()

# Run 2: recalls Rust research when comparing with Go
crew.tasks[0].description = "Compare Rust with Go"
crew.kickoff()
```

## API Reference

### Configuration

| Function | Description |
|----------|-------------|
| `configure(...)` | Set global connection and default settings |
| `get_config()` | Get current configuration |
| `reset_config()` | Reset configuration to None |

### Storage

| Parameter | Default | Description |
|-----------|---------|-------------|
| `bank_id` | required | MemoraNexus memory bank ID |
| `memoranexus_api_url` | from config | Override API URL |
| `api_key` | from config | Override API key |
| `budget` | `"mid"` | Recall budget (low/mid/high) |
| `max_tokens` | `4096` | Max tokens for recall results |
| `tags` | `None` | Tags applied when storing |
| `recall_tags` | `None` | Tags to filter when searching |
| `recall_tags_match` | `"any"` | Tag matching mode |
| `per_agent_banks` | `False` | Give each agent its own bank |
| `bank_resolver` | `None` | Custom `(bank_id, agent) -> bank_id` |
| `mission` | `None` | Bank mission for memory organization |
| `verbose` | `False` | Enable verbose logging |

### Reflect Tool

| Parameter | Default | Description |
|-----------|---------|-------------|
| `bank_id` | required | MemoraNexus memory bank ID |
| `budget` | `"mid"` | Reflect budget (low/mid/high) |
| `reflect_context` | `None` | Additional context for reasoning |
| `memoranexus_api_url` | from config | Override API URL |
| `api_key` | from config | Override API key |

## Requirements

- Python >= 3.10
- crewai >= 0.86.0, < 1.10
- A running MemoraNexus API server
