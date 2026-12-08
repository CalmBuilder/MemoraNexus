---
hide_table_of_contents: true
---

# Pipecat Integration Changelog

This page preserves upstream historical records. Their version and commit identifiers are not evidence of a MemoraNexus release, current compatibility or a security guarantee. The entries below describe changes recorded upstream at the time.

Current source: [`memoranexus-integrations/pipecat`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/pipecat). [Integration guide](../../sdks/integrations/pipecat.md).

← [Back to main changelog](../index.md)

## 0.1.3

**Bug Fixes**

- Pipecat now clears stale recalled memories when a recall returns no results and preserves the application's system prompt as the first prompt. Historical contributor: [@nicoloboschi](https://github.com/nicoloboschi). Upstream short commit ID: `54c51a6d0`.

## 0.1.2

**Breaking Changes**

- Migrated the Pipecat integration to the pipecat-ai 1.x release line, requiring compatibility with the newer Pipecat API. Historical contributor: [@dcbouius](https://github.com/dcbouius). Upstream short commit ID: `b95055ba2`.

**Features**

- Pipecat requests now identify the integration with a dedicated User-Agent header. Historical contributor: [@nicoloboschi](https://github.com/nicoloboschi). Upstream short commit ID: `5d4f5cfcd`.

**Improvements**

- Updated the Pipecat integration to use pipecat-ai 1.12.0. Historical contributor: [@cdbartholomew](https://github.com/cdbartholomew). Upstream short commit ID: `ccfe85b48`.

## 0.1.1

**Features**

- Added Pipecat voice AI pipeline integration to store and use memories in MemoraNexus. Historical contributor: [@benfrank241](https://github.com/benfrank241). Upstream short commit ID: `f7cc9ad6`.

The short commit IDs above are identifiers only; they do not link to this project's history.
