---
title: "Guide: Add LangGraph Persistent Memory with MemoraNexus"
authors: [benfrank241]
date: 2026-05-04T15:00:00Z
tags: [how-to, langgraph, langchain, memory]
description: "Add LangGraph persistent memory with MemoraNexus using tools, recall and retain nodes, or the BaseStore adapter so agents remember users across runs."
image: /img/guides/guide-langgraph-memory-with-memoranexus-brand.svg
hide_table_of_contents: true
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


![Guide: Add LangGraph Persistent Memory with MemoraNexus](/img/guides/guide-langgraph-memory-with-memoranexus-brand.svg)

If you want **LangGraph persistent memory with MemoraNexus**, the cleanest setup is to add MemoraNexus tools or memory nodes to your graph and resolve a stable bank ID for each user or thread. That gives LangGraph agents continuity across runs instead of treating every graph execution like a fresh start.

MemoraNexus is a good fit here because the integration supports three patterns. You can expose retain, recall, and reflect as tools, add pre built recall and retain nodes around your LLM node, or use the BaseStore adapter when you want LangGraph native storage semantics.

If you want the underlying reference open while you work, keep [the LangGraph integration docs](/sdks/integrations/langgraph), [the docs home](/), [the quickstart guide](/developer/api/quickstart), [MemoraNexus's recall API](/developer/api/recall), and [MemoraNexus's retain API](/developer/api/retain) nearby.

<!-- truncate -->

> **Quick answer**
>
> 1. Install the LangGraph integration or plugin.
> 2. Point it at MemoraNexus Cloud or a local MemoraNexus API.
> 3. Wire memory into your LangGraph runtime with a stable bank ID.
> 4. Store one preference or project fact, then start a fresh run.
> 5. Confirm that recall brings the earlier context back automatically.

## Why this setup works

LangGraph already has a clear execution graph, so memory placement is explicit. A recall node can run before your agent node, a retain node can run after it, and dynamic bank IDs from `RunnableConfig` make per user memory practical without hardcoding identifiers inside the graph.

## Prerequisites

- A working LangGraph or LangChain app
- Python and `memoranexus-langgraph` installed
- A stable user or thread identifier that you can map to a MemoraNexus bank

## Step 1: Install the integration

```bash
pip install memoranexus-langgraph
```

## Step 2: Connect LangGraph to MemoraNexus

```python
from memoranexus_client import MemoraNexus

client = MemoraNexus(base_url="http://localhost:8888")
```

Set the base URL to a server you operate; `http://localhost:8888` is only a local example. Pass a token through the client configuration only if your server requires one.

## Step 3: Wire memory into your runtime

```python
from memoranexus_client import MemoraNexus
from memoranexus_langgraph import create_recall_node, create_retain_node
from langgraph.graph import StateGraph, MessagesState, START, END

client = MemoraNexus(base_url="http://localhost:8888")
recall = create_recall_node(client=client, bank_id_from_config="user_id")
retain = create_retain_node(client=client, bank_id_from_config="user_id")

builder = StateGraph(MessagesState)
builder.add_node("recall", recall)
builder.add_node("agent", agent_node)
builder.add_node("retain", retain)
builder.add_edge(START, "recall")
builder.add_edge("recall", "agent")
builder.add_edge("agent", "retain")
builder.add_edge("retain", END)

graph = builder.compile()
```

If you prefer tool calling, `create_memoranexus_tools()` is the quickest option. If you want native LangGraph storage patterns, `MemoraNexusStore` is the better fit.

## Step 4: Choose the right bank strategy

Resolve bank IDs from `RunnableConfig` whenever you have a stable user or tenant key. That keeps memory attached to the correct person across graph runs. If you are building an internal assistant for one team, a shared bank can make sense, but most production graphs should scope memory by user, tenant, or thread.

## Step 5: Verify that memory is working

1. Run the graph once and store a preference or project fact for a test user.
2. Invoke the graph again with the same `user_id` in `configurable`.
3. Ask a question that depends on the earlier fact and confirm that recall surfaces it.
4. Repeat the same test with a different `user_id` to confirm isolation.

If the second run can answer with details from the first run, your setup is working. If it cannot, turn on debug logging, check the configured bank ID, and confirm that the retain call actually completed.

## Common mistakes

- Binding tools in plain LangChain but forgetting to run the tool execution loop
- Using a different runtime key on the second run, which silently creates a new bank
- Choosing one shared bank for all users when the app really needs user scoped memory

## FAQ

### Should I use tools, nodes, or BaseStore?

Use tools when you want agent controlled memory calls, nodes when you want automatic recall and retain around the graph, and BaseStore when you want LangGraph native store patterns.

### Can this work with plain LangChain?

Yes. The tools pattern works in LangChain too, but you need to handle tool execution yourself.

### How should I scope banks?

Per user is the safest default. Add tenant or thread context when your app needs stronger isolation.

## Next Steps

- Start with MemoraNexus Cloud (managed service not configured) if you want a hosted memory backend
- Read [the full MemoraNexus docs](/)
- Follow [the quickstart guide](/developer/api/quickstart)
- Review [MemoraNexus's recall API](/developer/api/recall)
- Review [MemoraNexus's retain API](/developer/api/retain)
- Compare the [Agno integration](/sdks/integrations/agno).
