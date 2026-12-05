---
sidebar_position: 5
---

> **Package availability:** MemoraNexus-branded packages are not currently published. Package-manager installation commands on this page are historical examples and should not be run until a trusted release is configured. Use the source in this repository; on supported Linux systems, start the server from the repository root with `./app.sh start`. Individual integrations require separate validation.

# Daemon CLI (memoranexus-embed)

Zero-configuration local memory system with automatic daemon management. Perfect for development, prototyping, and single-user applications.

## Overview

`memoranexus-embed` is a zero-configuration SDK that wraps the MemoraNexus API and PostgreSQL database into a single auto-managed local daemon. It's designed for development, prototyping, and single-user applications where you want memory capabilities without infrastructure overhead.

**How it works:**

1. **First command triggers startup**: When you run any `memoranexus-embed` command, it checks if a local daemon is running
2. **Auto-daemon management**: If no daemon exists, it automatically spawns `memoranexus-api --daemon` in the background
3. **Embedded database**: The daemon uses `pg0` (embedded PostgreSQL) — no separate database installation required
4. **Command forwarding**: Your command is forwarded to the local daemon via HTTP (localhost:8888)
5. **Auto-shutdown**: After 5 minutes of inactivity (configurable), the daemon gracefully shuts down to free resources

**Key features:**

- **Zero setup** — One `configure` command and you're ready
- **Automatic lifecycle** — Daemon starts on-demand and is shared by every client
- **Isolated storage** — Each bank gets its own embedded PostgreSQL database
- **Local-only** — Binds to `127.0.0.1:8888`, not accessible from network
- **Production-grade engine** — Uses the same memory engine as the full API service

Think of it as SQLite for long-term memory — all the power of MemoraNexus without managing servers.

## Installation

Install via `uvx` (recommended - always latest version):

```bash
# Run directly without installation
uvx memoranexus-embed@latest configure

# Or use pipx for persistent installation
pipx install memoranexus-embed
```

## Quick Start

### 1. Configure

```bash
# Interactive configuration
memoranexus-embed configure

# Or non-interactive via environment variables
export MEMORANEXUS_API_LLM_PROVIDER=openai
export MEMORANEXUS_API_LLM_API_KEY=sk-xxxxxxxxxxxx
export MEMORANEXUS_API_LLM_MODEL=gpt-4o-mini
memoranexus-embed configure
```

Configuration is saved to `~/.memoranexus/embed`:

```bash
MEMORANEXUS_API_LLM_PROVIDER=openai
MEMORANEXUS_API_LLM_MODEL=gpt-4o-mini
MEMORANEXUS_API_LLM_API_KEY=sk-xxxxxxxxxxxx

# Daemon settings (macOS: force CPU to avoid MPS/XPC issues)
MEMORANEXUS_API_EMBEDDINGS_LOCAL_FORCE_CPU=1
MEMORANEXUS_API_RERANKER_LOCAL_FORCE_CPU=1
```

### 2. Use Memory Operations

```bash
# Store a memory
memoranexus-embed memory retain default "User prefers dark mode"

# Query memories
memoranexus-embed memory recall default "user preferences"

# Reasoning with memory
memoranexus-embed memory reflect default "What color scheme should I use?"
```

The daemon starts automatically on first use!

### 3. Open the Control Center (optional)

Use the local control center when you want a browser-based configuration wizard and daemon supervisor:

```bash
# Launch the control center and open the browser
memoranexus-embed control start

# Or use the browser wizard instead of terminal prompts during setup
memoranexus-embed configure --ui
```

The control center listens on localhost only (`http://localhost:7878` by default) and prints a tokenized URL. It stores the local access token at `~/.memoranexus/control.token` and writes logs to `~/.memoranexus/control.log`.

```bash
# Pick a different control-center port for this launch
memoranexus-embed control start --port 7879

# Start without opening a browser automatically
memoranexus-embed control start --no-open

# Check, inspect, or stop the control center
memoranexus-embed control status
memoranexus-embed control logs -f
memoranexus-embed control stop
```

The control center runs as a separate process from the memory daemon. Stopping or restarting the control center does not stop a running daemon.

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `MEMORANEXUS_API_LLM_API_KEY` | **Required**. API key for LLM provider | - |
| `MEMORANEXUS_API_LLM_PROVIDER` | LLM provider: `openai`, `anthropic`, `gemini`, `groq`, `minimax`, `ollama` | `openai` |
| `MEMORANEXUS_API_LLM_MODEL` | Model name | `gpt-5-nano` |
| `MEMORANEXUS_EMBED_DAEMON_LOG_MAX_BYTES` | Rotate the daemon log at startup when it reaches this size; `0` disables rotation | `10485760` (10 MiB) |
| `MEMORANEXUS_EMBED_DAEMON_LOG_BACKUP_COUNT` | Retained backups; `0` truncates a full log at startup | `3` |
| `MEMORANEXUS_EMBED_UI_STARTUP_TIMEOUT` | Longest `ui start` waits for the UI to answer, in seconds. It fails sooner if the UI process exits. The first start downloads the UI package (~80 MB) | `600` |
| `MEMORANEXUS_EMBED_CONTROL_PORT` | Default port for `memoranexus-embed control start` | `7878` |

