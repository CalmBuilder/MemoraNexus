> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

# memoranexus-all

All-in-one package for MemoraNexus - Agent Memory That Learns

## Quick Start

```python
from memoranexus import start_server, MemoraNexusClient

# Start server with embedded PostgreSQL
server = start_server(
    llm_provider="groq",
    llm_api_key="your-api-key",
    llm_model="openai/gpt-oss-120b"
)

# Create client
client = MemoraNexusClient(base_url=server.url)

# Store memories
client.put(agent_id="assistant", content="User prefers Python for data analysis")

# Search memories
results = client.search(agent_id="assistant", query="programming preferences")

# Generate contextual response
response = client.think(agent_id="assistant", query="What languages should I recommend?")

# Stop server when done
server.stop()
```

## Using Context Manager

```python
from memoranexus import MemoraNexusServer, MemoraNexusClient

with MemoraNexusServer(llm_provider="groq", llm_api_key="...") as server:
    client = MemoraNexusClient(base_url=server.url)
  #  # ... use client ...
# Server automatically stops
```

## Installation

```bash
pip install memoranexus-all
```
