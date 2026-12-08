---
hide_table_of_contents: true
---

import PageHero from '@site/src/components/PageHero';

<PageHero title="Cursor Changelog" subtitle="memoranexus-memory - MemoraNexus memory plugin for Cursor." />

This page preserves upstream historical records. Their version and commit identifiers are not evidence of a MemoraNexus release, current compatibility or a security guarantee. The entries below describe changes recorded upstream at the time.

Current source: [`memoranexus-integrations/cursor`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/cursor). [Integration guide](../../sdks/integrations/cursor.md).

← [Back to main changelog](../index.md)

Project-based bank naming is not authorization; configure access controls separately.

## 0.2.1

**Features**

- Cursor Agent CLI can now be used as an LLM provider. Historical contributor: [@nicoloboschi](https://github.com/nicoloboschi). Upstream short commit ID: `8bc5ab103`.

**Improvements**

- Cursor and other integrations now identify themselves with integration-specific User-Agent headers. Historical contributor: [@nicoloboschi](https://github.com/nicoloboschi). Upstream short commit ID: `5d4f5cfcd`.
- Integrations launched through uvx now select a Python version compatible with the daemon. Historical contributor: [@r266-tech](https://github.com/r266-tech). Upstream short commit ID: `6c8a92c31`.

**Bug Fixes**

- Cursor now accepts BOM-prefixed input and correctly scopes memory banks to workspace roots. Historical contributor: [@nicoloboschi](https://github.com/nicoloboschi). Upstream short commit ID: `ab27418eb`.
- Cursor reliably installs its hooks and rules and flushes pending memories when a session ends. Historical contributor: [@nicoloboschi](https://github.com/nicoloboschi). Upstream short commit ID: `682f77a22`.
- In-flight Cursor integration requests are no longer terminated by the daemon idle timeout. Historical contributor: [@nicoloboschi](https://github.com/nicoloboschi). Upstream short commit ID: `d7d137fa1`.

## 0.2.0

**Features**

- Added a MemoraNexus memory plugin integration for Cursor. Historical contributor: [@DK09876](https://github.com/DK09876). Upstream short commit ID: `91d767cdc`.

## 0.1.0

**Features**

- Added a MemoraNexus memory plugin for Cursor using Cursor's plugin hooks for automatic recall and retain.
- Added Cursor-native extras including an always-on rule and an on-demand `memoranexus-recall` skill.
- Added support for local daemon mode, external MemoraNexus APIs, and native MCP as an alternative integration path.
- Added automated tests covering config loading, bank derivation, content formatting, and hook behavior.

The short commit IDs above are identifiers only; they do not link to this project's history.
