> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.

# memoranexus-google-adk

Persistent long-term memory for [Google ADK](https://adk.dev/) agents via [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus).

The package gives you two complementary patterns:

- **`MemoraNexusMemoryService`** — Implements ADK's `BaseMemoryService`. Pass it to `Runner(memory_service=...)` and sessions are automatically retained on completion; agents calling `search_memory` get results back from MemoraNexus.
- **`create_memoranexus_tools(...)`** — Returns a list of ADK `FunctionTool` instances (`memoranexus_retain`, `memoranexus_recall`, `memoranexus_reflect`) the model can call inside a turn.

## Installation

```bash
pip install memoranexus-google-adk
```

## Quick Start: Automatic Memory

```python
import asyncio
from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService

from memoranexus_google_adk import MemoraNexusMemoryService

memory = MemoraNexusMemoryService.from_url(
    memoranexus_api_url="http://localhost:8888",
    api_key="example-api-key",
)

agent = LlmAgent(name="assistant", model="gemini-2.0-flash")

runner = Runner(
    app_name="my-app",
    agent=agent,
    session_service=InMemorySessionService(),
    memory_service=memory,
)
```

When a session ends, `Runner` calls `add_session_to_memory`, which retains the session's events to a MemoraNexus bank keyed by `(app_name, user_id)`. When the agent (or another call) invokes `search_memory(app_name, user_id, query)`, the integration runs a MemoraNexus recall and returns the results as ADK `MemoryEntry` objects.

## Quick Start: Explicit Tools

```python
from google.adk.agents import LlmAgent
from memoranexus_google_adk import create_memoranexus_tools

tools = create_memoranexus_tools(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
    api_key="example-api-key",
)

agent = LlmAgent(name="assistant", model="gemini-2.0-flash", tools=tools)
```

The agent now has three tools (toggle with `include_retain` / `include_recall` / `include_reflect`):

- `memoranexus_retain(content)` — store information to long-term memory
- `memoranexus_recall(query)` — search memory and return matches
- `memoranexus_reflect(query)` — synthesize a coherent answer from memory

## Global Configuration

For shared defaults, call `configure(...)` once at startup:

```python
from memoranexus_google_adk import configure

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key=None,                      # falls back to MEMORANEXUS_API_KEY env var
    bank_id_template="{app_name}::{user_id}",
    budget="mid",
    max_tokens=4096,
)
```

Subsequent `MemoraNexusMemoryService.from_url()` and `create_memoranexus_tools()` calls use the global config as a fallback.

## Bank ID Derivation

By default, each `(app_name, user_id)` pair gets its own bank: `"{app_name}::{user_id}"`. Override with `bank_id_template`:

```python
# Per-user bank shared across apps
MemoraNexusMemoryService.from_url(..., bank_id_template="user::{user_id}")

# Static bank shared across all users
MemoraNexusMemoryService.from_url(..., bank_id_template="my-shared-bank")
```

## Configuration Reference

| Argument | Default | Description |
|---|---|---|
| `memoranexus_api_url` | `http://localhost:8888` | MemoraNexus API URL (Cloud by default). |
| `api_key` | `MEMORANEXUS_API_KEY` env | Bearer token for MemoraNexus Cloud. |
| `bank_id_template` | `"{app_name}::{user_id}"` | Format string for deriving the bank id. |
| `budget` | `"mid"` | Recall budget: `low`/`mid`/`high`. |
| `max_tokens` | `4096` | Max tokens for recall results. |
| `tags` | `None` | Extra tags added to retains. `app:` and `user:` are always added. |
| `recall_tags` | `None` | Extra tags appended to recall queries. `user:` is always added. |
| `recall_tags_match` | `"any"` | Tag match mode: `any` / `all` / `any_strict` / `all_strict`. |
| `mission` | `None` | If set, the bank is created (idempotent) on first use with this fact-extraction mission. |
| `context` | `"google-adk"` | Provenance label attached to retained content. |

## Memory Scoping with Tags

Each retained session/event carries `app:<app_name>` and `user:<user_id>` tags. Recall queries automatically include `user:<user_id>` so users never see each other's memories. Pass `tags=[...]` to extend the retain set or `recall_tags=[...]` to filter recall further.

## Connection Modes

### Hosted service (not configured)

```python
MemoraNexusMemoryService.from_url(
    memoranexus_api_url="http://localhost:8888",
    api_key="example-api-key",
)
```

### Self-hosted

```python
MemoraNexusMemoryService.from_url(memoranexus_api_url="http://localhost:8888")
```

## Error Handling

All `add_*` and `search_memory` methods are resilient: MemoraNexus failures are logged but never propagate to the `Runner`. The explicit tools raise `MemoraNexusError` on failure so the agent can react.

## Requirements

- Python 3.10+
- `google-adk>=2.0`
- `memoranexus-sdk>=0.4.0`

## License

MIT
