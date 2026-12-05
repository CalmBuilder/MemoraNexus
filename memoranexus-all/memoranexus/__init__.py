"""
MemoraNexus - All-in-one semantic memory system for AI agents.

This package provides a simple way to run MemoraNexus locally with embedded PostgreSQL.

Easiest way - Embedded client (recommended):
    ```python
    from memoranexus import MemoraNexusEmbedded

    # Server starts automatically on first use
    client = MemoraNexusEmbedded(
        profile="myapp",
        llm_provider="groq",
        llm_api_key="your-api-key",
    )

    # Use immediately - no manual server management needed
    client.retain(bank_id="alice", content="Alice loves AI")
    results = client.recall(bank_id="alice", query="What does Alice like?")
    ```

Manual server management:
    ```python
    from memoranexus import start_server, MemoraNexusClient

    # Start server with embedded PostgreSQL (pg0)
    server = start_server(
        llm_provider="groq",
        llm_api_key="your-api-key",
        llm_model="openai/gpt-oss-120b"
    )

    # Create client
    client = MemoraNexusClient(base_url=server.url)

    # Store memories
    client.retain(bank_id="assistant", content="User prefers Python for data analysis")

    # Search memories
    results = client.recall(bank_id="assistant", query="programming preferences")

    # Generate contextual response
    response = client.reflect(bank_id="assistant", query="What are my interests?")

    # Stop server when done
    server.stop()
    ```

Using context manager:
    ```python
    from memoranexus import MemoraNexusServer, MemoraNexusClient

    with MemoraNexusServer(llm_provider="groq", llm_api_key="...") as server:
        client = MemoraNexusClient(base_url=server.url)
        # ... use client ...
    # Server automatically stops
    ```
"""

from .client_wrapper import MemoraNexusClient
from .embedded import MemoraNexusEmbedded
from .server import Server as MemoraNexusServer, start_server

__all__ = [
    "MemoraNexusServer",
    "start_server",
    "MemoraNexusClient",
    "MemoraNexusEmbedded",
]
