---
sidebar_position: 2
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Historical documentation:** This versioned page retains an earlier feature description and may not apply to the current version. Process descriptions and examples below were checked against the current repository; examples use unique identifiers to avoid existing data. Check the installed package version and deployment configuration before running them. Calls to a configured language model may incur charges.

# Programmatic API (Python)

The `memoranexus-all` Python package lets your code spawn and manage a local MemoraNexus daemon without deploying any server infrastructure. It bundles the MemoraNexus API server, embedded PostgreSQL, and the Python client into one install — `pip install memoranexus-all` and you can start a fully-functional MemoraNexus instance from a few lines of Python.

`MemoraNexusServer` runs its API server in a background thread in the current Python process. `MemoraNexusEmbedded` manages a separate daemon process on `127.0.0.1`. Both clients communicate with their server over HTTP.

If you already have a MemoraNexus server running and just need a client, use [Python Client (memoranexus-sdk)](./python.mdx) instead.

## How it works

`memoranexus-all` exposes two primary APIs:

- **`MemoraNexusServer`** — explicit lifecycle. Use it as a context manager when you want deterministic startup/shutdown (e.g. in tests).
- **`MemoraNexusEmbedded`** — auto-managed. Starts a daemon on first use and reuses it across calls. Easiest for application code that doesn't want to think about lifecycle.

Both expose an HTTP API to the client, but `MemoraNexusServer` runs its server in a thread in the current process, while `MemoraNexusEmbedded` manages a separate daemon.

## Installation

```bash
pip install memoranexus-all
```

The `memoranexus-all` wheel declares dependencies on `memoranexus-core`, `memoranexus-sdk`, and `memoranexus-embed`. Make those packages and their dependencies available from a trusted source when installing.

On Intel (x86_64) Macs, install `memoranexus-all-slim` instead — the full bundle's local ML models have no Intel-Mac wheels. See [Supported Platforms](../developer/installation).

## `MemoraNexusServer` — explicit lifecycle

Use `MemoraNexusServer` as a context manager when you want the server to start immediately, run for the duration of a block, and shut down cleanly afterwards. Ideal for tests and short-lived scripts.

```python
import os
import uuid
from memoranexus import MemoraNexusServer, MemoraNexusClient

bank_id = f"example-{uuid.uuid4().hex[:12]}"
with MemoraNexusServer(
    llm_provider="openai",
    llm_model="gpt-4o-mini",
    llm_api_key=os.environ["OPENAI_API_KEY"],
) as server:
    client = MemoraNexusClient(base_url=server.url)

    client.retain(bank_id=bank_id, content="Alice works at Google")
    results = client.recall(bank_id=bank_id, query="What does Alice do?")
    for r in results.results:
        print(r.text)

    answer = client.reflect(bank_id=bank_id, query="Tell me about Alice")
    print(answer.text)
    # Optional: remove only this example bank after you finish inspecting it.
    # client.delete_bank(bank_id=bank_id)
# Server is stopped here
```

## `MemoraNexusEmbedded` — auto-managed

`MemoraNexusEmbedded` is the simplest way to use MemoraNexus in Python. It automatically manages a background daemon for you — starts on first use and stays alive across calls.

```python
from memoranexus import MemoraNexusEmbedded
import os
import uuid

# A unique profile and bank keep this example apart from existing data.
example_id = f"example-{uuid.uuid4().hex[:12]}"
client = MemoraNexusEmbedded(
    profile=example_id,
    llm_provider="openai",
    llm_model="gpt-4o-mini",
    llm_api_key=os.environ["OPENAI_API_KEY"],
)

client.retain(bank_id=example_id, content="Alice works at Google")
results = client.recall(bank_id=example_id, query="What does Alice do?")

# Optional: remove only this example bank after you finish inspecting it.
# client.banks.delete(bank_id=example_id)
# This stops only the daemon for the unique profile used by this example.
client.close(stop_daemon=True)
```

### What's a Profile?

A profile identifies a local MemoraNexus environment. With the default database configuration, each profile has its own embedded PostgreSQL data directory (`~/.pg0/instances/memoranexus-embed-{profile}/`) and API server. If multiple profiles use the same explicit external `database_url`, database isolation depends on that configuration. Profile names do not replace authentication or authorization.

### When to use which

| Use case | Pick |
|---|---|
| Tests, short-lived scripts, deterministic startup/shutdown | `MemoraNexusServer` (context manager) |
| Long-running application, auto-start on first use, don't want to manage lifecycle | `MemoraNexusEmbedded` |
| Existing MemoraNexus server running elsewhere | [`memoranexus-sdk`](./python.mdx) directly |

## API namespaces

Both `MemoraNexusEmbedded` and `MemoraNexusClient` expose API namespaces for bank management, mental models, directives, and memories. Use `source_query` to describe the question a mental model should answer. Creating or refreshing a model can invoke the configured LLM.

:::caution Version compatibility
The `mental_models.create(..., source_query=...)` namespace example below requires the corrected working-tree source, which has **not yet been released**. The published v1.0.0 `memoranexus-all` wheel passes the obsolete `content` argument from its `mental_models.create` and `mental_models.update` wrappers and those calls fail with the v1.0.0 SDK. With the released wheel, use the underlying `embedded.create_mental_model(..., source_query=...)` and `embedded.update_mental_model(..., source_query=...)` methods, or build the corrected source yourself. The old third positional argument was named `content`; it must not be treated as a compatible prewritten summary: `source_query` is the question used to generate a model.
:::

:::caution Example data and cleanup
The following examples use random profile and bank identifiers to avoid existing data. After all calls finish, you may run the commented cleanup commands; verify the identifiers refer to this example and that its data is no longer needed before deleting it.
:::

```python
from memoranexus import MemoraNexusEmbedded
import os
import uuid

example_id = f"example-{uuid.uuid4().hex[:12]}"
embedded = MemoraNexusEmbedded(
    profile=example_id,
    llm_provider="openai",
    llm_api_key=os.environ["OPENAI_API_KEY"],
)

# Bank management
embedded.banks.create(bank_id=example_id, name="Example Bank", mission="Help users")
embedded.banks.set_mission(bank_id=example_id, mission="Updated mission")

# Core operations
embedded.retain(bank_id=example_id, content="Alice prefers dark mode.")
results = embedded.recall(bank_id=example_id, query="What does Alice prefer?")

# Mental models
embedded.mental_models.create(
    bank_id=example_id,
    name="User Preferences",
    source_query="What are Alice's interface preferences?"
)
models = embedded.mental_models.list(bank_id=example_id)

# Directives
embedded.directives.create(
    bank_id=example_id,
    name="Response Style",
    content="Be concise and friendly"
)
directives = embedded.directives.list(bank_id=example_id)

# List memories
memories = embedded.memories.list(bank_id=example_id, type="world", limit=50)
```

API namespaces ensure the daemon is running before each call, so daemon crashes are handled gracefully:

```python
# GOOD - Uses API namespace (daemon restarts handled)
embedded.banks.create(bank_id=example_id, name="Example Bank")

# Direct client access does not handle daemon restarts automatically.
client = embedded.client
client.create_bank(bank_id=example_id, name="Example Bank")

# Optional cleanup, after all examples: delete only the randomly named bank.
# embedded.banks.delete(bank_id=example_id)
# embedded.close(stop_daemon=True)
```

For the full reference of retain/recall/reflect methods and their options (which work the same regardless of how you obtain the client) see the [Python Client page](./python.mdx).
