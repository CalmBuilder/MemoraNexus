---
title: "Give GitHub Copilot CLI a Memory of Your Codebase"
authors: [benfrank241]
slug: "2026/07/30/github-copilot-persistent-memory"
date: 2026-07-30T12:00
tags: [memoranexus, github-copilot, copilot-cli, agent-memory, persistent-memory, coding-agent, tutorial]
description: "A historical upstream example of recalling project context at Copilot CLI session start and retaining session content; current compatibility is not verified."
image: /img/blog/github-copilot-persistent-memory-brand.png
hide_table_of_contents: true
---

> **Package availability:** MemoraNexus-branded packages are not currently published. Package-manager installation commands on this page are historical examples and should not be run until a trusted release is configured. Use the source in this repository; on supported Linux systems, start the server from the repository root with `./app.sh start`. Individual integrations require separate validation.

> **Historical upstream material:** This article was adapted from the upstream project. Its performance figures, adoption claims, integrations and hosted features describe their original context and are not verified claims about this MemoraNexus deployment.

> **Historical service notice:** This article describes an upstream hosted offering. MemoraNexus has no configured managed cloud, hosted signup or hosted inference service. Use a server you operate; historical hosted-service and pricing instructions below are not current.


![Historical Copilot lifecycle illustration using a fictional Stripe refund and integer-cents example](/img/blog/github-copilot-persistent-memory-brand.svg)

