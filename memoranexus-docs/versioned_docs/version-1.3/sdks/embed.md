---
sidebar_position: 5
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

# Daemon CLI (memoranexus-embed)

:::warning Historical archive and component downloads
This inherited page records historical documentation; its runtime has not been verified and it does not describe a MemoraNexus release. The v1.0.0 wheel and current source prefer usable local API/console components. If one is missing, they report an error by default; setting `MEMORANEXUS_EMBED_ALLOW_PACKAGE_DOWNLOAD=1` explicitly permits the `uvx` API or `npx` console fallback. The launcher does not check whether the configured or default package source is trustworthy; verify it yourself before opting in. Project public registries are not configured, and dependencies or model files may still need separate downloads. Do not infer that historical runtimes have the same behavior; see the [current Daemon CLI documentation](/sdks/embed). The descriptions below of `--daemon`, local-only access, a five-minute idle exit and a separate database per bank are historical claims, not current guarantees. The v1.0.0 launcher and current source start the API without passing `--daemon`; the current API daemon defaults to loopback but a host override can change it, and `ui start` defaults to `0.0.0.0`. The current API ignores the legacy idle timeout; banks in the same profile share that profile's default database.
:::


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

:::warning Before configuring
In the current implementation, non-interactive `configure` rewrites the default profile configuration from the environment, so settings not supplied can be lost. Interactive configuration can also rewrite the default profile or create a named one, and can stop and restart the selected daemon. Confirm the target profile and running processes, and securely back up the relevant configuration before proceeding. Values such as `sk-xxxxxxxxxxxx` below are placeholders; do not use them as real credentials.
:::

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

Set the shell variable `MN_TEST_BANK_ID` to a unique, disposable test bank you are authorized to use, and verify its ownership before running the examples. An ID selects a bank; it does not grant or prove authorization. The examples can retain data or update bank settings, and model calls may incur charges. `bank list` can show other banks visible to the caller. The memory and bank examples are guarded: each skips its CLI calls when the variable is empty. Configuration and daemon-management commands are not guarded by this variable.


```bash
if [ -n "${MN_TEST_BANK_ID:-}" ]; then
  # Store a memory
  memoranexus-embed memory retain "$MN_TEST_BANK_ID" "User prefers dark mode"

  # Query memories
  memoranexus-embed memory recall "$MN_TEST_BANK_ID" "user preferences"

  # Reasoning with memory
  memoranexus-embed memory reflect "$MN_TEST_BANK_ID" "What color scheme should I use?"
else
  printf '%s\n' 'Set MN_TEST_BANK_ID to an authorized disposable bank first.' >&2
fi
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
| `MEMORANEXUS_EMBED_UI_STARTUP_TIMEOUT` | Historical description: maximum seconds `ui start` waits for the UI to answer; deployed versions may differ. See the component availability note above. | `600` |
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

The above is an unverified historical description; cache sizes vary. Before stopping a daemon, check that the selected profile is the one you intend to stop. `uv cache prune` affects the shared uv cache, not only MemoraNexus; check other uv users before running it. In current source, `daemon status` only checks status; it does not start the daemon as the historical comment below suggests.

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
if [ -n "${MN_TEST_BANK_ID:-}" ]; then
  memoranexus-embed memory retain "$MN_TEST_BANK_ID" "content"

  # With context
  memoranexus-embed memory retain "$MN_TEST_BANK_ID" "content" --context "source information"

  # Background processing
  memoranexus-embed memory retain "$MN_TEST_BANK_ID" "content" --async
else
  printf '%s\n' 'Set MN_TEST_BANK_ID to an authorized disposable bank first.' >&2
fi
```

### Recall (Search)

```bash
if [ -n "${MN_TEST_BANK_ID:-}" ]; then
  memoranexus-embed memory recall "$MN_TEST_BANK_ID" "query"

  # With budget control
  memoranexus-embed memory recall "$MN_TEST_BANK_ID" "query" --budget high

  # Show trace
  memoranexus-embed memory recall "$MN_TEST_BANK_ID" "query" --trace
else
  printf '%s\n' 'Set MN_TEST_BANK_ID to an authorized disposable bank first.' >&2
fi
```

### Reflect (Generate Response)

```bash
if [ -n "${MN_TEST_BANK_ID:-}" ]; then
  memoranexus-embed memory reflect "$MN_TEST_BANK_ID" "prompt"

  # With additional context
  memoranexus-embed memory reflect "$MN_TEST_BANK_ID" "prompt" --context "additional info"
else
  printf '%s\n' 'Set MN_TEST_BANK_ID to an authorized disposable bank first.' >&2
fi
```

### Bank Management

```bash
if [ -n "${MN_TEST_BANK_ID:-}" ]; then
  # List all banks
  memoranexus-embed bank list

  # View bank stats
  memoranexus-embed bank stats "$MN_TEST_BANK_ID"

  # Set bank name
  memoranexus-embed bank name "$MN_TEST_BANK_ID" "My Assistant"

  # Set bank mission
  memoranexus-embed bank mission "$MN_TEST_BANK_ID" "I am a helpful AI assistant"
else
  printf '%s\n' 'Set MN_TEST_BANK_ID to an authorized disposable bank first.' >&2
fi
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

This command deletes the default profile configuration, which may contain provider credentials and connection settings. Back it up securely first if needed; named profiles use separate configuration files. Verify the deployed version before acting.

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

For production deployments, use the [API Service](/developer/services) with external PostgreSQL instead.
