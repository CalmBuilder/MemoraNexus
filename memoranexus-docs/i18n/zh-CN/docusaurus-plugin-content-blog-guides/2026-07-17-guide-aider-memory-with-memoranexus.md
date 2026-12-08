---
title: "指南：使用 MemoraNexus 为 Aider 添加记忆功能"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, aider, coding-agents, memory]
description: "通过 memoranexus-aider 包装器使用 MemoraNexus 为 Aider 添加记忆功能，使每个 Aider 会话在启动前都能回忆相关的项目上下文，并在退出后保留对话记录。"
image: /img/guides/guide-aider-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **API 令牌示例：** `YOUR_API_TOKEN` 是服务器操作员仅在需要身份验证时提供的令牌的占位符；默认本地服务器没有账户身份验证。


> **包可用性：** 目前尚未发布带有 MemoraNexus 品牌标识的包。本页面上的软件包管理器安装命令仅为历史示例，在配置了可信版本之前请勿运行。请使用本仓库中的源代码；在受支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何由 MemoraNexus 管理的云服务平台、注册页面、公共软件包注册表或托管推理端点。以下任何关于云平台注册、定价、托管 API 密钥或目录发布说明的内容均描述了一个未经核实的历史工作流程。请使用您自行运营的服务器和凭据。


![指南：使用 MemoraNexus 为 Aider 添加记忆功能](/img/guides/guide-aider-memory-with-memoranexus.svg)

如果您希望**使用 MemoraNexus 为 Aider 添加记忆功能**，最简洁的设置方式是使用 `memoranexus-aider` 包装器。它替代 `aider` 命令运行，在每个会话开始前回忆相关的项目记忆，并在 Aider 退出后保留会话记录。这使得 Aider 能够在编码会话之间拥有长期记忆，而不是迫使每个新会话重新发现相同的仓库上下文。

这非常适合 Aider，因为 Aider 没有 MCP 客户端或每提示词钩子（per-prompt hook），但它会加载只读上下文文件并写入聊天历史记录文件。该包装器利用了这两者：它在启动时将回忆起的记忆注入为只读文件，并在您退出时读取聊天记录的一部分以进行保留。记忆按 git 仓库范围限定，因此项目的记忆与不相关的工作保持隔离。

本指南将引导您完成安装包装器、将其指向您的 MemoraNexus 后端、理解按仓库划分的存储策略，以及快速验证流程，以便您可以确认记忆功能确实在使用中。在工作期间，请保持 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 在手边。

<!-- truncate -->

> **快速回答**
>
> 1. `pip install memoranexus-aider aider-chat`。
> 2. 设置 `MEMORANEXUS_API_TOKEN`（云服务）或 `MEMORANEXUS_API_URL`（自托管）。
> 3. 像运行 `aider` 一样精确地运行 `memoranexus-aider` —— 所有参数都会透传。
> 4. 存储库默认使用 git 仓库名称，因此记忆是按项目划分的。
> 5. 验证后续会话是否记得先前会话存储的内容。

## 前置条件

在开始之前，请确保您具备以下条件：

- 已安装且正常工作的 Aider (`aider-chat`)
- 您可访问的 MemoraNexus 服务器
- 一个 git 仓库，因为 Aider 的记忆是按仓库范围限定的

## 第 1 步：安装包装器

将包装器与 Aider 本身一起安装。
```bash
pip install memoranexus-aider aider-chat
```
`memoranexus-aider` 是 `aider` 命令的即插即用替代品。它不会改变 Aider 的工作方式——它只是包装了启动过程，以便在会话开始前召回记忆，并在会话结束后保留记忆。

## 步骤 2：将包装器指向 MemoraNexus

对于 MemoraNexus Cloud：
```bash
export MEMORANEXUS_API_TOKEN="YOUR_API_TOKEN"
```
对于自托管的 MemoraNexus 服务器：
```bash
export MEMORANEXUS_API_URL="http://localhost:8888"
```
然后像 `aider` 一样使用它——所有参数都会透传：
```bash
memoranexus-aider                       # interactive, project memory loaded
memoranexus-aider -m "add retry logic"  # one-shot; recall uses the message
memoranexus-aider src/app.py            # any aider args
```
## 包装器如何使用内存

