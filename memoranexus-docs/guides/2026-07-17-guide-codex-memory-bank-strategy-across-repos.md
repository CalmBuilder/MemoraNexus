---
title: "Guide: A Codex CLI Memory Bank Strategy Across Repos, Bugs, and Decisions"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, codex, bank-strategy, memory]
description: "Plan Codex memory banks across repositories while accounting for name collisions, sharing, and authorization."
image: /img/guides/guide-codex-memory-bank-strategy-across-repos.svg
hide_table_of_contents: true
---

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Use a server and credentials you operate.

![Guide: A Codex CLI Memory Bank Strategy Across Repos, Bugs, and Decisions](/img/guides/guide-codex-memory-bank-strategy-across-repos.svg)

Routing unrelated repositories to different banks can reduce irrelevant recall. This guide describes the current Coding Agents source; **automatic installation, Codex hooks and cross-session behavior have not been verified end to end**. A bank ID is a routing identifier, not authentication or authorization. Enforce access on the server and start with synthetic data in disposable test banks.

Read the [Codex integration docs](/sdks/integrations/codex) for current connection and verification limits. The historical [Codex setup guide](/guides/2026/05/04/guide-codex-memory-with-memoranexus) may describe older installation and configuration; also see the [docs home](/) and [quickstart](/developer/api/quickstart).

<!-- truncate -->

## Why coding memory gets messy fast

When several projects use one bank, one repository's conventions, bugs, or decisions can appear in another's recall results. Routing by project can reduce that noise, but inspect the resolved bank and do not treat its name as an access boundary.

## One bank per repo

In the current Coding Agents source, when no path mapping matches, no fixed `bankId` is configured, and dynamic banking is not explicitly disabled, the default template is `coding-agent::{gitProject}`. If `dynamicBankId: false` is set without a `bankId`, the fixed bank falls back to `coding`. `{gitProject}` usually comes from the Git main worktree directory name; linked worktrees of the same repository share it by default. Outside a Git repository, the session-start directory name is used. If the repository probe fails, hooks can skip the session instead of guessing.

**Different repositories with the same basename can resolve to the same bank ID.** To separate them, back up the user configuration and map actual absolute paths to distinct banks. This is a fragment of `~/.memoranexus/coding-agent.json`; merge it with the existing configuration rather than replacing the whole file:

```json
{
  "mapPathToBank": {
    "/path/to/api-repo": "api-project",
    "/path/to/frontend-repo": "frontend-project"
  }
}
```

Path mappings take precedence over static and dynamic bank selection: the current directory is checked first, then the main Git worktree path if there was no match and worktree resolution is enabled (the default). Setting `resolveWorktrees: false` disables that fallback. The longest matching prefix wins within each lookup. Adjust paths and bank IDs for your deployment. The default template does not distinguish Coding Agents clients using the same repository.

## What to retain

Useful durable material includes project conventions, fragile areas, confirmed root causes, and engineering decisions. Check data authorization before writing; do not store secrets or data that must not be shared. Automatic session retention and fact extraction depend on integration version, configuration, server, and model; success is not guaranteed.

## Connect Codex to MemoraNexus

Choose a server you operate and a connection method using the [Codex integration docs](/sdks/integrations/codex), then check whether the hooks support your Codex version. This project has no configured public npm registry. Installation commands in the historical [setup guide](/guides/2026/05/04/guide-codex-memory-with-memoranexus) need a trusted package source; do not assume they are available. Inspect and back up existing Codex configuration before installing.

## A shared bank for team repos

If your team is authorized to share standards, a fixed bank can route sessions to one bank on an authorized server. This is a fragment of the same configuration file:

```json
{
  "bankId": "team-standards",
  "dynamicBankId": false
}
```

Only clients pointing to the same server and bank and granted access can share those memories. This changes routing to the fixed bank; it does not automatically query each project bank and the shared bank together. An application must explicitly implement and verify any multi-bank workflow. Path mappings still take precedence.

## Avoid one all-purpose bank

Unrelated projects writing to a single bank can produce mixed recall. Decide how project knowledge and team standards should be shared based on actual data permissions and retrieval needs. Before changing banks, check where old data lives and who can access it.

## Verify that memory is working

1. In two isolated test repositories, record different synthetic conventions.
2. Check the actual server address, bank ID, hook logs, and write operation result.
3. End and reopen each session; ask for its own convention and inspect the returned results and server records.
4. If they mix, check bank IDs and path mappings. If recall misses, check hooks, model configuration, server health, and permissions.

A successful installation or page load does not prove memory works. Tests may invoke configured models and incur charges.

## Common mistakes

### Leaving everything on one bank

Check whether a fixed `bankId` or path mapping sends several projects to the same bank.

### Putting team standards in a per-repo bank

Other banks do not automatically see that content. Design and authorize sharing explicitly if it is needed.

### Expecting one repo to recall another's context

Different repositories can have the same basename or be mapped to the same bank. Verify the resolved ID; routing and user authorization are separate concerns.

### Testing retain before a session ends

A hook firing does not prove the write completed. Inspect the server operation status; session timing, asynchronous processing, or model failures can affect the result.

## FAQ

### Do I need MemoraNexus Cloud?

No managed cloud is configured for this project. You can use a server you operate; verify connection options against the [setup guide](/guides/2026/05/04/guide-codex-memory-with-memoranexus) and current integration docs.

### Per-repo banks or one shared bank?

Route project-specific information by project; use shared banks only where sharing is needed and authorized. This configuration does not automatically query both a fixed and a project bank.

### How are per-repo banks named?

The current default is `coding-agent::{gitProject}`, usually based on the Git main worktree directory name. Different repositories with the same name can collide; use a verified path mapping when needed.

### What should I not bother retaining?

Temporary drafts, one-off commands, secrets, and data not authorized for sharing are usually poor candidates for persistent memory. Follow your actual privacy and retention policy.

## Next Steps

- Check the historical [Codex setup guide](/guides/2026/05/04/guide-codex-memory-with-memoranexus) against your current version.
- Start and secure a server you operate.
- Read the [full MemoraNexus docs](/) and [quickstart guide](/developer/api/quickstart).
- Review the [recall API](/developer/api/recall) and [retain API](/developer/api/retain).
- Read the [Codex integration docs](/sdks/integrations/codex).
