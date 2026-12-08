---
hide_table_of_contents: true
---

# Eve Integration Changelog

This page preserves upstream historical records. Their version and commit identifiers are not evidence of a MemoraNexus release, current compatibility or a security guarantee. The entries below describe changes recorded upstream at the time.

Current source: [`memoranexus-integrations/eve`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/eve). [Integration guide](../../sdks/integrations/eve.md).

← [Back to main changelog](../index.md)

## 0.3.1

**Improvements**

- Eve integration requests now use a dedicated User-Agent identifier for clearer service identification. Historical contributor: [@nicoloboschi](https://github.com/nicoloboschi). Upstream short commit ID: `5d4f5cfcd`.

## 0.3.0

**Features**

- Adds a MemoraNexus memory provider for Eve’s first-class memory slots, enabling managed memory retrieval and storage through the integration. Historical contributor: [@benfrank241](https://github.com/benfrank241). Upstream short commit ID: `295b53fac`.

## 0.2.1

**Features**

- Eve integration now retains the assistant’s reply in memory by default. Historical contributor: [@benfrank241](https://github.com/benfrank241). Upstream short commit ID: `29cc1d7fd`.

## 0.2.0

**Features**

- Added an auto-memory mode that works without model tool-calling, enabling Eve to capture memories automatically. Historical contributor: [@benfrank241](https://github.com/benfrank241). Upstream short commit ID: `dd7e25245`.

## 0.1.0

**Features**

- Added an Eve integration helper to connect Eve agents to MemoraNexus via MCP. Historical contributor: [@benfrank241](https://github.com/benfrank241). Upstream short commit ID: `d0b77f5be`.

The short commit IDs above are identifiers only; they do not link to this project's history.