Aider 没有 MCP 客户端，也没有每个提示的钩子，因此该包装器在 Aider 暴露的两个点上工作：

- **回忆（之前）：** 它查询 MemoraNexus，将结果写入 `.aider.memoranexus-memory.md`，并启动 `aider --read .aider.memoranexus-memory.md …` 以便内存进入上下文。使用 `memoranexus-aider -m "fix the auth bug"` 时，消息被用作回忆查询；否则，它会运行一个通用的项目上下文查询。
- **保留（之后）：** 当 Aider 退出时，包装器读取会话期间写入的聊天历史文件切片，并将其保留到仓库的银行中。

由于 Aider 无法在对话中途挂钩，因此每次会话只回忆一次。这符合其面向会话的工作流程：每次会话开始时都包含项目已学到的内容，并在退出时保存所学内容。

有关更低级别的行为，请阅读 [MemoraNexus 的回忆 API](/developer/api/recall) 和 [MemoraNexus 的保留 API](/developer/api/retain)。

## 按仓库划分的内存银行

银行默认使用 **git 仓库名称**，因此项目的内存与其他项目隔离，并与在同一仓库上工作的其他 MemoraNexus 编辑器集成共享。

这意味着如果您也在同一存储库上使用 MemoraNexus 与其他编辑器或编码代理一起使用，它们将从相同的项目内存中获取数据。在一个工具中学到的约定在其他工具中也可用。

如果您想要不同的银行策略——例如跨几个相关仓库的共享银行——请参阅 [包自述文件](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/aider) 以获取完整的配置选项。

## 验证内存是否正常工作

一个好的测试序列是：

1. 在仓库中运行 `memoranexus-aider`
2. 进行更改并让 Aider 记录决策或约定
3. 退出会话以便转录本被保留
4. 在同一仓库中再次运行 `memoranexus-aider`
5. 询问之前的决策

例如：

- 第一次会话重构了身份验证模块，并说明了重试逻辑更改的原因
- 第二次会话询问当前的身份验证约定是什么

如果回忆出的内存文件显示了之前的决策，则设置正在正常工作。

## 常见错误

### 在 git 仓库外运行

Aider 内存是按仓库范围限定的，因此请从您希望拥有内存的仓库内部运行包装器。

### 期望会话中的回忆

回忆仅在启动时运行一次。如果您想为新任务进行新的回忆，请开始新会话或使用 `-m` 传递任务。

### 过早测试保留

转录本在 Aider 退出时被保留。如果在退出前检查，会话可能尚未存储。

### 假设内存是全局的

默认情况下，每个仓库都有自己的银行。这通常是您想要的，但不要指望一个仓库能回忆另一个仓库的上下文。

## 常见问题

### 我需要 MemoraNexus Cloud 吗？

不需要。自托管的 MemoraNexus 服务器也可以工作——设置 `MEMORANEXUS_API_URL`。

### 这会改变我使用 Aider 的方式吗？

不会。所有参数都会透传，因此您使用 `memoranexus-aider` 的方式与使用 `aider` 完全相同。

### 内存是如何限定范围的？

按 git 仓库限定，默认使用仓库名称作为银行。

### 这与其它编码代理集成类似吗？

精神上是的。Aider 使用只读上下文文件和聊天历史，而不是插件或 MCP，但“回忆在前 / 保留在后”的模式是相同的。比较 [OpenCode 集成](/sdks/integrations/coding-agents) 和 [Claude Code 集成](/sdks/integrations/coding-agents)。

## 下一步

- 启动并保护您操作的服务器
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的回忆 API](/developer/api/recall)
- 查看 [MemoraNexus 的保留 API](/developer/api/retain)
- 阅读 [Aider 集成文档](/sdks/integrations/aider)
