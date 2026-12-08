---
hide_table_of_contents: true
---

import PageHero from '@site/src/components/PageHero';

<PageHero title="Vercel Chat SDK Changelog" subtitle="Historical memory integration records for Vercel Chat SDK." />

This page preserves upstream historical records. Their version and commit identifiers are not evidence of a MemoraNexus release, current compatibility or a security guarantee. Historical dependency fixes do not establish the security of today's dependency set.

Current source: [`memoranexus-integrations/chat`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/chat). [Integration guide](../../sdks/integrations/chat.md).

← [Back to main changelog](../index.md)

## 0.4.21

**Historical bug fix**

- The upstream release record described forwarding configured recall tags to chat memory searches. Historical contributor: [@rudycelekli](https://github.com/rudycelekli). Upstream short commit ID: `7a526ae8e`.

In the current integration, tags are filters rather than authorization. Its automatic recall forwards tags but does not expose a `tagsMatch` option; under the server's default `any` mode, nonempty tags may also return untagged memories. Do not rely on these tags alone for tenant isolation.

## 0.4.20

**Historical features**

- The upstream project added a Chat SDK integration for persistent chatbot memory. Upstream short commit ID: `fed987f9`.
- It added Deno compatibility to the TypeScript client. Upstream short commit ID: `72c25c97`.

**Historical bug fix**

- The release record reported fixes for vulnerabilities in dependencies used across integrations. Upstream short commit ID: `b6a4f17c`.

The short commit IDs above are identifiers only; they do not link to this project's history.
