---
hide_table_of_contents: true
---

import PageHero from '@site/src/components/PageHero';

<PageHero title="CrewAI Changelog" subtitle="memoranexus-crewai — persistent memory for CrewAI agents." />

[← CrewAI integration](../../sdks/integrations/crewai.md)

> These entries describe changes recorded before MemoraNexus was initialized. The version number is not a MemoraNexus release; past security notes are not an assessment of current dependencies. Verify the current source and deployment separately.

## 0.4.20 {#0420}

**Features**

- Added CrewAI integration enabling persistent memory for crews. Historical commit: `41db2960`.

**Improvements**

- HTTP requests included an identifying User-Agent header for compatibility and observability. Historical commit: `9372462e`.
- Packages included PEP 561 type information to support Python type checking. Historical commit: `d054b884`.
- Dependency security updates were recorded. Historical commit: `300d089b`.
