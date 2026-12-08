---
sidebar_position: 20
title: "Roo Code Persistent Memory with MemoraNexus | Integration"
description: "Add persistent long-term memory to Roo Code via MemoraNexus MCP. Auto-recalls relevant context before each task and retains learnings after — so every session builds on the last."
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


# Roo Code

Persistent long-term memory for [Roo Code](https://github.com/RooVetGit/Roo-Code) via [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). A one-command installer registers MemoraNexus's MCP server and injects custom rules that teach Roo to recall context before tasks and retain learnings after.

[View Changelog →](/changelog/integrations/roo-code)

## Quick Start

:::info Hosted service
A hosted service has not been configured. Use your own deployed endpoint.
:::

```bash
# Install the CLI
pip install memoranexus-roo-code

# Install the integration into your project (use a reachable server you operate)
memoranexus-roo-code install

# Restart Roo Code — memory is active
```

**Self-hosting alternative:**

```bash
# Start MemoraNexus locally first
pip install memoranexus-all
export MEMORANEXUS_API_LLM_API_KEY=your-openai-key
memoranexus-api

# Then install with the local URL
memoranexus-roo-code install --api-url http://localhost:8888
```

## How It Works

Roo Code has two primary extensibility mechanisms: **MCP servers** for tools and **custom rules** for system-prompt injection. This integration uses both.

```
New task starts
  └─ Rules file instructs Roo to call recall
       └─ Relevant memories injected into context automatically

Agent working…
  └─ Agent calls retain for significant decisions/discoveries

Task ends
  └─ Rules file instructs Roo to call retain with a summary
       └─ Summary stored for future sessions
```

The installer writes:
- **`.roo/mcp.json`** — registers MemoraNexus's `/mcp` endpoint as an MCP server, with `recall` and `retain` auto-approved
- **`.roo/rules/memoranexus-memory.md`** — instructions injected into every Roo system prompt

## Installation Options

### Project-local install (default)

Writes to `.roo/` in the current directory — memory is scoped to this project:

```bash
memoranexus-roo-code install
memoranexus-roo-code install --api-url http://localhost:8888  # local example
memoranexus-roo-code install --project-dir /path/to/project
```

### Global install

Writes to `~/.roo/` — applies to all projects:

```bash
memoranexus-roo-code install --global
```

## Configuration

The MCP entry written to `.roo/mcp.json`:

```json
{
  "mcpServers": {
    "memoranexus": {
      "type": "streamable-http",
      "url": "http://localhost:8888/mcp",
      "timeout": 30,
      "alwaysAllow": ["recall", "retain"]
    }
  }
}
```

To update the API URL after installation, re-run the installer or edit `.roo/mcp.json` directly.

## MCP Tools

MemoraNexus exposes two tools via its `/mcp` endpoint:

| Tool | Description |
|------|-------------|
| `recall` | Search memory for context relevant to a query |
| `retain` | Store content in memory immediately |

The rules file instructs Roo to call these automatically at task start and end. Agents can also call them explicitly mid-task.

## Verifying Setup

1. Start MemoraNexus and run the installer
2. Open Roo Code in your project
3. Check **Settings → MCP Servers** — `memoranexus` should show as connected
4. Start a task — you should see `recall` invoked in the tool call log

## Prerequisites

A running MemoraNexus instance:

**Hosted service:** Not configured. Use a server you operate.

**Self-hosted:**
```bash
pip install memoranexus-all
export MEMORANEXUS_API_LLM_API_KEY=your-api-key
memoranexus-api  # starts on http://localhost:8888
```
