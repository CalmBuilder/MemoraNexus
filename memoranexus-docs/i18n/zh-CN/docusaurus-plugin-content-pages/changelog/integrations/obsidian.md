---
hide_table_of_contents: true
---

# Obsidian 集成更新日志 {#obsidian-integration-changelog}

本页保留上游历史记录。版本与提交号不代表 MemoraNexus 已发布对应版本，也不能证明当前兼容性或提供安全保证。以下条目描述的是上游当时的变更。

当前源码：[`memoranexus-integrations/obsidian`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/obsidian)。[集成指南](/sdks/integrations/obsidian)。

← [返回主更新日志](/changelog)

## 0.4.1 {#041}

**功能**

- 跳过同步带有选定 frontmatter 标签的笔记，并为整个笔记库或单篇笔记选择写入策略。 历史贡献者：[@nicoloboschi](https://github.com/nicoloboschi)。上游短提交号：`2fbbddff4`。

## 0.4.0 {#040}

**功能**

- 新增选项，使用笔记的最后编辑时间对提取的事实进行日期标记。 历史贡献者：[@nicoloboschi](https://github.com/nicoloboschi)。上游短提交号：`a97284c86`。

**错误修复**

- 修复了当笔记已被删除时同步卡住的问题。 历史贡献者：[@nicoloboschi](https://github.com/nicoloboschi)。上游短提交号：`a97284c86`。

## 0.3.1 {#031}

**改进**

- Obsidian 集成在与 MemoraNexus 通信时，现在使用专用的 User-Agent 标识自身。 历史贡献者：[@nicoloboschi](https://github.com/nicoloboschi)。上游短提交号：`5d4f5cfcd`。

## 0.3.0 {#030}

**功能**

- 在 Obsidian 集成中增加了对观察范围的支持，允许将观察结果与配置的范围关联。 历史贡献者：[@omgbabyweb](https://github.com/omgbabyweb)。上游短提交号：`57f0b8d10`。

## 0.2.1 {#021}

**错误修复**

- 修复同步索引的作用域问题，让 Obsidian 的同步和对账按记忆库及 API 目标区分，避免跨目标的索引冲突。 历史贡献者：[@benfrank241](https://github.com/benfrank241)。上游短提交号：`ea81cf345`。

## 0.2.0 {#020}

**功能**

- 添加了无头 CLI 工具（memoranexus-obsidian-sync），用于将 Obsidian 笔记库导入或同步到 MemoraNexus，而无需运行 Obsidian 应用。 历史贡献者：[@benfrank241](https://github.com/benfrank241)。上游短提交号：`93fa0b016`。

## 0.1.2 {#012}

**错误修复**

- 修复了 Obsidian 聊天视图中的一个问题，以满足 v0.1.2 的社区商店审核要求。 历史贡献者：[@benfrank241](https://github.com/benfrank241)。上游短提交号：`c06e85b64`。

## 0.1.1 {#011}

**功能**

- 通过基于事实的笔记引用、默认折叠行为、持久化布局和行内深度控制，改进了聊天笔记的查看体验。 历史贡献者：[@benfrank241](https://github.com/benfrank241)。上游短提交号：`fe404efb2`。

## 0.1.0 {#010}

**功能**

- 介绍 MemoraNexus Obsidian 插件，支持在编辑器内使用 MemoraNexus 聊天并将 Obsidian 笔记和记忆与 MemoraNexus 同步。 历史贡献者：[@benfrank241](https://github.com/benfrank241)。上游短提交号：`b0f86f9c`。

以上短提交号仅供追溯，不链接至本项目历史。
