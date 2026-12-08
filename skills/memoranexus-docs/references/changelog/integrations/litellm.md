---
hide_table_of_contents: true
---

import PageHero from '@site/src/components/PageHero';

<PageHero title="LiteLLM Changelog" subtitle="memoranexus-litellm — universal LLM memory integration via LiteLLM." />

This page preserves upstream historical records. Their version and commit identifiers are not evidence of a MemoraNexus release, current compatibility or a security guarantee. The entries below describe changes recorded upstream at the time.

Current source: [`memoranexus-integrations/litellm`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/litellm). [Integration guide](../../sdks/integrations/litellm.md).

← [Back to main changelog](../index.md)

## 0.5.5

**Improvements**

- Removed the macOS-specific LiteLLM restriction now that supported macOS wheels are available. Historical contributor: [@vadimcomanescu](https://github.com/vadimcomanescu). Upstream short commit ID: `a46635506`.
- Added Python 3.14 compatibility by requiring a LiteLLM version that supports it. Historical contributor: [@nicoloboschi](https://github.com/nicoloboschi). Upstream short commit ID: `a514d3962`.
- Updated the minimum LiteLLM version to incorporate security fixes. Historical contributor: [@r266-tech](https://github.com/r266-tech). Upstream short commit ID: `383f0caa1`.

**Bug Fixes**

- Preserved every conversation turn when overlapping memory stores or failed reads occur. Historical contributor: [@nicoloboschi](https://github.com/nicoloboschi). Upstream short commit ID: `656d2c248`.
- Aligned LiteLLM's macOS dependency handling to prevent Darwin installation compatibility issues. Historical contributor: [@cdbartholomew](https://github.com/cdbartholomew). Upstream short commit ID: `fd6ed9406`.

**Other**

- The upstream record mentioned a website address change; the MemoraNexus website is not configured. Historical contributor: [@cdbartholomew](https://github.com/cdbartholomew). Upstream short commit ID: `268d862d9`.

## 0.5.4

**Bug Fixes**

- Fixes LiteLLM integration reliability by correcting injection mode behavior, ensuring context-manager state is restored properly, and making validation/errors consistent. Historical contributor: [@DK09876](https://github.com/DK09876). Upstream short commit ID: `dfe74b1d`.

## 0.5.3

*This release contains internal maintenance and infrastructure changes only.*

## 0.5.2

**Bug Fixes**

- Fix conversation storage when using streaming LiteLLM responses. Historical contributor: [@DK09876](https://github.com/DK09876). Upstream short commit ID: `ac5181f5`.

## 0.5.1

**Improvements**

- Add bundled type information for better type-checking support when using the integration in typed Python projects.  (Upstream short commit ID: `d054b884`)
- Improve security and stability by updating and constraining the LiteLLM dependency, including excluding a compromised version.  (Upstream short commit ID: `8a2388a4`)

**Bug Fixes**

- Set an identifying User-Agent header on all HTTP requests to improve compatibility with providers and proxies.  (Upstream short commit ID: `9372462e`)

## 0.5.0

**Features**

- Add streaming support when using the LiteLLM wrapper integration.  (Upstream short commit ID: `665877bb`)
- Add async retain and reflect support, along with a cleaned-up LiteLLM integration API.  (Upstream short commit ID: `1d4879a2`)
- Initial release of the MemoraNexus LiteLLM integration implementation.  (Upstream short commit ID: `dfccbf29`)

**Improvements**

- Support sending tags and mission metadata through the LiteLLM integration to improve memory organization and retrieval.  (Upstream short commit ID: `f3c5a9c1`)

**Bug Fixes**

- When no explicit MemoraNexus query is provided, the integration now uses the most recent user message as the query to avoid missing/empty memory lookups.  (Upstream short commit ID: `5e8952c5`)
- Fix API key handling by passing the configured api_key through to the MemoraNexus client in the LiteLLM integration.  (Upstream short commit ID: `c0ca9b02`)

The short commit IDs above are identifiers only; they do not link to this project's history.
