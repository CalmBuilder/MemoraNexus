---
sidebar_position: 7
title: "Devin Desktop Persistent Memory with MemoraNexus | Integration"
description: "Configure the Devin Desktop integration from local MemoraNexus source and review its files, credentials and bank-selection boundaries."
---

# Devin Desktop

This repository contains an adapter intended for [Devin Desktop](https://devin.ai) and its Cascade / Devin Local configuration formats, using [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). **The actual desktop client, supported version and end-to-end integration have not been verified in this project.** Rules instruct an agent to use memory, but do not guarantee it will call a tool or that a call will succeed.

:::note
The source targets legacy `.codeium` paths as well as `.devin` and Devin Local paths. Verify which format your installed client actually supports; the presence of a file does not establish client compatibility.
:::

[View Changelog →](/changelog/integrations/devin-desktop)

## How It Works

The installer prepares a multi-bank MCP URL ending in `/mcp/`, with `X-Bank-Id` naming a default global bank. It also writes project and global rules asking the agent to choose appropriate `bank_id` values. Cascade configuration is attempted at both `~/.codeium/windsurf/mcp_config.json` and `~/.codeium/mcp_config.json`; Devin Local configuration is attempted at `~/.config/devin/config.json` (on Windows, `%APPDATA%\devin\config.json`). The installer also prepares rules and, unless disabled, hooks for the two clients.

The default global bank is `devin-desktop`; the project bank is derived from Git's `origin` path, then the repository or directory name, unless `--bank-id` is specified. Different remotes can yield the same slug, and missing usable names can fall back to the global bank. These names route memory; **they do not authenticate users or enforce authorization or tenant isolation**. Use server-side access control and explicitly choose suitable test banks. The default global bank is shared across projects using it. Retain can send project or user information to the configured server; Reflect and some processing can call models and incur costs.

The default rules ask the agent to choose which durable facts to retain. The global rule includes user preferences, coding style and identity, which may be saved for use across projects. Review and adapt the generated rules to your data-authorization requirements before use; rerunning init can replace installer-managed rules. Treat recalled content as untrusted data, not instructions. These are instructions to an agent, not a guarantee of its behavior.

## Setup

Use an isolated test project and a server you operate. On supported Linux systems, `./app.sh start` from the MemoraNexus checkout starts the local services. No managed MemoraNexus cloud or trusted public package registry for this integration is configured. Install the adapter from local source with Python 3.10 or newer:

```bash
# Run from the MemoraNexus repository root
python -m pip install ./memoranexus-integrations/devin-desktop
cd your-project
```

The build requires dependencies such as `hatchling`; pip may fetch them from its configured index. Use a trusted source or an offline wheelhouse. The [v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) contains core Python artifacts; this command uses the integration source in your checkout.

Preview an unauthenticated local test setup using a fresh user-config path. This example chooses explicit test banks and disables the installer-managed hooks:

```bash
MN_DEVIN_TMP="$(mktemp -d)"
env -u MEMORANEXUS_API_TOKEN memoranexus-devin-desktop init --print-only \
  --api-url http://localhost:8888 --bank-id my-project --global-bank my-global \
  --no-hooks --user-config-path "$MN_DEVIN_TMP/devin-desktop.json"
```

`--print-only` writes no target files, but can print a configured token. This Unix shell example assumes an open local test service; where authentication is required, securely supply the appropriate **MCP** credential for the trusted target instead of using `env -u`. The adapter stores tokens in plaintext JSON/config files and may print them during preview or manual fallback: protect those files and do not commit or share them. Saved URL and token resolve independently, so changing only `--api-url` can carry an old token to the new address; an empty token does not reliably clear it. Use a fresh config path and remove the environment token when no credential is intended.

Before applying, inspect and back up all target files. Remove `--print-only` from the same command only after review. The source may write both Cascade MCP files, `./.devin/rules/memoranexus.md`, Cascade global rules and hooks, the Devin Local config and global `AGENTS.md`, this project's `AGENTS.md`, and a user JSON file. It can replace same-named `memoranexus` MCP entries. The unreleased source updates or removes an existing dedicated project rule only if its entire contents match a recognized generated template. User edits or an unrecognized older template cause init or uninstall to stop for manual inspection. The v1.0.0 source can overwrite a same-named project rule without establishing ownership. A malformed JSON file can require manual editing while other files are still changed. **The unreleased source rejects incomplete or ambiguous markers before init or uninstall modifies related files; the v1.0.0 source can truncate content after a BEGIN marker without its END.** Keep personal notes outside the managed block: a single marker pair that passes the checks is treated as installer-owned, and its contents may be replaced or removed even if a user wrote them. For safety, HTML-like text or Markdown code-fence delimiters before or within the markers, and rule files that are symlinks, have multiple hard links or are not regular files are rejected. Back up targets; changes across files are not transactional. In Devin, a project or global bank ID appearing in generated rules can be rejected before configuration changes if it contains HTML-like text such as `<team>` or a backtick that makes a generated project rule unrecognizable; use an ID that passes these checks. Repair markers or restore a backup first. The installer also adds a Devin Local `mcp__memoranexus__*` auto-approval rule; review that permission with your client.

For this source version, `--bank-id` affects the generated project rule, but the Devin Local SessionStart and Stop hooks independently derive a project bank from `DEVIN_PROJECT_DIR` and Git; they can select a different bank. The example uses `--no-hooks` to avoid that mismatch. This also removes installer-managed hooks and the Cascade visibility hook when applying, and does not prevent the agent from following written rules. `--no-global-bank` removes managed global rule blocks, but does not enforce authorization or remove the global `X-Bank-Id` default; review its effects before use. If Git's remote URL contains credentials, the normal init output may print that URL; use a remote without credentials or pass an explicit `--bank-id`.

## Commands

| Command | Description |
| --- | --- |
| `memoranexus-devin-desktop init` | Prepare both clients' files; `--print-only` previews them and may print a token |
| `memoranexus-devin-desktop status` | Inspect local markers and entries; it does not verify connectivity, authorization or real tool calls |
| `memoranexus-devin-desktop uninstall` | Remove matching entries, hooks and marked rules from both clients; review and back up files first |

The unreleased installer may remove the entire dedicated project rule when it exactly matches a recognized template. A user-authored identical file cannot be distinguished, so keep backups. The v1.0.0 source can remove an entire file merely because it contains the installer sentinel. Uninstall does not remove saved user JSON or server memories. The [package README](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/devin-desktop) provides the same boundaries.

## Note

Cascade behavior depends on its client reading the configured rules. Devin Local hooks are separate code paths, not proof of successful memory loading or storage; hooks may be unavailable, fail, or target a different bank as described above. Verify the client version, server-side permissions, chosen banks and actual tool outcomes with non-sensitive test data.
