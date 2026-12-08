---
sidebar_position: 5
title: "Claude Code Persistent Memory with MemoraNexus | Integration"
description: "Add long-term memory to Claude Code with MemoraNexus. Automatically captures conversations and recalls relevant context across sessions using Claude Code's hook-based architecture."
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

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

**Your server connection can be carried over.** When no `--server` mode is specified and the new
plugin has no server configuration, `install` tries to read the legacy configuration, including
`~/.memoranexus/claude-code.json`, and carry over its endpoint and token. An empty URL in an
existing legacy configuration means the local daemon. An existing new-plugin configuration takes
precedence; pass `--server` to choose a mode explicitly. Verify the resulting endpoint and
credentials after installation.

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
