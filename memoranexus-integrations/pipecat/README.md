> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.

# MemoraNexus Pipecat Integration

Persistent long-term memory for [Pipecat](https://github.com/pipecat-ai/pipecat) voice AI pipelines via [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). A single `FrameProcessor` slots between your user context aggregator and LLM service — recalling relevant memories before each turn and retaining conversation content after.

## Quick Start

```bash
pip install memoranexus-pipecat
```

> **Deployment:** No MemoraNexus hosted service or signup is configured. Use a server you operate.

```python
from pipecat.pipeline.pipeline import Pipeline
from memoranexus_pipecat import MemoraNexusMemoryService

memory = MemoraNexusMemoryService(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
    api_key="example-api-key",  # or set MEMORANEXUS_API_KEY env var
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

If you're running MemoraNexus locally with `./scripts/dev/start-api.sh`, point at your local server instead:

```python
memory = MemoraNexusMemoryService(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
)
```

See the [MemoraNexus installation guide](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-docs/docs/developer/installation.md) for self-hosting setup.

## How It Works

```
New turn starts
  └─ LLMContextFrame arrives
       ├─ Retain previous complete turn (user+assistant) — fire-and-forget
       └─ Recall relevant memories for current user query
            └─ Inject as <memoranexus_memories> system message
                 └─ Forward enriched context to LLM
```

On each `LLMContextFrame`:

1. **Retain** — any new complete user+assistant turn pairs are sent to MemoraNexus asynchronously (non-blocking)
2. **Recall** — the latest user message is used as the search query; results go in a `<memoranexus_memories>` system message just before that user message, replacing the previous turn's block (or removing it when nothing was recalled). Your own system prompt stays first, so it still reaches the LLM as its system instruction
3. **Forward** — the enriched context frame is pushed downstream

Memory accumulates across calls. By the third or fourth turn, recall starts surfacing useful context that the pipeline didn't have to re-establish.

## Prerequisites

A running MemoraNexus instance:

**Self-hosted:**
```bash
pip install memoranexus-all
export MEMORANEXUS_API_LLM_API_KEY=your-api-key
memoranexus-api  # starts on http://localhost:8888
```

**Hosted service:** Not configured. Use a server you operate.

## Configuration

```python
MemoraNexusMemoryService(
    bank_id="user-123",               # Required: memory bank to use
    memoranexus_api_url="...",          # MemoraNexus API URL
    api_key="example-api-key",        # API key, if required by the server
    recall_budget="mid",              # "low", "mid", or "high"
    recall_max_tokens=4096,           # Max tokens for recall results
    enable_recall=True,               # Inject memories before LLM
    enable_retain=True,               # Store turns after each exchange
    memory_prefix="Relevant memories from past conversations:\n",
)
```

### Global configuration

```python
from memoranexus_pipecat import configure

configure(
    memoranexus_api_url="http://localhost:8888",  # local API server (default)
    api_key="example-api-key",
    recall_budget="mid",
)

# Now create services without repeating connection details
memory = MemoraNexusMemoryService(bank_id="user-123")
```

## Running Tests

```bash
pip install pytest pytest-asyncio
pytest tests/ -v
```
