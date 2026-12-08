---
hide_table_of_contents: true
---

import PageHero from '@site/src/components/PageHero';

<PageHero title="OpenAI Codex CLI 更新日志" subtitle="MemoraNexus 针对 OpenAI Codex CLI 的记忆集成。" />

本页保留上游历史记录。版本与提交号不代表 MemoraNexus 已发布对应版本，也不能证明当前兼容性或提供安全保证。以下条目描述的是上游当时的变更。

当前源码：[`memoranexus-integrations/coding-agents`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/coding-agents)。[集成指南](/sdks/integrations/codex)。

← [返回主更新日志](/changelog)

当前没有独立的 `memoranexus-integrations/codex` 目录；现有 Coding Agents 适配器位于 `src/codex-hook.ts`。历史记录不代表两套实现完全相同或已经通过真实客户端联调。记忆库名称不是授权机制，应另行控制访问。

## 0.3.1 {#031}

**功能**

- 添加可配置的召回分数下限，以控制哪些记忆符合召回条件。 历史贡献者：[@ishanmalik](https://github.com/ishanmalik)。上游短提交号：`e93c56028`。

**错误修复**

- 增加守护进程健康检查超时时间，以防止在缓慢条件下出现反复终止和重启。 历史贡献者：[@21Felix04](https://github.com/21Felix04)。上游短提交号：`c5a61db2b`。

## 0.3.0 {#030}

**改进**

- 为 Codex 召回添加了可配置的超时设置，以防止长时间运行的召回挂起。 历史贡献者：[@voarsh2](https://github.com/voarsh2)。上游短提交号：`eb76510a`。

**错误修复**

- 过滤掉合成的 AGENTS 启动消息，以免污染已保存的记忆或转录内容。 历史贡献者：[@voarsh2](https://github.com/voarsh2)。上游短提交号：`b41e5e36`。
- 在 Windows 上运行 Codex 集成时，修复了与 PowerShell 相关的编码问题。 历史贡献者：[@jerviscui](https://github.com/jerviscui)。上游短提交号：`b837e66c`。
- 改进了读取转录内容并推导记忆库 ID 时的 UTF-8 处理逻辑，避免非 ASCII 记忆标识符或内容损坏。 历史贡献者：[@Desko77](https://github.com/Desko77)。上游短提交号：`08a75b5b`。

## 0.2.1 {#021}

**改进**

- 所有 Codex 集成 HTTP 请求现在都包含一个用于更好请求跟踪和兼容性的标识 User-Agent 标头。（上游短提交号：`9372462e`）

## 0.2.0 {#020}

**功能**

- 支持从 Codex 会话记录（rollout）文件中提取并写入结构化工具调用，以便保存在记忆中。（上游短提交号：`3461398b`）

## 0.1.1 {#011}

**功能**

- 为 OpenAI Codex CLI 添加了 MemoraNexus 记忆集成，使 Codex 能够在 MemoraNexus 中使用和存储记忆。（上游短提交号：`0b17a67c`）

## 0.1.0 {#010}

**功能**

- 为 OpenAI Codex CLI 添加了 MemoraNexus 记忆集成，包含三个钩子脚本：SessionStart（守护进程预热）、UserPromptSubmit（自动召回）和 Stop（自动写入）。（上游短提交号：`0b17a67c`）
- 使用会话 ID 作为文档 ID 进行全会话写入及会话级更新。 （上游短提交号：`0b17a67c`）
- 用于按项目隔离记忆的动态记忆库 ID。 （上游短提交号：`0b17a67c`）
- 带后台预启动的自动守护进程生命周期管理。 （上游短提交号：`0b17a67c`）
- 57 项自动化测试涵盖内容处理和端到端钩子行为。 （上游短提交号：`71125cd9`）

以上短提交号仅供追溯，不链接至本项目历史。
