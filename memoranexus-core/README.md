# MemoraNexus API

**Memory System for AI Agents** — Temporal + Semantic + Entity Memory Architecture using PostgreSQL with pgvector.

MemoraNexus gives AI agents persistent memory that works like human memory: it stores facts, tracks entities and relationships, handles temporal reasoning ("what happened last spring?"), and forms opinions based on configurable disposition traits.

## Installation

The Python package is not published. From the repository root, start the validated Linux deployment from source:

```bash
./app.sh start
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
from memoranexus_api import MemoryEngine

# Create and initialize the memory engine
memory = MemoryEngine()
await memory.initialize()

# Create a memory bank for your agent
bank = await memory.create_memory_bank(
    name="my-assistant",
    background="A helpful coding assistant"
)

# Store a memory
await memory.retain(
    memory_bank_id=bank.id,
    content="The user prefers Python for data science projects"
)

# Recall memories
results = await memory.recall(
    memory_bank_id=bank.id,
    query="What programming language does the user prefer?"
)

# Reflect with reasoning
response = await memory.reflect(
    memory_bank_id=bank.id,
    query="Should I recommend Python or R for this ML project?"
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
| `MEMORANEXUS_API_LLM_API_KEY` | API key for LLM provider | - |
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

Apache 2.0
