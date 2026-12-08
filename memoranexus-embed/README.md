# memoranexus-embed

MemoraNexus embedded CLI - local memory operations with automatic daemon management.

This package provides a simple CLI for storing and recalling memories using MemoraNexus's memory engine. It automatically manages a background daemon for fast operations - no manual server setup required.

## How It Works

`memoranexus-embed` uses a background daemon architecture for optimal performance:

1. **First command**: Automatically starts a local daemon (first run downloads dependencies and loads ML models - can take 1-3 minutes)
2. **Subsequent commands**: Near-instant responses (~1-2s) since daemon is already running
3. **Daemon lifetime**: The daemon stays running until stopped; the legacy idle-timeout argument is ignored

The daemon runs on `localhost:8888` and uses an embedded PostgreSQL database (pg0) - everything stays local on your machine.

## Installation

The MemoraNexus Python package is not published. On Linux or macOS, create a dedicated environment and install the CLI from this repository checkout:

```bash
# Run from the repository root. Third-party dependencies may need to be downloaded.
python -m venv .venv-embed
source .venv-embed/bin/activate
pip install -e ./memoranexus-embed
memoranexus-embed --help
```

The API and console are resolved from the local checkout or installed components. The console's standalone build must be prepared before starting it. Automatic project-package downloads are disabled by default. If a trusted registry is configured in the future, set `MEMORANEXUS_EMBED_ALLOW_PACKAGE_DOWNLOAD=1` to enable the versioned `uvx` / `npx` fallback.

## Quick Start

```bash
# Interactive setup (configures default profile)
memoranexus-embed configure

# Or set your LLM API key manually
export OPENAI_API_KEY=sk-...

# Store a memory (bank_id = "default")
memoranexus-embed memory retain default "User prefers dark mode"

# Recall memories
memoranexus-embed memory recall default "What are user preferences?"
```

All commands use the "default" profile unless you specify a different one with `--profile` or `MEMORANEXUS_EMBED_PROFILE`.

## Commands

### configure

Configure the default profile or create/update named profiles:

```bash
# Interactive setup for default profile
memoranexus-embed configure

# Create/update named profile with single command
memoranexus-embed configure --profile my-app \
  --env MEMORANEXUS_API_LLM_PROVIDER=openai \
  --env MEMORANEXUS_API_LLM_API_KEY=sk-xxx

# Create/update named profile interactively
memoranexus-embed configure --profile staging
```

This will:
- Let you choose an LLM provider (OpenAI, Groq, Google, Ollama, GitHub Copilot)
- Configure credentials when the provider requires them
- Set the model
- Start the daemon with your configuration

### memory retain

Store a memory:

```bash
memoranexus-embed memory retain default "User prefers dark mode"
memoranexus-embed memory retain default "Meeting on Monday" --context work
memoranexus-embed memory retain myproject "API uses JWT authentication"
```

### memory recall

Search memories:

```bash
memoranexus-embed memory recall default "user preferences"
memoranexus-embed memory recall default "upcoming events"
```

Use `-o json` for JSON output:
```bash
memoranexus-embed memory recall default "user preferences" -o json
```

### memory reflect

Get contextual answers that synthesize multiple memories:

```bash
memoranexus-embed memory reflect default "How should I set up the dev environment?"
```

### bank list

List all memory banks:

```bash
memoranexus-embed bank list
```

### profile

Manage configuration profiles:

```bash
# List all profiles with status
memoranexus-embed profile list

# Show current active profile
memoranexus-embed profile show

# Set active profile (persists across commands)
memoranexus-embed profile set-active my-app

# Clear active profile (revert to default)
memoranexus-embed profile set-active --none

# Delete a profile
memoranexus-embed profile delete my-app
```

### daemon

Manage the background daemon:

```bash
memoranexus-embed daemon status    # Check if daemon is running
memoranexus-embed daemon start     # Start the daemon
memoranexus-embed daemon stop      # Stop the daemon
memoranexus-embed daemon logs      # View last 50 lines of logs
memoranexus-embed daemon logs -f   # Follow logs in real-time
memoranexus-embed daemon logs -n 100  # View last 100 lines
```

## Configuration

### Interactive Setup

Run `memoranexus-embed configure` for a guided setup that saves to `~/.memoranexus/embed`.

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `MEMORANEXUS_EMBED_PROFILE` | Profile name to use (overrides active profile) | None (uses default profile) |
| `MEMORANEXUS_API_LLM_API_KEY` | LLM API key (or use `OPENAI_API_KEY`); required only when the selected provider uses an API key | Provider-dependent |
| `MEMORANEXUS_API_LLM_PROVIDER` | LLM provider (`openai`, `groq`, `gemini`, `ollama`, `github-copilot`) | `openai` |
| `MEMORANEXUS_API_LLM_MODEL` | LLM model | `gpt-4o-mini` |
| `MEMORANEXUS_EMBED_API_URL` | Use external API server instead of starting local daemon | None (starts local daemon) |
| `MEMORANEXUS_EMBED_API_TOKEN` | Authentication token for external API (sent as Bearer token) | None |
| `MEMORANEXUS_EMBED_API_DATABASE_URL` | Database URL for daemon (`MEMORANEXUS_API_DATABASE_URL` is used when this is unset) | `pg0://memoranexus-embed` |
| `MEMORANEXUS_EMBED_DAEMON_LOG_MAX_BYTES` | Rotate the daemon log at startup at this size; `0` disables rotation | `10485760` (10 MiB) |
| `MEMORANEXUS_EMBED_DAEMON_LOG_BACKUP_COUNT` | Retained backups; `0` truncates a full log at startup | `3` |
| `MEMORANEXUS_EMBED_UI_STARTUP_TIMEOUT` | Longest `ui start` waits for the UI to answer, in seconds. It fails sooner if the UI process exits. The first start downloads the UI package (~80 MB) | `600` |

