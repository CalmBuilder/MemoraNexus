---
hide_table_of_contents: true
---

import PageHero from '@site/src/components/PageHero';

<PageHero title="OpenAI Codex CLI Changelog" subtitle="MemoraNexus memory integration for OpenAI Codex CLI." />

This page preserves upstream historical records. Their version and commit identifiers are not evidence of a MemoraNexus release, current compatibility or a security guarantee. The entries below describe changes recorded upstream at the time.

Current source: [`memoranexus-integrations/coding-agents`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/coding-agents). [Integration guide](../../sdks/integrations/codex.md).

← [Back to main changelog](../index.md)

There is no standalone `memoranexus-integrations/codex` directory in this checkout. The current Coding Agents adapter is in `src/codex-hook.ts`; these historical records do not establish identical behavior or a verified real-client integration. Bank naming is not authorization; configure access controls separately.

## 0.3.1

**Features**

- Add configurable recall score floors to control which memories qualify for recall. Historical contributor: [@ishanmalik](https://github.com/ishanmalik). Upstream short commit ID: `e93c56028`.

**Bug Fixes**

- Increase the daemon health-check timeout to prevent repeated kill/restart loops under slow conditions. Historical contributor: [@21Felix04](https://github.com/21Felix04). Upstream short commit ID: `c5a61db2b`.

## 0.3.0

**Improvements**

- Added a configurable timeout for Codex recall to prevent long-running recalls from hanging. Historical contributor: [@voarsh2](https://github.com/voarsh2). Upstream short commit ID: `eb76510a`.

**Bug Fixes**

- Filtered out synthetic AGENTS startup messages so they don’t pollute saved memories or transcripts. Historical contributor: [@voarsh2](https://github.com/voarsh2). Upstream short commit ID: `b41e5e36`.
- Fixed PowerShell-related encoding issues when running the Codex integration on Windows. Historical contributor: [@jerviscui](https://github.com/jerviscui). Upstream short commit ID: `b837e66c`.
- Improved UTF-8 handling when reading transcripts and deriving bank IDs, preventing corrupted non-ASCII memory identifiers/content. Historical contributor: [@Desko77](https://github.com/Desko77). Upstream short commit ID: `08a75b5b`.

## 0.2.1

**Improvements**

- All Codex integration HTTP requests now include an identifying User-Agent header for better request tracking and compatibility.  (Upstream short commit ID: `9372462e`)

## 0.2.0

**Features**

- Retain structured Codex tool calls from rollout files so they’re preserved in MemoraNexus memory.  (Upstream short commit ID: `3461398b`)

## 0.1.1

**Features**

- Added MemoraNexus memory integration for the OpenAI Codex CLI, enabling Codex to use and store memories in MemoraNexus.  (Upstream short commit ID: `0b17a67c`)

## 0.1.0

**Features**

- Added MemoraNexus memory integration for OpenAI Codex CLI with three hook scripts: SessionStart (daemon warm-up), UserPromptSubmit (auto-recall), and Stop (auto-retain).  (Upstream short commit ID: `0b17a67c`)
- Full-session retain with session-level upsert using session ID as document ID.  (Upstream short commit ID: `0b17a67c`)
- Dynamic bank IDs for per-project memory isolation.  (Upstream short commit ID: `0b17a67c`)
- Automatic daemon lifecycle management with background pre-start.  (Upstream short commit ID: `0b17a67c`)
- 57 automated tests covering content processing and end-to-end hook behavior.  (Upstream short commit ID: `71125cd9`)

The short commit IDs above are identifiers only; they do not link to this project's history.
