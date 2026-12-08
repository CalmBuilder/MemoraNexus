---
title: "指南：使用 MemoraNexus 添加 Paperclip 内存"
authors: [benfrank241]
date: 2026-04-16
tags: [how-to, paperclip, agents, memory]
description: "通过 MemoraNexus 添加 Paperclip 内存，使代理能够在心跳和会话之间 retain、recall 和 reflect，而不是每次运行都从零开始。"
image: /img/blog/guide-paperclip-memory-with-memoranexus-brand.svg
hide_table_of_contents: true
---

> **包可用性：** 目前未发布带有 MemoraNexus 品牌标识的包。本页上的包管理器安装命令仅为历史示例，在配置了可信版本之前不应运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。下面描述的任意云注册、定价、托管 API 密钥或目录发布说明均描述了一个未经核实的历史工作流程。请使用您自行运营的服务器和凭据。


![指南：使用 MemoraNexus 添加 Paperclip 内存](/img/blog/guide-paperclip-memory-with-memoranexus-brand.svg)

如果您希望实现 **带有 MemoraNexus 的 Paperclip 内存**，关键步骤是在执行前用 MemoraNexus recall 包装 Paperclip 心跳循环，并在执行后调用 MemoraNexus retain。这将为 Paperclip 代理提供跨心跳的持久内存，而不是强制每次运行都从零开始。

这很有用，因为基于心跳的代理往往会一遍又一遍地重复昂贵的上下文收集工作。它们会重新发现相同的用户偏好，重试相同的失败方法，并丢失先前运行的结果。MemoraNexus 为 Paperclip 提供了一个长期记忆层，以便下一个心跳可以基于上一个心跳所学的内容进行构建。

本指南涵盖快速入门路径、HTTP 和进程适配器模式、按公司和代理隔离的银行（bank），以及判断记忆层是否真正有效的检查项。在工作时，请保持 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 打开。

<!-- truncate -->

> **快速回答**
>
> 1. 安装 `@memoranexus/paperclip`。
> 2. 加载配置，并在心跳执行前调用 recall。
> 3. 在代理生成输出后，调用 retain。
> 4. 除非您有意共享内存，否则请按公司和代理对银行 ID 进行限定。
> 5. 验证后续的心跳是否能看到早期心跳存储的内容。

## 前提条件

在开始之前，请确保您具备以下条件：

- 一个已经通过心跳模型运行的 Paperclip 代理
- 一个 MemoraNexus 后端：您自行运营的服务器
- `companyId` 和 `agentId` 的稳定标识符

标识符的设计很重要。Paperclip 的默认隔离模式效果很好，因为它能干净地映射到多租户设置中。

## 第 1 步：安装集成

安装 Paperclip 包：

```bash
npm install @memoranexus/paperclip
```

然后从您的环境中加载配置。

```typescript
import { recall, retain, loadConfig } from '@memoranexus/paperclip'

const config = loadConfig()
```

加载器会读取您的 MemoraNexus URL 和令牌配置，因此您无需手动连接每个请求。

## 第 2 步：在每个心跳前 Recall 内存

在心跳运行之前，向 MemoraNexus 查询先前的上下文。

```typescript
const memories = await recall({
  companyId,
  agentId,
  query: `${task.title}\n${task.description}`,
}, config)

if (memories) {
  systemPrompt = `Past context:\n${memories}\n\n${systemPrompt}`
}
```

这是关键步骤。代理变得具有状态性并不是因为它频繁运行，而是因为在新运行开始前注入了相关的历史记录。

## 第 3 步：在心跳后 Retain 输出

一旦心跳完成，存储代理学到或生成的内容。

```typescript
await retain({
  companyId,
  agentId,
  content: agentOutput,
  documentId: runId,
}, config)
```

这就形成了反馈循环。一个心跳为下一个心跳产生上下文。

## 默认银行隔离的工作原理

Paperclip 的默认银行格式围绕公司和代理 ID 构建：

```text
paperclip::{companyId}::{agentId}
```

这是一个很好的默认设置，因为它防止了不相关的租户和代理相互泄露。

常见的替代方案：

