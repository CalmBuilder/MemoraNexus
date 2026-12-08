---
title: "指南：使用 MemoraNexus 添加 Flowise 内存"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, flowise, agents, memory]
description: "使用三个工具节点 — Retain、Recall、Reflect — 通过 MemoraNexus 添加 Flowise 内存，以便任何聊天流或代理都能存储、recall 和基于长期内存进行推理。"
image: /img/guides/guide-flowise-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **包可用性：** MemoraNexus 品牌的产品目前尚未发布。本页上的包管理器安装命令是历史示例，在配置可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。下面描述的任何云注册、定价、托管 API 密钥或目录发布说明均描述了一个未经核实的历史工作流程。请使用您自己运营的服务器和凭据。


![指南：使用 MemoraNexus 添加 Flowise 内存](/img/guides/guide-flowise-memory-with-memoranexus.svg)

如果您想要**带有 MemoraNexus 的 Flowise 内存**，设置涉及三个工具节点 — **MemoraNexus Retain**、**MemoraNexus Recall** 和 **MemoraNexus Reflect** — 它们可以插入到任何聊天流或代理流中，与您的其他 LangChain 工具并列。每个节点都返回一个 LangChain `DynamicStructuredTool`，因此它可以嵌入到任何接受工具的代理中，并且它们共同赋予流程跨会话的长期内存，而不是保持无状态。

这非常适合 Flowise，因为 Flowise 是源自 LangChain 的可视化构建器，其代理已经知道如何调用工具。您附加内存节点，在它们之间共享一个 MemoraNexus 凭据，代理就会学会在回答之前 recall 上下文，并在有意义的交流之后 retain 它。默认银行 ID (Default Bank ID) 选择一个内存库；请在您的部署中单独强制执行用户或会话访问控制。

本指南将引导您将节点复制到 Flowise 结帐中，创建 MemoraNexus 凭据，将三个工具连接到对话代理，并进行快速验证流程，以便您可以确认内存确实在使用中。在工作时，请保留 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 在旁边。

<!-- truncate -->

> **快速答案**
>
> 1. 将 MemoraNexus Retain、Recall 和 Reflect 节点以及凭据类复制到 Flowise 结帐中，然后执行 `pnpm add memoranexus-sdk`、`pnpm install`、`pnpm build`、`pnpm start`。
> 2. 使用您的服务器 URL 以及（如果运营商要求）Bearer Token 创建一个 **MemoraNexus API** 凭据。
> 3. 将三个工具节点附加到对话代理，所有节点共享该凭据。
> 4. 在每个节点上将默认银行 ID (Default Bank ID) 设置为类似 `user-${sessionId}` 的内容，以便内存按用户隔离。
> 5. 验证后续轮次是否回忆起了早期轮次存储的内容。

## 前提条件

在开始之前，请确保您拥有：

- 您可以在本地构建和运行的 Flowise 结帐（`git clone` 的 `FlowiseAI/Flowise`）
- 可用于构建和运行 Flowise 的 `pnpm`
- 您可以操作的可达 MemoraNexus 服务器
- 如果您的部署需要身份验证，则提供来自服务器运营商的 Bearer Token

## 第 1 步：将节点复制到 Flowise 结帐中

Flowise 仅在其主 monorepo 内分发节点，因此今天的安装意味着使用带有复制的 MemoraNexus 节点的 Flowise 结帐。面向用户的发行版将是提交给 `FlowiseAI/Flowise` 的上游 PR。

```bash
git clone https://github.com/FlowiseAI/Flowise.git
cd Flowise

# Copy the three tool nodes
cp -r /path/to/memoranexus/memoranexus-integrations/flowise/nodes/tools/MemoraNexus* \
  packages/components/nodes/tools/

# Copy the credential class
cp /path/to/memoranexus/memoranexus-integrations/flowise/credentials/MemoraNexusApi.credential.ts \
  packages/components/credentials/

# Add the client dep
cd packages/components && pnpm add memoranexus-sdk
cd ../.. && pnpm install && pnpm build
pnpm start  # opens http://localhost:3000
```

一旦 Flowise 启动，三个 MemoraNexus 工具节点将在节点调色板中与您的其他工具一起可用。

## 第 2 步：创建 MemoraNexus 凭据

在 Flowise 中，创建类型为 **MemoraNexus API** 的新凭据：

- **API URL** — 使用从 Flowise 可访问的服务器地址；`http://localhost:8888` 仅是本地示例。
- **API Key** — 仅当您的服务器运营商需要身份验证时才提供令牌。

配置您自己运营的 MemoraNexus 服务器的端点。仅在该服务器需要凭据时提供凭据。

