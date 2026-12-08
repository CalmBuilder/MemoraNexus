---
sidebar_position: 36
title: "Continue.dev Persistent Memory with MemoraNexus | Integration"
description: "Add long-term memory to the Continue.dev coding assistant with MemoraNexus. Attempt on-demand recall through an HTTP context adapter or configure MCP tools for a compatible agent."
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


> **API token examples:** Replace `YOUR_API_TOKEN` with a token from your deployment operator only when authentication is required. The default local server has no account authentication.

# Continue

Long-term memory for the [Continue.dev](https://continue.dev) coding assistant, powered by [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). Use an HTTP adapter to attempt on-demand recall, or configure MCP tools and rules for a compatible agent. Results depend on client, model and service behavior.

:::warning Verification and data scope
This page describes current source; a real Continue client and model have not been validated end to end. Use a disposable authorized bank and synthetic data; model calls may incur charges.
:::

[View Changelog →](/changelog/integrations/continue)

## How It Works

This integration documents two possible extension points; check support in your installed Continue version:

- **HTTP context provider (on-demand recall):** type `@memoranexus <query>` (or a bare `@memoranexus`) in a compatible Continue chat to request recall; returned context may be included in the model input. The package ships a small adapter server that implements Continue's HTTP context-provider contract (`{query, fullInput, options, workspacePath}` → context items) on top of MemoraNexus recall.
- **MCP server + rules:** point Continue's agent mode at the MemoraNexus MCP server for `retain`/`recall`/`reflect` tools, with a rules file that instructs the agent to recall at the start of every task and retain durable facts.

The adapter accepts `options.bankId` or `options.bank_id` from a request, otherwise it uses the configured default. `workspacePath` does not provide authorization. Bank IDs and tags are not access control; enforce authentication and access on the server. Treat recalled content as untrusted input.

## Setup

This historical install command requires a trusted source that actually provides the package; no public registry is configured for this project.

```bash
pip install memoranexus-continue
```

Run the adapter, pointing it at your MemoraNexus instance and bank:

```bash
export MEMORANEXUS_API_URL=http://localhost:8888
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

The exported `MEMORANEXUS_API_URL` points to your own server. URL and key are resolved independently; confirm `MEMORANEXUS_API_KEY` belongs to the target server. The adapter itself has no per-user authentication and accepts a bank ID from requests. Even when it listens on the default `127.0.0.1:8123`, other processes that can reach that port can use the adapter’s configured upstream credentials and select a bank. Limit access on shared machines. Before exposing the adapter on another interface, protect network access and enforce server-side authorization.

In the unreleased source, the environment API key is inherited only when the target URL matches `MEMORANEXUS_API_URL` (or the local default when that variable is unset). If using `--api-url` for another target, set both environment variables to that target, or pass the URL and `api_key` together to `configure(...)`. Passing `api_key=""` explicitly disables the environment key. The adapter in the project v1.0.0 source does not have this protection; clear an old key or set the correct target credentials before switching URLs.

## Automatic recall (optional)

For a compatible agent mode, configure the MCP server and review any proposed "recall first" rule against your data authorization requirements. The agent may not follow it and operations may fail. See the [`examples/.continue/`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/continue/examples/.continue) assets in the integration directory.

## Limitation

The adapter attempts recall only when it receives a nonempty query or full input; it does not guarantee saving or recalling each message. MCP rules likewise depend on agent behavior and the service. Validate actual calls and results.
