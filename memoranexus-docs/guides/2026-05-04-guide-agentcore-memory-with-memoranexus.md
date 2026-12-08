---
title: "Guide: Add AgentCore Runtime Memory with MemoraNexus"
authors: [benfrank241]
date: 2026-05-04T15:00:00Z
tags: [how-to, agentcore, bedrock, memory]
description: "Add AgentCore Runtime memory with MemoraNexus using the runtime adapter, stable user bank IDs, and recall plus retain hooks across session churn."
image: /img/guides/guide-agentcore-memory-with-memoranexus-brand.svg
hide_table_of_contents: true
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


![Guide: Add AgentCore Runtime Memory with MemoraNexus](/img/guides/guide-agentcore-memory-with-memoranexus-brand.svg)

If you want **AgentCore Runtime memory with MemoraNexus**, the cleanest pattern is to wrap your Bedrock AgentCore handler with `MemoraNexusRuntimeAdapter` and key memory to a stable user identity instead of the ephemeral runtime session ID. That gives AgentCore durable memory across session churn, which is the main gap teams hit when they move from demos to real user traffic.

This matters because AgentCore Runtime sessions are intentionally short lived. Without an external memory layer, the agent can keep losing context whenever the runtime environment turns over.

If you want the underlying reference open while you work, keep [the AgentCore Runtime integration docs](/sdks/integrations/agentcore), [the docs home](/), [the quickstart guide](/developer/api/quickstart), [MemoraNexus's recall API](/developer/api/recall), and [MemoraNexus's retain API](/developer/api/retain) nearby.

<!-- truncate -->

> **Quick answer**
>
> 1. Install the AgentCore Runtime integration or plugin.
> 2. Point it at MemoraNexus Cloud or a local MemoraNexus API.
> 3. Wire memory into your AgentCore Runtime runtime with a stable bank ID.
> 4. Store one preference or project fact, then start a fresh run.
> 5. Confirm that recall brings the earlier context back automatically.

## Why this setup works

The runtime adapter gives you a clean recall, execute, retain loop around each turn. `before_turn()` fetches context, `run_turn()` wraps the whole exchange, and `after_turn()` stores the result. The critical design rule is simple: bank IDs must track stable user identity, not `runtimeSessionId`.

## Prerequisites

- An AgentCore Runtime handler that already receives a trusted user identifier
- Python and `memoranexus-agentcore` installed
- A stable bank pattern, usually tenant plus user plus agent name

## Step 1: Install the integration

```bash
pip install memoranexus-agentcore
```

## Step 2: Connect AgentCore Runtime to MemoraNexus

> **Deployment:** No MemoraNexus hosted service or signup is configured. Use a server you operate.

```python
import os
from memoranexus_agentcore import configure

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key=os.environ["MEMORANEXUS_API_KEY"],
)
```

If you'd rather self-host on AWS (ECS/EKS with RDS PostgreSQL + pgvector), set `memoranexus_api_url` to your in-VPC MemoraNexus endpoint.

## Step 3: Wire memory into your runtime

```python
from memoranexus_agentcore import MemoraNexusRuntimeAdapter, TurnContext

adapter = MemoraNexusRuntimeAdapter(agent_name="support-agent")

async def handler(event: dict) -> dict:
    context = TurnContext(
        runtime_session_id=event["sessionId"],
        user_id=event["userId"],
        agent_name="support-agent",
        tenant_id=event.get("tenantId"),
        request_id=event.get("requestId"),
    )

    result = await adapter.run_turn(
        context=context,
        payload={"prompt": event["prompt"]},
        agent_callable=run_my_agent,
    )
    return result
```

The default bank format follows `tenant:{tenant_id}:user:{user_id}:agent:{agent_name}`. That is exactly what you want for durable memory across Runtime session churn.

## Step 4: Choose the right bank strategy

Do not key memory to `runtimeSessionId`. That ID is ephemeral and will fragment memory immediately. Use a stable identity that survives across sessions, such as tenant plus user plus agent name. If several agent personas share the same account, give each persona its own suffix so memory stays coherent.

## Step 5: Verify that memory is working

1. Run one turn for a test user and store a preference or account detail.
2. Trigger another Runtime session for the same user.
3. Ask for the earlier detail and confirm that the adapter recalls it before the agent answers.
4. Repeat the test for a second user to confirm that banks stay isolated.

If the second run can answer with details from the first run, your setup is working. If it cannot, turn on debug logging, check the configured bank ID, and confirm that the retain call actually completed.

## Common mistakes

- Using a client supplied identifier that is not trusted, which can mix memory between users
- Keying the bank to `runtimeSessionId`, which breaks continuity by design
- Turning on reflect everywhere when recall would be faster and simpler for most turns

## FAQ

### Why should I avoid runtimeSessionId for memory?

Because AgentCore Runtime sessions are ephemeral. A memory bank tied to that ID dies with the session pattern you are trying to outgrow.

### When should I use reflect mode?

Use reflect selectively for harder reasoning steps. Keep normal turns on recall mode for lower latency.

### Can retention run in the background?

Yes. The integration supports async retention so user turns do not have to wait for retain to finish.

## Next Steps

- Start with MemoraNexus Cloud (managed service not configured) if you want a hosted memory backend
- Read [the full MemoraNexus docs](/)
- Follow [the quickstart guide](/developer/api/quickstart)
- Review [MemoraNexus's recall API](/developer/api/recall)
- Review [MemoraNexus's retain API](/developer/api/retain)
- Compare the [Agno integration](/sdks/integrations/agno).
