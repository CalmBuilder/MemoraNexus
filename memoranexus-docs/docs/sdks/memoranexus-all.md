---
sidebar_position: 2
---

> **Package availability:** MemoraNexus-branded packages are not currently published. Package-manager installation commands on this page are historical examples and should not be run until a trusted release is configured. Use the source in this repository; on supported Linux systems, start the server from the repository root with `./app.sh start`. Individual integrations require separate validation.

# Programmatic API (Python)

The `memoranexus-all` Python package lets your code spawn and manage a local MemoraNexus daemon without deploying any server infrastructure. It bundles the MemoraNexus API server, embedded PostgreSQL, and the Python client into one install — `pip install memoranexus-all` and you can start a fully-functional MemoraNexus instance from a few lines of Python.

The daemon runs as a **separate OS process** on `127.0.0.1` (not in your Python process memory). Your code talks to it over HTTP via the bundled `MemoraNexusClient`.

If you already have a MemoraNexus server running and just need a client, use [Python Client (memoranexus-sdk)](./python.mdx) instead.

## How it works

`memoranexus-all` exposes two primary APIs:

- **`MemoraNexusServer`** — explicit lifecycle. Use it as a context manager when you want deterministic startup/shutdown (e.g. in tests).
- **`MemoraNexusEmbedded`** — auto-managed. Starts a daemon on first use and reuses it across calls. Easiest for application code that doesn't want to think about lifecycle.

Both end up talking to the same underlying daemon via the same `MemoraNexusClient` HTTP interface — the difference is only how the server process is managed.

## Installation

```bash
pip install memoranexus-all
```

The `memoranexus-all` wheel bundles `memoranexus-core`, `memoranexus-sdk`, and `memoranexus-embed` as dependencies, so one `pip install` gets you everything.

On Intel (x86_64) Macs, install `memoranexus-all-slim` instead — the full bundle's local ML models have no Intel-Mac wheels. See [Supported Platforms](../developer/installation#supported-platforms).

## `MemoraNexusServer` — explicit lifecycle

Use `MemoraNexusServer` as a context manager when you want the server to start immediately, run for the duration of a block, and shut down cleanly afterwards. Ideal for tests and short-lived scripts.

```python
import os
from memoranexus import MemoraNexusServer, MemoraNexusClient

with MemoraNexusServer(
    llm_provider="openai",
    llm_model="gpt-4o-mini",
    llm_api_key=os.environ["OPENAI_API_KEY"],
) as server:
    client = MemoraNexusClient(base_url=server.url)

    client.retain(bank_id="my-bank", content="Alice works at Google")
    results = client.recall(bank_id="my-bank", query="What does Alice do?")
    for r in results:
        print(r.text)

    answer = client.reflect(bank_id="my-bank", query="Tell me about Alice")
    print(answer.text)
# Server is stopped here
```

## `MemoraNexusEmbedded` — auto-managed

`MemoraNexusEmbedded` is the simplest way to use MemoraNexus in Python. It automatically manages a background daemon for you — starts on first use and stays alive across calls.

```python
from memoranexus import MemoraNexusEmbedded
import os

# Server starts automatically on first call
client = MemoraNexusEmbedded(
    profile="myapp",                        # Profile for data isolation
    llm_provider="openai",
    llm_model="gpt-4o-mini",
    llm_api_key=os.environ["OPENAI_API_KEY"],
)

# Use immediately - no manual server management needed
client.retain(bank_id="my-bank", content="Alice works at Google")
results = client.recall(bank_id="my-bank", query="What does Alice do?")

# Server continues running (stop it with `memoranexus-embed daemon stop`)
# Or explicitly stop it:
client.close(stop_daemon=True)
```

### What's a Profile?

A profile is an isolated MemoraNexus environment. Each profile gets its own embedded PostgreSQL database (stored in `~/.pg0/instances/memoranexus-embed-{profile}/`) and its own API server. Use different profiles to separate environments (dev/prod), applications, or users.

### When to use which

| Use case | Pick |
|---|---|
| Tests, short-lived scripts, deterministic startup/shutdown | `MemoraNexusServer` (context manager) |
| Long-running application, auto-start on first use, don't want to manage lifecycle | `MemoraNexusEmbedded` |
| Existing MemoraNexus server running elsewhere | [`memoranexus-sdk`](./python.mdx) directly |

## API namespaces

Both `MemoraNexusEmbedded` and `MemoraNexusClient` expose organized API namespaces for bank management, mental models, directives, and memories:

```python
from memoranexus import MemoraNexusEmbedded
import os

embedded = MemoraNexusEmbedded(
    profile="myapp",
    llm_provider="openai",
    llm_api_key=os.environ["OPENAI_API_KEY"],
)

# Core operations
embedded.retain(bank_id="test", content="Hello")
results = embedded.recall(bank_id="test", query="Hello")

# Bank management
embedded.banks.create(bank_id="test", name="Test Bank", mission="Help users")
embedded.banks.set_mission(bank_id="test", mission="Updated mission")
embedded.banks.delete(bank_id="test")

# Mental models
embedded.mental_models.create(
    bank_id="test",
    name="User Preferences",
    content="User prefers dark mode"
)
models = embedded.mental_models.list(bank_id="test")

# Directives
embedded.directives.create(
    bank_id="test",
    name="Response Style",
    content="Be concise and friendly"
)
directives = embedded.directives.list(bank_id="test")

# List memories
memories = embedded.memories.list(bank_id="test", type="world", limit=50)
```

API namespaces ensure the daemon is running before each call, so daemon crashes are handled gracefully:

```python
# ✅ GOOD - Uses API namespace (daemon restarts handled)
embedded.banks.create(bank_id="test", name="Test")

# ❌ BAD - Direct client access (daemon crashes NOT handled)
client = embedded.client
client.create_bank(bank_id="test", name="Test")  # Fails if daemon crashed
```

For the full reference of retain/recall/reflect methods and their options (which work the same regardless of how you obtain the client) see the [Python Client page](./python.mdx).
