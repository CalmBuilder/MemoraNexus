
> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives for `memoranexus-sdk`, `memoranexus-all`, and related components. A trusted public PyPI/npm registry is not configured for this project. The `pip install` examples below require an explicitly configured trusted index or local release artifacts and their dependencies; they do not automatically use GitHub Release files. On supported Linux systems, you can start the source checkout with `./app.sh start`. Individual integrations still require validation.

# Python Client

Official HTTP client for the MemoraNexus API. Use this when you have a MemoraNexus server already running — locally, in Docker, or as a managed service — and you want a typed Python client to talk to it.

If you want Python code to manage a local MemoraNexus service without a separately deployed server, see [Embedded Python (memoranexus-all)](./memoranexus-all.md). `MemoraNexusServer` runs the API server in a background thread in the current Python process; `MemoraNexusEmbedded` manages a separate local daemon process.

## Installation

```bash
pip install memoranexus-sdk
```

## Quick Start

Configure an available LLM before running Retain or Reflect; a fresh `app.sh` configuration starts with the LLM disabled. Add your own authentication if the API requires it. This quick start creates a uniquely named example bank and prints its ID. The later snippets reuse its `bank_id`, `MEMORANEXUS_URL`, and `client`; run them in the same Python session. `create_bank` can update an existing bank with the same ID, and writing the same `document_id` again replaces that document by default: use the generated demo ID, not a business bank. The example does not delete the bank automatically; after checking its ID, create a new authenticated client and explicitly call `client.delete_bank(bank_id=bank_id)` to clean up. The context-manager example closes its client, so do not reuse that closed client.

```python
import os
import uuid

from memoranexus_client import MemoraNexus

MEMORANEXUS_URL = os.getenv("MEMORANEXUS_API_URL", "http://localhost:8888")
bank_id = f"python-sdk-example-{uuid.uuid4().hex}"
print(f"Example bank: {bank_id}")
client = MemoraNexus(base_url=MEMORANEXUS_URL)
client.create_bank(bank_id=bank_id, name="Python SDK example")

# Retain a memory
client.retain(bank_id=bank_id, content="Alice works at Google")

# Recall memories
results = client.recall(bank_id=bank_id, query="What does Alice do?")
for r in results.results:
    print(r.text)

# Reflect - generate a contextual answer
answer = client.reflect(bank_id=bank_id, query="Tell me about Alice")
print(answer.text)
```

## Client Initialization

```python
from memoranexus_client import MemoraNexus

client = MemoraNexus(
    base_url=MEMORANEXUS_URL,           # API URL from quick start
    timeout=30.0,                       # Request timeout in seconds
    # api_key="your-api-key",          # Optional bearer token
)

# Core operations
client.retain(bank_id=bank_id, content="Hello world")
results = client.recall(bank_id=bank_id, query="Hello")

# Bank, mental model, directive and memory helpers
models = client.list_mental_models(bank_id=bank_id)
directives = client.list_directives(bank_id=bank_id)
memories = client.list_memories(bank_id=bank_id)
```

For operations the helper methods don't cover, the client also exposes the full generated API as async namespaces (`client.banks`, `client.memory`, `client.documents`, `client.mental_models`, `client.directives`, ...). Their methods must be awaited.

## Core Operations

### Version and Feature Checks

```python
version = client.get_version()

print(version.api_version)

if not version.features.mcp:
    print("MCP is disabled; the Python HTTP client can still be used.")
```

The async client method is available as `await client.aget_version()`.

### Retain (Store Memory)

```python
# Simple
client.retain(
    bank_id=bank_id,
    content="Alice works at Google as a software engineer",
)

# With options
from datetime import datetime

client.retain(
    bank_id=bank_id,
    content="Alice got promoted",
    context="career update",
    timestamp=datetime(2024, 1, 15),
    document_id="conversation_update_001",
    metadata={"source": "slack"},
    retain_async=False,  # Set True for background processing
)
```

### Retain Batch

