> **Package availability:** MemoraNexus-branded packages are not currently published. Package-manager installation commands on this page are historical examples and should not be run until a trusted release is configured. Use the source in this repository; on supported Linux systems, start the server from the repository root with `./app.sh start`. Individual integrations require separate validation.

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
