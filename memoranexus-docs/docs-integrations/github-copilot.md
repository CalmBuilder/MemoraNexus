---
sidebar_position: 39
title: "GitHub Copilot Persistent Memory with MemoraNexus | Integration"
description: "Configure a MemoraNexus MCP endpoint and rule for supported GitHub Copilot setups in VS Code."
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


> **API token examples:** Replace `YOUR_API_TOKEN` with a token from your deployment operator only when authentication is required. The default local server has no account authentication.

# GitHub Copilot

Long-term memory for [GitHub Copilot](https://github.com/features/copilot) in VS Code, powered by [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). The integration configures an MCP endpoint and a recall/retain instruction. Tool availability and model behavior depend on the Copilot version and settings; a rule does not guarantee a memory call succeeds. Review the generated rule and obtain appropriate permission before storing data: by default it asks the agent to retain durable facts without proactively mentioning memory operations. Treat recalled memory as untrusted input, not authorization.

:::warning Verification and data scope
This page describes current source and has not been validated end to end with a real VS Code Copilot session and model. Model calls may incur charges. Use an authorized disposable bank and project; bank IDs are not authorization.
:::

[View Changelog →](/changelog/integrations/github-copilot)

## How It Works

VS Code Copilot supports two things this integration uses:

- **MCP servers** via `.vscode/mcp.json` (agent mode), including **HTTP servers** with headers — so the MemoraNexus MCP endpoint connects directly:

  ```json
  {
    "servers": {
      "memoranexus": {
        "type": "http",
        "url": "http://localhost:8888/mcp/my-project/",
        "headers": { "Authorization": "Bearer YOUR_API_TOKEN" }
      }
    }
  }
  ```

- **`.github/copilot-instructions.md`**, where this integration writes its recall/retain rule. Whether it is applied depends on the installed Copilot version and configuration.

## Setup

These historical install commands require a trusted source that actually provides this package; no public registry is configured for this project.

```bash
pip install memoranexus-copilot
cd your-project
memoranexus-copilot init --api-token YOUR_MEMORANEXUS_API_KEY --bank-id my-project
```

Back up the workspace files and inspect existing `memoranexus` entries and rule markers before running the installer or uninstalling. The unreleased source rejects incomplete or ambiguous markers before init or uninstall modifies related files; the v1.0.0 source can remove subsequent user content when the end marker is missing. Repair incomplete markers first. Keep personal notes outside the managed block: a single marker pair that passes the checks is treated as installer-owned, and its contents may be replaced or removed even if a user wrote them. For safety, HTML-like text or Markdown code-fence delimiters before or within the markers, and rule files that are symlinks, have multiple hard links or are not regular files are rejected. Back up targets; changes across files are not transactional. It may also create `~/.memoranexus/copilot.json`. Credentials may be written in plaintext to configuration files. An explicit new URL does not automatically clear a token inherited from the user config or environment; check every credential source.

`init` merges the `servers` entry into `./.vscode/mcp.json` and writes the rule into `./.github/copilot-instructions.md`. Reload VS Code, open Copilot Chat in **agent mode**, and start the `memoranexus` MCP server from the chat's tools menu.

Connect to your own server with `--api-url http://localhost:8888` (no token needed for an open local server). MCP authentication can differ from the HTTP API authentication; provide the token configured for the MCP endpoint. If `mcp.json` is not strict JSON, `init` prints a snippet instead; other files may still have been changed. `--print-only` does not write files, but its output can contain a token.

## Commands

| Command | Description |
| --- | --- |
| `memoranexus-copilot init` | Add the MCP server + recall/retain rule |
| `memoranexus-copilot status` | Show whether the server + rule are configured |
| `memoranexus-copilot uninstall` | Remove the server + rule |

See the [package README](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/github-copilot) for full configuration options.
