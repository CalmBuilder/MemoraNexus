---
hide_table_of_contents: true
---

import PageHero from '@site/src/components/PageHero';

<PageHero title="Pydantic AI Changelog" subtitle="Historical memory integration records for Pydantic AI agents." />

This page preserves upstream historical records. Their version and commit identifiers are not evidence of a MemoraNexus release, current compatibility or a security guarantee. Historical dependency fixes do not establish the security of today's dependency set.

Current source: [`memoranexus-integrations/pydantic-ai`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/pydantic-ai). [Integration guide](../../sdks/integrations/pydantic-ai.md).

← [Back to main changelog](../index.md)

## 0.5.0

**Historical feature**

- The upstream record described adding the memory capability object, combining tools and automatic recall. It reported testing Pydantic AI 2.x and raising the minimum `pydantic-ai-slim` version from 1.0.0 to 1.71.0. The current source calls this capability `MemoraNexusMemory`. Historical contributor: [@nicoloboschi](https://github.com/nicoloboschi). Upstream short commit ID: `b2034e033`.

## 0.4.20

**Historical feature**

- The upstream project added a Pydantic AI integration for persistent agent memory. Upstream short commit ID: `cab5a40f`.

**Historical improvements**

- The release record stated that clients' HTTP requests included an identifying User-Agent header. Upstream short commit ID: `9372462e`.
- It added the PEP 561 `py.typed` marker for bundled type hints. Upstream short commit ID: `d054b884`.
- It reported updating dependencies to address critical and high-severity vulnerabilities. Upstream short commit ID: `ee4510a7`.

The short commit IDs above are identifiers only; they do not link to this project's history.
