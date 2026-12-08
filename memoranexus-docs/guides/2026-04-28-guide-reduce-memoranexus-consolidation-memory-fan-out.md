---
title: "Reduce MemoraNexus Consolidation Memory Fan-Out Safely"
authors: [benfrank241]
date: 2026-04-28T14:00:00Z
tags: [consolidation, memory, operations, guide]
description: "Measure consolidation recall budgets, source fact limits, and FlashRank memory settings against your workload."
image: /img/guides/guide-reduce-memoranexus-consolidation-memory-fan-out-brand.svg
hide_table_of_contents: true
---

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Use a server and credentials you operate.

![Reduce MemoraNexus Consolidation Memory Fan-Out Safely](/img/guides/guide-reduce-memoranexus-consolidation-memory-fan-out-brand.svg)

Consolidation can recall existing observations and source facts before deciding how to update them. Larger banks or more candidates can increase memory and model-context costs. The following describes current source defaults; measure the effect with your own data and configuration. See the [configuration guide](/developer/configuration), [observations guide](/developer/observations), [installation guide](/developer/installation), and [docs home](/).

<!-- truncate -->

## The quick answer

- The current default consolidation recall budget is `low`.
- The current default is 256 source-fact tokens per observation. When that limit is non-negative, the separate 4096-token total budget is unused. A negative per-observation limit uses the total budget for each internal Recall; `-1` is the documented setting.
- FlashRank's ONNX Runtime CPU memory arena defaults to off. Current consolidation internal Recall explicitly uses `interleave`, not the FlashRank cross-encoder; the setting applies to other paths that actually use FlashRank and does not guarantee that RSS falls.

## Why consolidation used to fan out

A consolidation round can involve several memories, internal recall, source facts, and reranking. Larger inputs at each step can increase work downstream. Limiting candidates and context controls some costs but does not determine the whole process footprint.

## Use the new bounded defaults first

These values are current source defaults. To set them explicitly, first check your deployment and existing settings:

```bash
export MEMORANEXUS_API_CONSOLIDATION_RECALL_BUDGET=low
export MEMORANEXUS_API_CONSOLIDATION_SOURCE_FACTS_MAX_TOKENS=4096
export MEMORANEXUS_API_CONSOLIDATION_SOURCE_FACTS_MAX_TOKENS_PER_OBSERVATION=256
export MEMORANEXUS_API_RERANKER_FLASHRANK_CPU_MEM_ARENA=false
```

With the default 256 per-observation limit, the 4096 total budget is unused. A negative per-observation value uses the total budget for one internal Recall (`-1` is the documented setting); multiple recalls can be combined, so it does not cap an entire batch or model context at 4096 tokens. Consolidation internal Recall uses `interleave`, not FlashRank; the FlashRank setting above applies only to other paths that actually use it.

Variables must reach the actual API or worker process. Record previous values, restart the appropriate process following your deployment procedure, and confirm the effective configuration. Do not assume this snippet describes a running instance.

## Tune up only when you have a reason

- If consolidation misses important facts, evaluate a larger internal recall budget or whichever per-observation or total source-fact budget is active and compare quality, latency, and cost.
- To adjust concurrency or batching, consult the options and defaults for your version in the [configuration guide](/developer/configuration), including `MEMORANEXUS_API_CONSOLIDATION_MAX_MEMORIES_PER_ROUND` and `MEMORANEXUS_API_CONSOLIDATION_LLM_BATCH_SIZE`.
- Change one setting at a time, retest with comparable data, and keep before-and-after results.

## Check the rest of the deployment shape too

Resident memory (RSS) also depends on the embedding model, reranker, worker count, database, and concurrent requests. Check whether components share a host or are separated, and compare local with remote inference. The [installation guide](/developer/installation) and [services guide](/developer/services) can help diagnose the broader deployment.

## A simple operating playbook

1. Record effective settings, memory, latency, and provider charges.
2. Choose a representative test bank and observe peak RSS and output quality during consolidation.
3. Change one setting and repeat the same scenario.
4. Compare results and quality before deciding whether to keep the change.

## FAQ

### Does low recall budget hurt normal user recall quality?

This setting directly controls consolidation's internal recall, not the budget of a user's direct Recall call. Changed consolidation results can nevertheless change which observations are available later, so verify real business outcomes.

### Why cap source facts at 4096 tokens?

4096 is the configured total budget default, but the default per-observation budget is 256, so the total budget is not active by default. A negative per-observation value (`-1` is the documented setting) makes it limit source facts selected by one internal Recall; merged recalls can exceed it. Validate effective settings against model context, data size, and quality requirements.

### Should I turn the FlashRank CPU memory arena back on?

Consider this only for a path that actually uses that reranker. Current consolidation internal Recall uses `interleave`, not the FlashRank cross-encoder. For other paths, measure memory, throughput, and latency on the target system.

## Next Steps

- No managed cloud is configured for this project.
- [the configuration guide](/developer/configuration)
- [the observations guide](/developer/observations)
- [the installation guide](/developer/installation)
- [the docs home](/)
