---
title: "Guide: Add Codex CLI Persistent Memory with MemoraNexus"
authors: [benfrank241]
date: 2026-05-04T15:00:00Z
tags: [how-to, codex, coding-agents, memory]
description: "Add Codex CLI persistent memory with MemoraNexus using hook based recall, automatic retain, and project scoped bank IDs that survive across sessions."
image: /img/guides/guide-codex-memory-with-memoranexus-brand.svg
hide_table_of_contents: true
---

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


![Guide: Add Codex CLI Persistent Memory with MemoraNexus](/img/guides/guide-codex-memory-with-memoranexus-brand.svg)

If you want **Codex CLI persistent memory with MemoraNexus**, the fastest path is to install the MemoraNexus hook bundle, point Codex at MemoraNexus Cloud or a local daemon, and let the session hooks handle recall and retain automatically. That gives Codex continuity across coding sessions without making you re explain the same repo habits and project context every time.

This pattern works especially well for project based development. Codex already exposes session hooks, so MemoraNexus can recall relevant context before each prompt and retain the finished turn after each response.

If you want the underlying reference open while you work, keep [the docs home](/), [the quickstart guide](/developer/api/quickstart), [MemoraNexus's recall API](/developer/api/recall), and [MemoraNexus's retain API](/developer/api/retain) nearby.

<!-- truncate -->

> **Quick answer**
>
> 1. Install the Codex CLI integration or plugin.
> 2. Point it at MemoraNexus Cloud or a local MemoraNexus API.
> 3. Wire memory into your Codex CLI runtime with a stable bank ID.
> 4. Store one preference or project fact, then start a fresh run.
> 5. Confirm that recall brings the earlier context back automatically.

## Why this setup works

Codex CLI exposes exactly the lifecycle points a memory system needs. `SessionStart` can warm the server, `UserPromptSubmit` can inject recalled context, and `Stop` can retain the conversation. That means you get automatic memory without adding manual retain calls to every workflow.

## Prerequisites

- OpenAI Codex CLI version 0.116.0 or later
- Python 3.9 or later for the hook scripts
- A reachable MemoraNexus backend and one decision about whether memory should be shared or project scoped

## Step 1: Install the integration

The historical hosted installer is retired and has no configured distribution. The current integration source is available in `memoranexus-integrations/coding-agents/`; package publication and installation have not yet been verified for this fork.

## Step 2: Connect Codex CLI to MemoraNexus

> **Deployment:** No MemoraNexus hosted service or signup is configured. Use a server you operate.

```json
{
  "memoranexusApiUrl": "http://localhost:8888",
  "memoranexusApiToken": "your-api-key",
  "bankId": "my-codex-memory"
}
```

Save that as `~/.memoranexus/codex.json`. If you'd rather self-host with the local daemon (`memoranexus-embed`), leave `memoranexusApiUrl` empty and export a provider key before starting Codex:

```bash
export OPENAI_API_KEY=sk-your-key
codex
```

## Step 3: Wire memory into your runtime

```json
{
  "dynamicBankId": true,
  "dynamicBankGranularity": ["agent", "project"],
  "autoRecall": true,
  "autoRetain": true,
  "retainEveryNTurns": 10,
  "recallBudget": "mid"
}
```

That configuration keeps memory separate per project. If you want one shared bank for everything, set `dynamicBankId` to `false` and keep a single `bankId`.

## Step 4: Choose the right bank strategy

For Codex, project scoped banks are usually the right default. They stop unrelated repositories from leaking into each other while still giving you continuity for the same codebase. A shared bank only makes sense when the same conventions should follow you everywhere, such as global shell preferences or personal coding habits.

## Step 5: Verify that memory is working

1. Use Codex in one repo and store a fact such as the preferred lint command or release process.
2. End the session and start a new Codex session in the same repo.
3. Ask Codex to recall the repo preference you stored earlier.
4. If recall misses, confirm that hooks are enabled and that both runs used the same derived bank ID.

If the second run can answer with details from the first run, your setup is working. If it cannot, turn on debug logging, check the configured bank ID, and confirm that the retain call actually completed.

## Common mistakes

- Installing the hook bundle on an older Codex version that does not support hooks
- Forgetting to turn on `codex_hooks = true` in `~/.codex/config.toml`
- Keeping `dynamicBankId` off when you expected memory isolation per project

## FAQ

### Does this work with MemoraNexus Cloud?

Yes. Set `memoranexusApiUrl` to `http://localhost:8888` and provide your token in `~/.memoranexus/codex.json`.

### Can I use a local server instead?

Yes. Leave `memoranexusApiUrl` empty and let the hooks connect to a local MemoraNexus daemon.

### How do I debug missing memories?

Turn on `debug`, check stderr output, and confirm that the same bank ID is used when Codex retains and recalls.

## Next Steps

- Start with MemoraNexus Cloud (managed service not configured) if you want a hosted memory backend
- Read [the full MemoraNexus docs](/)
- Follow [the quickstart guide](/developer/api/quickstart)
- Review [MemoraNexus's recall API](/developer/api/recall)
- Review [MemoraNexus's retain API](/developer/api/retain)
- Compare a related workflow in [Adding Memory to Codex with MemoraNexus](/blog/2026/04/08/adding-memory-to-codex-with-memoranexus)
