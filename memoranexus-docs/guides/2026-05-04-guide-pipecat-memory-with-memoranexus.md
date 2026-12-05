---
title: "Guide: Add Pipecat Voice Agent Memory with MemoraNexus"
authors: [benfrank241]
date: 2026-05-04T15:00:00Z
tags: [how-to, pipecat, voice-ai, memory]
description: "Add Pipecat voice agent memory with MemoraNexus using MemoraNexusMemoryService to recall context before replies and retain completed turns across calls."
image: /img/guides/guide-pipecat-memory-with-memoranexus-brand.svg
hide_table_of_contents: true
---

> **API token examples:** `YOUR_API_TOKEN` is a placeholder for a token provided by your server operator only if authentication is required; the default local server has no account authentication.


> **Package availability:** MemoraNexus-branded packages are not currently published. Package-manager installation commands on this page are historical examples and should not be run until a trusted release is configured. Use the source in this repository; on supported Linux systems, start the server from the repository root with `./app.sh start`. Individual integrations require separate validation.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


![Guide: Add Pipecat Voice Agent Memory with MemoraNexus](/img/guides/guide-pipecat-memory-with-memoranexus-brand.svg)

If you want **Pipecat voice agent memory with MemoraNexus**, the cleanest setup is to insert `MemoraNexusMemoryService` between the user aggregator and the LLM service in your pipeline. That lets Pipecat recall relevant context before each turn and retain completed turns after the response, which is exactly what a voice agent needs for continuity across calls.

This is more reliable than hoping the assistant will summarize its own history correctly. MemoraNexus handles the memory loop, while Pipecat keeps doing the real time audio and LLM orchestration it is already good at.

If you want the underlying reference open while you work, keep [the Pipecat integration docs](/sdks/integrations/pipecat), [the docs home](/), [the quickstart guide](/developer/api/quickstart), [MemoraNexus's recall API](/developer/api/recall), and [MemoraNexus's retain API](/developer/api/retain) nearby.

<!-- truncate -->

> **Quick answer**
>
> 1. Install the Pipecat integration or plugin.
> 2. Point it at MemoraNexus Cloud or a local MemoraNexus API.
> 3. Wire memory into your Pipecat runtime with a stable bank ID.
> 4. Store one preference or project fact, then start a fresh run.
> 5. Confirm that recall brings the earlier context back automatically.

## Why this setup works

Voice agents need memory at the pipeline level, not only inside prompt text. `MemoraNexusMemoryService` intercepts the conversation frame, recalls memories for the current user query, injects them into context, and retains complete turn pairs asynchronously so latency stays predictable.

## Prerequisites

- A Pipecat pipeline with user and assistant aggregators already working
- Python and `memoranexus-pipecat` installed
- A stable bank ID per caller, user, or account

## Step 1: Install the integration

```bash
pip install memoranexus-pipecat
```

## Step 2: Connect Pipecat to MemoraNexus

> **Deployment:** No MemoraNexus hosted service or signup is configured. Use a server you operate.

```python
from memoranexus_pipecat import MemoraNexusMemoryService

memory = MemoraNexusMemoryService(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",  # or set MEMORANEXUS_API_KEY env var
)
```

If you're self-hosting MemoraNexus locally instead, set `memoranexus_api_url` to `http://localhost:8888` and drop the `api_key`.

## Step 3: Wire memory into your runtime

```python
from pipecat.pipeline.pipeline import Pipeline
from memoranexus_pipecat import MemoraNexusMemoryService

memory = MemoraNexusMemoryService(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",
    recall_budget="mid",
    recall_max_tokens=4096,
)

pipeline = Pipeline([
    transport.input(),
    stt_service,
    user_aggregator,
    memory,
    llm_service,
    assistant_aggregator,
    tts_service,
    transport.output(),
])
```

## Step 4: Choose the right bank strategy

Use one bank per caller or account when the assistant should remember the same person across calls. Use a shared bank only when several users truly need the same memory context, such as a team queue. Voice systems feel wrong quickly when banks are too broad, so isolation matters here.

## Step 5: Verify that memory is working

1. Run a short conversation and state a preference or account detail that should matter later.
2. Start a second conversation with the same bank ID.
3. Ask a follow up question that depends on the earlier detail and confirm that the assistant recalls it.
4. If recall is missing, inspect where the memory processor sits in the pipeline and confirm it is before the LLM service.

If the second run can answer with details from the first run, your setup is working. If it cannot, turn on debug logging, check the configured bank ID, and confirm that the retain call actually completed.

## Common mistakes

- Placing the memory processor after the LLM, which prevents recalled context from influencing the response
- Using a transient call identifier instead of a stable user identifier for the bank
- Expecting low latency when recall is configured too aggressively for a real time voice use case

## FAQ

### Where should the memory processor go in the pipeline?

Place it between the user aggregator and the LLM so it can inject recalled context before generation.

### Does retain block the user turn?

No. Completed turns are retained asynchronously so the response path stays responsive.

### Should I use one bank per phone number?

Often yes, if the phone number maps cleanly to one user. Otherwise choose the stable account identifier you trust most.

## Next Steps

- Start with MemoraNexus Cloud (managed service not configured) if you want a hosted memory backend
- Read [the full MemoraNexus docs](/)
- Follow [the quickstart guide](/developer/api/quickstart)
- Review [MemoraNexus's recall API](/developer/api/recall)
- Review [MemoraNexus's retain API](/developer/api/retain)
- Compare a related workflow in team shared memory for AI coding agents (historical page unavailable)
