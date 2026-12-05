---
title: "Give Aider a Memory That Outlives the Session"
authors: [benfrank241]
slug: "2026/07/09/aider-persistent-memory"
date: 2026-07-09T12:00
tags: [memoranexus, aider, integration, memory, persistent-memory, pair-programming, tutorial]
description: "A historical upstream example of recalling project conventions before Aider sessions; current installation and compatibility are not verified."
image: /img/blog/aider-persistent-memory-brand.png
hide_table_of_contents: true
---

> **API token examples:** `YOUR_API_TOKEN` is a placeholder for a token provided by your server operator only if authentication is required; the default local server has no account authentication.


> **Package availability:** MemoraNexus-branded packages are not currently published. Package-manager installation commands on this page are historical examples and should not be run until a trusted release is configured. Use the source in this repository; on supported Linux systems, start the server from the repository root with `./app.sh start`. Individual integrations require separate validation.

> **Historical upstream material:** This article was adapted from the upstream project. Its performance figures, adoption claims, integrations and hosted features describe their original context and are not verified claims about this MemoraNexus deployment.

> **Historical service notice:** This article describes an upstream hosted offering. MemoraNexus has no configured managed cloud, hosted signup or hosted inference service. Use a server you operate; historical hosted-service and pricing instructions below are not current.


![Historical Aider session illustration with fictional project conventions and recall before a session](/img/blog/aider-persistent-memory-brand.svg)

