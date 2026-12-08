---
title: "Guide: Add LlamaIndex Persistent Memory with MemoraNexus"
authors: [benfrank241]
date: 2026-05-04T15:00:00Z
tags: [how-to, llamaindex, agent-frameworks, memory]
description: "Add LlamaIndex persistent memory with MemoraNexus using MemoraNexusMemory for auto recall and retain, or MemoraNexusToolSpec when agents need explicit tools."
image: /img/guides/guide-llamaindex-memory-with-memoranexus-brand.svg
hide_table_of_contents: true
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


![Guide: Add LlamaIndex Persistent Memory with MemoraNexus](/img/guides/guide-llamaindex-memory-with-memoranexus-brand.svg)

If you want **LlamaIndex persistent memory with MemoraNexus**, the smoothest setup is to use `MemoraNexusMemory` for automatic recall and retain, then switch to `MemoraNexusToolSpec` only when you want the agent to decide explicitly when memory tools should run. That gives LlamaIndex agents continuity across sessions without turning every workflow into manual memory plumbing.

This is a strong fit for LlamaIndex because the integration supports both patterns cleanly. You can stay high level with `BaseMemory`, or expose retain, recall, and reflect tools when you want more control.

If you want the underlying reference open while you work, keep [the LlamaIndex integration docs](/sdks/integrations/llamaindex), [the docs home](/), [the quickstart guide](/developer/api/quickstart), [MemoraNexus's recall API](/developer/api/recall), and [MemoraNexus's retain API](/developer/api/retain) nearby.

<!-- truncate -->

> **Quick answer**
>
> 1. Install the LlamaIndex integration or plugin.
> 2. Point it at MemoraNexus Cloud or a local MemoraNexus API.
> 3. Wire memory into your LlamaIndex runtime with a stable bank ID.
> 4. Store one preference or project fact, then start a fresh run.
> 5. Confirm that recall brings the earlier context back automatically.

## Why this setup works

LlamaIndex already has a memory abstraction, so MemoraNexus can attach at the right layer. `MemoraNexusMemory` recalls context before the agent runs and retains messages after the turn, while the tool spec pattern gives you explicit tool control when that fits the agent design better.

## Prerequisites

- A working LlamaIndex agent or workflow
- Python and `memoranexus-llamaindex` installed
- A stable bank ID that represents the user, project, or assistant you want to persist over time

## Step 1: Install the integration

```bash
pip install memoranexus-llamaindex
```

## Step 2: Connect LlamaIndex to MemoraNexus

```python
from memoranexus_client import MemoraNexus

client = MemoraNexus(base_url="http://localhost:8888")
```

For MemoraNexus Cloud (managed service not configured), use the cloud API URL and authenticate the client the same way you do in other Python integrations.

## Step 3: Wire memory into your runtime

```python
import asyncio
from memoranexus_client import MemoraNexus
from memoranexus_llamaindex import MemoraNexusMemory
from llama_index.core.agent import ReActAgent
from llama_index.llms.openai import OpenAI

async def main():
    client = MemoraNexus(base_url="http://localhost:8888")
    memory = MemoraNexusMemory.from_client(
        client=client,
        bank_id="user-123",
        mission="Track user preferences and project context",
    )

    agent = ReActAgent(tools=[], llm=OpenAI(model="gpt-4o"))
    response = await agent.run("Remember that I prefer dark mode", memory=memory)
    print(response)

asyncio.run(main())
```

If you want explicit memory tools instead, create `MemoraNexusToolSpec` and pass its tools into the agent.

## Step 4: Choose the right bank strategy

Use per user banks for assistants that follow one person across sessions. Use per project banks when the same user works across multiple unrelated domains. The key is consistency: whatever key you choose, keep it stable so `aput()` and `aget()` hit the same bank over time.

## Step 5: Verify that memory is working

1. Run the agent once and store a test preference or project fact.
2. Start a new session with the same bank ID and ask for that detail.
3. Confirm that `MemoraNexusMemory` injects the earlier context without needing a manual tool call.
4. If recall fails, verify that the bank was auto created and that the same bank ID was reused.

If the second run can answer with details from the first run, your setup is working. If it cannot, turn on debug logging, check the configured bank ID, and confirm that the retain call actually completed.

## Common mistakes

- Using a new bank ID for each run, which destroys continuity
- Choosing the tool spec pattern when automatic memory would be simpler
- Leaving the mission blank when the agent has a specialized domain and would benefit from better extraction guidance

## FAQ

### Should I start with MemoraNexusMemory or MemoraNexusToolSpec?

Start with `MemoraNexusMemory` if you want automatic memory behavior. Switch to `MemoraNexusToolSpec` when your agent should decide when to store or search memory.

### Does MemoraNexusMemory keep a local buffer too?

Yes. The local chat buffer is separate from the long term bank, so each new session can start fresh while still recalling past memories.

### What should the bank mission say?

Describe the facts and context you want remembered, such as project decisions, user preferences, or recurring workflow details.

## Next Steps

- Start with MemoraNexus Cloud (managed service not configured) if you want a hosted memory backend
- Read [the full MemoraNexus docs](/)
- Follow [the quickstart guide](/developer/api/quickstart)
- Review [MemoraNexus's recall API](/developer/api/recall)
- Review [MemoraNexus's retain API](/developer/api/retain)
- Compare the [Agno integration](/sdks/integrations/agno).
