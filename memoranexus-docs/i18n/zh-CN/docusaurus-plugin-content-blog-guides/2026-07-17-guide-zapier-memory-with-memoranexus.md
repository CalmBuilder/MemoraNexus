---
title: "指南：使用 MemoraNexus 添加 Zapier 记忆"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, zapier, automation, memory]
description: "使用 MemoraNexus Zapier 应用添加 MemoraNexus 记忆，使您的 Zaps 能够在 7,000 多个应用中跨长期记忆进行 retain、recall 和 reflect。"
image: /img/guides/guide-zapier-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **部署说明：** 未配置任何由 MemoraNexus 管理的云、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布说明的内容均描述了一个未经核实的历史工作流程。请使用您自己操作的服务器和凭据。


![指南：使用 MemoraNexus 添加 Zapier 记忆](/img/guides/guide-zapier-memory-with-memoranexus.svg)

如果您希望获得带有 MemoraNexus 的 Zapier 记忆，设置方法是使用 MemoraNexus Zapier 应用。它添加了三个操作 — Retain、Recall 和 Reflect — 以及当记忆事件触发时启动 Zap 的即时触发器。这为您的 Zaps 提供了长期记忆，而不是让每个自动化都保持无状态，从而使上下文能够在 MemoraNexus 和 Zapier 连接的数千个应用之间流动。

这对于 Zapier 来说是一个很好的契合点，因为 Zapier 已经连接了 Gmail、Slack、Sheets、HubSpot、Notion、表单等成千上万的应用。单独来看，这些 Zaps 在每次运行之间会忘记所有内容。通过 MemoraNexus 步骤，您可以存储发生的情况，在 AI 步骤之前搜索历史记录，在 Zap 内部获取基于事实的答案，甚至在记忆操作完成的瞬间启动一个新的 Zap。

本指南将引导您在 Zapier 中连接您的 MemoraNexus 账户，使用 Retain、Recall 和 Reflect 操作，连接记忆事件触发器，并进行快速验证流程，以便您可以确认记忆确实在被使用。在工作期间，请保留 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 在旁边。

<!-- truncate -->

> **快速回答**
>
> 1. 启动您自己操作的服务器并配置适当的访问控制。仅在需要时从服务器操作员处获取令牌。
> 2. 连接一个可访问的服务器端点。原生 Zapier 应用的发布和端到端兼容性尚未验证。
> 3. 使用 **Retain** 操作将内容存储在记忆库中。
> 4. 在 AI 步骤之前，使用 **Recall** 或 **Reflect** 操作搜索该库。
> 5. 验证后续的 Zap 是否显示了早期 Zap 存储的内容。

## 前提条件

在开始之前，请确保您拥有：

- 一个 Zapier 账户
- 一个您自己操作的、可访问的 MemoraNexus 服务器
- 如果您的部署需要身份验证，则从服务器操作员处获取的 bearer token（承载令牌）

## 第 1 步：获取 MemoraNexus API 密钥

启动您自己操作的服务器。未配置托管注册或密钥服务；仅在启用身份验证时从服务器操作员处获取令牌。

如果您自行托管且在没有身份验证的情况下运行，您可以跳过密钥 — 连接可以使用空白密钥建立。

## 第 2 步：在 Zapier 中连接 MemoraNexus

在 Zapier 中，添加一个 MemoraNexus 步骤并连接您的账户。连接需要两个字段：

- **API 密钥** — 如果需要身份验证，则由服务器操作员提供的 bearer token。
- **API URL** — 可从 Zapier 访问的服务器地址。托管 Zapier 无法通过 `localhost` 访问您自己的计算机；在暴露之前，请配置 HTTPS 和访问控制。

连接后，每个 MemoraNexus 步骤都会暴露一个 **Bank（库）** 字段作为动态下拉菜单。您可以选择现有的库或输入新的库 id — 库会在首次使用时创建。

## 第 3 步：将 Retain 内容存入库

**Retain** 操作将内容存储在记忆库中。MemoraNexus 在调用返回后异步提取事实。

| 字段      | 描述                                                                 |
| --------- | -------------------------------------------------------------------- |
| Bank      | 要存储的记忆库（动态下拉菜单；首次使用时自动创建）                   |
| Content   | 要 retain 的自由文本                                              |
| Context   | 内容的可选上下文                                                     |
| Tags      | 逗号分隔的标签                                                       |
| Timestamp | 内容发生的时间（默认为当前时间）                                     |

一种典型用法是触发器在某些完成的事件上触发 — 例如关闭的工单、表单提交、通话摘要 — 将其文本输入到 **Retain** 中，使其成为库的一部分。

## 第 4 步：在 AI 步骤之前 Recall 或 Reflect

要将上下文拉取出来，请使用两种搜索操作之一。

**Recall** 在库中搜索与查询相关的记忆并返回匹配项：

