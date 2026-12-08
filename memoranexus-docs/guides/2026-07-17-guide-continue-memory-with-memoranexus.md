---
title: "Guide: Add Continue Memory with MemoraNexus"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, continue, coding-agents, memory]
description: "Add Continue memory with MemoraNexus using the memoranexus-continue adapter, so you can recall project memory into chat with @memoranexus and optionally recall and retain automatically in agent mode."
image: /img/guides/guide-continue-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **API token examples:** `YOUR_API_TOKEN` is a placeholder for a token provided by your server operator only if authentication is required; the default local server has no account authentication.


> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


![Guide: Add Continue Memory with MemoraNexus](/img/guides/guide-continue-memory-with-memoranexus.svg)

If you want **Continue memory with MemoraNexus**, the cleanest setup is the `memoranexus-continue` adapter. It runs a small local server that implements Continue's HTTP context-provider contract on top of MemoraNexus recall. Type `@memoranexus` in Continue chat and relevant project memory is pulled in and injected into the model's context at query time.

This is a good fit for Continue because Continue has no hook that runs before a message is sent, but it does support two native extension points the package uses. The HTTP context provider gives precise, on-demand recall through `@memoranexus`. An optional MCP server plus a rules file gives automatic recall and retain in agent mode, subject to the agent following the rule.

This guide walks through installing the adapter, pointing it at your MemoraNexus backend, registering it in Continue's config, and a quick verification flow so you can confirm memory is actually being used. Keep the [docs home](/) and the [quickstart guide](/developer/api/quickstart) nearby while you work.

<!-- truncate -->

> **Quick answer**
>
> 1. `pip install memoranexus-continue`.
> 2. Set `MEMORANEXUS_API_KEY` (Cloud) or `MEMORANEXUS_API_URL` (self-hosted), plus `MEMORANEXUS_CONTINUE_BANK_ID`.
> 3. Run `memoranexus-continue` — it serves on `127.0.0.1:8123`.
> 4. Register it as an `http` context provider in Continue's `config.yaml`.
> 5. Type `@memoranexus` in chat and verify the recalled memory shows up in context.

## Prerequisites

Before you start, make sure you have:

- Continue installed (VS Code or JetBrains extension)
- Python 3.10+ for the adapter
- A reachable MemoraNexus server you operate

## Step 1: Install the adapter

Install the adapter with pip.

```bash
pip install memoranexus-continue
```

`memoranexus-continue` is a tiny local server. It receives Continue's context-provider requests, recalls from MemoraNexus, and returns context items shaped exactly the way Continue expects.

## Step 2: Point the adapter at MemoraNexus

Set the environment variables, then run the adapter.

For MemoraNexus Cloud:

```bash
export MEMORANEXUS_API_KEY=YOUR_API_TOKEN
export MEMORANEXUS_CONTINUE_BANK_ID=my-project

memoranexus-continue            # serves on 127.0.0.1:8123
```

For a self-hosted MemoraNexus server, point at it with `MEMORANEXUS_API_URL` and omit the key:

```bash
export MEMORANEXUS_API_URL=http://localhost:8888
export MEMORANEXUS_CONTINUE_BANK_ID=my-project

memoranexus-continue            # serves on 127.0.0.1:8123
```

The bank is set by `MEMORANEXUS_CONTINUE_BANK_ID`. Use one bank per project so context from one codebase doesn't leak into another.

## Step 3: Register it in Continue

Add the adapter as an `http` context provider in Continue's `config.yaml` (`~/.continue/config.yaml` or a workspace `.continue` block):

```yaml
context:
  - provider: http
    params:
      url: "http://127.0.0.1:8123/"
      title: memoranexus
      displayTitle: MemoraNexus
      description: Recall long-term memory from MemoraNexus
```

Now in Continue chat, type `@memoranexus` — optionally followed by what you want to recall — and the matching memories are added to the model's context.

## How the adapter uses memory

Continue has no pre-prompt hook, so the adapter works at the extension points Continue does expose:

- **Recall (HTTP context provider):** type `@memoranexus <query>` (or a bare `@memoranexus`) and the adapter receives Continue's request (`{query, fullInput, options, workspacePath}`), recalls from MemoraNexus, and returns context items shaped `{name, description, content}`. Recall happens at query time, on demand.
- **Recall and retain (optional, MCP + rules):** point Continue's agent mode at the MemoraNexus MCP server for `retain`/`recall`/`reflect` tools, with a rules file that tells the agent to recall at the start of every task and retain durable facts.

For lower-level behavior, read [MemoraNexus's recall API](/developer/api/recall) and [MemoraNexus's retain API](/developer/api/retain).

## Automatic recall in agent mode

The `@memoranexus` provider is precise, on-demand recall. For hands-off recall and retain, wire the MemoraNexus MCP server into Continue's agent mode and add a "recall first" rule. Example assets are in the [`examples/.continue/`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/continue/examples/.continue) directory:

- an MCP server block that registers the MemoraNexus tools
- a rules file that tells the agent to recall automatically

Automatic recall is subject to the agent following the rule, so it is less deterministic than the `@memoranexus` provider.

## Per-project memory banks

Memory is scoped per **bank**. The `MEMORANEXUS_CONTINUE_BANK_ID` you set is the default bank the adapter recalls against.

A single request can target a different bank by sending `options.bankId` in the provider config, so you can override the default per provider block. Using one bank per project keeps each codebase's memory isolated and lets other MemoraNexus editor integrations working on the same project share the same memory.

## Verify that memory is working

A good test sequence is:

1. run `memoranexus-continue` and register it in Continue
2. store a decision or convention in the project's bank
3. open Continue chat and type `@memoranexus` with a related query
4. confirm the recalled memory appears in the model's context

For example:

- store the current auth conventions for the project
- ask about the auth conventions with `@memoranexus auth conventions`

If the recalled context surfaces the earlier decision, the setup is working.

## Common mistakes

### Forgetting to set the bank

Recall runs against `MEMORANEXUS_CONTINUE_BANK_ID`. If it is unset, the adapter has no default bank to recall from — set one per project.

### Expecting passive recall on every message

Continue has no pre-prompt hook, so the `@memoranexus` provider only recalls when you invoke it. Type `@memoranexus` when you want memory in context, or use the MCP + rules setup in agent mode.

### Mismatched URL between adapter and config

The adapter serves on `127.0.0.1:8123` by default. If you change the host or port, update the `url` in Continue's `config.yaml` to match.

### Assuming memory is global

Memory is scoped per bank. That is usually what you want, but do not expect one project's bank to recall another project's context.

## FAQ

### Do I need MemoraNexus Cloud?

No. A self-hosted MemoraNexus server works too — set `MEMORANEXUS_API_URL` and omit the key.

### Does @memoranexus recall automatically?

No. The `@memoranexus` provider recalls on demand when you invoke it. For automatic recall, use the optional MCP server plus a rules file in agent mode.

### How is memory scoped?

Per bank, set by `MEMORANEXUS_CONTINUE_BANK_ID`. Use one bank per project, and override per request with `options.bankId` if needed.

### Can I change the adapter's host or port?

Yes. Set `MEMORANEXUS_CONTINUE_HOST` and `MEMORANEXUS_CONTINUE_PORT`, then update the `url` in Continue's config to match.

## Next Steps

- Start and secure a server you operate
- Read the [full MemoraNexus docs](/)
- Follow the [quickstart guide](/developer/api/quickstart)
- Review [MemoraNexus's recall API](/developer/api/recall)
- Review [MemoraNexus's retain API](/developer/api/retain)
- Read the [Continue integration docs](/sdks/integrations/continue)
