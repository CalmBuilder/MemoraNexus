---
sidebar_position: 36
title: "Continue.dev Persistent Memory with MemoraNexus | Integration"
description: "Add long-term memory to the Continue.dev coding assistant with MemoraNexus. Recall project memory into chat with @memoranexus, plus optional automatic recall/retain via the MemoraNexus MCP server."
---

> **Package availability:** MemoraNexus-branded packages are not currently published. Package-manager installation commands on this page are historical examples and should not be run until a trusted release is configured. Use the source in this repository; on supported Linux systems, start the server from the repository root with `./app.sh start`. Individual integrations require separate validation.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


> **API token examples:** Replace `YOUR_API_TOKEN` with a token from your deployment operator only when authentication is required. The default local server has no account authentication.

# Continue

Long-term memory for the [Continue.dev](https://continue.dev) coding assistant, powered by [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). Recall relevant project memory directly into chat, and optionally let the agent recall and retain automatically in agent mode.

[View Changelog →](/changelog/integrations/continue)

## How It Works

Continue has no hook that runs before a message is sent, but it supports two native extension points that `memoranexus-continue` uses:

- **HTTP context provider (precise recall):** type `@memoranexus <query>` (or a bare `@memoranexus`) in Continue chat and relevant memory is recalled and injected into the model's context **at query time**. The package ships a small adapter server that implements Continue's HTTP context-provider contract (`{query, fullInput, options, workspacePath}` → context items) on top of MemoraNexus recall.
- **MCP server + rules (automatic):** point Continue's agent mode at the MemoraNexus MCP server for `retain`/`recall`/`reflect` tools, with a rules file that instructs the agent to recall at the start of every task and retain durable facts.

Memory is scoped per **bank** — use one bank per project so context from one codebase doesn't leak into another.

## Setup

```bash
pip install memoranexus-continue
```

Run the adapter, pointing it at your MemoraNexus instance and bank:

```bash
export MEMORANEXUS_API_KEY=YOUR_API_TOKEN
export MEMORANEXUS_CONTINUE_BANK_ID=my-project
memoranexus-continue            # serves on 127.0.0.1:8123
```

Then register it in Continue's `config.yaml`:

```yaml
context:
  - provider: http
    params:
      url: "http://127.0.0.1:8123/"
      title: memoranexus
      displayTitle: MemoraNexus
      description: Recall long-term memory from MemoraNexus
```

Connect to your own server with `MEMORANEXUS_API_URL=http://localhost:8888`.

## Automatic recall (optional)

For hands-off recall and retain in agent mode, wire the MemoraNexus MCP server into Continue and add a "recall first" rule. See the [`examples/.continue/`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/continue/examples/.continue) assets in the integration directory.

## Limitation

Continue has no pre-prompt hook, so memory cannot be injected fully passively on every message. The `@memoranexus` provider gives precise, query-time recall on demand; the MCP + rules setup gives automatic recall in agent mode, subject to the agent following the rule.