[GitHub Copilot CLI](https://docs.github.com/en/copilot/concepts/agents/copilot-cli/about-copilot-cli) brings the Copilot agent into your terminal: it plans, edits files, runs commands, and works a task end to end. It is genuinely good at the task in front of it. It is also completely amnesiac between sessions. Close the terminal, come back tomorrow, and it has forgotten that this repo uses `pnpm` not `npm`, the architecture decision you talked through last week, and the approach you already ruled out.

The upstream article described a hook-based integration that recalled project context when a Copilot CLI session started and retained session content when it ended. Installation and compatibility have not been verified for this MemoraNexus deployment.

<!-- truncate -->

## TL;DR

- Two steps: `pip install memoranexus-copilot-cli` then `memoranexus-copilot-cli install`.
- It uses Copilot CLI's **hooks**: recall runs on `sessionStart`, retain runs on `agentStop` and `sessionEnd`. It is automatic.
- **Subagents get memory too**: every spawned subagent is seeded with baseline project context on `subagentStart`.
- No hosted MemoraNexus signup is configured. Use a server you operate and configure its endpoint and any required credentials.
- Honest limitation: recall fires once per session start, not before every prompt (a Copilot CLI hook constraint, explained below).

## Why a terminal agent needs memory most

A chat assistant at least keeps one conversation going. Copilot CLI works in discrete sessions: you start one, it runs a task, and when it exits the slate wipes. That is great for focus and terrible for continuity. Every session re-learns your stack from scratch, rediscovers the same gotchas, and re-asks what you already answered.

Persistent memory is what turns a series of isolated sessions into an agent that actually knows your project. The learnings from session one become the starting context for session fifty, so the agent gets more useful the longer you work in a repo instead of resetting every morning.

## Setup

No hosted MemoraNexus signup is configured. Use a server you operate and configure its endpoint and any required credentials.

Then install the integration and run the one-time installer:

```bash
pip install memoranexus-copilot-cli

# MemoraNexus Cloud
memoranexus-copilot-cli install --api-url http://localhost:8888 --api-token your-api-key

# or a local server, omit the flags
memoranexus-copilot-cli install
```

The installer copies the hook scripts under `~/.copilot`, registers a standalone `~/.copilot/hooks/memoranexus-copilot-cli.json` so it never collides with other tools' hooks, and seeds a config file at `~/.memoranexus/copilot-cli.json`. Restart Copilot CLI to load the hooks, and memory is live.

## How it works: four hooks, zero manual steps

Copilot CLI can run scripts at lifecycle events, and the integration wires memory into four of them. That is what makes it feel automatic instead of like a tool you have to remember to call.

| Hook | What MemoraNexus does |
|------|---------------------|
| `sessionStart` | Recalls memories relevant to your opening prompt and injects them as context |
| `subagentStart` | Recalls baseline project context for each spawned subagent |
| `agentStop` | Retains the conversation every N turns |
| `sessionEnd` | Forces a final retain so even short sessions get stored |

On the read side, when a session starts MemoraNexus searches your bank and injects the relevant facts as `additionalContext` before the agent answers. On the write side, the session transcript is read and stored on exit, where the memory engine extracts the durable facts, relationships, and decisions. You never re-explain your stack.

One honest limitation, and the README is upfront about it: Copilot CLI only lets a few hooks inject context, so **recall happens once at session start, not before every prompt.** On a very long session the context recalled at the top can go stale. A per-turn refresh is a possible future addition, not something this version does. For the common pattern, starting a session aimed at a task, once-at-the-top is exactly when memory pays off.

## Your subagents remember too

Copilot CLI can spawn subagents (`explore`, `task`, `research`, `code-review`, and others), and normally each one runs in an isolated context with no idea what the main session knows. The `subagentStart` hook fixes that: every subagent is seeded with baseline project memory when it spawns, so your reviewer and your explorer start from the same shared understanding of the codebase rather than from nothing.

## Memory that fits your workflow

By default everything goes to one bank named `copilot-cli`. If you want memory scoped per project instead, turn on dynamic banks in `~/.memoranexus/copilot-cli.json`:

```json
{
  "dynamicBankId": true,
  "dynamicBankGranularity": ["agent", "project"]
}
```

Now each repo gets its own bank, derived from the working directory, so one project's conventions never bleed into another's. The same file controls retain frequency (`retainEveryNTurns`), recall depth (`recallBudget`), and how much memory gets injected (`recallMaxTokens`), and you can install at repo scope with `--scope repo` to share the hook registration with a team. Never commit a token: set `MEMORANEXUS_API_TOKEN` per environment instead.

Because the memory lives in a MemoraNexus bank rather than inside Copilot, it is not locked to one tool. Point another MemoraNexus integration at the same bank and the context carries over: a decision Copilot CLI retained is available to Cursor, Claude Code, or anything else reading from that bank. If you want the full picture on scoping, we wrote a [field guide on bank strategy](/blog/2026/07/16/bank-strategy-agent-memory).

## Verifying it works

Teach it something in one session ("this repo uses pnpm, not npm, and tests live next to the source"), then exit. Start a fresh `copilot` session the next day, ask it to add a test, and watch it apply that convention on its own, because the `sessionStart` hook recalled it before the agent even began. If something looks off, set `debug` to `true` in the config and tail the logs under `~/.memoranexus/copilot-cli/state/`.

## Frequently asked questions

**Do I have to run any memory commands?**
No. Recall and retain run through hooks, automatically. There is nothing to invoke by hand.

**Does recall run before every prompt?**
No. Copilot CLI only allows context injection on certain hooks, so recall runs at session start (and when a subagent spawns), not on every message.

**Is my memory scoped to one project?**
By default all sessions share one bank. Set `dynamicBankId` to true for a separate bank per repo.

**Does it work offline?**
Yes. Run a local MemoraNexus server and install without the API flags, and nothing leaves your machine.

## Try it

If you use Copilot CLI, configure a server you operate and run `memoranexus-copilot-cli install`. Work through a task, start a fresh session, and check whether relevant context is recalled.

## Further reading

- [Inside retain()](/blog/2026/07/13/inside-retain-agent-memory): what MemoraNexus does with each session it stores.
- [recall vs reflect](/blog/2026/07/24/recall-vs-reflect): the two ways to read memory back.
- [One memory for every AI tool](/blog/2026/04/07/one-memory-for-every-ai-tool): why the store lives outside any single agent.
