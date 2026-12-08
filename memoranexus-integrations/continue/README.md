> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.

# memoranexus-continue

[Continue.dev](https://continue.dev) integration for [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) — persistent long-term memory for your coding assistant.

Continue has no plugin hook that runs before a message is sent, but it does
support two native extension points that this integration uses:

1. **HTTP context provider** — type `@memoranexus <query>` (or a bare `@memoranexus`)
   in chat and relevant memory is recalled and injected into the model's context
   **at query time**. This package ships a tiny adapter server that implements
   Continue's HTTP context-provider contract on top of MemoraNexus recall.
2. **MCP server + rules** (optional) — wire the MemoraNexus MCP server into
   Continue's agent mode for `retain`/`recall`/`reflect` tools, with a rules file
   that tells the agent to recall automatically.

## Prerequisites

- A running MemoraNexus instance you operate ([self-hosted setup](https://github.com/CalmBuilder/MemoraNexus#quick-start)); no managed cloud is configured.
- Continue (VS Code or JetBrains extension)
- Python 3.10+

## Installation

```bash
pip install memoranexus-continue
```

## Quick start (HTTP context provider)

**1. Run the adapter**, pointing it at your MemoraNexus instance and bank:

```bash
export MEMORANEXUS_API_KEY=example-api-key          # omit if the server does not require authentication
export MEMORANEXUS_API_URL=http://localhost:8888  # default: local server
export MEMORANEXUS_CONTINUE_BANK_ID=my-project

memoranexus-continue            # serves on 127.0.0.1:8123
```

**2. Register it** in Continue's `config.yaml` (`~/.continue/config.yaml` or a
workspace `.continue` block):

```yaml
context:
  - provider: http
    params:
      url: "http://127.0.0.1:8123/"
      title: memoranexus
      displayTitle: MemoraNexus
      description: Recall long-term memory from MemoraNexus
```

**3. Use it.** In Continue chat, type `@memoranexus` (optionally followed by what
you want to recall) and the matching memories are added to the model's context.

The adapter receives Continue's request (`{query, fullInput, options, workspacePath}`),
recalls from MemoraNexus, and returns context items shaped `{name, description, content}` —
exactly what Continue expects.

### Per-request bank override

The configured `MEMORANEXUS_CONTINUE_BANK_ID` is the default. A request may target
a different bank by sending `options.bankId`:

```yaml
context:
  - provider: http
    params:
      url: "http://127.0.0.1:8123/"
      options:
        bankId: another-bank
```

## Optional: automatic recall via MCP + rules

For hands-off recall/retain in **agent mode**, point Continue at the MemoraNexus
MCP server and add a rule telling the agent to call it. Example assets are in
[`examples/.continue/`](./examples/.continue):

- [`examples/.continue/mcpServers/memoranexus.yaml`](./examples/.continue/mcpServers/memoranexus.yaml) — the MCP server block
- [`examples/.continue/rules/memoranexus.md`](./examples/.continue/rules/memoranexus.md) — "always recall first" rule

## Configuration

| Env var | Description | Default |
| --- | --- | --- |
| `MEMORANEXUS_API_KEY` | MemoraNexus API key | _(none; required for Cloud)_ |
| `MEMORANEXUS_API_URL` | MemoraNexus API URL | `http://localhost:8888` |
| `MEMORANEXUS_CONTINUE_BANK_ID` | Default memory bank to recall against | _(none)_ |
| `MEMORANEXUS_CONTINUE_HOST` | Adapter bind host | `127.0.0.1` |
| `MEMORANEXUS_CONTINUE_PORT` | Adapter listen port | `8123` |

These can also be set programmatically via `configure(...)`. See `memoranexus-continue --help`
for CLI flags.

## Development

```bash
uv sync
uv run pytest tests -v -m 'not requires_real_llm'   # deterministic suite
uv run pytest tests -v -m requires_real_llm          # gated live E2E (needs a MemoraNexus server)
```

## License

MIT