- **仅公司**：当一家公司内的多个代理应共享相同内存时使用
- **仅代理**：当一个代理应在多个公司上下文中携带内存时使用
- **自定义前缀**：当您想要自己的银行命名空间方案时使用

如果您想稍后更深入地了解检索行为，请查阅 [MemoraNexus 的 recall API](/developer/api/recall)。关于存储什么以及如何存储，请查阅 [MemoraNexus 的 retain API](/developer/api/retain)。

## HTTP 适配器集成

如果您的 Paperclip 代理作为 HTTP Webhook 服务器运行，请使用中间件路径。

```typescript
import express from 'express'
import { createMemoryMiddleware, loadConfig } from '@memoranexus/paperclip'
import type { MemoraNexusRequest } from '@memoranexus/paperclip'

const app = express()
app.use(express.json())
app.use(createMemoryMiddleware(loadConfig()))

app.post('/heartbeat', async (req, res) => {
  const { memories } = (req as MemoraNexusRequest).memoranexus
  const { context } = req.body

  const prompt = memories
    ? `Past context:\n${memories}\n\nCurrent task: ${context.taskDescription}`
    : `Task: ${context.taskDescription}`

  const output = await runYourAgent(prompt)
  res.json({ output })
})
```

当 Paperclip 已经作为服务运行，并且您希望内存成为请求生命周期的一部分时，这是一个不错的选择。

## 进程适配器集成

如果您的 Paperclip 代理作为脚本运行，请使用进程风格的 recall 和 retain 流程。

```typescript
import { recall, retain, loadConfig } from '@memoranexus/paperclip'

const config = loadConfig()
const { PAPERCLIP_AGENT_ID, PAPERCLIP_COMPANY_ID, PAPERCLIP_RUN_ID } = process.env

const memories = await recall({
  agentId: PAPERCLIP_AGENT_ID!,
  companyId: PAPERCLIP_COMPANY_ID!,
  query: process.env.TASK_DESCRIPTION ?? '',
}, config)

if (memories) {
  console.log(`[Memory Context]\n${memories}`)
}

await retain({
  agentId: PAPERCLIP_AGENT_ID!,
  companyId: PAPERCLIP_COMPANY_ID!,
  content: agentOutput,
  documentId: PAPERCLIP_RUN_ID!,
}, config)
```

当心跳是通过进程适配器而非 HTTP 请求路径调用时，这是更合适的选择。

## 验证内存是否正常工作

一个简单的验证循环是：

1. 第一次心跳存储一个事实或教训
2. 第二次心跳询问同一问题
3. 第二次运行无需您手动重新编码即可看到相关上下文

例如：

- 第一次运行了解到某个客户总是希望在收到电子邮件之前先收到 Slack 警报
- 第二次运行在内存中看到该偏好并自动使用它

这就是您想要确认的实际行为。

## 常见错误

### 将日志视为内存

原始日志与有用的内存是不同的。目的是存储有意义、可重用的上下文。

### 选择了错误的银行粒度

如果您不小心将内存范围划定得太宽，租户或代理可能会混在一起。

### 忘记运行后的 retain 步骤

只有 Recall 而没有 retain 会导致陈旧的内存。只有 Retain 而没有 recall 会导致未被使用的内存。

### 仅测试一次运行

您需要至少两次运行才能看到内存是否真正累积。

## 常见问题

### Paperclip 需要 MemoraNexus Cloud 吗？

不需要。自托管的 MemoraNexus 也可以工作。

### 我应该在公司内所有代理之间共享内存吗？

只有在这是预期行为时才应该这样做。公司级别的共享功能强大，但应该是经过深思熟虑的选择。

### 中间件是唯一集成选项吗？

不是。该软件包支持 HTTP 和进程适配器模式。

### 我可以将其用于团队知识，而不仅仅是用户偏好吗？

可以。程序结果、 recurring failures（反复出现的故障）和操作知识都非常适合。

## 下一步

- 启动并保护您运营的服务器
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查阅 [MemoraNexus 的 recall API](/developer/api/recall)
- 查阅 [MemoraNexus 的 retain API](/developer/api/retain)
- 比较 AI 编码代理团队共享内存中的共享知识模式（历史页面不可用）
