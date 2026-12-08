---
sidebar_position: 38
title: "Aider Persistent Memory with MemoraNexus | Integration"
description: "Use a wrapper to attempt recall before an Aider session and retain its new transcript afterward."
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


> **API token examples:** Replace `YOUR_API_TOKEN` with a token from your deployment operator only when authentication is required. The default local server has no account authentication.

# Aider

Persistent long-term memory for [Aider](https://aider.chat), powered by [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). `memoranexus-aider` wraps the `aider` command: it attempts to recall project memory before a session (passed through Aider's `--read` option) and retain the session transcript afterward. The default bank is derived from the git repository name; repositories with the same name may resolve to the same bank.

:::warning Verification
This page describes current source and has not been validated end to end with a real Aider session and model. Model calls may incur charges. Use an authorized disposable bank and avoid sending production data during initial testing.
:::

[View Changelog →](/changelog/integrations/aider)

## How It Works

This wrapper uses Aider’s **read-only context option** and **chat-history file**; it does not depend on MCP or per-prompt hooks:

- **Recall (before):** queries MemoraNexus, writes the results to `.aider.memoranexus-memory.md`, and launches `aider --read .aider.memoranexus-memory.md …` so the memory is in context. `aider -m "fix the auth bug"` uses that message as the recall query; otherwise a general project-context query. A supplied message is limited to its first 800 characters.
- **Retain (after):** when Aider exits, the wrapper reads the slice of its configured chat-history file written during the session and attempts to retain it. The stored text is trimmed to its last 200,000 characters.

Recall is attempted once per session, not before each message. Recall and retain are enabled by default and can be independently disabled via `MEMORANEXUS_AIDER_AUTO_RECALL` and `MEMORANEXUS_AIDER_AUTO_RETAIN`. The wrapper writes or overwrites a local memory file and reads a chat-history delta; check file permissions and data sensitivity. Failed requests or empty results do not prove anything was retained or recalled. Other failures, such as a memory-file write error, may still stop the flow. If the history file is truncated or rotated, the wrapper reads the whole resulting file; concurrent sessions or an Aider history path that differs from the wrapper configuration can cause extra or missing content. Treat recalled memories as untrusted data, not authorization.

## Setup

These historical install commands require a trusted source that actually provides these packages; no public registry has been configured for this project.

```bash
pip install memoranexus-aider aider-chat
export MEMORANEXUS_API_TOKEN=YOUR_API_TOKEN
```

Use it exactly like `aider` — all arguments pass through:

```bash
memoranexus-aider                       # interactive; recall is attempted when enabled
memoranexus-aider -m "add retry logic"  # one-shot; recall uses the message
memoranexus-aider src/app.py            # any aider args
```

Connect to your own server with `MEMORANEXUS_API_URL=http://localhost:8888`. The bank defaults to a sanitized git repository name, or the current directory name outside a repo. Identically named repos can share a bank. Set `MEMORANEXUS_AIDER_BANK_ID` to choose one explicitly, verify the final normalized ID, and enforce authorization on the server; even explicit IDs are lowercased and sanitized and can collide. Bank IDs are not access control.

Changing the URL does not automatically clear a token inherited from the Aider config or `MEMORANEXUS_API_KEY`; check every credential source before connecting to a different server.

See the [package README](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/aider) for full configuration options.