| 字段             | 描述               |
| ---------------- | ------------------ |
| Bank             | 要搜索的记忆库     |
| Query            | 自然语言查询       |
| Budget           | `low` / `mid` / `high` |
| Tags / Tags Match| 可选的标签过滤器   |

**Reflect** 返回一个基于库记忆的单个 LLM 合成答案：

| 字段   | 描述               |
| ------ | ------------------ |
| Bank   | 记忆库             |
| Query  | 要回答的问题       |
| Budget | `low` / `mid` / `high` |

在 AI 步骤之前放置一个 **Recall** 步骤，以便模型看到历史记录，或者当您希望在 Zap 内部获得现成的基于事实的答案时使用 **Reflect**。对于更低级别的行为，请参阅 [MemoraNexus's recall API](/developer/api/recall) 和 [MemoraNexus's retain API](/developer/api/retain)。

## 第 5 步：从记忆事件触发 Zaps

源定义了两个即时触发器（REST Hooks）。集成兼容性尚未验证，且 `memory_defense.triggered` 未作为 Zapier 触发器公开：

| 触发器                      | 触发时机                                                    |
| ---------------------------- | ------------------------------------------------------------- |
| **Retain Completed**         | 异步 retain 完成处理时                                    |
| **Consolidation Completed**  | 记忆整合综合观察结果/心理模型时                               |

这些允许您在记忆工作完成的瞬间启动 Zap — 例如，格式化来自 **Consolidation Completed** 触发器的新观察结果，并发布到 Slack，以便团队了解智能体学到了什么。

## 您将获得的功能

这些组件共同使记忆成为您自动化中的头等大事：

- **Retain** 每个关闭的工单、表单提交或通话摘要到记忆库中
- **Recall** AI 步骤之前的相关上下文，以便模型看到历史记录
- **Reflect** 直接在 Zap 内获取合成的、基于记忆的答案
- **Trigger** 在记忆操作完成的瞬间触发 Zap

由于 **Bank** 字段在所有操作和触发器之间共享，所有读取和写入同一库的内容都源自相同的记忆。

## 验证记忆是否正常工作

一个好的测试序列是：

1. 构建一个包含 **Retain** 步骤的 Zap，将一段独特的内容存储到测试库中
2. 运行 Zap 以保留内容
3. 构建第二个 Zap，其中包含指向同一库的 **Recall**（或 **Reflect**）步骤
4. 查询之前的内容
5. 确认召回的结果显示了第一个 Zap 存储的内容

例如，retain 一条笔记，指出特定客户更喜欢电子邮件而非电话，然后在随后的 Zap 中 recall “这个客户偏好如何联系？”如果召回的记忆显示了之前的笔记，则设置正在正常工作。

## 常见错误

### 为 retain 和 recall 使用不同的库

Retain 和 recall 必须指向相同的 **Bank** 才能看到相同的记忆。如果您输入略有不同的库 id，recall Zap 将会看起来为空。

### 过早测试 recall

Retain 在调用返回后异步提取事实。如果您立即检查 recall，内容可能尚未完全处理 — 等待 retain 完成，或者触发 **Retain Completed**。

### 将 API URL 留在 Cloud 上用于自托管实例

将 URL 指向您自己可访问的服务器，并且仅在该部署在没有身份验证的情况下运行时，才将 API Key 留空。

### 期望在完全隔离的实例上触发触发器

触发器依赖于您的 MemoraNexus 实例向 Zapier 的 webhook URL 发送出站 POST。任何具有出站互联网连接的实例都可以工作；完全隔离的实例无法传递触发事件。

## 常见问题

### 我需要 MemoraNexus Cloud 吗？

不需要。自托管的 MemoraNexus 服务器也可以工作 — 将连接的 **API URL** 指向您的实例，如果它没有运行身份验证，则将 **API Key** 留空。

### 我可以将记忆连接到哪些应用？

Zapier 支持的任何应用。由于 MemoraNexus 步骤是普通的 Zapier 操作和触发器，它们可以与 Zapier 生态系统中的数千个应用组合使用。

### Recall 和 Reflect 有什么区别？

**Recall** 返回与您的查询匹配的记忆。**Reflect** 返回一个基于库记忆的单个 LLM 合成答案。使用 Recall 将上下文馈送到您自己的 AI 步骤；当您想要现成的基于事实的答案时使用 Reflect。

### 记忆的作用域是什么？

按记忆库划分。每个操作和触发器上的 **Bank** 字段选择您从中读取或写入哪个库，库会在首次使用时创建。

## 下一步

- 启动并保护您自己操作的服务器
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus's recall API](/developer/api/recall)
- 查看 [MemoraNexus's retain API](/developer/api/retain)
- 阅读 [Zapier 集成文档](/sdks/integrations/zapier)
