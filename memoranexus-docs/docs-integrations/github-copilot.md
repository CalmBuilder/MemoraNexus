---
sidebar_position: 39
title: "GitHub Copilot Persistent Memory with MemoraNexus | Integration"
description: "Add long-term memory to GitHub Copilot in VS Code with MemoraNexus via MCP. One command wires up the MemoraNexus MCP server plus a recall/retain rule."
---

> **Package availability:** MemoraNexus-branded packages are not currently published. Package-manager installation commands on this page are historical examples and should not be run until a trusted release is configured. Use the source in this repository; on supported Linux systems, start the server from the repository root with `./app.sh start`. Individual integrations require separate validation.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


> **API token examples:** Replace `YOUR_API_TOKEN` with a token from your deployment operator only when authentication is required. The default local server has no account authentication.

# GitHub Copilot

Long-term memory for [GitHub Copilot](https://github.com/features/copilot) in VS Code, powered by [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). One command connects Copilot's agent mode to the MemoraNexus MCP server and adds a recall/retain rule — so Copilot recalls relevant memory at the start of a task and retains durable facts as it works.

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

- **`.github/copilot-instructions.md`**, which Copilot applies to every chat in the workspace — that's where the recall/retain rule lives.

## Setup

```bash
pip install memoranexus-copilot
cd your-project
memoranexus-copilot init --api-token YOUR_MEMORANEXUS_API_KEY --bank-id my-project
```

`init` merges the `servers` entry into `./.vscode/mcp.json` and writes the rule into `./.github/copilot-instructions.md`. Reload VS Code, open Copilot Chat in **agent mode**, and start the `memoranexus` MCP server from the chat's tools menu.

Connect to your own server with `--api-url http://localhost:8888` (no token needed for an open local server). If `mcp.json` has comments, `init` prints the snippet to paste instead — or run `memoranexus-copilot init --print-only` anytime.

## Commands

| Command | Description |
| --- | --- |
| `memoranexus-copilot init` | Add the MCP server + recall/retain rule |
| `memoranexus-copilot status` | Show whether the server + rule are configured |
| `memoranexus-copilot uninstall` | Remove the server + rule |

See the [package README](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/github-copilot) for full configuration options.
