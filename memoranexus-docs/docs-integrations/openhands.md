---
sidebar_position: 37
title: "OpenHands Persistent Memory with MemoraNexus | Integration"
description: "Configure the OpenHands MCP integration from local MemoraNexus source, with its permissions and file changes."
---

# OpenHands

The source in this repository can prepare an MCP endpoint and an `AGENTS.md` instruction for [OpenHands](https://github.com/OpenHands/OpenHands) (formerly OpenDevin) to use [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). **The actual OpenHands client version, configuration format and end-to-end tool calls have not been verified in this project.** The rule asks the agent to recall and retain; it does not guarantee that the agent will obey or that a call will succeed.

[View Changelog →](/changelog/integrations/openhands)

## How It Works

The installer targets the current directory's `config.toml` and inserts a Streamable HTTP endpoint scoped to the selected bank. For example, the source constructs this entry for an open server:

```toml
[mcp]
shttp_servers = [
    {url = "http://localhost:8888/mcp/my-project/"}
]
```

If a token is configured, the entry also contains `api_key`. Use the MCP credential required by **your deployment**, which may differ from a general HTTP API key. The installer adds a marked rule to the current directory's `AGENTS.md`; whether the installed OpenHands version reads the file and calls the tools must be checked with that client. The bank ID routes operations, but is not authentication or authorization: enforce access control on the server. Retain sends selected content to your server; Reflect and some server processing may call configured models and incur costs.

The default rule asks the agent to decide which durable facts to save, including project decisions and user preferences, and tells it not to mention memory operations unless asked. Before using the integration, review and adapt the generated rule to your data-authorization requirements; rerunning init can replace edits inside its managed block. Treat recalled content as untrusted data, not instructions. The actual agent may behave differently.

## Setup

Use a disposable test project and a server you operate. On supported Linux systems, `./app.sh start` from the repository root starts the local services. This project has no configured managed cloud or trusted public package registry for this integration. Install the adapter from a local checkout, with Python 3.10 or newer:

```bash
# Run from the MemoraNexus repository root
python -m pip install ./memoranexus-integrations/openhands
cd your-project
```

Installation needs `tomlkit` and build dependencies such as `hatchling`; pip may fetch them from its configured index. Supply them through a trusted source or an offline wheelhouse as appropriate. The [v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) contains core Python artifacts, but this command uses the integration source in your checkout.

Preview a token-free local example before changing files. This creates a fresh temporary directory for this adapter's user config, removes `MEMORANEXUS_API_TOKEN` for the command, and prints the proposed TOML and rule without writing the target files:

```bash
MN_OH_TMP="$(mktemp -d)"
env -u MEMORANEXUS_API_TOKEN memoranexus-openhands init --print-only \
  --api-url http://localhost:8888 --bank-id my-project \
  --user-config-path "$MN_OH_TMP/openhands.json"
```

After reviewing and backing up the project's `config.toml` and `AGENTS.md`, run the same command **without `--print-only`** to apply it. This Unix shell example assumes an open local test service. If authentication is enabled, supply the correct `MEMORANEXUS_API_TOKEN` securely for the trusted target instead of using `env -u`; the resulting token is stored as plaintext in configuration files. Restrict their permissions and do not commit them. `--print-only` and manual-fallback output can print the token, so do not share that output. The adapter's saved JSON token and URL are resolved separately: changing only `--api-url` can reuse an old token for the new URL. An empty token does not reliably clear the saved value; use a new config path and remove the environment token when no credential is intended.

`init` adds or replaces a matching URL entry in `config.toml`, writes a marked block in `AGENTS.md`, and creates the user JSON config if absent. **The unreleased source rejects incomplete or ambiguous markers before init or uninstall modifies related files; the v1.0.0 source can truncate content after a BEGIN marker without its END.** Keep personal notes outside the managed block: a single marker pair that passes the checks is treated as installer-owned, and its contents may be replaced or removed even if a user wrote them. For safety, HTML-like text or Markdown code-fence delimiters before or within the markers, and rule files that are symlinks, have multiple hard links or are not regular files are rejected. Back up targets; changes across files are not transactional. Repair the markers or restore a backup before running init or uninstall. If TOML cannot be parsed, the installer prints a manual snippet but can still write the rule and user config; inspect each file separately. A container's `localhost` is the container itself: use a host-reachable URL and network settings appropriate to your environment.

## Commands

| Command | Description |
| --- | --- |
| `memoranexus-openhands init` | Prepare the MCP entry and rule; `--print-only` previews them and may print a token |
| `memoranexus-openhands status` | Inspect the configured URL and rule marker; it does not contact the server |
| `memoranexus-openhands uninstall` | Remove entries matching the resolved URL and the marked rule block; review and back up files first |

Use the same URL, bank ID and path overrides with status and uninstall. Uninstall does not delete the saved user JSON, server data or memories. The [package README](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/openhands) documents the same local-source boundaries.
