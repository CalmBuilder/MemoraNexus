---
sidebar_position: 5
title: "Vercel Chat SDK 持久化内存与 MemoraNexus | 集成"
description: "为您的 Vercel Chat SDK 机器人提供跨 Slack、Discord、Teams 等平台的持久化、按用户隔离的内存。单个处理器包装器，无需自定义连接逻辑。"
---

> **包可用性：** MemoraNexus 品牌的包目前尚未发布。本页面上的包管理器安装命令仅为历史示例，在配置了可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

# Vercel Chat SDK

我们构建了 `@memoranexus/chat`，旨在为 [Vercel Chat SDK](https://github.com/vercel/chat) 机器人提供持久化、按用户隔离的内存，且仅需一个处理器包装器。该集成适用于 Slack、Discord、Teams、Google Chat、GitHub 和 Linear —— 无需自定义连接逻辑。

[查看更新日志 →](/changelog/integrations/chat)

## 设置

:::info 托管服务
尚未配置托管服务。请使用您自己部署的端点。
:::

## 安装

```bash
npm install @memoranexus/chat
```

## 快速开始

```typescript
import { Chat } from 'chat';
import { MemoraNexusClient } from 'memoranexus-sdk';
import { withMemoraNexusChat } from '@memoranexus/chat';
import { streamText } from 'ai';
import { openai } from '@ai-sdk/openai';

const chat = new Chat({ connectors: [/* your connectors */] });
const memoranexus = new MemoraNexusClient({ apiKey: process.env.MEMORANEXUS_API_KEY });

chat.onNewMention(
  withMemoraNexusChat(
    {
      client: memoranexus,
      bankId: (msg) => msg.author.userId, // per-user memory
    },
    async (thread, message, ctx) => {
      await thread.subscribe();

      const result = await streamText({
        model: openai('gpt-4o'),
        system: ctx.memoriesAsSystemPrompt(),
        messages: [{ role: 'user', content: message.text }],
      });

      // Stream the response
      const chunks: string[] = [];
      for await (const chunk of result.textStream) {
        chunks.push(chunk);
      }
      const fullResponse = chunks.join('');
      await thread.post(fullResponse);

      // Store the conversation in memory
      await ctx.retain(
        `User: ${message.text}\nAssistant: ${fullResponse}`
      );
    }
  )
);
```

## 配置

### `withMemoraNexusChat(options, handler)`

`withMemoraNexusChat` 包装您现有的 Chat SDK 处理器，并自动注入内存上下文。它返回一个标准的处理器 `(thread, message) => Promise<void>`，因此您可以直接替换而无需更改处理器的签名。

#### 选项

| 选项 | 类型 | 默认值 | 描述 |
|--------|------|---------|-------------|
| `client` | `MemoraNexusClient` | *必填* | MemoraNexus 客户端实例 |
| `bankId` | `string \| (msg) => string` | *必填* | 内存库 ID 或解析函数 |
| `recall.enabled` | `boolean` | `true` | 在处理前自动 recall 内存 |
| `recall.budget` | `'low' \| 'mid' \| 'high'` | `'mid'` | recall 的处理预算 |
| `recall.maxTokens` | `number` | API 默认值 | recall 结果的最大令牌数 |
| `recall.types` | `FactType[]` | all | 过滤到特定的事实类型 |
| `recall.includeEntities` | `boolean` | `true` | 包含实体观察结果 |
| `retain.enabled` | `boolean` | `false` | 自动 retain 传入消息 |
| `retain.async` | `boolean` | `true` | 即发即忘式 retain |
| `retain.tags` | `string[]` | – | 保留内存的标签 |
| `retain.metadata` | `Record<string, string>` | – | 保留内存的元数据 |

### 上下文 (`ctx`)

我们向您的处理器注入第三个 `ctx` 参数，该参数暴露了当前用户内存库作用域内的完整 MemoraNexus 内存 API：

| 属性/方法 | 描述 |
|----------------|-------------|
| `ctx.bankId` | 已解析的库 ID |
| `ctx.memories` | 召回的内存数组 |
| `ctx.entities` | 实体观察结果（或 null） |
| `ctx.memoriesAsSystemPrompt(options?)` | 格式化内存以用于 LLM 系统提示词 |
| `ctx.retain(content, options?)` | 将内容存储到内存中 |
| `ctx.recall(query, options?)` | 搜索内存 |
| `ctx.reflect(query, options?)` | 对内存进行推理 |

## 示例

### 订阅的消息处理器

```typescript
chat.onSubscribedMessage(
  withMemoraNexusChat(
    {
      client: memoranexus,
      bankId: (msg) => msg.author.userId,
      recall: { budget: 'high', maxTokens: 1000 },
    },
    async (thread, message, ctx) => {
      const result = await generateText({
        model: openai('gpt-4o'),
        system: ctx.memoriesAsSystemPrompt(),
        messages: [{ role: 'user', content: message.text }],
      });
      await thread.post(result.text);
    }
  )
);
```

### 自动 Retain 传入消息

```typescript
chat.onNewMention(
  withMemoraNexusChat(
    {
      client: memoranexus,
      bankId: (msg) => msg.author.userId,
      retain: { enabled: true, tags: ['slack', 'inbound'] },
    },
    async (thread, message, ctx) => {
      // Inbound message is already being retained automatically
      const result = await generateText({
        model: openai('gpt-4o'),
        system: ctx.memoriesAsSystemPrompt(),
        messages: [{ role: 'user', content: message.text }],
      });
      await thread.post(result.text);

      // Retain the assistant response separately
      await ctx.retain(`Assistant: ${result.text}`, {
        tags: ['slack', 'outbound'],
      });
    }
  )
);
```

### 静态库 ID（共享内存）

```typescript
// All users share the same memory bank
chat.onNewMention(
  withMemoraNexusChat(
    { client: memoranexus, bankId: 'shared-team-memory' },
    async (thread, message, ctx) => {
      // ...
    }
  )
);
```

## 错误处理

我们设计该集成以确保内存故障永远不会导致您的机器人崩溃。自动 recall 和自动 retain 错误会在内部被捕获，记录为警告，并且处理器将继续使用空内存运行。手动调用 `ctx.retain()`、`ctx.recall()` 和 `ctx.reflect()` 会正常传播错误，以便您根据需要处理它们。