The size is checked only when a daemon starts, so a single uninterrupted run is never truncated and can
grow past `MAX_BYTES` — and at the next start that whole file is kept as the first backup. Retained size
is therefore around `MAX_BYTES × (BACKUP_COUNT + 1)` (40 MiB by default) only for daemons that restart
regularly; a daemon left running for weeks keeps whatever it wrote. Restart it to keep the bound
meaningful.

**Provider Examples:**

```bash
# OpenAI
export MEMORANEXUS_API_LLM_PROVIDER=openai
export MEMORANEXUS_API_LLM_API_KEY=sk-xxxxxxxxxxxx
export MEMORANEXUS_API_LLM_MODEL=gpt-4o

# Groq (fast inference)
export MEMORANEXUS_API_LLM_PROVIDER=groq
export MEMORANEXUS_API_LLM_API_KEY=gsk_xxxxxxxxxxxx
export MEMORANEXUS_API_LLM_MODEL=llama-3.3-70b-versatile

# Anthropic
export MEMORANEXUS_API_LLM_PROVIDER=anthropic
export MEMORANEXUS_API_LLM_API_KEY=sk-ant-xxxxxxxxxxxx
export MEMORANEXUS_API_LLM_MODEL=claude-sonnet-4-20250514
```

## Daemon Management

The daemon runs until you stop it — it never exits on its own, so a long retain, reflect or
consolidation is never cut short.

### Daemon Commands

```bash
# Check daemon status
memoranexus-embed daemon status

# View daemon logs in real-time
memoranexus-embed daemon logs -f

# Stop daemon manually
memoranexus-embed daemon stop
```

### Reclaiming Disk Space

When the daemon is launched with `uvx` (the default for the npm package and the editor plugins), every MemoraNexus version it has run keeps its own cached Python environment — around 1.5 GB each — and these are not removed automatically. If disk space gets tight, stop the daemon before clearing the cache: unused entries can only be reclaimed while no daemon is running.

```bash
memoranexus-embed daemon stop
uv cache prune
memoranexus-embed daemon status   # starts fresh on the current version
```

### Control Center Commands

```bash
# Start or reuse the local browser control center
memoranexus-embed control start

# Check whether it is running
memoranexus-embed control status

# View control-center logs
memoranexus-embed control logs -f

# Stop the control-center process
memoranexus-embed control stop
```

## Commands

All memory operations follow the same interface as the CLI:

### Retain (Store Memory)

```bash
memoranexus-embed memory retain <bank_id> "content"

# With context
memoranexus-embed memory retain <bank_id> "content" --context "source information"

# Background processing
memoranexus-embed memory retain <bank_id> "content" --async
```

### Recall (Search)

```bash
memoranexus-embed memory recall <bank_id> "query"

# With budget control
memoranexus-embed memory recall <bank_id> "query" --budget high

# Show trace
memoranexus-embed memory recall <bank_id> "query" --trace
```

### Reflect (Generate Response)

```bash
memoranexus-embed memory reflect <bank_id> "prompt"

# With additional context
memoranexus-embed memory reflect <bank_id> "prompt" --context "additional info"
```

### Bank Management

```bash
# List all banks
memoranexus-embed bank list

# View bank stats
memoranexus-embed bank stats <bank_id>

# Set bank name
memoranexus-embed bank name <bank_id> "My Assistant"

# Set bank mission
memoranexus-embed bank mission <bank_id> "I am a helpful AI assistant"
```

## Troubleshooting

### Daemon Won't Start

Check the daemon logs:

```bash
memoranexus-embed daemon logs
# Or watch in real-time
memoranexus-embed daemon logs -f
```

Common issues:
- **Missing API key**: Set `MEMORANEXUS_API_LLM_API_KEY`
- **Port conflict**: Another service using port 8888
- **Permissions**: Check `~/.memoranexus/` directory permissions

### Daemon Exits Immediately

The daemon never stops itself, so an exit is a crash or a failed startup. Check the log:

```bash
memoranexus-embed daemon status
tail -n 100 ~/.memoranexus/daemon.log
```

### Reset Configuration

```bash
# Remove config file and reconfigure
rm ~/.memoranexus/embed
memoranexus-embed configure
```

## When to Use

**Perfect for:**
- Development and prototyping
- Single-user applications
- Local-first tools
- Quick experiments with MemoraNexus

**Not suitable for:**
- Production multi-user deployments
- Network-accessible services
- High-availability requirements
- Multi-tenant applications

For production deployments, use the [API Service](../developer/services.md) with external PostgreSQL instead.