## 第 3 步：将三个工具附加到代理

每个 MemoraNexus 工具节点都返回一个 LangChain `DynamicStructuredTool`，因此它可以嵌入到任何接受工具的 Flowise 代理中。典型的对话支持代理配方如下：

1. **ChatOpenAI**（或任何聊天 LLM）
2. 一个带有三个附加工具的 **Conversational Agent**：MemoraNexus Retain + MemoraNexus Recall + MemoraNexus Reflect，所有节点共享相同的 MemoraNexus API 凭据
3. 在每个工具上将 **默认银行 ID (Default Bank ID)** 设置为类似 `user-${sessionId}` 的内容
4. 代理学会在回答之前调用 Recall，并在有意义的交流之后调用 Retain。使用 Reflect 来提示“关于这个用户我们知道什么？”

## 每个工具的作用

这三个节点映射到 MemoraNexus 的核心内存操作，代理在调用时传递输入字段：

- **MemoraNexus Retain** 将自由文本内容存储在内存库中；MemoraNexus 在调用返回后异步提取事实。该节点有一个 **默认银行 ID (Default Bank ID)** 字段，代理传递 `bankId`、`content` 和可选的 `tags`。
- **MemoraNexus Recall** 搜索与查询相关的内存并返回排序结果。它具有 **默认银行 ID (Default Bank ID)** 和 **默认预算 (Default Budget)**（`low` / `mid` / `high`）字段，代理传递 `bankId`、`query` 和可选的 `budget`、`maxTokens`、`tags`。
- **MemoraNexus Reflect** 返回针对内存库由 LLM 合成的答案。它具有 **默认银行 ID (Default Bank ID)** 和 **默认预算 (Default Budget)** 字段，代理传递 `bankId`、`query` 和可选的 `budget`。

当代理不传递自己的 `bankId` 时，每个节点上的默认银行 ID 将被使用。对于更低级别的行为，请阅读 [MemoraNexus 的 recall API](/developer/api/recall) 和 [MemoraNexus 的 retain API](/developer/api/retain)。

## 验证内存是否正常工作

一个好的测试序列是：

1. 运行一个带有所有三个 MemoraNexus 工具附加且设置了默认银行 ID 的聊天流
2. 告诉代理一些它应该记住的东西（偏好、决定、事实）
3. 让代理对该交流调用 Retain
4. 针对同一银行开始新的轮次或会话
5. 询问之前的细节，以便代理调用 Recall

例如：

- 第一轮告诉代理用户偏好 Rust 的简洁答案
- 后续轮次询问代理应如何为该用户格式化代码

如果代理通过 Recall 展示了之前的偏好，则设置正在工作。您还可以使用 Reflect 提出合成性问题，如“关于这个用户我们知道什么？”

## 常见错误

### 节点未共享凭据

所有三个工具节点都应指向相同的 MemoraNexus API 凭据。如果一个使用不同的凭据或 URL，它可能会写入或读取不同的后端。

### 银行 ID 不匹配

Retain 和 Recall 必须定位同一个银行，内存才能延续。如果 Retain 写入一个默认银行 ID，而 Recall 从另一个读取，则之前的上下文不会浮现。

### 在 retain 运行之前测试 recall

MemoraNexus 在 Retain 返回后异步提取事实。如果您立即 recall，最新内容可能尚未完全处理。

### 期望在不附加工具的情况下拥有内存

Flowise 聊天流本身在会话之间是无状态的。只有附加了 MemoraNexus 工具节点且代理实际调用它们时，内存才存在。

## 常见问题解答

### 我需要 MemoraNexus Cloud 吗？

不需要。自托管的 MemoraNexus 服务器也可以工作 — 将凭据的 API URL 设置为您的自托管 URL。对于自托管的未认证实例，API Key 是可选的。

### 内存是如何分区的？

按银行分区。在每个节点上设置默认银行 ID — 银行 ID 选择数据；单独配置访问控制。

### Recall 和 Reflect 有什么区别？

Recall 搜索银行并返回排序结果供代理读取。Reflect 返回针对银行由 LLM 合成的单个答案，这对于诸如“关于这个客户我们知道什么？”之类的问题更好。

### 为什么复制节点而不是安装包？

Flowise 仅在其主 monorepo 内分发节点，因此今天您需要将节点复制到 Flowise 结帐中。面向用户的发行版将是提交给 `FlowiseAI/Flowise` 的上游 PR。

## 下一步

- 启动并保护您运营的服务器
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的 recall API](/developer/api/recall)
- 查看 [MemoraNexus 的 retain API](/developer/api/retain)
- 阅读 [Flowise 集成文档](/sdks/integrations/flowise)
