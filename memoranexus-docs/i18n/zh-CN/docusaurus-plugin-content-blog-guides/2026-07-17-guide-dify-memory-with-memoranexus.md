---
title: "指南：使用 MemoraNexus 为 Dify 添加记忆功能"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, dify, agents, memory]
description: "通过插件为 Dify 添加 MemoraNexus 记忆功能，该插件提供了 Retain、Recall 和 Reflect 工具，您可以将它们放入任何 Dify 工作流、聊天流或智能体应用中。"
image: /img/guides/guide-dify-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **部署说明：** 未配置 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布说明的内容均描述了一个未经核实的历史工作流程。请使用您自行操作的服务器和凭据。


![指南：使用 MemoraNexus 为 Dify 添加记忆功能](/img/guides/guide-dify-memory-with-memoranexus.svg)

如果您希望**在 Dify 中使用带有 MemoraNexus 的记忆功能**，最简洁的设置方式是使用 MemoraNexus Dify 插件。它添加了三个工具——Retain、Recall 和 Reflect——您可以将它们与其他的 LLM、搜索和工具节点一起放入任何 Dify 工作流中。这使得 Dify 能够在多次运行之间拥有长期记忆，而不是强制每次工作流执行都从无状态开始。

这非常适合 Dify，因为 Dify 是一个视觉化工作流构建器，拥有不断增长的工具和插件生态系统，但其工作流默认情况下在运行之间是无状态的。该插件使用了与 Dify 中其他所有内容相同的节点模型：您放置一个 Retain 节点来存储内容，一个 Recall 节点在 LLM 步骤之前拉取相关上下文，或者一个 Reflect 节点来对知识库提出综合性问题。

本指南将引导您完成安装插件、添加 MemoraNexus 凭据、将三个工具连接到工作流以及快速验证流程的步骤，以便您可以确认记忆功能确实在使用中。在工作时，请保留 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 在旁边。

<!-- truncate -->

> **快速回答**
>
> 1. 在 `memoranexus-integrations/dify` 中为您的 Dify 环境构建并验证插件源代码。
> 2. 打开 MemoraNexus 插件并添加您的 **API URL** 和 **API Key** 凭据。
> 3. 在 LLM 步骤之前添加一个 **Recall** 节点以拉取相关上下文。
> 4. 添加一个 **Retain** 节点以将新内容存储到知识库中。
> 5. 验证后续运行是否回忆起了早期运行所存储的内容。

## 前提条件

在开始之前，请确保您具备以下条件：

- 一个可以安装插件并构建工作流的 Dify 实例
- 一个您可以操作的可达 MemoraNexus 服务器
- 如果您的部署需要身份验证，则提供来自服务器操作员的 bearer token（承载令牌）

## 第 1 步：安装插件

源代码位于 `memoranexus-integrations/dify`。为您的 Dify 环境构建并安装它。尚未验证市场发布、可下载的 `.difypkg` 以及与本次发布的端到端兼容性。

## 第 2 步：添加您的 MemoraNexus 凭据

打开 MemoraNexus 插件并添加凭据：

- **API URL** — 使用 Dify 可达的服务器地址；`http://localhost:8888` 是一个本地示例，当 Dify 在容器中运行时指代 Dify 的容器。
- **API Key** — 仅当您的服务器操作员要求身份验证时才提供令牌。

未配置托管账户或密钥服务。默认本地服务器没有账户身份验证；请配置适合您部署的网络访问控制。

## 第 3 步：将工具连接到工作流

该插件为您提供三个工具，您可以像放置任何其他 Dify 节点一样放置它们。

- **Retain** — 在知识库中存储自由文本内容。字段包括 **Bank ID**（要存储到的记忆库，首次使用时自动创建）、**Content**（要保留的自由文本）和可选的 **Tags**（逗号分隔）。MemoraNexus 会在调用返回后异步提取事实。
- **Recall** — 搜索知识库中与查询相关的记忆。字段包括 **Bank ID**、**Query**（自然语言）、**Budget**（`low` / `mid` / `high`）、**Max Tokens**（返回令牌的限制）和可选的 **Tags**。它返回一个 `results` 数组。
- **Reflect** — 获取基于知识库的 LLM 综合答案。字段包括 **Bank ID**、**Query**（要回答的问题）和 **Budget**（`low` / `mid` / `high`）。它返回一个 `text` 字段。