The size is checked only when a daemon starts, so a single uninterrupted run is never truncated and can
grow past `MAX_BYTES` — and at the next start that whole file is kept as the first backup. Retained size
is therefore around `MAX_BYTES × (BACKUP_COUNT + 1)` (40 MiB by default) only for daemons that restart
regularly; a daemon left running for weeks keeps whatever it wrote. Restart it, or lower
`MEMORANEXUS_EMBED_DAEMON_IDLE_TIMEOUT`, to keep the bound meaningful.

**Using an External API Server:**

To connect to an existing MemoraNexus API server instead of starting the local daemon:

```bash
export MEMORANEXUS_EMBED_API_URL=http://your-server:8000
export MEMORANEXUS_EMBED_API_TOKEN=your-api-token  # Optional, if API requires auth
memoranexus-embed memory recall default "query"
```

**Custom Database:**

To use an external PostgreSQL database instead of the embedded pg0 database (useful when running as root or in containerized environments):

```bash
export MEMORANEXUS_EMBED_API_DATABASE_URL=postgresql://user:password@localhost:5432/dbname
memoranexus-embed daemon start
```

**Note:** All banks share a single database. Bank isolation happens within the database via the `bank_id` parameter passed to CLI commands.

### Configuration Profiles

Profiles let you maintain multiple independent configurations (e.g., different API endpoints, LLM providers, or projects). Each profile runs its own daemon on a unique port (8889-9888).

**The Default Profile:**

When you run `memoranexus-embed configure` without specifying a profile, it configures the "default" profile. This uses the backward-compatible configuration at `~/.memoranexus/embed` and runs on port 8888.

**Creating Named Profiles:**

```bash
# Create a profile with single command
memoranexus-embed configure --profile my-app \
  --env MEMORANEXUS_API_LLM_PROVIDER=openai \
  --env MEMORANEXUS_API_LLM_API_KEY=sk-xxx \
  --env MEMORANEXUS_API_LLM_MODEL=gpt-4o-mini

# Create a profile interactively
memoranexus-embed configure --profile staging
```

**Using Profiles:**

```bash
# Option 1: Environment variable (recommended for apps)
MEMORANEXUS_EMBED_PROFILE=my-app memoranexus-embed memory retain default "text"

# Option 2: CLI flag
memoranexus-embed --profile my-app memory recall default "query"

# Option 3: Set as active (persists across commands)
memoranexus-embed profile set-active my-app
memoranexus-embed memory recall default "query"  # Uses my-app profile

# Clear active profile (revert to default)
memoranexus-embed profile set-active --none
```

**Profile Management:**

```bash
# List all profiles with status
memoranexus-embed profile list

# Show active profile
memoranexus-embed profile show

# Delete a profile
memoranexus-embed profile delete my-app
```

**Profile Resolution Priority:**
1. `MEMORANEXUS_EMBED_PROFILE` environment variable (highest)
2. `--profile` CLI flag
3. Active profile from `~/.memoranexus/active_profile` file
4. Default profile (lowest)

**Note:** If a profile is specified but doesn't exist, the command will fail with an error. Profiles must be explicitly created using `memoranexus-embed configure --profile <name>`.

### Files

**Default Profile:**
| Path | Description |
|------|-------------|
| `~/.memoranexus/embed` | Configuration file for default profile |
| `~/.memoranexus/daemon.log` | Daemon logs for default profile |
| `~/.memoranexus/daemon.lock` | Daemon lock file (PID) for default profile |

**Named Profiles:**
| Path | Description |
|------|-------------|
| `~/.memoranexus/profiles/<name>.env` | Configuration file for profile |
| `~/.memoranexus/profiles/<name>.log` | Daemon logs for profile |
| `~/.memoranexus/profiles/<name>.lock` | Daemon lock file (PID) for profile |
| `~/.memoranexus/profiles/metadata.json` | Profile metadata (ports, timestamps) |
| `~/.memoranexus/active_profile` | Active profile name (when set with `profile set-active`) |

## Use with AI Coding Assistants

This CLI is designed to work with AI coding assistants like Claude Code, Cursor, and Windsurf. The hosted skill installer is not configured; inspect the source under `skills/` and `memoranexus-integrations/coding-agents/` and configure an agent using artifacts you build and control.

## Troubleshooting

**Daemon won't start:**
```bash
# Check logs for errors
memoranexus-embed daemon logs

# Stop any stuck daemon and restart
memoranexus-embed daemon stop
memoranexus-embed daemon start
```

**Slow first command:**
This is expected - the first command needs to download dependencies, start the daemon, and load ML models. First run can take 1-3 minutes depending on network speed. Subsequent commands will be fast (~1-2s).

**Change configuration:**
```bash
# Re-run configure (automatically restarts daemon)
memoranexus-embed configure
```

## License

Apache 2.0
