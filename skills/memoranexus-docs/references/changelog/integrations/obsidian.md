---
hide_table_of_contents: true
---

# Obsidian Integration Changelog

This page preserves upstream historical records. Their version and commit identifiers are not evidence of a MemoraNexus release, current compatibility or a security guarantee. The entries below describe changes recorded upstream at the time.

Current source: [`memoranexus-integrations/obsidian`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/obsidian). [Integration guide](../../sdks/integrations/obsidian.md).

← [Back to main changelog](../index.md)

## 0.4.1

**Features**

- Skip syncing notes with selected frontmatter tags and choose a retain strategy for an entire vault or individual notes. Historical contributor: [@nicoloboschi](https://github.com/nicoloboschi). Upstream short commit ID: `2fbbddff4`.

## 0.4.0

**Features**

- Added an option to date extracted facts using a note's last-edited time. Historical contributor: [@nicoloboschi](https://github.com/nicoloboschi). Upstream short commit ID: `a97284c86`.

**Bug Fixes**

- Fixed sync getting stuck when notes had already been deleted. Historical contributor: [@nicoloboschi](https://github.com/nicoloboschi). Upstream short commit ID: `a97284c86`.

## 0.3.1

**Improvements**

- The Obsidian integration now identifies itself with a dedicated User-Agent when communicating with MemoraNexus. Historical contributor: [@nicoloboschi](https://github.com/nicoloboschi). Upstream short commit ID: `5d4f5cfcd`.

## 0.3.0

**Features**

- Adds support for observation scopes in the Obsidian integration, allowing observations to be associated with a configured scope. Historical contributor: [@omgbabyweb](https://github.com/omgbabyweb). Upstream short commit ID: `57f0b8d10`.

## 0.2.1

**Bug Fixes**

- Fix sync index scoping so Obsidian syncs/reconciliation are isolated per memory bank and API target, preventing cross-target index conflicts. Historical contributor: [@benfrank241](https://github.com/benfrank241). Upstream short commit ID: `ea81cf345`.

## 0.2.0

**Features**

- Added a headless CLI tool (memoranexus-obsidian-sync) to ingest/sync an Obsidian vault into MemoraNexus without running the Obsidian app. Historical contributor: [@benfrank241](https://github.com/benfrank241). Upstream short commit ID: `93fa0b016`.

## 0.1.2

**Bug Fixes**

- Fixes an issue in the Obsidian chat view to meet community-store review requirements for v0.1.2. Historical contributor: [@benfrank241](https://github.com/benfrank241). Upstream short commit ID: `c06e85b64`.

## 0.1.1

**Features**

- Improved chat note viewing with grounded-note citations, collapsed-by-default behavior, persisted layout, and inline depth controls. Historical contributor: [@benfrank241](https://github.com/benfrank241). Upstream short commit ID: `fe404efb2`.

## 0.1.0

**Features**

- Introduces the MemoraNexus Obsidian plugin, enabling in-editor MemoraNexus chat and syncing Obsidian notes/memory with MemoraNexus. Historical contributor: [@benfrank241](https://github.com/benfrank241). Upstream short commit ID: `b0f86f9c`.

The short commit IDs above are identifiers only; they do not link to this project's history.
