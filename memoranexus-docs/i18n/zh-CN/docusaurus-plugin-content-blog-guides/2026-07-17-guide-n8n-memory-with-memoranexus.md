---
title: "指南：使用 MemoraNexus 为 n8n 添加记忆功能"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, n8n, automation, memory]
description: "使用 @memoranexus/n8n-nodes-memoranexus 社区节点，通过 MemoraNexus 为 n8n 添加记忆功能，使任何工作流都能与其他 n8n 集成一起进行长期记忆的 retain、recall 和 reflect。"
image: /img/guides/guide-n8n-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **包可用性说明：** MemoraNexus 品牌包目前尚未发布。本页上的包管理器安装命令仅为历史示例，在配置可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。下面描述的任何云注册、定价、托管 API 密钥或目录发布说明均属于未经核实的历史工作流程。请使用您自行运营的服务器和凭据。


![指南：使用 MemoraNexus 为 n8n 添加记忆功能](/img/guides/guide-n8n-memory-with-memoranexus.svg)

如果您希望获得带有 MemoraNexus 的 **n8n 记忆**功能，最简洁的设置是使用 `@memoranexus/n8n-nodes-memoranexus` 社区节点。它添加了一个单一的 **MemoraNexus** 节点，包含三种操作 — **Retain**、**Recall** 和 **Reflect** — 您可以将其放入任何工作流中，与您现有的 Slack、Sheets、OpenAI 及其他节点并列放置。这将为您的自动化提供长期记忆，而不是让每次运行都从零开始（无状态）。

这对于 n8n 来说非常契合，因为 n8n 是自动化的连接纽带：触发器来自 Gmail、Slack、Sheets、Stripe 和 Notion，并在数百个应用中执行操作。在此之前，每次工作流运行都是无状态的。有了 MemoraNexus 节点，您可以在工作流中出现事实时 retain 它们，在 LLM 步骤之前 recall 相关上下文，并 reflect 以获取银行所了解的一切的综合答案。

本指南将逐步介绍如何安装社区节点、创建 MemoraNexus API 凭据、使用每种操作，以及一个快速验证流程，以便您确认记忆功能确实在使用中。在工作时，请保持 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 在旁边。

<!-- truncate -->

> **快速回答**
>
> 1. 在 `memoranexus-integrations/n8n` 中构建并验证集成源代码；品牌包尚未发布。
> 2. 配置您自行运营的服务器，并确保 n8n 可以访问它。
> 3. 使用该 URL 创建一个 **MemoraNexus API** 凭据，仅在需要时由运营商提供令牌。
> 4. 添加一个 **MemoraNexus** 节点并选择一种操作 — Retain、Recall 或 Reflect — 并指定一个 Bank ID（银行 ID）。
> 5. 验证后续运行是否能回忆起先前运行保留的内容。

## 前置条件

在开始之前，请确保您具备：

- 正在运行的 n8n 实例（云端或自托管）
- 您可访问的 MemoraNexus 服务器
- 如果您的部署需要身份验证，则需从服务器运营商处获取的 bearer token（承载令牌）

## 第 1 步：安装社区节点

集成源代码位于 `memoranexus-integrations/n8n`。品牌 npm 包尚未发布，且此版本的 n8n 安装尚未经过验证。请在继续之前，在您自己的 n8n 环境中构建并验证源代码。

## 第 2 步：创建 MemoraNexus API 凭据

在 n8n 中，创建一个新的 **MemoraNexus API** 凭据：

- **API URL**：您的服务器地址，必须可从 n8n 访问。`http://localhost:8888` 仅是一个本地示例；在容器内部，它指向该容器。
- **API Key**：除非您的服务器运营商提供了用于身份验证的令牌，否则请留空。

如果已配置，该凭据将使用 bearer token，并且可以与服务器的 `/health` 端点进行测试。

未配置托管账户或密钥服务。默认本地服务器没有账户身份验证；请根据您的部署配置适当的网络访问控制。

## 第 3 步：添加 MemoraNexus 节点并选择操作

向您的工作流中添加一个 **MemoraNexus** 节点，选择您创建的凭据，并从三种操作中选择一个。每种操作都需要一个 **Bank ID**（银行 ID）— 如果银行不存在，将在首次使用时创建，因此您可以将其命名为用户、客户或工作流的名称。