典型的形状是在 LLM 步骤之前放置一个 **Recall** 节点以显示先前的历史记录，然后在运行之后放置一个 **Retain** 节点以将新内容存储回同一个知识库。

有关底层行为，请参阅 [MemoraNexus 的 recall API](/developer/api/recall) 和 [MemoraNexus 的 retain API](/developer/api/retain)。

## 您将得到什么

由于这些工具是普通的 Dify 节点，您可以在不离开视觉构建器的情况下将记忆功能放入聊天流、工作流和智能体应用中：

- **客户支持助手** — 每个已关闭的工单都会保留其解决方案。每个新工单开始时都会针对知识库进行 Recall，以显示类似的过往问题，然后将该上下文传递给您的 LLM 节点以起草第一封回复。
- **销售通话教练** — 每次通话后都会保留通话摘要。在下一次准备通话之前，针对潜在客户名称的 Recall 会将每一次之前的接触点拉到每日准备文档中。
- **知识库智能体** — 上传的文档会被保留，并且聊天流使用 Recall 而不是仅基于向量数据库的检索来获取事实提取、去重和时间感知的结果。

## 验证记忆功能是否正常工作

一个好的测试序列是：

1. 运行一个以 **Retain** 节点结尾并将内容写入知识库的工作流
2. 存储一个独特的信息——例如一个决定或一个客户细节
3. 运行第二个包含 **Recall** 节点的工作流，读取相同的 **Bank ID**
4. 查询早期的信息
5. 确认早期信息出现在 `results` 数组中

如果 Recall 节点显示了早期运行所存储的内容，则设置正在正常工作。

## 常见错误

### Bank ID 不匹配

只有当 Recall 和 Retain 使用相同的 **Bank ID** 时，它们才会共享记忆。如果后续的 Recall 返回空值，请检查它是否指向早期 Retain 写入的那个知识库。

### 在 Retain 后立即测试 Recall

Retain 会在调用返回后异步提取事实。如果您在 Retain 完成的瞬间进行 Recall，这些事实可能还无法被搜索到。

### 缺少或错误的凭据

如果工具报错，请确认 **API URL** 可从 Dify 访问，并且设置了部署所需的任何令牌。

### 将 Reflect 误认为 Recall

Recall 返回一个包含记忆的 `results` 数组；Reflect 返回一个合成的 `text` 答案。使用 Recall 来为 LLM 步骤提供输入，并在您希望直接获得合成答案时使用 Reflect。

## 常见问题

### 我需要 MemoraNexus Cloud 吗？

不需要。自托管的 MemoraNexus 服务器也可以工作——将插件的 **API URL** 指向它，对于未经身份验证的实例，API 密钥是可选的。

### 插件在 Dify 中的哪里出现？

安装后，**MemoraNexus** 插件会显示在工作流编辑器的 **Tools**（工具）下。

### 记忆是如何分区的？

按 **Bank ID** 分区。每个知识库都是一个独立的记忆存储，您可以选择每个工具节点从中读取或写入哪个知识库。

### 我应该使用哪个工具？

使用 **Retain** 存储内容，使用 **Recall** 在 LLM 步骤之前拉取相关记忆，使用 **Reflect** 获取基于知识库的 LLM 综合答案。
## 后续步骤

- 启动并保护您运营的服务器
- 阅读 [MemoraNexus 完整文档](/)
- 查看 [快速入门指南](/developer/api/quickstart)
- 查阅 [MemoraNexus 的 recall API](/developer/api/recall)
- 查阅 [MemoraNexus 的 retain API](/developer/api/retain)
- 阅读 [Dify 集成文档](/sdks/integrations/dify)
