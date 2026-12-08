---
sidebar_position: 22
title: "Pipecat Persistent Memory with MemoraNexus | Integration"
description: "Add persistent long-term memory to Pipecat voice AI pipelines via MemoraNexus. A single FrameProcessor slots between the user aggregator and LLM to recall context before each turn and retain conversation content after."
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


> **API token examples:** Replace `YOUR_API_TOKEN` with a token from your deployment operator only when authentication is required. The default local server has no account authentication.

# Pipecat

Persistent long-term memory for [Pipecat](https://github.com/pipecat-ai/pipecat) voice AI pipelines via [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). A single `FrameProcessor` slots between your user context aggregator and LLM service — recalling relevant memories before each turn and retaining conversation content after.

[View Changelog →](/changelog/integrations/pipecat)

## Quick Start

:::note Deployment
No MemoraNexus hosted service or signup is configured. Use a server you operate and its explicitly configured credentials.
:::

```bash
pip install memoranexus-pipecat
```

```python
from pipecat.pipeline.pipeline import Pipeline
from memoranexus_pipecat import MemoraNexusMemoryService

memory = MemoraNexusMemoryService(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",  # or set MEMORANEXUS_API_KEY env var
)

pipeline = Pipeline([
    transport.input(),
    stt_service,
    user_aggregator,
    memory,           # ← add between user_aggregator and LLM
    llm_service,
    assistant_aggregator,
    tts_service,
    transport.output(),
])
```

### Self-hosting (local development)

If you'd rather self-host:

```bash
# 1. Start MemoraNexus
pip install memoranexus-all
export MEMORANEXUS_API_LLM_API_KEY=your-openai-key
memoranexus-api
```

```python
# 2. Point pipecat at the local server
memory = MemoraNexusMemoryService(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
)
```

## How It Works

```
New turn starts
  └─ OpenAILLMContextFrame arrives
       ├─ Retain previous complete turn (user+assistant) — fire-and-forget
       └─ Recall relevant memories for current user query
            └─ Inject as <memoranexus_memories> system message
                 └─ Forward enriched context to LLM
```

On each `OpenAILLMContextFrame`:

1. **Retain** — any new complete user+assistant turn pairs are sent to MemoraNexus asynchronously (non-blocking)
2. **Recall** — the latest user message is used as the search query; results go in a `<memoranexus_memories>` system message just before that user message, replacing the previous turn's block (or removing it when nothing was recalled). Your own system prompt stays first, so it still reaches the LLM as its system instruction
3. **Forward** — the enriched context frame is pushed downstream

Memory accumulates across calls. By the third or fourth turn, recall starts surfacing useful context that the pipeline didn't have to re-establish.

## Configuration

```python
MemoraNexusMemoryService(
    bank_id="user-123",              # Required: memory bank to use
    memoranexus_api_url="...",         # MemoraNexus API URL
    api_key="YOUR_API_TOKEN",               # bearer token if the server requires one
    recall_budget="mid",             # "low", "mid", or "high"
    recall_max_tokens=4096,          # Max tokens for recall results
    enable_recall=True,              # Inject memories before LLM
    enable_retain=True,              # Store turns after each exchange
    memory_prefix="Relevant memories from past conversations:\n",
)
```

### Global Configuration

```python
from memoranexus_pipecat import configure

configure(
    memoranexus_api_url="http://localhost:8888",  # local example; use an address reachable by this process
    api_key="YOUR_API_TOKEN",
    recall_budget="mid",
)

# Now create services without repeating connection details
memory = MemoraNexusMemoryService(bank_id="user-123")
```

## Compatibility

Tested with Pipecat `v0.0.108`. The processor handles both the new `LLMContextFrame` and the deprecated `OpenAILLMContextFrame` for forward compatibility.

## Manual Testing

The `examples/` directory includes an interactive text-based chat simulator for testing memory recall/retain without requiring Daily/Deepgram/Cartesia API keys:

```bash
python examples/interactive_chat.py --bank demo-user
```

The `examples/basic_pipeline.py` shows the full voice pipeline with Daily + Deepgram + OpenAI + Cartesia.

## Prerequisites

A running MemoraNexus instance:

**Self-hosted:**
```bash
pip install memoranexus-all
export MEMORANEXUS_API_LLM_API_KEY=your-api-key
memoranexus-api  # starts on http://localhost:8888
```

**Hosted service:** Not configured. Use a server you operate.
