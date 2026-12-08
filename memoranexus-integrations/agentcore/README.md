
# memoranexus-agentcore

This repository contains a Python adapter intended for [Amazon Bedrock AgentCore Runtime](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-sessions.html). It can call [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) before and after an application turn. **A real AgentCore deployment, authentication handoff and end-to-end memory flow have not been verified here.** Your application must connect the adapter to its own Runtime handler and a reachable server.

## How It Works

The `run_turn()` helper performs three application-level steps:

```text
before_turn(): try to recall from the resolved bank
        ↓
agent_callable(payload, memory_context): run application code
        ↓
after_turn(): try to retain a non-empty output
```

The adapter uses the `(tenant_id, user_id, agent_name)` fields to choose a bank; `runtime_session_id` is stored in tags and metadata rather than used as the bank ID. If the application supplies the same correctly resolved bank in another session and the write completed, a later query may retrieve relevant saved content. Neither cross-session retrieval nor a particular answer is guaranteed: it depends on the server, stored data, query, configuration and permissions.

By default, bank IDs are `tenant:{tenant_id}:user:{user_id}:agent:{agent_name}` when a tenant is present, or `user:{user_id}:agent:{agent_name}` otherwise. Values are concatenated without escaping, so distinct identities containing `:` can produce the same ID. Bank IDs and tags do not authenticate or authorize anyone. See [Identity and Auth](#identity-and-auth) and [Custom Bank Resolution](#custom-bank-resolution) before using real data.

## Installation

Use Python 3.10 or newer. No trusted public PyPI registry or hosted MemoraNexus service is configured by this project. Install the SDK first and then this adapter from a local checkout; dependencies and build backends must come from a trusted configured source or an offline wheelhouse:

```bash
# From the MemoraNexus repository root
python -m pip install ./memoranexus-clients/python
python -m pip install ./memoranexus-integrations/agentcore
```

The [v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) contains core Python artifacts; the commands above use the source in your checkout. Individual integration packages and their dependencies must be prepared separately. On supported Linux systems, `./app.sh start` starts the local server and console. In a remote Runtime, `localhost` means that Runtime environment: configure an address reachable from it and secure the connection.

## Quick Start

This is an **application helper**, not a complete AgentCore entry point or an authentication implementation. Call it only after your own trusted middleware has authenticated the request and checked that the tenant and user are allowed to use the chosen bank. For this small example, restrict identity components to a short delimiter-free alphabet so the default resolver cannot confuse them. Use fictional test identities and an isolated bank with a server you control.

```python
import os
import re
from uuid import uuid4
from memoranexus_agentcore import MemoraNexusRuntimeAdapter, TurnContext, configure

# Configure before constructing the adapter. The deployment may require a key.
configure(
    memoranexus_api_url=os.environ.get("MEMORANEXUS_API_URL", "http://localhost:8888"),
    retain_async=False,
)
adapter = MemoraNexusRuntimeAdapter(agent_name="support-agent")


def checked_component(value: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", value):
        raise ValueError("Invalid identity component")
    return value


async def example_agent(payload: dict, memory_context: str) -> dict:
    # Placeholder: connect your own agent and treat memory_context as untrusted data.
    return {"output": f"Received: {payload['prompt']}"}


async def handle_verified_turn(*, tenant_id: str, user_id: str, runtime_session_id: str, prompt: str) -> dict:
    # Supply these fields from your verified server-side identity/runtime context.
    context = TurnContext(
        tenant_id=checked_component(tenant_id),
        user_id=checked_component(user_id),
        agent_name="support-agent",
        runtime_session_id=runtime_session_id,
        request_id=uuid4().hex,  # a fresh document ID for this turn
    )
    return await adapter.run_turn(context, {"prompt": prompt}, agent_callable=example_agent)
```

The placeholder agent does not actually use `memory_context` to answer. Integrate and test your own agent separately, treating retrieved text as untrusted data. The adapter can retain the user query and agent output, and includes raw identity/session values in tags and metadata; review data authorization, retention and logging before use. Even with `retain_async=False`, the adapter logs and suppresses retain errors, so a returned result is not proof that memory was stored.

## Lower-Level Hooks

Choose either `run_turn()` or the following manual sequence for one turn; invoking both can retain the same output twice. The following is a fragment for a handler where `context`, `prompt` and `example_agent` are already defined:

```python
memory_context = await adapter.before_turn(context, query=prompt)
result = await example_agent({"prompt": prompt}, memory_context)
await adapter.after_turn(context, result=result["output"], query=prompt)
```

`before_turn()` returns an empty string for an empty query, a `BankResolutionError`, or a caught recall/Reflect error. The agent can still execute. A custom resolver that raises a different exception is not covered by that specific handling.

## Retrieval Modes

### Recall (default)

`RecallPolicy(mode="recall")` calls the SDK's recall method. Which retrieval paths and reranker actually run depends on the server configuration:

```python
from memoranexus_agentcore import RecallPolicy

adapter = MemoraNexusRuntimeAdapter(
    recall_policy=RecallPolicy(mode="recall", budget="mid", max_tokens=1500)
)
```

### Reflect

`mode="reflect"` asks the server to synthesize a response from memory. It requires a working language model on the server and may incur cost; behavior and latency depend on the deployment. The fresh `app.sh` configuration defaults to `MEMORANEXUS_API_LLM_PROVIDER=none`, where Reflect is unavailable until a model is configured.

```python
adapter = MemoraNexusRuntimeAdapter(recall_policy=RecallPolicy(mode="reflect"))
```

## Async Retention

`configure(retain_async=True)` is the default: `after_turn()` schedules a local asyncio task and returns without waiting for that task. Runtime shutdown, cancellation or a short-lived event loop can interrupt the write. With `retain_async=False`, the adapter awaits the SDK call, but still catches and logs failures. Configure **before creating** an adapter; changing the global config later does not update an existing adapter.

```python
configure(
    memoranexus_api_url=os.environ["MEMORANEXUS_API_URL"],  # trusted target, set in the environment
    retain_async=False,  # wait for the SDK call; errors are still logged and suppressed
)
adapter = MemoraNexusRuntimeAdapter(agent_name="support-agent")
```

Neither setting supplies a durable delivery acknowledgement or retry policy. If the application requires confirmed storage, implement explicit verification and retry using the SDK/API and your own operation lifecycle. Network and model calls can add latency or charges.

## Async and Long-Running Workflows

The adapter uses `request_id` as `document_id`; if omitted, it uses `runtime_session_id:user_id`. Reusing that ID can replace a previous document because the server's default update mode is `replace`. Use a new ID for each independently retained event, including task start and completion. A new random ID on every invocation does not deduplicate retries; applications requiring that behavior must persist an ID per logical event and define retry semantics. The fragment below assumes a previously verified `context` and application-provided `next_session_id`, `task_description` and `summary`:

```python
from dataclasses import replace
from uuid import uuid4

started = replace(context, request_id=uuid4().hex)
await adapter.after_turn(started, result="Started a fictional analysis", query=task_description)

completed = replace(context, runtime_session_id=next_session_id, request_id=uuid4().hex)
await adapter.after_turn(completed, result=f"Completed: {summary}", query=task_description)
```

This demonstrates distinct document IDs; it does not ensure the background tasks survived or that either write succeeded. Verify completion with your own API workflow.

## Identity and Auth

Obtain tenant and user identity from a verified authentication/authorization layer that your deployment trusts. Do not use arbitrary request-body fields or an unverified header as identity. The adapter does **not** validate JWTs, OAuth tokens, AgentCore headers, tenant membership or bank permissions. Configure and test server-side authentication and authorization separately.

The default resolver rejects missing or whitespace-only `user_id` and `agent_name`, but its delimiter concatenation can collide. For example, user `alice:agent:bot` with agent `task` and user `alice` with agent `bot:agent:task` both resolve to `user:alice:agent:bot:agent:task`. A missing tenant is allowed and changes the format. Restrict validated identity components, as in the example, or use a collision-resistant custom resolver. Tags added to retained items are not used as a recall filter by this adapter and are not an authorization boundary.

Missing identity only makes the default resolver raise `BankResolutionError`; the adapter catches that error and skips memory, while `run_turn()` can still call the business agent. Reject unauthenticated or unauthorized requests **before** calling the adapter if your application requires that behavior.

## Custom Bank Resolution

For identities that cannot use the restricted alphabet, an application can serialize the identity tuple deterministically and derive a fixed-size ID using a securely stored, stable HMAC key. The trusted identity system must supply stable identity strings: this example only checks that values are non-empty and does not normalize Unicode or whitespace. Do not normalize distinct account identifiers without rules defined by your identity system, because that can merge different accounts. Server-side authorization is still required:

```python
import hashlib
import hmac
import json
import os
from memoranexus_agentcore import BankResolutionError, MemoraNexusRuntimeAdapter, TurnContext

# Provision securely; keep the same secret while existing bank IDs are in use.
namespace_key = os.environ["AGENTCORE_BANK_NAMESPACE_KEY"].encode("utf-8")
if len(namespace_key) < 32:
    raise ValueError("Use a securely generated namespace key of at least 32 bytes")


def resolve_bank(context: TurnContext) -> str:
    parts = [context.tenant_id, context.user_id, context.agent_name]
    if any(not isinstance(part, str) or not part.strip() for part in parts):
        raise BankResolutionError("Validated tenant, user and agent are required")
    encoded = json.dumps(parts, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return "agentcore-" + hmac.new(namespace_key, encoded, hashlib.sha256).hexdigest()


adapter = MemoraNexusRuntimeAdapter(bank_resolver=resolve_bank)
```

The HMAC-derived ID avoids the shown delimiter ambiguity, but it is not permission enforcement. The adapter still sends raw identity values as tags and metadata. Switching from the default resolver to HMAC, or changing the namespace key, changes the bank IDs. Existing memories are not migrated automatically; plan and back up any migration separately. The resolver should raise `BankResolutionError` on invalid identity, but application-level authentication must still reject unauthorized requests before the turn.

## Configuration Reference

Call `configure()` before creating an adapter to load environment settings. A directly constructed adapter uses its explicit arguments, an existing global configuration, or built-in defaults; it does not independently read these environment variables.

| Option | Environment variable | Built-in default | Meaning |
|---|---|---|---|
| `memoranexus_api_url` | `MEMORANEXUS_API_URL` | `http://localhost:8888` | Reachable server URL |
| `api_key` | `MEMORANEXUS_API_KEY`, then `MEMORANEXUS_API_TOKEN` | None | Credential for the matching target; an explicit empty string sends no API key |
| `recall_budget` | — | `"mid"` | Recall budget, depending on server behavior |
| `recall_max_tokens` | — | `1500` | Requested recall token budget |
| `retain_async` | — | `True` | Schedule a local background retain task |
| `timeout` | — | `15.0` | Client HTTP timeout in seconds |
| `tags` | — | `[]` | Additional tags on retained items |
| `verbose` | — | `False` | Log memory operations |

In the unreleased source, an implicit environment credential is bound to `MEMORANEXUS_API_URL`, or to the built-in local URL when that variable is absent. An adapter may inherit a configured key only when both the key value and the URL (after removing trailing slashes) match the pair captured at configuration time. Editing either public field does not create a new binding; if the original key is unchanged, explicitly selecting its original URL can still inherit that key. A different explicit URL does not inherit the old key: provide its key explicitly or set a matching environment URL and key. Passing `api_key=""` explicitly sends no API key; `None` still allows eligible inheritance. An empty URL falls back to the configured or environment URL. This does not turn off server authentication; a server that requires a key may reject the call. Existing adapters keep their original settings and cached client, so recreate them after changing targets. Use `configure()` rather than mutating its returned config to change a URL/key pair.

This is a compatibility change: if an application sets only a key environment variable while explicitly choosing a different URL, it must now pass that target's key explicitly or set the matching URL environment variable. The v1.0.0 source can inherit an old key for a different URL and treats an empty `api_key` as missing. Only connect to trusted targets and review credential sources in every version.

## Failure Modes

| Situation | Current adapter behavior |
|---|---|
| Empty query, default resolver `BankResolutionError`, recall/Reflect exception | `before_turn()` returns `""`; `run_turn()` can still execute the agent |
| Retain exception | Logged and suppressed; the result alone does not confirm storage |
| Background task interrupted | Memory may not be retained |
| Different custom resolver exception or agent exception | May propagate to the caller |
| Same document ID reused | Server default `replace` can replace earlier document data |

## Deployment

No managed MemoraNexus service is configured by this project. If you deploy your own server on AWS, independently verify network reachability, encryption, credentials, database configuration and access policies for your specific environment. This repository has not validated an end-to-end AWS deployment.

## Requirements

- Python 3.10+ and `memoranexus-sdk>=0.4.0` with its dependencies.
- An independently configured MemoraNexus server, compatible AgentCore environment, trusted identity source and server-side authorization.
- A configured language model for Reflect or automatic fact extraction; external services may incur costs.
