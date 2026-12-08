---
title: "Guide: Add NemoClaw Memory with MemoraNexus"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, nemoclaw, agents, memory]
description: "Add NemoClaw memory with MemoraNexus using the memoranexus-nemoclaw setup command, so sandboxed OpenClaw agents recall past sessions and retain new conversations without code changes."
image: /img/guides/guide-nemoclaw-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


![Guide: Add NemoClaw Memory with MemoraNexus](/img/guides/guide-nemoclaw-memory-with-memoranexus.svg)

If you want **NemoClaw memory with MemoraNexus**, the cleanest setup is the `memoranexus-nemoclaw` command. NemoClaw runs OpenClaw inside an OpenShell sandbox with strict network egress policies, and this package automates the full setup in one command: it installs the `memoranexus-openclaw` plugin, configures external API mode, merges the MemoraNexus egress rule into your sandbox policy, and restarts the gateway. No code changes required.

This is a good fit for NemoClaw because the sandbox enforces strict network egress — every outbound endpoint must be explicitly permitted. The `memoranexus-openclaw` plugin supports an external API mode, where it skips the local daemon and makes direct HTTPS calls to MemoraNexus Cloud. That turns the plugin into a thin HTTP client, so the only sandbox change needed is one egress rule for the MemoraNexus API.

This guide walks through running the setup command, understanding how the plugin hooks into the OpenClaw gateway lifecycle, choosing a bank strategy, and a quick verification flow so you can confirm memory is actually being used. Keep the [docs home](/) and the [quickstart guide](/developer/api/quickstart) nearby while you work.

<!-- truncate -->

> **Quick answer**
>
> 1. Sign up for MemoraNexus Cloud (managed service not configured) and get an API key.
> 2. Run `npx @memoranexus/nemoclaw setup --sandbox <name> --api-token <key> --bank-prefix <prefix>`.
> 3. The command installs the `memoranexus-openclaw` plugin, applies the egress policy, and restarts the gateway.
> 4. Memories go to a bank named `<prefix>-openclaw`.
> 5. Verify that a later session recalls what an earlier one stored.

## Prerequisites

Before you start, make sure you have:

- A NemoClaw sandbox with `openshell` and `openclaw` installed and working
- A MemoraNexus API token, from MemoraNexus Cloud (managed service not configured) or a self-hosted server
- Ability to update the sandbox network policy (or use `--skip-policy` if you manage policies manually)

## Step 1: Run the setup command

The one-command setup installs and configures everything:

```bash
npx @memoranexus/nemoclaw setup \
  --sandbox my-assistant \
  --api-token <your-api-key> \
  --bank-prefix my-sandbox
```

You'll see output like:

```
[0] Preflight checks...
  ✓ openshell found
  ✓ openclaw found

[1] Installing @memoranexus/openclaw plugin...
  ✓ Plugin installed

[2] Configuring plugin in ~/.openclaw/openclaw.json...
  ✓ Plugin config written (bank: my-sandbox-openclaw)

[3] Applying MemoraNexus network policy to sandbox "my-assistant"...
  ✓ Policy version 2 submitted
  ✓ Policy version 2 loaded (active version: 2)

[4] Restarting OpenClaw gateway...
  ✓ Gateway restarted

✓ Setup complete!
```

Use `--dry-run` first if you want to preview all changes before applying anything.

## Step 2: Understand the setup steps

The setup command performs five steps:

1. **Preflight** — verifies `openshell` and `openclaw` are installed
2. **Install plugin** — runs `openclaw plugins install @memoranexus/openclaw`
3. **Configure plugin** — writes external API mode config to `~/.openclaw/openclaw.json`
4. **Apply policy** — reads the current sandbox policy, merges the MemoraNexus egress block, and re-applies via `openshell policy set`
5. **Restart gateway** — runs `openclaw gateway restart`

The setup handles the fact that `openshell policy set` replaces the entire policy document, so it exports the current policy first and merges the MemoraNexus block in — existing rules aren't lost.

## Step 3: Choose a bank strategy

The plugin config controls how memory banks are named and isolated:

| Option | Type | Default | Description |
|---|---|---|---|
| `memoranexusApiUrl` | string | — | MemoraNexus API base URL |
| `memoranexusApiToken` | string | — | API token for authentication |
| `llmProvider` | string | auto-detect | LLM provider for memory extraction |
| `dynamicBankId` | boolean | `false` | Isolate memory per user (`true`) or share across sessions (`false`) |
| `bankIdPrefix` | string | `"nemoclaw"` | Prefix for the memory bank name |

When `dynamicBankId: false`, all sessions write to a single bank named `{bankIdPrefix}-openclaw`. When `dynamicBankId: true`, each user gets an isolated bank — useful for multi-tenant deployments.

Setting `llmProvider: "claude-code"` uses the Claude Code process already present in the sandbox, so no additional API key is needed for memory extraction.

## How the plugin uses memory

Once set up, the `memoranexus-openclaw` plugin hooks into the OpenClaw gateway lifecycle at two points:

- **Recall (`before_agent_start`):** it recalls relevant memories from past sessions and injects them into context.
- **Retain (`agent_end`):** when the agent finishes, it retains the conversation to the MemoraNexus memory bank.

The sandbox doesn't interfere with either step — it sees the MemoraNexus calls as normal HTTPS egress to a permitted endpoint. For lower-level behavior, read [MemoraNexus's recall API](/developer/api/recall) and [MemoraNexus's retain API](/developer/api/retain).

## Verify that memory is working

After setup, check the gateway logs:

```bash
tail -f /tmp/openclaw/openclaw-*.log | grep MemoraNexus
```

On startup you should see:

```
[MemoraNexus] Plugin loaded successfully
[MemoraNexus] ✓ Using external API: http://localhost:8888
[MemoraNexus] External API health: {"status":"healthy","database":"connected"}
[MemoraNexus] Default bank: my-sandbox-openclaw
[MemoraNexus] ✓ Ready (external API mode)
```

After a conversation:

```
[MemoraNexus] before_agent_start - bank: my-sandbox-openclaw, channel: undefined/webchat
[MemoraNexus Hook] agent_end triggered - bank: my-sandbox-openclaw
[MemoraNexus] Retained 6 messages to bank my-sandbox-openclaw for session agent:main:...
```

If the retain line appears after a session and a later session recalls that context, the setup is working.

## Common mistakes

### Expecting policy merge when applying manually

`openshell policy set` replaces the entire policy document. The setup command handles this automatically, but if you apply the policy yourself, export the current policy first so existing rules aren't lost.

### Symlinked plugin install on macOS

On macOS, the OpenClaw gateway runs as a LaunchAgent under a restricted security context. `openclaw plugins install --link` creates a symlink the LaunchAgent can't follow. If you see `EPERM: operation not permitted, scandir` in gateway logs, install as a copy instead — which is what the setup command does.

### Testing retain too early

Fact extraction and entity resolution happen in the background after retain. If you open a new session immediately after closing one, the most recent memories may not be indexed yet — typically a few seconds.

### Assuming egress survives binary upgrades

The `binaries` field in the network policy restricts the egress rule to a specific executable path. If OpenClaw updates and the binary path changes, the rule silently stops working. Check your binary path after upgrades.

## FAQ

### Do I need MemoraNexus Cloud?

No. You can point the plugin at a self-hosted MemoraNexus server with `--api-url` (or `memoranexusApiUrl` in the config). MemoraNexus Cloud is the natural fit for sandboxes because it needs only a single HTTPS egress rule.

### Does this require code changes to my sandbox?

No. The setup command installs the plugin, writes the config, applies the egress policy, and restarts the gateway — no code changes required.

### How is memory scoped?

By bank. With `dynamicBankId: false` all sessions share a single `{bankIdPrefix}-openclaw` bank; with `dynamicBankId: true` each user gets an isolated bank.

### What if I manage sandbox policies manually?

Pass `--skip-policy` to skip the network policy update, then add the MemoraNexus egress block to your policy yourself.

## Next Steps

- Start and secure a server you operate
- Read the [full MemoraNexus docs](/)
- Follow the [quickstart guide](/developer/api/quickstart)
- Review [MemoraNexus's recall API](/developer/api/recall)
- Review [MemoraNexus's retain API](/developer/api/retain)
- Read the [NemoClaw integration docs](/sdks/integrations/nemoclaw)
