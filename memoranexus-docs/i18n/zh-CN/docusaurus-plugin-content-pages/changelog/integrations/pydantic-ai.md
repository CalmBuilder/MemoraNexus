---
hide_table_of_contents: true
---

import PageHero from '@site/src/components/PageHero';

<PageHero title="Pydantic AI 更新日志" subtitle="Pydantic AI 智能体记忆集成历史记录。" />

本页保留上游历史记录。其版本与提交号不代表 MemoraNexus 已发布对应版本，也不能证明当前兼容性或提供安全保证。历史依赖修复不能证明当前依赖没有安全问题。

当前源码：[`memoranexus-integrations/pydantic-ai`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/pydantic-ai)。[集成指南](/sdks/integrations/pydantic-ai)。

← [返回主更新日志](/changelog)

## 0.5.0 {#050}

**历史功能**

- 上游记录描述了新增将记忆工具和自动召回组合在一起的能力对象，并称已测试 Pydantic AI 2.x，`pydantic-ai-slim` 最低版本由 1.0.0 提高到 1.71.0。当前源码将该能力称为 `MemoraNexusMemory`。历史贡献者：[@nicoloboschi](https://github.com/nicoloboschi)。上游短提交号：`b2034e033`。

## 0.4.20 {#0420}

**历史功能**

- 上游项目增加了 Pydantic AI 集成，用于智能体的持久记忆。上游短提交号：`cab5a40f`。

**历史改进**

- 发布记录称，客户端的 HTTP 请求加入了标识来源的 User-Agent 请求头。上游短提交号：`9372462e`。
- 上游增加了 PEP 561 的 `py.typed` 标记，供类型检查工具识别随包提供的类型提示。上游短提交号：`d054b884`。
- 发布记录称，依赖更新处理了严重和高危级别的漏洞。上游短提交号：`ee4510a7`。

以上短提交号仅供追溯，不链接至本项目历史。
