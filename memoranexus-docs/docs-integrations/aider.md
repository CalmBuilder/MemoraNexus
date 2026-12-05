---
sidebar_position: 38
title: "Aider Persistent Memory with MemoraNexus | Integration"
description: "Give Aider persistent long-term memory with MemoraNexus. memoranexus-aider wraps the aider CLI — recalls relevant project memory before each session and retains the transcript after."
---

> **Package availability:** MemoraNexus-branded packages are not currently published. Package-manager installation commands on this page are historical examples and should not be run until a trusted release is configured. Use the source in this repository; on supported Linux systems, start the server from the repository root with `./app.sh start`. Individual integrations require separate validation.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


> **API token examples:** Replace `YOUR_API_TOKEN` with a token from your deployment operator only when authentication is required. The default local server has no account authentication.

# Aider

Persistent long-term memory for [Aider](https://aider.chat), powered by [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). `memoranexus-aider` is a drop-in wrapper for the `aider` command: it **recalls relevant project memory before each session** (injected into Aider's context via a read-only file) and **retains the session transcript after** — so each Aider session starts with what you've learned and saves what it learns. Memory is scoped **per git repo**.

[View Changelog →](/changelog/integrations/aider)

## How It Works

Aider has no MCP client or per-prompt hook, but it loads **read-only context files** and writes a **chat-history file**. The wrapper uses both:

- **Recall (before):** queries MemoraNexus, writes the results to `.aider.memoranexus-memory.md`, and launches `aider --read .aider.memoranexus-memory.md …` so the memory is in context. `aider -m "fix the auth bug"` uses that message as the recall query; otherwise a general project-context query.
- **Retain (after):** when Aider exits, the wrapper reads the slice of the chat-history file written during the session and retains it to the repo's bank.

Recall is once per session (Aider can't be hooked mid-conversation), which fits its session-oriented workflow.

## Setup

```bash
pip install memoranexus-aider aider-chat
export MEMORANEXUS_API_TOKEN=YOUR_API_TOKEN
```

Use it exactly like `aider` — all arguments pass through:

```bash
memoranexus-aider                       # interactive, project memory loaded
memoranexus-aider -m "add retry logic"  # one-shot; recall uses the message
memoranexus-aider src/app.py            # any aider args
```

Connect to your own server with `MEMORANEXUS_API_URL=http://localhost:8888`. The bank defaults to the git repo name, so a project's memory is shared with the other MemoraNexus editor integrations on the same repo.

See the [package README](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/aider) for full configuration options.
