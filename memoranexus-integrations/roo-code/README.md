> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.

# memoranexus-roo-code

Persistent long-term memory for [Roo Code](https://github.com/RooVetGit/Roo-Code) via [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus).

Run the installer once and every Roo Code session automatically recalls past context before tasks and retains learnings after.

## What It Does

- **Before each task** — Roo Code recalls relevant memories from MemoraNexus and includes them as context
- **During a task** — agents can store important decisions and discoveries immediately via `retain`
- **After each task** — agents summarize and retain what was accomplished for future sessions

## Prerequisites

> **Deployment:** No MemoraNexus hosted service or signup is configured. Use a server you operate.

**Self-hosting alternative** — run MemoraNexus locally:

```bash
pip install memoranexus-all
export MEMORANEXUS_API_LLM_API_KEY=your-openai-key
memoranexus-api  # starts on http://localhost:8888
```

## Installation

```bash
pip install memoranexus-roo-code
```

Then, from your project directory:

```bash
memoranexus-roo-code install
```

Or with a custom API URL:

```bash
memoranexus-roo-code install --api-url https://my-memoranexus.example.com
```

Install globally (applies to all projects):

```bash
memoranexus-roo-code install --global
```

This writes two files:
- `.roo/mcp.json` — registers the MemoraNexus MCP server with Roo Code
- `.roo/rules/memoranexus-memory.md` — rules injected into every system prompt

## How It Works

```
New task starts
  └─ Roo Code rules instruct agent to call recall
       └─ Relevant memories injected into context

Agent working…
  └─ retain stores decisions/discoveries immediately

Task ends
  └─ Roo Code rules instruct agent to call retain with summary
       └─ Summary stored for future sessions
```

MemoraNexus exposes `recall` and `retain` as MCP tools via its built-in `/mcp` endpoint. The rules file in `.roo/rules/` tells Roo Code when to call them.

## Configuration

The installer writes to `.roo/mcp.json`:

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

To change the API URL after installation, edit `.roo/mcp.json` directly or re-run the installer:

```bash
memoranexus-roo-code install --api-url https://new-url.example.com
```

## Verifying Setup

1. Start MemoraNexus (`memoranexus-api` or MemoraNexus Cloud)
2. Open Roo Code in your project
3. Check **Settings → MCP Servers** — `memoranexus` should show as connected
4. Start a task — you should see `recall` called automatically

## Development

```bash
uv sync
uv run pytest tests/ -v
```
