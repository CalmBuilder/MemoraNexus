> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.

# memoranexus-aider

Persistent long-term memory for [Aider](https://aider.chat), powered by [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus).

`memoranexus-aider` is a drop-in wrapper for the `aider` command. It **recalls
relevant project memory before each session** (injected into Aider's context via
a read-only file) and **retains the session transcript afterwards** — so every
Aider session starts with what you've learned before and saves what it learns
for next time. Memory is scoped **per git repo**.

## How it works

Aider has no MCP client or per-prompt hook, but it does load **read-only context
files** and writes a **chat-history file**. The wrapper uses both:

- **Recall (before):** queries MemoraNexus, writes the results to
  `.aider.memoranexus-memory.md`, and launches `aider --read .aider.memoranexus-memory.md …`
  so the memory is in context. If you run `aider -m "fix the auth bug"`, that
  message is used as the recall query; otherwise a general project-context query.
- **Retain (after):** when Aider exits, the wrapper reads the slice of the
  chat-history file written during the session and retains it to the repo's bank.

Recall is once per session (Aider can't be hooked mid-conversation), which fits
its session-oriented workflow.

## Install

```bash
pip install memoranexus-aider          # also needs aider installed: pip install aider-chat
export MEMORANEXUS_API_TOKEN=example-api-key    # omit for an open self-hosted server
```

## Usage

Use it exactly like `aider` — all arguments pass straight through:

```bash
memoranexus-aider                         # interactive, project memory loaded
memoranexus-aider -m "add retry logic"    # one-shot; recall uses the message
memoranexus-aider src/app.py tests/       # any aider args
```

Connect to your own server
with `MEMORANEXUS_API_URL=http://localhost:8888`.

## Configuration

Settings come from `~/.memoranexus/aider.json` or environment variables:

| Setting | Env var | Default |
| --- | --- | --- |
| API URL | `MEMORANEXUS_API_URL` | `http://localhost:8888` |
| API token | `MEMORANEXUS_API_TOKEN` | _(none; required for Cloud)_ |
| Bank id | `MEMORANEXUS_AIDER_BANK_ID` | _(git repo name)_ |
| Auto-recall | `MEMORANEXUS_AIDER_AUTO_RECALL` | `true` |
| Auto-retain | `MEMORANEXUS_AIDER_AUTO_RETAIN` | `true` |
| Aider command | `MEMORANEXUS_AIDER_COMMAND` | `aider` |

The bank defaults to the git repo name so a project's memory is shared with the
other MemoraNexus editor integrations on the same repo.

## Development

```bash
uv sync
uv run pytest tests -v -m 'not requires_real_llm'   # deterministic suite
uv run pytest tests -v -m requires_real_llm          # gated live retain/recall
```

## License

MIT
