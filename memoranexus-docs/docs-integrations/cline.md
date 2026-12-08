---
sidebar_position: 7
title: "Cline | MemoraNexus Integration"
description: "Historical Cline integration notes and the current Coding Agents source."
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

# Cline

:::warning Historical standalone integration
The earlier standalone Cline integration is retired in the historical documentation. The current [Coding Agents plugin](/sdks/integrations/coding-agents) contains an adapter for `cline-cli` in [`cline.ts`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/coding-agents/src/cline.ts). The current source targets Cline CLI; do not assume it is the same implementation as the historical VS Code integration.

The MemoraNexus-branded npm package is not published to a configured registry. Build from source in an isolated environment and verify installation, permissions and actual behavior with your client version before use. The adapter's availability in source does not establish that automatic retain or recall works end to end.

Memory is not automatically migrated between differently scoped banks. Before changing an existing installation, back up its configuration and data, and verify the supported migration path. See [migration notes](/sdks/integrations/coding-agents#migrating-from-the-per-agent-plugins).
:::

[View Changelog →](/changelog/integrations/cline)
