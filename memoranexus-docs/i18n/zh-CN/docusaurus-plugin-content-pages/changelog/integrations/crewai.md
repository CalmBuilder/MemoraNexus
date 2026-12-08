---
hide_table_of_contents: true
---

import PageHero from '@site/src/components/PageHero';

<PageHero title="CrewAI 更新日志" subtitle="memoranexus-crewai — 为 CrewAI 智能体提供持久记忆。" />

[← CrewAI 集成](/sdks/integrations/crewai)

> 以下内容是 MemoraNexus 初始化之前的历史变更记录，版本号不代表 MemoraNexus 的发布版本；历史安全记录也不代表当前依赖的安全状况。请以当前源码和实际部署情况为准。

## 0.4.20 {#0420}

**功能**

- 增加了 CrewAI 集成，为智能体团队提供持久记忆。历史提交：`41db2960`。

**改进**

- HTTP 请求使用标识性的 User-Agent 请求头，以改善兼容性和可观测性。历史提交：`9372462e`。
- 软件包包含 PEP 561 类型信息，支持 Python 类型检查。历史提交：`d054b884`。
- 记录了依赖项的安全更新。历史提交：`300d089b`。
