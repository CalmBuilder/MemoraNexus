---
sidebar_position: 41
title: "Omnigent Persistent Memory with MemoraNexus | Integration"
description: "Give every harness you run in Omnigent persistent memory. One MemoraNexus setup powers memoranexus_recall, memoranexus_retain, and memoranexus_reflect across Claude Code, Codex, Cursor, Hermes, Pi, and any custom agent."
---

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


> **API token examples:** Replace `YOUR_API_TOKEN` with a token from your deployment operator only when authentication is required. The default local server has no account authentication.

# Omnigent

Persistent long-term memory for every harness in [Omnigent](https://github.com/omnigent-ai/omnigent) — the meta-harness that wraps and coordinates multiple AI agents (Claude Code, Codex, Cursor, OpenCode, Hermes, Pi, and more).

Omnigent ships three built-in memory tools — `memoranexus_recall`, `memoranexus_retain`, and `memoranexus_reflect` — that Omnigent intercepts and executes locally using `memoranexus-sdk`. Because the tools live in the Omnigent runner rather than in each harness, every wrapped agent gets memory regardless of whether it has native MemoraNexus support.

## Installation

```bash
pip install "omnigent[memory]"
export MEMORANEXUS_API_KEY=YOUR_API_TOKEN
```

Set `MEMORANEXUS_API_URL` to a server you operate and obtain credentials from its operator if authentication is enabled.

## Setup

Add the three tools to your agent's YAML spec under `tools.builtins`:

```yaml
name: my-agent

tools:
  builtins:
    - name: memoranexus_recall
      api_key: ${MEMORANEXUS_API_KEY}
      bank_id: my-agent-memory      # optional; defaults to agent_id
      budget: mid                   # low / mid / high
      max_tokens: 4096

    - name: memoranexus_retain
      api_key: ${MEMORANEXUS_API_KEY}
      bank_id: my-agent-memory

    - name: memoranexus_reflect
      api_key: ${MEMORANEXUS_API_KEY}
      bank_id: my-agent-memory
```

Restart your agent — the three tools will appear in its tool list.

## How It Works

Omnigent intercepts `memoranexus_*` calls at the runner level before they reach the wrapped harness, executes them locally via `memoranexus-sdk`, and returns the result. This means:

- **Wrapped harnesses** (Claude Code, Codex, Cursor, Pi…) never need to handle the call; the runner does it.
- **Native harnesses** (when running agents in native mode) have the tools relayed to them as well.
- **One setup for all of them.** Many of these harnesses have their own native MemoraNexus integration, but through Omnigent you configure memory once and it applies to every harness you orchestrate, including custom ones with no native option.

The agent calls the tools **explicitly**; there are no automatic lifecycle hooks. Include instructions in your agent's system prompt:

```
- At the start of each task, call memoranexus_recall with the user's request
  to load relevant decisions, preferences, and project context.
- When the user gives you a durable fact (a convention, a decision, a
  preference), call memoranexus_retain to store it.
- Call memoranexus_reflect to synthesize what you know about a topic across sessions.
```

## Bank Scoping

Omnigent resolves the memory bank in this order:

1. The explicit `bank_id` in your YAML config — most predictable, recommended.
2. The agent's `agent_id` — one bank per agent, shared across conversations.
3. The `conversation_id` — one bank per conversation; lost when the conversation ends.

To share memory between two agents, point them at the same `bank_id`.

## Configuration Reference

| Field | Description | Default |
|---|---|---|
| `api_key` | MemoraNexus API key | _(required for Cloud)_ |
| `api_url` | MemoraNexus API base URL | `http://localhost:8888` |
| `bank_id` | Memory bank name | `agent_id` or `conversation_id` |
| `budget` | Recall token budget (`low` / `mid` / `high`) | `mid` |
| `max_tokens` | Maximum tokens returned by recall | `4096` |
| `tags` | CSV tags applied to retained memories | _(none)_ |
| `recall_tags` | CSV tags to filter recalled memories | _(none)_ |
| `recall_tags_match` | Tag match mode (`any` / `all` / `any_strict` / `all_strict`) | `any` |

## Self-Hosted

Point at your own server with `api_url`; no token needed for an open server:

```yaml
- name: memoranexus_recall
  api_url: http://localhost:8888
  bank_id: local-memory
```

## Working Example

Omnigent ships a complete example at [`examples/remy/config.yaml`](https://github.com/omnigent-ai/omnigent/blob/main/examples/remy/config.yaml) — a conversational assistant with all three tools wired up and instructions on when to call each one:

```bash
MEMORANEXUS_API_KEY=YOUR_API_TOKEN omnigent run examples/remy
```

After a few conversations, ask it something it learned in a previous session.

## Which Harnesses Benefit

| Harness | Native MemoraNexus integration | Via Omnigent |
|---|---|---|
| Claude Code | Yes (official) | Yes |
| Cursor | Yes (official) | Yes |
| Codex | Yes (official) | Yes |
| OpenCode | Yes (official) | Yes |
| Pi | Yes (community, via epimetheus) | Yes |
| Custom harness | Usually none | Yes |

Most of these harnesses already have a native MemoraNexus integration, ideal when you run that tool standalone. Omnigent's value is one central memory setup that spans every harness you orchestrate at once, plus coverage for custom harnesses with no native option.

## Further Reading

- [One memory for every AI tool](/blog/2026/04/07/one-memory-for-every-ai-tool): point multiple harnesses at the same bank.
- [Inside retain()](/blog/2026/07/13/inside-retain-agent-memory): what happens when the agent calls `memoranexus_retain`.
- [Omnigent on GitHub](https://github.com/omnigent-ai/omnigent): the meta-harness source and examples.
