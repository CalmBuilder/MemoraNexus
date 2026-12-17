#!/usr/bin/env python3
"""
Python SDK page examples for MemoraNexus (docs/sdks/python.mdx).
Run: python examples/api/python-sdk.py
"""
import os

MEMORANEXUS_URL = os.getenv("MEMORANEXUS_API_URL", "http://localhost:8888")

# =============================================================================
# Doc Examples
# =============================================================================

# [docs:quickstart]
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
# [/docs:quickstart]


# [docs:client-init]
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
# [/docs:client-init]


# [docs:get-version]
version = client.get_version()

print(version.api_version)

if not version.features.mcp:
    print("MCP is disabled; the Python HTTP client can still be used.")
# [/docs:get-version]


# [docs:retain]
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
# [/docs:retain]


# [docs:retain-batch]
client.retain_batch(
    bank_id=bank_id,
    items=[
        {"content": "Alice works at Google", "context": "career"},
        {"content": "Bob is a data scientist", "context": "career"},
    ],
    document_id="batch_demo_001",
    retain_async=False,  # Set True for background processing
)
# [/docs:retain-batch]


# [docs:recall]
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
# [/docs:recall]


# [docs:recall-chunks]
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
# [/docs:recall-chunks]


# [docs:reflect]
answer = client.reflect(
    bank_id=bank_id,
    query="What should I know about Alice?",
    budget="low",  # low, mid, or high
    context="preparing for a meeting",
)

print(answer.text)  # Generated response
# [/docs:reflect]


# [docs:create-bank]
client.create_bank(
    bank_id=bank_id,
    name="Assistant",
)
# [/docs:create-bank]


# [docs:list-memories]
client.list_memories(
    bank_id=bank_id,
    type="world",  # Optional: filter by type
    search_query="Alice",  # Optional: text search
    limit=100,
    offset=0,
)
# [/docs:list-memories]

client.close()


# [docs:async]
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
# [/docs:async]


# [docs:context-manager]
from memoranexus_client import MemoraNexus

with MemoraNexus(base_url=MEMORANEXUS_URL) as client:
    client.retain(bank_id=bank_id, content="Hello")
    results = client.recall(bank_id=bank_id, query="Hello")
# Client automatically closed
# [/docs:context-manager]


# [docs:custom-http-client]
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
# [/docs:custom-http-client]


# =============================================================================
# The example bank remains available for inspection. Delete it explicitly with
# an authenticated SDK client only after checking the printed bank ID.
# =============================================================================
print(f"python-sdk.py: All examples passed; example bank: {bank_id}")