```python
client.retain_batch(
    bank_id=bank_id,
    items=[
        {"content": "Alice works at Google", "context": "career"},
        {"content": "Bob is a data scientist", "context": "career"},
    ],
    document_id="batch_demo_001",
    retain_async=False,  # Set True for background processing
)
```

### Recall (Search)

```python
# Simple - returns a RecallResponse
results = client.recall(
    bank_id=bank_id,
    query="What does Alice do?",
)

for r in results.results:
    print(f"{r.text} (type: {r.type})")

# With options
results = client.recall(
    bank_id=bank_id,
    query="What does Alice do?",
    types=["world", "observation"],  # Filter by fact type
    max_tokens=4096,
    budget="high",  # low, mid, or high
)
```

### Recall with Chunks

```python
# Returns RecallResponse with source chunks
response = client.recall(
    bank_id=bank_id,
    query="What does Alice do?",
    types=["world", "experience"],
    budget="mid",
    max_tokens=4096,
    include_chunks=True,
    max_chunk_tokens=500
)

print(f"Found {len(response.results)} memories")
for r in response.results:
    print(f"  - {r.text}")
    chunk = (response.chunks or {}).get(r.chunk_id)
    if chunk:
        print(f"    Source: {chunk.text[:100]}...")
```

### Reflect (Generate Response)

```python
answer = client.reflect(
    bank_id=bank_id,
    query="What should I know about Alice?",
    budget="low",  # low, mid, or high
    context="preparing for a meeting",
)

print(answer.text)  # Generated response
```

## Bank Management

### Create Bank

```python
client.create_bank(
    bank_id=bank_id,
    name="Assistant",
)
```

### List Memories

```python
client.list_memories(
    bank_id=bank_id,
    type="world",  # Optional: filter by type
    search_query="Alice",  # Optional: text search
    limit=100,
    offset=0,
)
```

## Async Support

Core operations have async versions prefixed with `a`:

```python
import asyncio

from memoranexus_client import MemoraNexus

async def main():
    client = MemoraNexus(base_url=MEMORANEXUS_URL)

    # Async retain
    await client.aretain(bank_id=bank_id, content="Hello world")

    # Async recall
    results = await client.arecall(bank_id=bank_id, query="Hello")
    for r in results.results:
        print(r.text)

    # Async reflect
    answer = await client.areflect(bank_id=bank_id, query="What did I say?")
    print(answer.text)

    await client.aclose()

asyncio.run(main())
```

## Context Manager

```python
from memoranexus_client import MemoraNexus

with MemoraNexus(base_url=MEMORANEXUS_URL) as client:
    client.retain(bank_id=bank_id, content="Hello")
    results = client.recall(bank_id=bank_id, query="Hello")
# Client automatically closed
```

## Bring Your Own HTTP Client

By default the client sends requests with its own aiohttp session. If your code runs on event loops it does not own (`asyncio.run` per call, short-lived worker threads), you may want it on the same HTTP stack as the rest of your app instead. Pass `rest_client=` to `ApiClient` (or to `MemoraNexus`):

```python
import asyncio

from memoranexus_client_api import ApiClient, Configuration
from memoranexus_client_api.api.banks_api import BanksApi
from memoranexus_client_api.rest import RESTClientObject

async def main():
    configuration = Configuration(host="http://localhost:8888")
    # Any object with async request(...) and async close() works here,
    # e.g. an adapter over your own httpx client.
    transport = RESTClientObject(configuration)

    async with ApiClient(configuration, rest_client=transport) as api_client:
        banks = await BanksApi(api_client).list_banks(
            _headers={"Authorization": "Bearer per-call-token"},
        )
        print(banks.total)

    # The ApiClient left your transport open; closing it is up to you.
    await transport.close()

asyncio.run(main())
```

The object you pass must provide:

- `async request(method, url, headers=None, body=None, post_params=None, _request_timeout=None)`, returning a response with `status`, `reason`, `data`, `async read()`, `getheader(name, default=None)` and `getheaders()` (the same shape as `memoranexus_client_api.rest.RESTResponse`).
- `async close()`.

A client you pass in is yours: `close()`, `aclose()` and `async with` leave it open. When you don't pass one, the library creates its own and closes it as before.
