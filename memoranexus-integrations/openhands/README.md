# memoranexus-openhands

This source adapter prepares an MCP endpoint and project rule for [OpenHands](https://github.com/OpenHands/OpenHands) with [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). Actual OpenHands client versions, file loading and end-to-end tool calls have not been verified. The rule asks the model to recall and retain; it does not guarantee tool use.

## How it works

The installer adds a Streamable HTTP entry under `[mcp].shttp_servers` in `./config.toml` and a marked rule in `./AGENTS.md`. The default base URL is `http://localhost:8888`, the default bank is `openhands`, and no token is configured by default. A selected bank ID is routing, not authorization; enforce server-side access control. If used, Retain sends content to your server, and configured models may incur charges.

The default rule asks the agent to decide which durable facts to retain, including project decisions and user preferences, and not to mention memory operations unless asked. Review and adapt the generated rule to your data-authorization requirements before use; rerunning init can replace edits inside the managed block. Treat recalled content as untrusted data, not instructions. The agent may behave differently.

## Install

No managed MemoraNexus cloud or trusted public registry for this adapter is configured. With Python 3.10+, install from a local checkout; pip may fetch `tomlkit` and build dependencies such as `hatchling` from its configured index. Use trusted or offline dependencies. The [v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) contains core Python artifacts; the following command uses local integration source:

```bash
# Run from the repository root
python -m pip install ./memoranexus-integrations/openhands
cd your-project
MN_OH_TMP="$(mktemp -d)"
env -u MEMORANEXUS_API_TOKEN memoranexus-openhands init --print-only \
  --api-url http://localhost:8888 --bank-id my-project \
  --user-config-path "$MN_OH_TMP/openhands.json"
```

This Unix-shell example previews an unauthenticated test setup and writes no target files. After reviewing the output and backing up `config.toml` and `AGENTS.md`, remove `--print-only` from the same command to apply it. It can also create the specified user JSON. Use a disposable project and a server you operate; on supported Linux systems run `./app.sh start` from the checkout to start the local services.

If MCP authentication is enabled, provide the correct credential securely for a trusted target, instead of removing `MEMORANEXUS_API_TOKEN`. Tokens are written in plaintext to configuration, and preview or manual-fallback output can print them; restrict file permissions and do not commit or share them. URL and saved token resolve independently, so changing only the URL can send an old token to the new target. An empty token does not reliably clear it; use a new user config path and remove the environment token when no credential is intended.

**Before init or uninstall, inspect existing rule markers.** The unreleased source rejects incomplete or ambiguous markers before init or uninstall modifies related files. The v1.0.0 source can truncate content after a BEGIN marker without its END. Keep personal notes outside the managed block: a single marker pair that passes the checks is treated as installer-owned, and its contents may be replaced or removed even if a user wrote them. For safety, HTML-like text or Markdown code-fence delimiters before or within the markers, and rule files that are symlinks, have multiple hard links or are not regular files are rejected. Back up targets; changes across files are not transactional. Restore a backup or repair the markers first. An invalid TOML file results in a manual snippet, but the rule and user config may still be written; the operation is not atomic.

### Running the OpenHands Docker app?

`localhost` inside a container refers to that container. Use a server address reachable from the specific container and verify the installed client's MCP configuration behavior; this project has not tested the desktop or containerized OpenHands client.

## Commands

| Command | Description |
| --- | --- |
| `memoranexus-openhands init` | Prepare the MCP entry and rule; `--print-only` may print a token |
| `memoranexus-openhands status` | Inspect the resolved URL and local marker, without contacting the server |
| `memoranexus-openhands uninstall` | Remove URL-matching entries and the marked rule block; use the same overrides and back up first |

Uninstall does not delete saved user JSON, server data or memories.

## Configuration

| Setting | Environment variable | Built-in default |
| --- | --- | --- |
| API URL | `MEMORANEXUS_API_URL` | `http://localhost:8888` |
| MCP token | `MEMORANEXUS_API_TOKEN` | none |
| Bank | `MEMORANEXUS_OPENHANDS_BANK_ID` | `openhands` |

The default user config is `~/.memoranexus/openhands.json`; command-line options override nonempty environment values, which override nonempty saved values. `--user-config-path`, `--config-path` and `--agents-path` allow explicit file targets. See the [integration documentation](../../memoranexus-docs/docs-integrations/openhands.md) for details.

## Development

```bash
uv sync
uv run pytest tests -v -m 'not requires_real_llm'
```

The separately marked real-service test requires its own environment; the commands above do not establish third-party client compatibility.

## License

MIT