### Retain

将内容存储到银行中。MemoraNexus 会在调用返回后异步提取结构化事实。

| 字段 | 描述 |
|---|---|
| Bank ID | 要存储内容的记忆银行（首次使用时自动创建） |
| Content | 要 retain 的自由文本 |
| Tags | 应用于存储记忆的逗号分隔标签（例如 `user:alex,scope:profile`） |

### Recall

搜索与查询相关的银行记忆。返回一个 `results` 数组。

| 字段 | 描述 |
|---|---|
| Bank ID | 要搜索的记忆银行 |
| Query | 自然语言查询 |
| Budget | `low` / `mid` / `high` — 控制检索的详尽程度（默认为 `mid`） |
| Max Tokens | 返回的最大记忆令牌数（默认为 `4096`） |
| Tags Filter | 用于过滤 recall 的逗号分隔标签（留空表示不过滤） |

### Reflect

获取基于银行累积知识的 LLM 综合答案。返回 `text`。

| 字段 | 描述 |
|---|---|
| Bank ID | 要 reflect 的记忆银行 |
| Query | 使用银行记忆回答的问题 |
| Budget | `low` / `mid` / `high`（默认为 `mid`） |

## 您将得到什么

历史集成使用了 n8n 的 HTTP 助手；必须验证其与您的 n8n 环境的兼容性。由于这三种操作都是普通的 n8n 节点，您可以将它们连接到工作流中的任何位置：

- **Retain** 每个已关闭的支持工单、销售通话摘要或表单提交到银行
- **Recall** 在 OpenAI、Anthropic 或 Cohere 步骤之前获取相关上下文，以便 LLM 看到先前的历史记录
- **Reflect** 以在工作流内部直接询问综合问题（“我们对这个客户了解多少？”）

对于更低级别的行为，请阅读 [MemoraNexus's recall API](/developer/api/recall) 和 [MemoraNexus's retain API](/developer/api/retain)。

## 验证记忆是否正常工作

一个好的测试序列是：

1. 添加一个设置为 **Retain** 的 **MemoraNexus** 节点，Bank ID 类似于 `demo-bank`，并包含一些 Content（内容）
2. 运行工作流以保留该内容
3. 添加第二个设置为 **Recall** 的 **MemoraNexus** 节点，指向相同的 Bank ID
4. 提供一个与您保留内容相关的 Query（查询）
5. 运行它并检查 `results` 数组

例如，retain 关于客户计划的备注，然后在后续运行中 recall 客户的姓名。如果 recall 显示了之前的备注，则设置正在正常工作。

## 常见错误

### 安装后忘记重启 n8n

**MemoraNexus** 节点只有在安装社区节点并重启 n8n 后才会出现在节点面板中。

### Bank ID 不匹配

Retain 和 Recall 必须使用相同的 Bank ID 才能看到相同的记忆。拼写错误会在首次使用时创建一个全新的空银行，而不是报错。

### 过早测试 recall

MemoraNexus 会在 Retain 调用返回后异步提取事实。如果您立即 recall，刚刚保留的内容可能尚未完全处理完毕。

### 自托管时的 API URL 错误

将 API URL 设置为您的可访问部署版本，并且仅在该部署不需要身份验证时将 API Key 留空。

## 常见问题

### 我需要 MemoraNexus Cloud 吗？

不需要。自托管的 MemoraNexus 服务器也可以工作 — 将凭据的 API URL 设置为您的部署版本，如果无需身份验证，则将 API Key 留空。

### 我在哪里安装节点？

源代码位于 `memoranexus-integrations/n8n`。品牌包尚未发布；必须在您的环境中验证集成安装。

### 记忆是如何作用域的？

按 Bank ID 作用域。每种操作都接受一个 Bank ID，并且银行在首次使用时创建，因此您可以按用户、客户或工作流隔离记忆。

### 我可以用它构建什么？

任何受益于持久上下文的事物 — 一个能回忆类似过往工单的客户支持助手，一个能拉取先前接触点的销售通话教练，或一个能在跨会话中记住对话的 Slack 机器人。

## 下一步

- 启动并保护您自行运营的服务器
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus's recall API](/developer/api/recall)
- 查看 [MemoraNexus's retain API](/developer/api/retain)
- 阅读 [n8n 集成文档](/sdks/integrations/n8n)