[Aider](https://aider.chat) is one of the best terminal AI pair programmers there is. It edits real files, makes its own git commits, and stays out of your way. But like every coding agent, it is brilliant inside a single session and a blank slate between them. Quit Aider, come back tomorrow, and it has forgotten that this repo uses `uv` not `pip`, that you decided against the ORM last week, and that your tests live next to the code they cover.

The upstream article described an Aider wrapper that recalled project context before a session and retained session content afterward. Installation and compatibility have not been verified for this MemoraNexus deployment.

<!-- truncate -->

## TL;DR

- `memoranexus-aider` wraps `aider`. Every argument passes straight through, so it is a one-word change to how you launch.
- **Before** the session it recalls relevant project memory and injects it via Aider's own `--read` context file.
- **After** the session it retains the transcript to MemoraNexus, so the next session starts with what this one learned.
- Memory is scoped **per git repo**, so Aider shares one memory with your other MemoraNexus editor integrations on the same project.
- No hosted MemoraNexus signup is configured. Use a server you operate and configure its endpoint and any required credentials.

## The problem: a great pair programmer with no yesterday

A pair programmer that forgets everything between sessions makes you the memory. You re-explain the stack, restate the conventions, and re-argue decisions you already settled, every time you start a fresh Aider run. The model is capable; it just has no continuity from one session to the next.

Persistent memory closes that gap. The point of memory is that the things you have already told Aider, and the things it worked out with you, are still there next time. That is what turns a per-session tool into a pair programmer that actually knows your project.

## How Aider's memory works

Aider has no MCP client and no per-prompt hook, so there is nowhere to inject context mid-conversation the way an editor with a plugin API can. What Aider does give you is two building blocks, and the wrapper uses both.

**Read-only context files.** Aider loads files passed with `--read` into the model's context as reference material it will not edit. `memoranexus-aider` queries MemoraNexus, writes the results to a Markdown file (`.aider.memoranexus-memory.md`), and launches `aider --read .aider.memoranexus-memory.md …` so your project memory is in context from the first message.

**A chat-history file.** Aider records the session to `.aider.chat.history.md`. After Aider exits, the wrapper reads only the slice written during this session and retains it to the repo's MemoraNexus bank, so the exchange becomes durable memory for next time.

Recall runs once, at launch. If you start a one-shot task with `aider -m "fix the auth bug"`, that message becomes the recall query, so the memory pulled is relevant to what you are about to do. For an interactive session it recalls general project context instead. Because Aider cannot be hooked mid-conversation, once-per-session recall is the honest fit for its workflow, and it lines up with how people actually use Aider: open it to work on a thing, close it when the thing is done.

## Install and quick start

```bash
pip install memoranexus-aider        # also needs Aider: pip install aider-chat
export MEMORANEXUS_API_TOKEN=YOUR_API_TOKEN # omit for an open self-hosted server
```

Then use it exactly like `aider`. Every argument passes through untouched:

```bash
memoranexus-aider                        # interactive, project memory loaded
memoranexus-aider -m "add retry logic"   # one-shot; recall uses the message
memoranexus-aider src/app.py tests/      # any aider args work
```

That is the whole change: type `memoranexus-aider` where you used to type `aider`. It needs Python 3.10 or newer, and it leans on Aider's own flags rather than replacing any of them.

## Cloud or self-hosted

**Historical hosted-service description; not configured for MemoraNexus:** For **MemoraNexus Cloud**, set `MEMORANEXUS_API_TOKEN` to a key from your dashboard. The API URL defaults to `http://localhost:8888`, so there is nothing else to configure.

For a **self-hosted** server, point at your own base URL with `MEMORANEXUS_API_URL=http://localhost:8888`. An open local server needs no token.

Configuration resolves from `~/.memoranexus/aider.json` or environment variables:

| Setting | Env var | Default |
| --- | --- | --- |
| API URL | `MEMORANEXUS_API_URL` | `http://localhost:8888` |
| API token | `MEMORANEXUS_API_TOKEN` | none (required for Cloud) |
| Bank id | `MEMORANEXUS_AIDER_BANK_ID` | git repo name |
| Auto-recall | `MEMORANEXUS_AIDER_AUTO_RECALL` | `true` |
| Auto-retain | `MEMORANEXUS_AIDER_AUTO_RETAIN` | `true` |
| Aider command | `MEMORANEXUS_AIDER_COMMAND` | `aider` |

## One memory per repo

By default the bank is your **git repo name**, not an Aider-specific label. That is deliberate. Point Aider and your other MemoraNexus editor integrations at the same repo and they share one memory, so a decision you make in [Cursor](/blog/2026/06/12/cursor-persistent-memory) or [Zed](/blog/2026/07/07/zed-persistent-memory) is there when you open Aider, and vice versa. That is the idea behind [one memory for every AI tool](/blog/2026/04/07/one-memory-for-every-ai-tool): the project remembers, no matter which agent you happen to be driving.

## Verify it works

Give Aider a durable fact in one session: tell it "this project uses `uv`, never `pip`," and let it make an edit. Quit, then start a **new** session on a related task, like `memoranexus-aider -m "add the httpx dependency"`. A memory-aware run recalls the convention and reaches for `uv` without being reminded, because the fact was retained to MemoraNexus and recalled against your new request.

You can watch it from the other side too. Open your MemoraNexus bank after the first session and you will see the retained transcript show up as stored memory.

## Frequently asked questions

**Does recall happen automatically?**
Yes, at launch. `memoranexus-aider` recalls before it starts Aider and injects the result via `--read`, so you do nothing extra. It recalls once per session rather than per message, because Aider exposes no mid-conversation hook.

**Will it get in the way of normal Aider usage?**
No. It is a pass-through wrapper: all your usual `aider` arguments work unchanged, and if recall or retain ever fails it is logged and skipped rather than blocking the session.

**What do I need installed?**
**Historical hosted-service description; not configured for MemoraNexus:** Python 3.10+, Aider (`pip install aider-chat`), and `memoranexus-aider`. Point it at MemoraNexus Cloud with an API token, or at a self-hosted server with `MEMORANEXUS_API_URL`.

**Can I turn off recall or retain?**
Yes. Set `MEMORANEXUS_AIDER_AUTO_RECALL=false` or `MEMORANEXUS_AIDER_AUTO_RETAIN=false` (or the matching keys in `~/.memoranexus/aider.json`) to run one side of the loop only.

**Why not just paste context into a CONVENTIONS file?**
A static file captures what you thought to write down and never updates itself. Memory grows as you work, recalls what is relevant to the current task, and is shared across every tool pointed at the repo. It is durable and selective, not a manual note you maintain by hand.

## Further reading

- What is agent memory? (historical page unavailable): the concepts behind recall and retention.
- Best AI agent memory systems (historical page unavailable): how the major memory frameworks compare.
- [Cursor persistent memory](/blog/2026/06/12/cursor-persistent-memory): the same idea for the AI-first editor.
- [One memory for every AI tool](/blog/2026/04/07/one-memory-for-every-ai-tool): point Aider and your other agents at the same bank.
