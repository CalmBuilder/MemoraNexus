---
title: "Guide: Add SmolAgents Persistent Memory with MemoraNexus"
authors: [benfrank241]
date: 2026-05-04T15:00:00Z
tags: [how-to, smolagents, agent-frameworks, memory]
description: "Add SmolAgents persistent memory with MemoraNexus using native Tool subclasses, optional memory instructions, and stable bank IDs for repeat runs."
image: /img/guides/guide-smolagents-memory-with-memoranexus-brand.svg
hide_table_of_contents: true
---

> **API token examples:** `YOUR_API_TOKEN` is a placeholder for a token provided by your server operator only if authentication is required; the default local server has no account authentication.


> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


![Guide: Add SmolAgents Persistent Memory with MemoraNexus](/img/guides/guide-smolagents-memory-with-memoranexus-brand.svg)

If you want **SmolAgents persistent memory with MemoraNexus**, the cleanest setup is to create MemoraNexus tools for retain, recall, and reflect, then optionally pre inject recalled memories into the system prompt with `memory_instructions()`. That gives SmolAgents long term memory without changing the rest of the agent loop.

This pattern fits SmolAgents well because the integration uses native Tool subclasses. You keep the familiar CodeAgent flow while adding a durable memory layer behind it.

If you want the underlying reference open while you work, keep [the SmolAgents integration docs](/sdks/integrations/smolagents), [the docs home](/), [the quickstart guide](/developer/api/quickstart), [MemoraNexus's recall API](/developer/api/recall), and [MemoraNexus's retain API](/developer/api/retain) nearby.

<!-- truncate -->

> **Quick answer**
>
> 1. Install the SmolAgents integration or plugin.
> 2. Point it at MemoraNexus Cloud or a local MemoraNexus API.
> 3. Wire memory into your SmolAgents runtime with a stable bank ID.
> 4. Store one preference or project fact, then start a fresh run.
> 5. Confirm that recall brings the earlier context back automatically.

## Why this setup works

SmolAgents is designed around tools, so MemoraNexus can drop in cleanly. The agent can call memory tools directly when needed, while a simple instruction string can front load the most relevant context at the start of a run.

## Prerequisites

- A working SmolAgents agent, such as `CodeAgent`
- Python and `memoranexus-smolagents` installed
- A stable bank ID for the same user, project, or assistant across runs

## Step 1: Install the integration

```bash
pip install memoranexus-smolagents
```

## Step 2: Connect SmolAgents to MemoraNexus

> **Deployment:** No MemoraNexus hosted service or signup is configured. Use a server you operate.

```python
from memoranexus_smolagents import configure

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",  # or set MEMORANEXUS_API_KEY env var
    budget="mid",
    max_tokens=4096,
)
```

If you're self-hosting MemoraNexus locally instead, swap the API URL for `http://localhost:8888` and drop the `api_key`.

You can skip global configuration and pass `memoranexus_api_url` directly into `create_memoranexus_tools()` if you prefer.

## Step 3: Wire memory into your runtime

```python
from smolagents import CodeAgent, HfApiModel
from memoranexus_smolagents import create_memoranexus_tools, memory_instructions

tools = create_memoranexus_tools(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",
)

memories = memory_instructions(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",
)

agent = CodeAgent(
    tools=tools,
    model=HfApiModel(),
    system_prompt=f"You are a helpful assistant.

{memories}",
)
```

## Step 4: Choose the right bank strategy

Use one bank per user when the same person should be remembered across tasks. Use one bank per project when a single user switches between unrelated contexts. The important part is that both the tools and the optional memory instructions use the same bank key.

## Step 5: Verify that memory is working

1. Ask the agent to remember a preference or reusable project fact.
2. Run the agent again and ask for that detail.
3. Confirm that recall finds the earlier memory, either via injected context or a tool call.
4. If you test with multiple users, switch bank IDs and verify that memories stay isolated.

If the second run can answer with details from the first run, your setup is working. If it cannot, turn on debug logging, check the configured bank ID, and confirm that the retain call actually completed.

## Common mistakes

- Passing one bank ID into the tools and a different one into `memory_instructions()`
- Using only the tools but expecting automatic prompt injection
- Leaving recall on broad shared banks when the application really needs user isolation

## FAQ

### Do I need to use memory instructions?

No. They are optional. Use them when you want context injected automatically before the agent starts reasoning.

### Can I use only recall and retain?

Yes. `create_memoranexus_tools()` lets you include only the tools you need.

### Is this limited to CodeAgent?

No. The integration follows the SmolAgents tool model, so the same memory tools can fit other agents that accept tools.

## Next Steps

- Start with MemoraNexus Cloud (managed service not configured) if you want a hosted memory backend
- Read [the full MemoraNexus docs](/)
- Follow [the quickstart guide](/developer/api/quickstart)
- Review [MemoraNexus's recall API](/developer/api/recall)
- Review [MemoraNexus's retain API](/developer/api/retain)
- Compare the [Agno integration](/sdks/integrations/agno).
