---
title: "MemoraNexus Is a Source in Strands Stash"
authors: [nicoloboschi]
slug: "2026/12/01/strands-stash"
date: 2026-12-01T12:00
tags: [memoranexus, strands, stash, aws, integration, coding-agents, claude-code, codex]
description: "Strands Stash gives your coding agent its context as plain files. With the MemoraNexus plugin, one of those folders is everything your memory bank knows about the project."
image: /img/blog/strands-stash-brand.png
hide_table_of_contents: true
---

> **Package availability:** MemoraNexus-branded packages are not currently published. Package-manager installation commands on this page are historical examples and should not be run until a trusted release is configured. Use the source in this repository; on supported Linux systems, start the server from the repository root with `./app.sh start`. Individual integrations require separate validation.

> **Historical upstream material:** This article was adapted from the upstream project. Its performance figures, adoption claims, integrations and hosted features describe their original context and are not verified claims about this MemoraNexus deployment.

> **Historical service notice:** This article describes an upstream hosted offering. MemoraNexus has no configured managed cloud, hosted signup or hosted inference service. Use a server you operate; historical hosted-service and pricing instructions below are not current.


![MemoraNexus is a source in Strands Stash: the bank mounted as a folder of pages and memories](/img/blog/strands-stash-brand.svg)

The Strands team launched [Strands Stash](https://github.com/strands-agents/stash) today. Stash mounts your agent's context as a folder: memory, knowledge bases and tools, read with `ls`, `cat` and `grep`. Read [their launch post](https://strandsagents.com/blog/introducing-strands-stash/) for the whole story.

MemoraNexus works with Strands Stash from day one, as a [plugin source](https://strandsagents.com/docs/user-guide/stash/sources/plugin/). Install one plugin, name your bank, and Claude Code, Codex or Kiro reads what MemoraNexus knows about your project as plain files.

<!-- truncate -->

## TL;DR

- **Install:** `pipx install memoranexus-stash`.
- **Configure:** add a `plugin` source with `plugin = "memoranexus"` and your bank id.
- **Read:** the bank shows up as two folders. `pages/` has its knowledge pages, and `memories/` has its observations grouped by topic.
- **Write:** each agent session goes back to the bank, so the next session knows more.

## What the agent sees

```text
plugin/my-project/
  pages/deploying-kestrel.md
  pages/kestrel-gpu-tuning.md
  memories/index.md
  memories/misc.md
```

Each page answers one question about the project, and MemoraNexus keeps it current as new facts arrive. `memories/` is the bank's observations, with an `index.md` in each folder that links to its topics. `stash search` finds pages by meaning and memory files by their words, including the ones MemoraNexus learned after the mount started.

## Try it

```sh
pipx install memoranexus-stash
```

```toml
mount_point = "/tmp/memoranexus-mount"
harnesses = ["claude"]

[sources.project]
kind = "plugin"
plugin = "memoranexus"
description = "What MemoraNexus knows about this project"
settings = { bank = "my-project" }
env = { MEMORANEXUS_API_KEY = { from_env = "MEMORANEXUS_API_KEY" } }
write.trajectory = {}
```

```sh
stash create project --config stash.toml --attach
```

You need a MemoraNexus server you operate. The historical plugin trial described filling a bank with project facts, mounting it, and asking a question that depends on that bank; verify the integration against your own deployment.

## Already using the MemoraNexus coding-agents plugin?

Point the source at the same bank, `coding-agent::<repo>`, and the agent reads what that plugin already learned. If both plugins run, set `"retainSessions": false` in the coding-agents config, so each session goes to the bank once.

## Learn more

- [Strands Stash launch post](https://strandsagents.com/blog/introducing-strands-stash/)
- [Strands Stash on GitHub](https://github.com/strands-agents/stash)
- memoranexus-stash on GitHub (not configured)
- memoranexus-stash on PyPI (not configured)
