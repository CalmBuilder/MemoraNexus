> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

# MemoraNexus API

**Memory System for AI Agents** — Temporal + Semantic + Entity Memory Architecture using PostgreSQL with pgvector.

MemoraNexus gives AI agents persistent memory that works like human memory: it stores facts, tracks entities and relationships, handles temporal reasoning ("what happened last spring?"), and forms opinions based on configurable disposition traits.

## Installation

```bash
pip install memoranexus-api
```

## Quick Start

### Run the Server

```bash
# Set your LLM provider
export MEMORANEXUS_API_LLM_PROVIDER=openai
export MEMORANEXUS_API_LLM_API_KEY=sk-xxxxxxxxxxxx

# Start the server (uses embedded PostgreSQL by default)
memoranexus-api
```

The server starts at http://localhost:8888 with:
- REST API for memory operations
- MCP server at `/mcp` for tool-use integration

### Use the Python API

```python
from memoranexus_api.engine.memory_engine import MemoryEngine
from memoranexus_api.models import RequestContext

# Create and initialize the memory engine
memory = MemoryEngine()
await memory.initialize()
ctx = RequestContext()

# Create a memory bank for your agent
# (optional: banks are also auto-created on first retain)
await memory.ensure_bank_profile("my-assistant", request_context=ctx)
await memory.set_bank_mission(
    "my-assistant",
    "A helpful coding assistant",
    request_context=ctx,
)

# Store a memory
await memory.retain_async(
    bank_id="my-assistant",
    content="The user prefers Python for data science projects",
    request_context=ctx,
)

# Recall memories
results = await memory.recall_async(
    bank_id="my-assistant",
    query="What programming language does the user prefer?",
    request_context=ctx,
)

# Reflect with reasoning
answer = await memory.reflect_async(
    bank_id="my-assistant",
    query="Should I recommend Python or R for this ML project?",
    request_context=ctx,
)
```

## CLI Options

```bash
memoranexus-api --help

# Common options
memoranexus-api --port 9000          # Custom port (default: 8888)
memoranexus-api --host 127.0.0.1     # Bind to localhost only
memoranexus-api --workers 4          # Multiple worker processes
memoranexus-api --log-level debug    # Verbose logging
```

## Configuration

Configure via environment variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `MEMORANEXUS_API_DATABASE_URL` | PostgreSQL connection string | `pg0` (embedded) |
| `MEMORANEXUS_API_LLM_PROVIDER` | LLM provider, including `openai`, `anthropic`, `gemini`, `groq`, `ollama`, `lmstudio`, and `github-copilot` | `openai` |
| `MEMORANEXUS_API_LLM_API_KEY` | API key for providers that require one; unused by `github-copilot` | - |
| `MEMORANEXUS_API_LLM_MODEL` | Model name | `gpt-4o-mini` |
| `MEMORANEXUS_API_HOST` | Server bind address | `0.0.0.0` |
| `MEMORANEXUS_API_PORT` | Server port | `8888` |

### Example with External PostgreSQL

```bash
export MEMORANEXUS_API_DATABASE_URL=postgresql://user:pass@localhost:5432/memoranexus
export MEMORANEXUS_API_LLM_PROVIDER=groq
export MEMORANEXUS_API_LLM_API_KEY=gsk_xxxxxxxxxxxx

memoranexus-api
```

## Docker

```bash
docker run -it --name memoranexus --restart unless-stopped -p 8888:8888 \
  -e MEMORANEXUS_API_LLM_API_KEY=$OPENAI_API_KEY \
  -v $HOME/.memoranexus-docker:/home/memoranexus/.pg0 \
  memoranexus:local
```

## MCP Server

For local MCP integration without running the full API server:

```bash
memoranexus-local-mcp
```

This runs a stdio-based MCP server that can be used directly with MCP-compatible clients.

## Key Features

- **Multi-Strategy Retrieval (TEMPR)** — Semantic, keyword, graph, and temporal search combined with RRF fusion
- **Entity Graph** — Automatic entity extraction and relationship tracking
- **Temporal Reasoning** — Native support for time-based queries
- **Disposition Traits** — Configurable skepticism, literalism, and empathy influence opinion formation
- **Three Memory Types** — World facts, experience facts (the bank's own actions), and observations

## Documentation

Full documentation: [MemoraNexus repository](https://github.com/CalmBuilder/MemoraNexus)

- [Installation Guide](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-docs/docs/developer/installation.md)
- [Configuration Reference](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-docs/docs/developer/configuration.mdx)
- [API Reference](http://localhost:3000/api-reference)
- [Python SDK](http://localhost:3000/sdks/python)

## License

- Apache 2.0
