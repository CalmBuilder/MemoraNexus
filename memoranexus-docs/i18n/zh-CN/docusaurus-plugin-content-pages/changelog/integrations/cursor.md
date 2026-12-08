---
hide_table_of_contents: true
---

import PageHero from '@site/src/components/PageHero';

<PageHero title="Cursor 更新日志" subtitle="memoranexus-memory - MemoraNexus 用于 Cursor 的记忆插件。" />

本页保留上游历史记录。版本与提交号不代表 MemoraNexus 已发布对应版本，也不能证明当前兼容性或提供安全保证。以下条目描述的是上游当时的变更。

当前源码：[`memoranexus-integrations/cursor`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/cursor)。[集成指南](/sdks/integrations/cursor)。

← [返回主更新日志](/changelog)

按项目命名记忆库并不等于访问授权；应另行配置访问控制。

## 0.2.1 {#021}

**功能**

- Cursor Agent CLI 现在可以用作 LLM 提供商。 历史贡献者：[@nicoloboschi](https://github.com/nicoloboschi)。上游短提交号：`8bc5ab103`。

**改进**

- Cursor 和其他集成现在使用特定于集成的 User-Agent 标头来标识自身。 历史贡献者：[@nicoloboschi](https://github.com/nicoloboschi)。上游短提交号：`5d4f5cfcd`。
- 通过 uvx 启动的集成现在会选择与守护进程兼容的 Python 版本。 历史贡献者：[@r266-tech](https://github.com/r266-tech)。上游短提交号：`6c8a92c31`。

**错误修复**

- Cursor 现在接受以 BOM 开头的输入，并正确地将记忆库范围限定为工作区根目录。 历史贡献者：[@nicoloboschi](https://github.com/nicoloboschi)。上游短提交号：`ab27418eb`。
- 修复了 Cursor 的钩子和规则安装，并在会话结束时提交待处理的记忆。 历史贡献者：[@nicoloboschi](https://github.com/nicoloboschi)。上游短提交号：`682f77a22`。
- 进行中的 Cursor 集成请求不再因守护进程空闲超时而终止。 历史贡献者：[@nicoloboschi](https://github.com/nicoloboschi)。上游短提交号：`d7d137fa1`。

## 0.2.0 {#020}

**功能**

- 为 Cursor 添加了 MemoraNexus 记忆插件集成。 历史贡献者：[@DK09876](https://github.com/DK09876)。上游短提交号：`91d767cdc`。

## 0.1.0 {#010}

**功能**

- 使用 Cursor 的插件钩子，为 Cursor 添加了支持自动召回和写入的 MemoraNexus 记忆插件。
- 添加了 Cursor 原生附加功能，包括一条始终启用的规则和一项按需触发的 `memoranexus-recall` 技能。
- 添加了对本地守护进程模式、外部 MemoraNexus API 以及作为替代集成路径的原生 MCP 的支持。
- 添加了涵盖配置加载、记忆库派生、内容格式化和钩子行为的自动化测试。

以上短提交号仅供追溯，不链接至本项目历史。
