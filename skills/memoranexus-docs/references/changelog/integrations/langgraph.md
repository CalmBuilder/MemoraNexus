---
hide_table_of_contents: true
---

import PageHero from '@site/src/components/PageHero';

<PageHero title="LangGraph Changelog" subtitle="memoranexus-langgraph — LangGraph and LangChain memory integration." />

This page preserves upstream historical records. Their version and commit identifiers are not evidence of a MemoraNexus release, current compatibility or a security guarantee. The entries below describe changes recorded upstream at the time.

Current source: [`memoranexus-integrations/langgraph`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/langgraph). [Integration guide](../../sdks/integrations/langgraph.md).

← [Back to main changelog](../index.md)

## 0.3.1

**Bug Fixes**

- Clear stale recalled memory context when a conversation turn has no new user input, preventing outdated memories from being reused. Historical contributor: [@rudycelekli](https://github.com/rudycelekli). Upstream short commit ID: `7ba944aa4`.

## 0.3.0

**Bug Fixes**

- Fixes LangGraph integration to correctly load tool bank IDs from configuration, improving tool selection and execution. Historical contributor: [@koriyoshi2041](https://github.com/koriyoshi2041). Upstream short commit ID: `760bfc744`.

## 0.2.0

**Breaking Changes**

- Updated the LangGraph integration API by removing the legacy BaseStore-based store and adjusting nodes/tools to use the new memory instructions flow. Historical contributor: [@DK09876](https://github.com/DK09876). Upstream short commit ID: `b67e813a`.

**Improvements**

- Improved LangGraph integration reliability by fixing graph nodes and adding expanded end-to-end and flow tests. Historical contributor: [@DK09876](https://github.com/DK09876). Upstream short commit ID: `b67e813a`.

## 0.1.2

**Improvements**

- Improved Python typing support for the MemoraNexus LangGraph integration (added PEP 561 py.typed marker) so type checkers work correctly.  (Upstream short commit ID: `d054b884`)
- Updated dependencies to address critical/high security vulnerabilities in the MemoraNexus LangGraph integration.  (Upstream short commit ID: `ee4510a7`)

**Bug Fixes**

- All HTTP requests from the MemoraNexus LangGraph integration now include a consistent identifying User-Agent header.  (Upstream short commit ID: `9372462e`)

## 0.1.1

**Features**

- Added LangGraph integration for MemoraNexus.  (Upstream short commit ID: `b4320254`)

The short commit IDs above are identifiers only; they do not link to this project's history.
