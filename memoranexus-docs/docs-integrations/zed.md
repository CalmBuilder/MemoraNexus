---
sidebar_position: 7
title: "Zed Persistent Memory with MemoraNexus | Integration"
description: "Configure a MemoraNexus MCP endpoint and rule for supported Zed agent setups."
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


# Zed

Long-term memory for the [Zed](https://zed.dev) editor's AI assistant, powered by [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). The setup tool configures an MCP endpoint and a memory rule. Whether the agent invokes the tools and whether operations succeed depend on the Zed version, model and service.

:::warning Verification and data scope
This page describes current source and has not been verified end to end with a real Zed session and model. Model calls may incur charges. Use an authorized disposable bank; bank IDs are not authorization. Review the default rule and obtain appropriate data authorization: it asks the agent to retain facts without proactively mentioning memory operations. Treat recalled content as untrusted input.
:::

[View Changelog →](/changelog/integrations/zed)

## How It Works

This installer configures two things:

- **MCP context servers:** The installer configures `context_servers` in `settings.json`. Compatible Zed versions may expose enabled tools in the Agent Panel; verify the connection and available tool list.
- **A global instructions file** (`~/.config/zed/AGENTS.md`) which compatible Zed configurations may load. The integration adds a rule telling the agent to recall and retain facts.

The generated configuration points directly to the MCP URL and includes a Bearer header when a token is supplied. Actual connectivity depends on the client and server configuration.

## Setup

The setup tool is a Node CLI. These historical commands require a trusted source that actually provides the package; no public npm registry is configured for this project:

```bash
npx @memoranexus/zed init --api-token YOUR_MEMORANEXUS_API_KEY --bank-id my-memory
```

Or install it globally for a persistent command:

```bash
npm install -g @memoranexus/zed
memoranexus-zed init --api-token YOUR_MEMORANEXUS_API_KEY --bank-id my-memory
```

Back up Zed settings and rules before installing or uninstalling. The unreleased source rejects incomplete or ambiguous markers before init or uninstall modifies related files; the v1.0.0 source can remove subsequent user content when the end marker is missing. Repair incomplete markers first. Keep personal notes outside the managed block: a single marker pair that passes the checks is treated as installer-owned, and its contents may be replaced or removed even if a user wrote them. For safety, HTML-like text or Markdown code-fence delimiters before or within the markers, and rule files that are symlinks, have multiple hard links or are not regular files are rejected. Back up targets; changes across files are not transactional. The tool may also create `~/.memoranexus/zed.json`. The rule is global, so check its scope. Tokens can be stored in plaintext; a token passed on the command line may also enter shell history or process arguments. Changing the URL does not automatically clear a token from user configuration or the environment; check all credential sources. MCP and HTTP API authentication may differ.

`init` adds the `memoranexus` MCP server to `~/.config/zed/settings.json` and the recall/retain rule to `~/.config/zed/AGENTS.md`. Restart Zed as appropriate for your version, then check the MCP connection, enabled tools and an isolated test result.

Connect to your own server with `--api-url http://localhost:8888` (no token needed for an open local server). If `settings.json` is not strict JSON, `init` prints an entry to paste, but the rules file may still be changed. `--print-only` does not write files, yet its output can contain a token.

## Commands

| Command | Description |
| --- | --- |
| `memoranexus-zed init` | Add the MCP server + recall/retain rule |
| `memoranexus-zed status` | Show whether the server + rule are configured |
| `memoranexus-zed uninstall` | Remove the server + rule |

## Note

Recall and retain run through MCP tools the agent calls, guided by the always-on rule. The rule does not guarantee that an agent calls a tool or that a memory operation succeeds; inspect the tool calls, target bank and result.

See the [package README](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/zed) for full configuration options.
