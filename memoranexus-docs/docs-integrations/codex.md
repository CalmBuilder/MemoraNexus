---
sidebar_position: 6
title: "Codex CLI and MemoraNexus | MCP and Migration Notes"
description: "Connect Codex CLI to a self-hosted MemoraNexus MCP server and understand the limits of the optional coding-agent migration."
---

> **Package and verification:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels, source archives and CLI binaries. This project has not configured a trusted public npm registry for `@memoranexus/coding-agents`. The source contains Codex support, but installing the plugin and its automatic memory workflow have not been end-to-end verified in this review. No MemoraNexus managed cloud is configured.

# Codex

Codex CLI can be configured to connect to a self-operated MemoraNexus MCP server. This makes permitted tools available; it does not by itself guarantee that Codex will automatically retain every conversation or recall on every prompt. Check the actual client version, tool calls, results and permissions.

## Connect through MCP

Start a MemoraNexus server you control with MCP enabled. The following commands show the syntax supported by the locally inspected Codex CLI. They assume an isolated local server without MCP authentication; use your deployment's real address and an authorized test bank. **The add command changes the current user's Codex configuration.** First inspect the existing MCP entries and configuration, choose a name that is not already in use, and adjust the example before running it:

```bash
codex mcp list
codex mcp add memoranexus-demo --url http://127.0.0.1:8888/mcp/memoranexus-demo/
```

For an authenticated server, configure a bearer token using the client's supported secure mechanism; `codex mcp add --help` describes the token environment-variable option for versions that support it. Do not put a real token in documentation or a shared config. A bank-specific URL selects a bank but does not authenticate the caller or enforce tenant authorization. With the default tenant extension and no static MCP token, backend MCP operation requests are open; configure and test access before sharing the endpoint. See [MCP authentication](/developer/mcp-server#authentication).

`codex mcp list` checks local registration, not a successful tool call. Restart or reconnect the client as required by your version, inspect the MCP tool list and test an authorized operation using a separate test bank and synthetic data. Write operations persist data, and configured models may incur charges. The current review checked local CLI help, not an actual Codex-to-MemoraNexus connection.

## Optional Coding Agents plugin

The repository contains Codex hooks in `memoranexus-integrations/coding-agents`. Its installer changes Codex hook/MCP settings and may set up shared memory behavior. Review the source, destination files and configuration before installing. The commands on the [Coding Agents page](/sdks/integrations/coding-agents) that use `npx @memoranexus/coding-agents` require a trusted npm source or a separately built package and dependencies; they do not automatically use GitHub Release assets. No npm registry is configured by this project.

The plugin's configuration can enable session retention, Git-history ingestion, bank configuration changes and model-backed operations. Confirm the destination server and bank, data scope, authentication and costs first. Do not assume all history will be retained or that every automatic step succeeds. With an effective LLM provider of `none`, Retain uses chunks mode and Reflect is unavailable; see [configuration](/developer/configuration).

## Migrating an older configuration

The current source attempts to read `~/.memoranexus/codex.json` when installing Codex and, if that is unavailable, can fall back to the corresponding Claude Code configuration. It carries recognized endpoint/token fields only if no explicit server mode is requested and the new configuration has neither `serverMode` nor `apiUrl`. A missing or invalid file is skipped; an existing old file with no URL is interpreted as daemon mode. It does not automatically read an old project's differently named data directory. Check the selected endpoint and credentials without exposing them, and back up existing configuration before making changes. Other legacy behavior settings and old memory banks are not automatically migrated.

## Optional conversation import

`--import-conversations` is an explicit installer option in the source, not an automatic transfer from an old memory bank. For Codex, the current reader scans `~/.codex/sessions`, filters sessions using their recorded working directory and configured originator exclusions, and derives a target bank from the current working directory and configuration. Missing, malformed, unreadable or mismatched sessions can be skipped; a successful install alone does not prove complete import. The reader does not use a custom `CODEX_HOME` path for this history scan. Its subdirectory comparison uses `/`, so native Windows paths using `\` can miss nested sessions. Verify the selected repository, bank and resulting records.

When matching sessions exist, import writes a temporary `memoranexus-import-*/conversations.json` copy under the operating system's temporary directory; current source does not remove that copy on success or failure. Even with `retainSessions=false`, this local copy can be created before the deepen process skips session ingestion. It may contain sensitive conversation text. The import also invokes the deepen process, which may change bank configuration and ingest Git history according to the active settings, as well as call configured models. It can produce persistent data and provider charges. Before any import, review the data, configured endpoint and permissions, retain/seed settings, temporary-file handling and costs. Check the logs and stored results; an import failure is logged separately and may not make the installer report failure.

[View historical Codex changelog](/changelog/integrations/codex)
