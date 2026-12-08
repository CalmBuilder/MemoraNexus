---
hide_table_of_contents: true
---

# LlamaIndex Integration Changelog

This page preserves upstream historical records. Their version and commit identifiers are not evidence of a MemoraNexus release, current compatibility or a security guarantee. This project has not configured a trusted public PyPI or npm registry.

Changelog for `memoranexus-llamaindex` (historical record).

For the source code, see [`memoranexus-integrations/llamaindex`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/llamaindex).

← [Back to main changelog](/changelog)

## 0.1.5

**Improvements**

- Replaced the deprecated manual test with a gated end-to-end test suite, improving integration reliability without requiring a real LLM for every run.<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/DK09876" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/DK09876.png?size=40" alt="@DK09876" width="18" height="18" style={{borderRadius: "50%"}} />@DK09876</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span>`ed34756c`

**Bug Fixes**

- The historical upstream record described defaulting to an upstream cloud service. No MemoraNexus-managed cloud is configured.<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/DK09876" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/DK09876.png?size=40" alt="@DK09876" width="18" height="18" style={{borderRadius: "50%"}} />@DK09876</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span>`ed34756c`

## 0.1.4

**Improvements**

- All HTTP requests now include a consistent identifying User-Agent header. (`9372462e`)
- Improved Python type-checking support by shipping a PEP 561 marker file in the package. (`d054b884`)
- Updated dependencies to address critical and high-severity security vulnerabilities. (`ee4510a7`)

## 0.1.3

**Bug Fixes**

- Fixed LlamaIndex integration issues with document IDs, the memory API, and ReAct trace handling to improve reliability and correctness. (`d93dfea8`)

## 0.1.2

**Features**

- Added LlamaIndex integration for MemoraNexus. (`2d787c4f`)

The short commit IDs above are identifiers only; they do not link to this project’s history.
