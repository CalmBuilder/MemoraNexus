---
title: "指南：使用 MemoraNexus 为 Grok Build 添加记忆功能"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, grok-build, coding-agents, memory]
description: "通过 MemoraNexus 和 memoranexus-memory 插件为 Grok Build 添加记忆功能，使 Grok Build 能在每次提示时回忆相关上下文，并在会话之间保留对话记录。"
image: /img/guides/guide-grok-build-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **包可用性说明：** MemoraNexus 品牌的包目前尚未发布。本页面上的包管理器安装命令仅为历史示例，在配置了可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。下面描述的任意云端注册、定价、托管 API 密钥或目录发布说明均描述了一个未经核实的历史工作流程。请使用您自行运营的服务器和凭据。


![指南：使用 MemoraNexus 为 Grok Build 添加记忆功能](/img/guides/guide-grok-build-memory-with-memoranexus.svg)

如果您希望 **Grok Build 具备 MemoraNexus 的记忆功能**，设置方法非常简单，只需安装 `memoranexus-memory` 插件即可。Grok Build 原生支持读取 Claude Code 插件格式，因此驱动 Claude Code 的同一插件无需修改即可在 Grok Build 中安装和运行。在每次用户提示时，它会回忆相关的记忆并将其作为上下文注入；在每次响应后，它会提取并保留对话内容以供长期存储。

这之所以可行，是因为 Grok Build 原生读取 Claude Code 插件——钩子（hooks）、MCP 服务器、技能（skills）和市场元数据均可直接使用。该插件挂钩到 Grok Build 的生命周期事件：`UserPromptSubmit` 钩子驱动自动 recall，而 `Stop` 钩子驱动自动 retain。这使得 Grok Build 能够在跨会话期间拥有长期记忆，而不是迫使每个新会话重新发现相同的上下文。

本指南将引导您完成添加市场、安装插件、配置用于记忆提取的大语言模型（LLM）提供商、理解记忆的适用范围，以及快速验证流程，以便您可以确认记忆功能正在实际使用中。在工作时，请保持 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 在旁边备用。

<!-- truncate -->

> **快速回答**
>
> 1. `npx @memoranexus/coding-agents install grok-build`。
> 2. 设置用于提取的 LLM 提供商密钥（`OPENAI_API_KEY` 或 `ANTHROPIC_API_KEY`）。
> 3. 运行 `grok` —— 插件将自动激活。
> 4. 验证后续会话是否记住了先前会话存储的内容。

## 前提条件

在开始之前，请确保您具备以下条件：

- 已安装并正常工作的 Grok Build（即 `grok` 命令可用）
- 安装了 Node.js 且可用 `npx` 来运行安装程序
- 用于记忆提取的 LLM 提供商密钥，或可访问的外部 MemoraNexus 服务器
- 可选：MemoraNexus Cloud（托管服务未配置）或自托管服务器，如果您不希望插件在本地运行 MemoraNexus

## 第 1 步：添加市场并安装插件

Grok Build 原生读取 Claude Code 插件，因此一条安装器命令即可完成设置。Grok Build 将自动发现并激活该插件。

```bash
npx @memoranexus/coding-agents install grok-build
```

`memoranexus-memory` 插件与驱动 Claude Code 的是同一个插件——所有功能、配置选项和知识工具在 Grok Build 中均完全可用。

## 第 2 步：配置用于记忆提取的提供商

该插件需要一个 LLM 提供商来从您的对话中提取事实。设置以下自动检测到的提供商密钥之一：

```bash
# Option A: OpenAI (auto-detected)
export OPENAI_API_KEY="sk-your-key"

# Option B: Anthropic (auto-detected)
export ANTHROPIC_API_KEY="your-key"
```

或者连接到外部 MemoraNexus 服务器，而不是在本地运行 MemoraNexus：

```bash
mkdir -p ~/.memoranexus
echo '{"memoranexusApiUrl": "https://your-memoranexus-server.com"}' > ~/.memoranexus/claude-code.json
```

## 第 3 步：启动 Grok Build

正常启动 Grok Build —— 插件会自动激活：

```bash
grok
```

从此处开始，插件将在后台捕获和回忆记忆，无需更改您的工作流程。

## 插件如何使用记忆

该插件挂钩到 Grok Build 的生命周期事件：

