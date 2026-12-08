---
hide_table_of_contents: true
---

# n8n Integration Changelog

This page preserves upstream historical records. Their version and commit identifiers are not evidence of a MemoraNexus release, current compatibility or a security guarantee. The entries below describe changes recorded upstream at the time.

Current source: [`memoranexus-integrations/n8n`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/n8n). [Integration guide](../../sdks/integrations/n8n.md).

← [Back to main changelog](../index.md)

## 0.1.4

**Improvements**

- The n8n integration now identifies its requests with a dedicated User-Agent, improving service-side request attribution and supportability. Historical contributor: [@nicoloboschi](https://github.com/nicoloboschi). Upstream short commit ID: `5d4f5cfcd`.

## 0.1.3

**Improvements**

- Improved reliability and compatibility of the MemoraNexus n8n node by removing the runtime dependency on the MemoraNexus client and making direct HTTP requests instead. Historical contributor: [@benfrank241](https://github.com/benfrank241). Upstream short commit ID: `e18ab10a`.

## 0.1.2

**Bug Fixes**

- Synced the n8n MemoraNexus integration with recent configuration changes to keep documentation and node behavior consistent. Historical contributor: [@nicoloboschi](https://github.com/nicoloboschi). Upstream short commit ID: `23dc07b0`.

## 0.1.1

**Features**

- Added an n8n community node package to integrate MemoraNexus Memory into n8n workflows. Historical contributor: [@benfrank241](https://github.com/benfrank241). Upstream short commit ID: `c1eaf711`.

**Bug Fixes**

- Fixed the n8n MemoraNexus node packaging/authentication so it loads correctly and sends the proper authorization header. Historical contributor: [@nicoloboschi](https://github.com/nicoloboschi). Upstream short commit ID: `ad4c0e77`.

The short commit IDs above are identifiers only; they do not link to this project's history.
