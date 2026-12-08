---
hide_table_of_contents: true
---

import PageHero from '@site/src/components/PageHero';

<PageHero title="Vercel Chat SDK 更新日志" subtitle="Vercel Chat SDK 记忆集成历史记录。" />

本页保留上游历史记录。其版本与提交号不代表 MemoraNexus 已发布对应版本，也不能证明当前兼容性或提供安全保证。历史依赖修复不能证明当前依赖没有安全问题。

当前源码：[`memoranexus-integrations/chat`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/chat)。[集成指南](/sdks/integrations/chat)。

← [返回主更新日志](/changelog)

## 0.4.21 {#0421}

**历史问题修复**

- 上游发布记录描述了向聊天记忆搜索转发配置的召回标签。历史贡献者：[@rudycelekli](https://github.com/rudycelekli)。上游短提交号：`7a526ae8e`。

当前集成中的标签用于筛选，不能代替授权。自动召回会转发标签，但未提供 `tagsMatch` 选项；服务端默认 `any` 模式下，即使标签非空也可能返回无标签记忆。不要仅凭这些标签实现租户隔离。

## 0.4.20 {#0420}

**历史功能**

- 上游项目增加了 Chat SDK 集成，用于聊天机器人的持久记忆。上游短提交号：`fed987f9`。
- 上游为 TypeScript 客户端增加了 Deno 兼容性。上游短提交号：`72c25c97`。

**历史问题修复**

- 发布记录称，跨集成使用的依赖中的安全漏洞得到了修复。上游短提交号：`b6a4f17c`。

以上短提交号仅供追溯，不链接至本项目历史。