- **自动 recall（之前）：** 在每次用户提示时，`UserPromptSubmit` 钩子会查询 MemoraNexus 以获取相关记忆，并将其作为 `additionalContext` 注入——这对聊天转录不可见，但对 Grok 可见。
- **自动 retain（之后）：** 在每次响应后（或每 N 轮后），`Stop` 钩子会提取对话内容并将其保留到 MemoraNexus 以供长期存储。
- **知识工具：** Grok 可以直接通过 MCP 工具（如 `agent_knowledge_recall` 和 `agent_knowledge_ingest`）读取、写入和搜索其自身的记忆。
- **守护进程管理：** 插件可以自动启动和停止本地 `memoranexus-embed` 守护进程，或连接到外部 MemoraNexus 服务器。

如需了解更低级别的行为，请参阅 [MemoraNexus 的 recall API](/developer/api/recall) 和 [MemoraNexus 的 retain API](/developer/api/retain)。

## 按项目和按工具的记忆

默认情况下，Grok Build 和 Claude Code 共享 `~/.memoranexus/claude-code.json`，因此它们共享记忆。若要为每个项目提供独立的记忆库，请在 `~/.memoranexus/claude-code.json` 中设置以下内容：

```json
{
  "dynamicBankId": true,
  "dynamicBankGranularity": ["agent", "project"]
}
```

通过此配置，在 `~/projects/api` 和 `~/projects/frontend` 中运行 Grok Build 将分别存储和回忆记忆。同一仓库的 Git worktree 默认共享一个记忆库。

如果您希望 Grok Build 和 Claude Code 保持独立的记忆而不共享，请在您的 Grok Build shell 中覆盖代理名称：

```bash
export MEMORANEXUS_AGENT_NAME=grok-build
export MEMORANEXUS_BANK_ID=grok_build
grok
```

有关完整的配置参考，请参阅 [Claude Code 配置文档](/sdks/integrations/coding-agents#configuration)。

## 验证记忆是否正常工作

一个好的测试序列如下：

1. 在项目内运行 `grok`
2. 告诉它一个值得记住的决定或惯例
3. 退出以使转录被保留
4. 在同一项目中再次运行 `grok`
5. 询问之前的决定

记忆至少需要经过一个 retain 周期才能可用，因此请先完成一个完整的会话——说点什么，退出，然后开始一个新会话。如果新会话浮现出之前的决定，则说明设置正在工作。您还可以在配置中启用 `"debug": true`，以在 stderr 中看到 `[MemoraNexus]` 消息，从而确认 recall 和 retain。

## 常见错误

### 在第一个 retain 周期之前检查 recall

记忆至少需要经过一个 retain 周期才能被回忆。如果您在第一个会话时进行检查，此时还没有存储任何内容——请完成一个完整的会话并开始一个新会话。

### 忘记设置提取提供商

该插件需要一个 LLM 提供商来提取事实。如果您跳过设置 `OPENAI_API_KEY` 或 `ANTHROPIC_API_KEY`（并且没有指向外部服务器），则不会运行记忆提取。

### 假设 Grok Build 和 Claude Code 的记忆是分离的

默认情况下，这两个工具共享 `~/.memoranexus/claude-code.json` 和相同的记忆。如果需要隔离，请如上所述覆盖代理名称和银行 ID。

### 期望项目自动隔离

如果没有 `dynamicBankId`，所有项目都共享一个记忆库。如果需要按项目的记忆，请通过 `dynamicBankGranularity` 启用它。

## 常见问题

### 我需要 MemoraNexus Cloud 吗？

不需要。该插件可以通过 `memoranexus-embed` 守护进程在本地运行 MemoraNexus，或者您可以使用 `memoranexusApiUrl` 将其指向自托管服务器。MemoraNexus Cloud 只是一个选项，并非必需。

### 这会改变我使用 Grok Build 的方式吗？

不会。该插件会自动激活，并在后台捕获和回忆记忆——无需更改您的工作流程。

### 记忆的适用范围是如何定义的？

默认情况下跨工具共享。通过 `dynamicBankGranularity` 启用 `dynamicBankId` 可实现按项目隔离，或设置 `MEMORANEXUS_AGENT_NAME` 和 `MEMORANEXUS_BANK_ID` 以将 Grok Build 与 Claude Code 分开。

### 插件未列出或钩子未触发——我应该检查什么？

运行 `grok plugin list` 以确认 `memoranexus-memory` 已安装，并运行 `grok inspect` 以检查 Hooks 部分。在配置中启用 `"debug": true`，以在 stderr 中看到 `[MemoraNexus]` 消息。

## 下一步

- 启动并保护您运营的服务器
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查阅 [MemoraNexus 的 recall API](/developer/api/recall)
- 查阅 [MemoraNexus 的 retain API](/developer/api/retain)
- 阅读 Grok Build 集成文档（历史页面不可用）
