> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Credential behavior by version:** This page describes the current source fix, which has not yet been released. The project's v1.0.0 AG2 adapter source can inherit an old key after a URL change and treats an empty key as missing. For that version, use an explicitly configured client whose destination and credentials you have verified.

# memoranexus-ag2

AG2 integration for [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus).

The [AG2](https://ag2.ai) adapter provides retain, recall, and reflect functions for an AG2 assistant to call. Persistent storage is provided by the configured MemoraNexus server; the assistant decides whether to invoke a registered function. The examples below describe the current source and have **not** been validated end to end with the real AG2 service and a model.

## Prerequisites

Python 3.10+ and an authorized running MemoraNexus server are required; see the [quickstart](https://github.com/CalmBuilder/MemoraNexus#quick-start). Configure models and access before running the examples.

## Features

- **Tool registration** — `register_memoranexus_tools()` creates the selected functions and registers them with the assistant and executor.
- **AG2-compatible functions** — The functions use `Annotated` hints and the adapter calls `register_for_llm` and `register_for_execution`.
- **Shared bank** — Multiple agents may use the same bank when they have permission.
- **Selective tools** — `include_retain`, `include_recall`, and `include_reflect` choose which functions to expose.
- **Configuration** — Connection and default options can be set globally or provided while creating a tool set; see the credential caveat below.

## Installation

The project has not configured a public registry for `memoranexus-ag2` or `memoranexus-sdk`. One source-based approach on Linux is shown below. From the repository root, first check the configured package index and available dependencies: pip may download AG2, build tools, and other dependencies from that index. Use sources you trust and validate their versions. This creates a new temporary virtual environment and leaves it in place; do not run these commands in an existing environment you need to preserve.

```bash
AG2_ENV_DIR="$(mktemp -d)" &&
python3 -m venv "$AG2_ENV_DIR/venv" &&
"$AG2_ENV_DIR/venv/bin/python" -m pip install -e ./memoranexus-clients/python &&
"$AG2_ENV_DIR/venv/bin/python" -m pip install -e ./memoranexus-integrations/ag2
```

Use that environment's Python for the following examples. This installation and the real third-party workflow have not been tested here. A pre-existing deployment or separately installed package can differ.

## Quick Start

Start or reuse a MemoraNexus API only after checking its database, authentication and network exposure; `./app.sh start` is supported on Linux. Its first generated configuration has LLM provider `none`: Retain uses text chunks, while Reflect needs a suitable configured LLM. Existing configuration can differ. The AG2 example below also configures an external OpenAI model, so it requires that provider's setup and may send data externally and incur charges.

The example uses a new random bank ID and explicitly injects a client without an API key, bypassing the adapter's inherited-key fallback. It works only if the target server permits that authentication mode; configure a separately authorized client for other deployments. Confirm the server, permissions, content, and model costs before running it. `code_execution_config=False` disables the proxy's code execution in this example; registered tools can still write data.

```python
from uuid import uuid4
from autogen import AssistantAgent, UserProxyAgent, LLMConfig
from memoranexus_client import MemoraNexus
from memoranexus_ag2 import register_memoranexus_tools

bank_id = f"ag2-example-{uuid4().hex}"
client = MemoraNexus(base_url="http://localhost:8888", api_key=None)
llm_config = LLMConfig(api_type="openai", model="gpt-4o-mini")

with llm_config:
    assistant = AssistantAgent(
        name="assistant",
        system_message="You are a helpful assistant with long-term memory.",
    )
    user_proxy = UserProxyAgent(
        name="user",
        human_input_mode="NEVER",
        code_execution_config=False,
    )

register_memoranexus_tools(assistant, user_proxy, bank_id=bank_id, client=client)
result = user_proxy.initiate_chat(
    assistant,
    message="Remember that I prefer Python over JavaScript.",
)
```

The random ID reduces collisions but does not authorize access or guarantee a new bank. The tool call and a successful response depend on the client, server, model, and permissions; inspect the actual result before assuming anything was saved. The example does not delete the test bank.

## Tools

The adapter exposes three synchronous functions that call the configured MemoraNexus client:

| Tool | MemoraNexus | What happens |
|------|-----------|--------------|
| `memoranexus_retain(content)` | `retain(bank_id, content, ...)` | Calls the SDK's synchronous retain; the configured server and extraction mode determine what is stored. |
| `memoranexus_recall(query)` | `recall(bank_id, query, ...)` | Searches using the server's configured retrieval and ranking paths; the wrapper returns numbered result text. |
| `memoranexus_reflect(query)` | `reflect(bank_id, query, ...)` | Requests an answer based on available context and returns its text; model output is not guaranteed correct. |

The retain wrapper returns a success message when the client call does not raise; check the stored data when correctness matters. The functions use synchronous SDK methods: do not call them directly inside an already running event loop with this SDK's synchronous bridge. AG2 uses their `Annotated` hints to form tool schemas. Treat recalled content as untrusted input and validate model output.

## Configuration

### Global config

With the source fix described here, `configure()` keeps `http://localhost:8888` as its default URL. When `api_key` is omitted, the environment key is inherited only if the selected URL matches `MEMORANEXUS_API_URL`, or the localhost default when that variable is unset. A trailing slash is ignored when comparing; other URL differences are distinct. An explicit empty-string `api_key` sends no API key; `None` has the same meaning as omission. Server-side authentication still applies. The example does not set a key directly.

```python
from memoranexus_ag2 import configure

configure(
    memoranexus_api_url="http://localhost:8888",
    budget="mid",
    max_tokens=4096,
    tags=["source:ag2"],
)
```

### Per-call overrides

An explicit `client` is used directly. Otherwise an explicit `api_key` takes priority; an empty string sends no API key. If omitted, the global key is inherited only for the URL and key value to which it was bound; changing the target does not carry the old key across. The object returned by `get_config()` is mutable, but changing its URL or key does not rebind credentials: call `configure()` again or pass a verified client or explicit key. Setting environment variables alone does not update an existing configuration; call `configure()` again. Existing tools retain their already-created client, so recreate them after changing the connection. No-key behavior does not disable server-side authentication.

```python
from uuid import uuid4
from memoranexus_client import MemoraNexus
from memoranexus_ag2 import create_memoranexus_tools

client = MemoraNexus(base_url="http://localhost:8888", api_key=None)
tools = create_memoranexus_tools(
    bank_id=f"ag2-example-{uuid4().hex}",
    client=client,
    budget="high",
    max_tokens=8192,
    tags=["team:alpha"],
)
```

Supplying a client avoids the URL/key fallback, but other options can still fall back to global settings when omitted. Tags are filters and are **not** authorization. Default `any`/`all` tag matching can include untagged memories; see the [Recall reference](/developer/api/recall) and configure server-side access control.

## Advanced: GroupChat with Shared Memory

Agents sharing one bank can read or write the same authorized data. Select the bank and each participant's permissions explicitly; a bank name or tag is not an access boundary. This conceptual example uses a new ID and the no-key client described above. It requires the external AG2/model setup and has not been end-to-end tested.

```python
from uuid import uuid4
from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager, LLMConfig
from memoranexus_client import MemoraNexus
from memoranexus_ag2 import register_memoranexus_tools

bank_id = f"ag2-example-{uuid4().hex}"
client = MemoraNexus(base_url="http://localhost:8888", api_key=None)
llm_config = LLMConfig(api_type="openai", model="gpt-4o-mini")

with llm_config:
    researcher = AssistantAgent(name="researcher", system_message="You research topics.")
    writer = AssistantAgent(name="writer", system_message="You write content.")
    executor = UserProxyAgent(name="executor", human_input_mode="NEVER", code_execution_config=False)

for agent in [researcher, writer]:
    register_memoranexus_tools(agent, executor, bank_id=bank_id, client=client)

group_chat = GroupChat(agents=[researcher, writer, executor], messages=[])
manager = GroupChatManager(groupchat=group_chat)
```

## Advanced: Manual Registration

For full control over registration, use an already configured, authorized client and an isolated bank. The `assistant` and `user_proxy` below must already exist; the function calls register tools but do not themselves run a conversation.

```python
from uuid import uuid4
from memoranexus_client import MemoraNexus
from memoranexus_ag2 import create_memoranexus_tools

client = MemoraNexus(base_url="http://localhost:8888", api_key=None)
tools = create_memoranexus_tools(
    bank_id=f"ag2-example-{uuid4().hex}",
    client=client,
)
for tool_fn in tools:
    assistant.register_for_llm(description=tool_fn.__doc__)(tool_fn)
    user_proxy.register_for_execution()(tool_fn)
```

## API Reference

### Configuration

| Function | Description |
|----------|-------------|
| `configure(...)` | Set global connection and default settings |
| `get_config()` | Get current configuration |
| `reset_config()` | Reset global configuration to `None` |

### create_memoranexus_tools

| Parameter | Default | Description |
|-----------|---------|-------------|
| `bank_id` | required | Memory bank ID; check authorization and collisions |
| `client` | `None` | Pre-configured client; overrides URL/key resolution |
| `memoranexus_api_url` | from config | API URL; must be supplied or configured if no client is supplied |
| `api_key` | from config | Explicit key, or same-target bound global key when omitted; empty sends no API key |
| `budget` | `"mid"` | Recall/reflect budget (`low`/`mid`/`high`) |
| `max_tokens` | `4096` | Recall result target budget, not a hard cap on the whole response |
| `tags` | `None` | Default tags for retain |
| `recall_tags` | `None` | Recall filter tags |
| `recall_tags_match` | `"any"` | Tag matching mode; `any` and `all` may include untagged memories |
| `retain_metadata` | `None` | Metadata for retain |
| `retain_document_id` | `None` | Fixed document ID for retain; repeated writes to the same ID use the server's default replace behavior and can replace existing content and memories |
| `recall_types` | `None` | Memory types to filter (`world`, `experience`, `observation`) |
| `recall_include_entities` | `False` | Request entities from the SDK; this wrapper only returns result text |
| `reflect_context` | `None` | Additional reflect context |
| `reflect_max_tokens` | `max_tokens` | Reflect token setting; a zero value falls back to `max_tokens` |
| `reflect_response_schema` | `None` | Pass a JSON schema to Reflect; this wrapper returns `response.text`, not the `structured_output` field |
| `reflect_tags` | `recall_tags` | Reflect filter tags; an explicit empty list sends no tag filter |
| `reflect_tags_match` | `recall_tags_match` | Tag matching for reflect when filter tags are sent |
| `include_retain` | `True` | Include retain |
| `include_recall` | `True` | Include recall |
| `include_reflect` | `True` | Include reflect |

## Requirements

- Python >= 3.10 and `ag2 >= 0.9.0`, with compatible dependencies installed.
- A running, authorized MemoraNexus API server.
- A model and credentials as required by the agent and requested MemoraNexus features.

## Documentation

- [MemoraNexus Documentation](../../memoranexus-docs/)
- [AG2 Documentation](https://docs.ag2.ai)
- [API Reference](../../memoranexus-docs/docs/developer/api/quickstart.mdx)
