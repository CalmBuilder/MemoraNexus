---
hide_table_of_contents: true
---

# Pipecat 集成更新日志 {#pipecat-integration-changelog}

本页保留上游历史记录。版本与提交号不代表 MemoraNexus 已发布对应版本，也不能证明当前兼容性或提供安全保证。以下条目描述的是上游当时的变更。

当前源码：[`memoranexus-integrations/pipecat`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/pipecat)。[集成指南](/sdks/integrations/pipecat)。

← [返回主更新日志](/changelog)

## 0.1.3 {#013}

**错误修复**

- 当召回没有返回结果时，Pipecat 会清除过期的已召回记忆，并将应用程序的系统提示词保留为第一个提示词。 历史贡献者：[@nicoloboschi](https://github.com/nicoloboschi)。上游短提交号：`54c51a6d0`。

## 0.1.2 {#012}

**重大变更**

- 将 Pipecat 集成迁移至 pipecat-ai 1.x 发布线，需要与新版 Pipecat API 兼容。 历史贡献者：[@dcbouius](https://github.com/dcbouius)。上游短提交号：`b95055ba2`。

**功能**

- Pipecat 请求现在通过专用的 User-Agent 标头来标识集成。 历史贡献者：[@nicoloboschi](https://github.com/nicoloboschi)。上游短提交号：`5d4f5cfcd`。

**改进**

- 更新了 Pipecat 集成以使用 pipecat-ai 1.12.0。 历史贡献者：[@cdbartholomew](https://github.com/cdbartholomew)。上游短提交号：`ccfe85b48`。

## 0.1.1 {#011}

**功能**

- 将 Pipecat 语音 AI 流水线集成添加到 MemoraNexus，以存储和使用记忆。 历史贡献者：[@benfrank241](https://github.com/benfrank241)。上游短提交号：`f7cc9ad6`。

以上短提交号仅供追溯，不链接至本项目历史。
