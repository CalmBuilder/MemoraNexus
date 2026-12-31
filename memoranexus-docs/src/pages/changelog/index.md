---
title: Changelog
description: Releases of the MemoraNexus project.
---

import ChangelogTimeline, {Released} from '@site/src/components/ChangelogTimeline';

# Changelog

<ChangelogTimeline />

## [v1.5.1](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.5.1)

<Released date="2026-12-31" />

- Reduce false positives when masking card numbers. Numeric IDs and timestamps must also match a supported prefix and length.
- Update JSON handling for audit logs, graph data and model requests. Binary audit fields keep their placeholder.
- Workers can use an optional PostgreSQL routine to narrow startup recovery to tenants with unfinished work. Missing or failed routines fall back to checking all tenants.

## [v1.5.0](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.5.0)

<Released date="2026-12-26" />

- Operation validators can control bank deletion, bank-wide reads and access to operation payloads separately. Follow-on writes respect the caller’s tag scope.
- Microsoft Agent Framework integration 0.2.0. Select a bank per run. Automatic retention derives a stable document ID from the session and content. Enable asynchronous retention, session tags and explicit retain, recall and reflect tools as needed.
- Updated document parsing, control center and coding assistant dependencies.

## [v1.4.1](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.4.1)

<Released date="2026-12-23" />

- Fixed interrupted session cleanup when reading the server retention default. Review per-bank retention settings before upgrading.
- Keep oversized items without an explicit ID in one document across batches and retries. Support all configured entity label keys during ingestion.
- Skip unreadable hits during reranking and report missing PyAV without retrying the file.
- Hermes now isolates concurrent chats, connects to the embedded service port and writes to additional banks. Tool output is opt-in and authentication stays on the original host.

## [v1.4.0](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.4.0)

<Released date="2026-12-22" />

- Chart session activity by time of day, set retention per bank and validate session operations through extensions.
- In experimental scan mode, appends read new turns and the earlier context they refer to.
- Knowledge bank ingest extensions can keep passages alone. Fixed upgrades from older schemas, Oracle session I/O and worker startup on Windows.
- Coding agents now save through the sessions API across harnesses. Resuming a Hermes chat no longer reuses earlier message IDs.

## [v1.3.0](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.3.0)

<Released date="2026-12-21" />

- Added bulk memory invalidation and fixed the archive cascade for existing PostgreSQL tenants.
- Added experimental task-based conversation chunking and resumable retain sub-batches.
- Improved session checks, per-session feedback, traces and retention.
- Added Entra ID authentication and improved coding-agent and Hermes session write-back.

## [v1.2.0](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.2.0)

<Released date="2026-12-18" />

- Improved session checks with a client-supplied question and traces for checks that sent no suggestion.
- Improved coding-agent session retention, authentication refresh, and page relevance filtering.
- Bound work for supported PostgreSQL search extensions and treated percent and underscore as literal search text.
- Extended prompt-cache affinity to the OpenAI Responses provider and updated integration development dependencies.

## [v1.1.0](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.1.0)

<Released date="2026-12-17" />

- Added live sessions with turn history, search, and optional memory-backed suggestions.
- Improved append ordering, retry deduplication, and preservation of existing documents.
- Added bulk document deletion, multi-ID memory lookup, and model request detail.
- Improved scoped retrieval, page refresh, and storage-backed exports.

## [v1.0.0](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0)

<Released date="2026-12-08" />

The first release of MemoraNexus, an enterprise unified memory engine.

- Retain, recall, and reflect over persistent memories.
- Run with PostgreSQL and pgvector, with an HTTP API, MCP access, and a web console.
- Start the local deployment with `./app.sh`; the console uses a production build.
- Use Simplified Chinese by default, with language selection in the console and documentation.

The project does not yet offer a hosted cloud service or published package and image registries.
See the [upstream historical changelog](/changelog/upstream-history) for the earlier source history;
those entries are not previous MemoraNexus releases.
