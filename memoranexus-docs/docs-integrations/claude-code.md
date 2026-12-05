---
sidebar_position: 5
title: "Claude Code Persistent Memory with MemoraNexus | Integration"
description: "Add long-term memory to Claude Code with MemoraNexus. Automatically captures conversations and recalls relevant context across sessions using Claude Code's hook-based architecture."
---

> **Package availability:** MemoraNexus-branded packages are not currently published. Package-manager installation commands on this page are historical examples and should not be run until a trusted release is configured. Use the source in this repository; on supported Linux systems, start the server from the repository root with `./app.sh start`. Individual integrations require separate validation.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


# Claude Code

:::warning Retired — use the Coding Agents plugin
**The Claude Code plugin** is superseded by the [Coding Agents plugin](/sdks/integrations/coding-agents) — one
package covering Claude Code, Codex, opencode, Kilo, Cursor, Copilot, Grok, Antigravity, Devin and Cline and other CLI agents, with a per-repo memory bank they all share instead
of one bank per agent.

This integration is retired: it is no longer maintained and its published package gets no further updates. To switch:

```bash
cd /path/to/your/repo
npx @memoranexus/coding-agents install claude-code --import-conversations
```

Two things move, and nothing else does.

**Your server moves automatically.** `install` reads `~/.memoranexus/claude-code.json` and keeps the same
`apiUrl` and token — an empty URL still means the local daemon — so you are not silently switched
to an unconfigured hosted endpoint. Pass `--server` to change it.

**Your conversations are re-imported from local transcripts** by `--import-conversations`, as new
documents. They are not copied from the old bank: that bank's default was a single static bank
shared by every project, and its documents record only a session id, so working out which ones
belong to this repo means reading the local transcripts anyway.

**Nothing else carries over.** The old `recall*` and `retain*` settings, missions and bank-naming
options describe a pipeline this package replaced. Bank naming changes too — one bank per repo,
shared by every agent. See
[Migrating from the per-agent plugins](/sdks/integrations/coding-agents#migrating-from-the-per-agent-plugins).
:::

[View Changelog →](/changelog/integrations/claude-code)
