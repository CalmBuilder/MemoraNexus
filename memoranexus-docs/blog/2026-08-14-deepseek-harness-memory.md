---
title: "Historical DeepSeek Harness and Codebase Memory Example"
authors: [benfrank241]
slug: "2026/08/14/deepseek-harness-persistent-memory"
date: 2026-08-14T15:00
tags: [memoranexus, deepseek, deepseek-harness, coding-agents, agent-memory, persistent-memory]
description: "An upstream historical example of retaining coding conventions. The DeepSeek Harness integration and renamed packages are not verified or published here."
image: /img/blog/deepseek-harness-memory-cover-brand.png
hide_table_of_contents: true
---

> **Historical upstream material:** This article was adapted from the upstream project. Its performance figures, adoption claims, integrations and hosted features describe their original context and are not verified claims about this MemoraNexus deployment.

> **Historical service notice:** This article describes an upstream hosted offering. MemoraNexus has no configured managed cloud, hosted signup or hosted inference service. Use a server you operate; historical hosted-service and pricing instructions below are not current.


![DeepSeek Harness with MemoraNexus: a coding agent that retains your project's rules and recalls them in future sessions](/img/blog/deepseek-harness-memory-cover-brand.svg)

Yesterday DeepSeek open-sourced [Harness](https://github.com/deepseek-ai/dsh) (`dsh`), a coding agent built on the [Cordis](https://github.com/deepseek-ai/dsh) plugin framework whose guiding principle is "everything is a plugin." It is MIT licensed, written in TypeScript, and positioned squarely as an open alternative to Claude Code. It passed 27,000 stars within hours of launch.

It is also, like every coding agent, completely amnesiac between sessions. Close the terminal, come back tomorrow, and it has forgotten that this example repo uses `pnpm` not `npm`, that PR titles must follow Conventional Commits, and the tie-break rule you talked through last week. Because Harness is plugin-first, the upstream example used a plugin. The original cover and prose misspelled `pnpm` as `pgm`; the historical session screenshots show `pnpm`.

<!-- truncate -->

## TL;DR

- **DeepSeek Harness now has long-term memory**, via the [MemoraNexus Coding Agents integration](/sdks/integrations/coding-agents).
- The upstream example used a native Cordis plugin. The renamed integration package has not been published or validated for this project.
- It is **fully automatic**: a repo's git history and conversations flow into a memory bank in the background, and Harness recalls the relevant context when it starts a task.
- It also builds and reads **Knowledge Pages**: a self-healing wiki of your architecture, conventions, and decisions that future sessions start from.
- No hosted MemoraNexus signup is configured. Use a server you operate and configure its endpoint and any required credentials.

## Why a coding agent needs memory most

An agent that works in discrete sessions is great for focus and terrible for continuity. Every session re-learns your stack from scratch, rediscovers the same gotchas, and re-asks what you already answered. Most of a real fix is derivable from the code, but the last mile often hinges on a project-specific decision that is not in the code at all: a rounding rule, a retry allowlist, a naming convention. Those decisions live in git history and past conversations. Memory is what puts them back in front of the agent at the moment it starts working.

## Setup: one command

Harness treats everything as a plugin. The original install command referred to an upstream package; no renamed package has been published for this project. Review the integration source and its dependencies before attempting a local installation.

That registers a Cordis plugin row that every `dsh` profile composes, using native tools rather than MCP. Point memory at a server you operate or a local daemon. Harness writes session logs as Zstandard-framed JSONL, which requires Node 22.15 or later.

There is no capture command to remember. From the next session on, memory is automatic.

## Teach it once

In a normal working session, tell Harness the rules of the repo. Here it records two project conventions, and MemoraNexus retains them as durable memory:

![Historical diagram of two project rules retained in a coding-agent example; integration not verified here](/img/blog/deepseek-harness-retain-brand.svg)

Those retentions land in a MemoraNexus bank scoped to the repo. You can watch them arrive in the Control Plane, tagged by the harness that produced them:

![Historical diagram of a conversation and conventions document with source and harness tags](/img/blog/deepseek-harness-memory-brand.svg)

Nothing here required a manual export. Harness worked, and the integration captured what mattered in the background.

## It remembers in the next session

Start a fresh session later and ask about the project's conventions. Instead of guessing, Harness recalls the rules it was taught, from memory:

![Historical diagram of a new session recalling package-management and PR-title conventions](/img/blog/deepseek-harness-recall-brand.svg)

The package-management rule and the Conventional Commits requirement come back verbatim, because they are stored as reconciled memory rather than left to a context window that resets every session. The learnings from session one become the starting context for session fifty.

## Beyond recall: a self-healing wiki

The integration does more than retain and recall individual facts. On a cold repo it runs a read-only survey and seeds **Knowledge Pages** for architecture, conventions, and in-flight initiatives, then keeps them current as you work. Harness reads those pages before it starts, and records new work as tracked pages, so the documentation writes and repairs itself. You can read more in [Knowledge Pages for coding agents](/blog/2026/08/13/knowledge-pages-coding-agents).

## The nice thing about a shared bank

Because memory lives in a MemoraNexus bank and not inside Harness, it is portable. The same bank that Harness fills is recalled by Claude Code, Codex, Cursor, and the other [ten coding agents](/sdks/integrations/coding-agents) the integration supports. Teach one, and the rest of your fleet knows it too.

The upstream article described a plugin-first coding agent and its memory integration. Read the [integration guide](/sdks/integrations/coding-agents) and verify compatibility before attempting to use it in this project.

---

**Learn more:**
- [Coding Agents integration](/sdks/integrations/coding-agents) — historical integration overview
- [Knowledge Pages for coding agents](/blog/2026/08/13/knowledge-pages-coding-agents) — the self-healing wiki your agent builds and reads
- [MemoraNexus on GitHub](https://github.com/CalmBuilder/MemoraNexus) — the open-source memory engine underneath
