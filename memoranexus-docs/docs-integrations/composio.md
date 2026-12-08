---
sidebar_position: 13
title: "Composio Persistent Memory with MemoraNexus | Integration Guide"
description: "Configure MemoraNexus memory tools for Composio and understand bank selection and access boundaries."
---

# Composio

The source tree provides an adapter intended to register MemoraNexus Retain, Recall and Reflect as in-process [Composio](https://composio.dev) custom tools. This project has not verified installation or an end-to-end workflow with a real Composio client; verify the Composio SDK version, credentials, tool registration and invocation in your own disposable environment.

The adapter selects a memory-bank ID from the call context. **Selecting a bank is not authentication, authorization or tenant isolation.** The application must authenticate the caller, verify which bank it may use, and enforce access on the MemoraNexus server. Do not trust an arbitrary `user_id` from an untrusted request. No MemoraNexus hosted service or public package registry is configured.

[View Changelog →](/changelog/integrations/composio)

## Features

- Registers selected functions through `composio.experimental.tool()` for a Composio session.
- Uses a truthy `ctx.user_id` as the bank ID; a missing or empty value can fall back to `default_bank`.
- Retain stores memory, Recall searches, and Reflect asks the model to synthesize an answer. These calls can fail or incur model-provider charges depending on the server configuration.
- Accepts an existing client or a URL and optional API key; `configure()` can hold process-wide defaults.

## Installation

From the repository root, install the checkout's SDK and adapter into a Python environment. This is a source-install example, not a claim that the adapter is available from a public index:

```bash
python -m pip install -e ./memoranexus-clients/python -e ./memoranexus-integrations/composio
```

The resolver also needs access to trusted sources for third-party dependencies, including `composio>=0.13.1,<1` and `pydantic>=2`. Use a reachable MemoraNexus server you operate; on supported Linux systems, `./app.sh start` starts the local stack. The initial `app.sh` LLM provider is `none`; Reflect needs a configured, available model.

## Quick Start

Use a disposable test server and an authorized test account. The sample generates a fresh session ID to reduce collisions. Creating a Composio session may contact Composio; invoking a tool may write to MemoraNexus or call a model. It does not automatically clean up any created resources.

```python
import os
from uuid import uuid4

from composio import Composio
from memoranexus_client import MemoraNexus
from memoranexus_composio import register_memoranexus_tools

composio = Composio(api_key=os.environ["COMPOSIO_API_KEY"])
test_user_id = f"composio-demo-{uuid4().hex}"
print("Example session and bank ID:", test_user_id)

client = MemoraNexus(
    base_url=os.environ.get("MEMORANEXUS_API_URL", "http://localhost:8888"),
    api_key=os.environ.get("MEMORANEXUS_API_KEY") or None,
)
tools = register_memoranexus_tools(
    composio,
    client=client,
    default_bank="",  # do not inherit a previously configured fallback
    enable_reflect=False,
)

session = composio.create(
    user_id=test_user_id,
    experimental={"custom_tools": tools},
)
# Supply session.tools() to an agent only after verifying the installed Composio SDK.
```

The client above receives `MEMORANEXUS_API_KEY` explicitly. Passing a URL directly to registration does not read that environment variable by itself. `configure()` reads that environment variable when its `api_key` argument is omitted. A MemoraNexus API token is needed only if your server requires one; Composio credentials are separate.

**Credential scope and release boundary:** The current unreleased source fix inherits a `configure()` key only when the effective URL matches the configured URL after removing trailing slashes. A different explicit URL does not inherit the old key; pass that target's key explicitly if needed. An explicit `api_key=""` disables inheritance. This is a compatibility change: callers previously relying on a shared key across different URLs must pass it explicitly; equivalent URLs differing beyond trailing slashes are treated as different.

`configure(api_key=None)` still reads `MEMORANEXUS_API_KEY` even when a new URL is supplied. Verify that the environment key belongs to that URL, or use `configure(api_key="")` to suppress it. An explicitly supplied `client` remains authoritative. The v1.0.0 source predates this fix and can forward an old key to a different explicit URL, including when `api_key=""` is passed. On that version, use a separately constructed `client=MemoraNexus(base_url=..., api_key=None)` when no credential should be sent. The fix has not been released or tested with a real Composio client.

The adapter invokes synchronous SDK methods. When called in a thread with an already-running asyncio event loop, the synchronous wrapper can fail; run the synchronous call in an appropriate non-event-loop execution context and verify your client's dispatch behavior. Real Composio scheduling has not been tested.

## Bank selection

For each invocation, the adapter uses the first truthy value in this order:

1. `ctx.user_id` supplied to the tool by the Composio call context.
2. `default_bank` supplied during registration, or the configured fallback.

Without either, it raises `MemoraNexusError`. Passing `default_bank=None` to registration inherits any fallback set by `configure()`; passing an empty string explicitly prevents that inheritance and is treated as no usable fallback. Different calls without a user ID can therefore target the same fallback bank. For per-user systems, avoid a shared fallback and verify both the caller and the selected bank before invocation; the server must enforce the same authorization boundary. Tags also do not provide access control.

On the first Retain for a bank in each registered tool set, the adapter calls `create_bank(bank_id=bank, name=bank)`. The current server treats this as create-or-update, so an existing bank's display name can be changed to its ID. The adapter catches creation errors and caches that ID even on failure; a later Retain call is still attempted. Use an isolated server and unique IDs for examples, and verify the effective bank and permissions before enabling writes. Recall and Reflect do not call this create helper.

### Self-hosting (local development)

The following uses the `composio`, `client` and `os` variables from Quick Start. Pass an API URL that the process running the tools can actually reach. `localhost` refers to that process's host or container, not automatically to the host machine. Use the [installation guide](/developer/installation) to configure your own deployment and authentication.

```python
tools = register_memoranexus_tools(
    composio,
    client=client,
    default_bank="",
)
```

## Selecting tools

The following also continues from Quick Start. For example, omit Reflect until a model and access controls have been verified:

```python
tools = register_memoranexus_tools(
    composio,
    client=client,
    default_bank="",
    enable_retain=True,
    enable_recall=True,
    enable_reflect=False,
)
```

`tags` are sent with Retain, while `recall_tags` and `recall_tags_match` are sent only with Recall. **The adapter's Reflect call does not pass these tags.** With the server's default unfiltered Reflect scope, enabling Reflect may reach other memories in the selected bank. Enforce access in the server or application; tag filters are not authorization. In particular, `any` matching can include untagged memories.

## Global configuration

The following continues from the Quick Start's `composio` variable. `configure()` stores defaults for the entire current process; it does not configure the server or authenticate users. In a shared process, avoid changing global settings while other sessions are using them.

```python
from memoranexus_composio import configure, register_memoranexus_tools

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key=os.environ.get("MEMORANEXUS_API_KEY") or None,
    default_bank=None,
    tags=["scope:demo"],
    recall_tags=["scope:demo"],
)

tools = register_memoranexus_tools(
    composio,
    default_bank="",
    budget="mid",
    max_tokens=4096,
    recall_tags_match="any_strict",
    enable_reflect=False,
)
```

In the current implementation, registration's non-empty defaults for `budget`, `max_tokens` and `recall_tags_match` override values set only in `configure()`. Pass the desired values explicitly to `register_memoranexus_tools()`. The example's strict tag filter narrows Recall only and is not a security boundary.

For manual prompt context, `memory_instructions(bank_id=..., client=...)` performs synchronous Recall and returns formatted text. It returns an empty string both when there are no results and when Recall raises an exception; it does not inject context automatically. `_resolve_client` errors before Recall can still raise `MemoraNexusError`.

## Configuration Reference

### `register_memoranexus_tools()`

| Parameter | Default | Meaning |
| --- | --- | --- |
| `composio` | required | Instance providing `experimental.tool` |
| `client` | `None` | Existing client; takes precedence over URL and key |
| `memoranexus_api_url` | `None` | Explicit API URL or configured URL |
| `api_key` | `None` | In the unreleased fix, a configured key is inherited only for the same target; empty disables inheritance |
| `default_bank` | `None` | `None` inherits the configured fallback; an empty string disables fallback |
| `budget` | `"mid"` | Recall and Reflect budget |
| `max_tokens` | `4096` | Recall token budget; not passed to Reflect |
| `tags` | `None` | Retain tags |
| `recall_tags` | `None` | Recall filters; not passed to Reflect |
| `recall_tags_match` | `"any"` | Recall matching mode |
| `enable_retain`, `enable_recall`, `enable_reflect` | `True` | Select registered tools |

### `configure()`

| Parameter | Default | Meaning |
| --- | --- | --- |
| `memoranexus_api_url` | `http://localhost:8888` | URL saved in process config |
| `api_key` | `MEMORANEXUS_API_KEY` if set | Key saved in process config |
| `default_bank` | `None` | Fallback bank ID |
| `budget`, `max_tokens`, `recall_tags_match` | `"mid"`, `4096`, `"any"` | Registration defaults take precedence unless explicitly passed there |
| `tags`, `recall_tags` | `None` | Defaults used by registration when not passed |

## Requirements

- Python 3.10 or later, `composio>=0.13.1,<1`, `pydantic>=2`, and the local MemoraNexus Python SDK.
- A MemoraNexus API server with independently enforced access controls.
- Compatible Composio credentials and SDK; real third-party registration and end-to-end execution have not been verified by this project.
