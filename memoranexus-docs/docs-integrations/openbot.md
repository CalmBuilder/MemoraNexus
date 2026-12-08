---
sidebar_position: 42
title: "OpenBot Shared Agent Memory with MemoraNexus | Integration"
description: "Give your OpenBot teammates persistent long-term memory that outlives a single thread and is shared across the whole team — connect MemoraNexus's MCP server to any OpenBot agent."
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


> **API token examples:** Replace `YOUR_API_TOKEN` with a token from your deployment operator only when authentication is required. The default local server has no account authentication.

# OpenBot

Give your [OpenBot](https://openbot.run) teammates a memory that lasts, powered by [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). OpenBot runs a team of persistent AI agents on your own computer — Claude, Codex, Grok, Gemini, OpenCode and more. Connect MemoraNexus as an MCP server and every agent can **recall** what it learned in earlier threads, **retain** new facts as it works, and **reflect** over everything it knows about you and your projects.

## Why this matters

OpenBot agents are persistent, but their context is not: each thread compacts as it fills, and what one agent learns is invisible to the next. OpenBot's built-in memory helps, but it's small (a few kilobytes per agent) and private to one agent. MemoraNexus adds a durable layer that sits beside it:

- **Recall** is semantic — it finds the relevant fact even when the words don't match.
- **Retain** keeps facts, experiences and decisions across threads and restarts.
- **Reflect** reasons over everything an agent knows to answer a question.
- **One shared bank** means the whole team draws on the same memory, instead of 17 agents each keeping their own stale copy.

## What it does

Connecting the MemoraNexus MCP server gives every OpenBot agent the MemoraNexus tools (`recall`, `retain`, `sync_retain`, `reflect`, mental-model and document tools). Point each agent — or your whole team — at a MemoraNexus **bank**, and:

- **Memory outlives the thread** — facts retained in one session are recalled in the next, after compaction, and after a restart.
- **Separate banks** — select a bank through the MCP URL. Bank selection alone does not enforce authorization; configure access controls on the server.
- **Same data everywhere** — the memory an OpenBot agent writes is the same bank your other MemoraNexus integrations and automations read, so they see one consistent view.

## MemoraNexus and OpenBot's built-in memory

OpenBot ships its own built-in memory (the `remember` / `search_memories` tools) — a small, per-agent store. When MemoraNexus is connected, an agent has **both** sets of memory tools available, and the two stores don't share. Left to its own judgement, an agent may still save some facts to OpenBot's built-in store instead of to MemoraNexus.

Two things follow:

- **The MCP connection is a capability, not a habit.** Connecting MemoraNexus makes its tools available to every agent on the server — but an agent only *uses* them when it decides to. To make agents consistently recall from and retain to MemoraNexus (rather than the built-in store), pair the connection with the **MemoraNexus Memory skill** (see [Make it automatic](/)).
- **MemoraNexus is the shared, durable layer.** Built-in memory is per-agent and small; a MemoraNexus bank is semantic, long-lived, and shared across every agent pointed at it.

## Installation

> **Deployment:** No MemoraNexus hosted service or signup is configured. Use a server you operate.

### Marketplace listing (historical)

The upstream listing and hosted sign-in described by older versions have not been verified for MemoraNexus. No managed cloud, marketplace listing, or sign-up is configured. Connect a server you operate as a custom MCP server instead.

### Add it manually as a custom MCP server

Use this when you want one connection scoped to exactly one bank, or when you are self-hosting. In OpenBot's **server settings**, add a URL MCP server:

- **URL**: `http://localhost:8888/mcp/<bank>/`
- **Header**: `Authorization: Bearer YOUR_API_TOKEN`

## Self-hosting

Prefer to run MemoraNexus on your own machine? Start a local server and point the MCP URL at it:

```bash
pip install memoranexus-all
export MEMORANEXUS_API_LLM_API_KEY=your-openai-key
memoranexus-api
```

Then use `http://localhost:8888/mcp/<bank>/` as the MCP URL. A local server with no auth needs no API key — leave that field blank.

## Choosing a bank

Choose a bank in the MCP URL. Restrict access separately through server-side authorization.

**Manual setup.** The bank is part of the MCP URL (`/mcp/<bank>/`), so each connection is scoped to exactly one bank — agents never have to pass a `bank_id`.

- **Team memory** — give every agent the same URL (e.g. `/mcp/team/`).
- **Per-agent memory** — give each agent its own URL (e.g. `/mcp/research-bot/`, `/mcp/ops-bot/`).

See the [MCP server reference](/developer/mcp-server) for the full tool list and bank-selection rules.

## Make it automatic (optional)

Connecting the app gives agents the memory _tools_; the **MemoraNexus Memory skill** gives them the _habit_ — recall before acting, retain durable facts, and use MemoraNexus's tools instead of OpenBot's built-in memory. [View `SKILL.md`](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-docs/static/skills/openbot/memoranexus-memory/SKILL.md), add it to OpenBot's skill library, and enable it for the agents that use MemoraNexus.

**Enabling it across agents.** A skill is enabled **per agent** — there's no "all agents" switch, and new agents don't inherit it automatically:

- Enable it on each agent that should use MemoraNexus (from the agent's **Skills** panel, or ask an agent to run `install_local_skill`).
- The MCP server connection, by contrast, is added once in the Local server's settings and is available to **every** agent — so the tools reach everyone; only the skill (the habit) is per-agent.
- For **Claude** agents specifically, a skill placed in `~/.agents/skills/<slug>/` is loaded by every Claude agent automatically. Other providers (OpenCode, Codex, Gemini, …) need the per-agent install.

> The cleanest long-term answer to "every agent should use MemoraNexus automatically" is MemoraNexus _replacing_ OpenBot's built-in memory rather than sitting beside it — tracked upstream in [nightly-labs/openbot#3682](https://github.com/nightly-labs/openbot/issues/3682).

## Try it

Ask an agent to remember something, then start a fresh thread and ask it back:

> **Remember that we decided to standardize on Postgres for all new services.**

> _(new thread)_ **What database did we standardize on, and why?**

With the **MemoraNexus Memory skill** enabled, the agent saves with MemoraNexus's `sync_retain` and the second thread recalls the decision from MemoraNexus — even though its own context was empty.

> **Tip:** if the first thread reports it saved to its own "essential memories" and the second thread can't recall it, the agent used OpenBot's built-in memory instead of MemoraNexus. Enable the memory skill (below) so it uses MemoraNexus's `retain`/`recall`.
