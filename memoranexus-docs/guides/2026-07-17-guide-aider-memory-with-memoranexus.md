---
title: "Guide: Add Aider Memory with MemoraNexus"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, aider, coding-agents, memory]
description: "Add Aider memory with MemoraNexus using the memoranexus-aider wrapper, so each Aider session recalls relevant project context before it starts and retains the transcript after."
image: /img/guides/guide-aider-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **API token examples:** `YOUR_API_TOKEN` is a placeholder for a token provided by your server operator only if authentication is required; the default local server has no account authentication.


> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


![Guide: Add Aider Memory with MemoraNexus](/img/guides/guide-aider-memory-with-memoranexus.svg)

If you want **Aider memory with MemoraNexus**, the cleanest setup is the `memoranexus-aider` wrapper. It runs in place of the `aider` command, recalls relevant project memory before each session, and retains the session transcript after Aider exits. That gives Aider long-term memory across coding sessions instead of forcing every new session to rediscover the same repo context.

This is a good fit for Aider because Aider has no MCP client or per-prompt hook, but it does load read-only context files and write a chat-history file. The wrapper uses both: it injects recalled memory as a read-only file at launch, and reads the session slice of the chat history to retain when you exit. Memory is scoped per git repo, so a project's memory stays isolated from unrelated work.

This guide walks through installing the wrapper, pointing it at your MemoraNexus backend, understanding the per-repo bank strategy, and a quick verification flow so you can confirm memory is actually being used. Keep the [docs home](/) and the [quickstart guide](/developer/api/quickstart) nearby while you work.

<!-- truncate -->

> **Quick answer**
>
> 1. `pip install memoranexus-aider aider-chat`.
> 2. Set `MEMORANEXUS_API_TOKEN` (Cloud) or `MEMORANEXUS_API_URL` (self-hosted).
> 3. Run `memoranexus-aider` exactly like `aider` — all arguments pass through.
> 4. The bank defaults to the git repo name, so memory is per project.
> 5. Verify that a later session remembers what an earlier one stored.

## Prerequisites

Before you start, make sure you have:

- Aider installed and working (`aider-chat`)
- A reachable MemoraNexus server you operate
- A git repository, since Aider memory is scoped per repo

## Step 1: Install the wrapper

Install the wrapper alongside Aider itself.

```bash
pip install memoranexus-aider aider-chat
```

`memoranexus-aider` is a drop-in replacement for the `aider` command. It does not change how Aider works — it wraps the launch so memory is recalled before the session and retained after it.

## Step 2: Point the wrapper at MemoraNexus

For MemoraNexus Cloud:

```bash
export MEMORANEXUS_API_TOKEN="YOUR_API_TOKEN"
```

For a self-hosted MemoraNexus server:

```bash
export MEMORANEXUS_API_URL="http://localhost:8888"
```

Then use it exactly like `aider` — all arguments pass through:

```bash
memoranexus-aider                       # interactive, project memory loaded
memoranexus-aider -m "add retry logic"  # one-shot; recall uses the message
memoranexus-aider src/app.py            # any aider args
```

## How the wrapper uses memory

Aider has no MCP client and no per-prompt hook, so the wrapper works at the two points Aider does expose:

- **Recall (before):** it queries MemoraNexus, writes the results to `.aider.memoranexus-memory.md`, and launches `aider --read .aider.memoranexus-memory.md …` so the memory is in context. With `memoranexus-aider -m "fix the auth bug"`, the message is used as the recall query; otherwise it runs a general project-context query.
- **Retain (after):** when Aider exits, the wrapper reads the slice of the chat-history file written during the session and retains it to the repo's bank.

Recall happens once per session because Aider cannot be hooked mid-conversation. That fits its session-oriented workflow: each session starts with what the project has learned and saves what it learned on exit.

For lower-level behavior, read [MemoraNexus's recall API](/developer/api/recall) and [MemoraNexus's retain API](/developer/api/retain).

## Per-repo memory banks

The bank defaults to the **git repo name**, so a project's memory is isolated from other projects and shared with the other MemoraNexus editor integrations working on the same repo.

That means if you also use MemoraNexus with another editor or coding agent on the same repository, they draw from the same project memory. A convention learned in one tool is available in the others.

If you want a different bank strategy — for example a shared bank across several related repos — see the [package README](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/aider) for the full configuration options.

## Verify that memory is working

A good test sequence is:

1. run `memoranexus-aider` in a repo
2. make a change and let Aider record a decision or convention
3. exit the session so the transcript is retained
4. run `memoranexus-aider` again in the same repo
5. ask about the earlier decision

For example:

- session one refactors the auth module and notes why the retry logic changed
- session two asks what the current auth conventions are

If the recalled memory file surfaces the earlier decision, the setup is working.

## Common mistakes

### Running outside a git repo

Aider memory is scoped per repo, so run the wrapper from inside the repository you want memory for.

### Expecting mid-session recall

Recall runs once at launch. If you want fresh recall for a new task, start a new session or pass the task with `-m`.

### Testing retain too early

The transcript is retained when Aider exits. If you check before exiting, the session may not have been stored yet.

### Assuming memory is global

By default each repo gets its own bank. That is usually what you want, but do not expect one repo to recall another repo's context.

## FAQ

### Do I need MemoraNexus Cloud?

No. A self-hosted MemoraNexus server works too — set `MEMORANEXUS_API_URL`.

### Does this change how I use Aider?

No. All arguments pass through, so you use `memoranexus-aider` exactly like `aider`.

### How is memory scoped?

Per git repo, using the repo name as the bank by default.

### Is this similar to other coding-agent integrations?

Yes in spirit. Aider uses read-only context files and chat history instead of a plugin or MCP, but the recall-before / retain-after pattern is the same. Compare the [OpenCode integration](/sdks/integrations/coding-agents) and [the Claude Code integration](/sdks/integrations/coding-agents).

## Next Steps

- Start and secure a server you operate
- Read the [full MemoraNexus docs](/)
- Follow the [quickstart guide](/developer/api/quickstart)
- Review [MemoraNexus's recall API](/developer/api/recall)
- Review [MemoraNexus's retain API](/developer/api/retain)
- Read the [Aider integration docs](/sdks/integrations/aider)
