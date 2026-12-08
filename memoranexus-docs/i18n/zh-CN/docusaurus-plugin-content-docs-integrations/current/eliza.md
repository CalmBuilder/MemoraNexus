---
title: "elizaOS 长期记忆与 MemoraNexus | 集成"
description: "为 elizaOS 智能体提供持久的长期记忆。MemoraNexus 插件会在每次模型调用前将相关记忆召回至提示词中，并在每轮对话后保留聊天记录。"
---

> **包可用性：** 目前尚未发布带有 MemoraNexus 品牌标识的包。本页面上的包管理器安装命令仅为历史示例，在配置了可信版本之前请勿运行。请使用本仓库中的源代码；在受支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

# elizaOS

`@memoranexus/eliza` 包为 [elizaOS](https://github.com/elizaOS/eliza) 智能体提供了由 [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) 支持的长期记忆功能。

它为你的智能体注册了两个组件：

- **提供者**（`MEMORANEXUS_MEMORY`）：在每次模型调用前，召回相关记忆并将其注入到提示词中。
- **评估器**（`MEMORANEXUS_RETAIN`）：在每轮对话后，将聊天记录保留至 MemoraNexus。

两者默认均处于启用状态，叠加在 elizaOS 现有的记忆机制之上，并具有故障安全特性——记忆服务的任何小插曲都不会阻碍你的智能体做出响应。

[查看更新日志 →](/changelog/integrations/eliza)

## 安装

```bash
npm install @memoranexus/eliza memoranexus-sdk
```

此包针对 `@elizaos/core` `^1.7.2`（声明为对等依赖项）。

## 用法

创建插件并将其添加到角色的插件列表中：

```ts
import { createMemoraNexusPlugin } from "@memoranexus/eliza";
import { MemoraNexus } from "memoranexus-sdk";

const memoranexusPlugin = createMemoraNexusPlugin({
  client: new MemoraNexus({ apiKey: process.env.MEMORANEXUS_API_KEY }),
  recall: { budget: "high", includeEntities: true },
  retain: { tags: ["source:eliza"] },
});

export const character = {
  name: "Ada",
  plugins: [
    // ...your other plugins
    memoranexusPlugin,
  ],
};
```

默认情况下，每条智能体消息都存储在一个以消息的 `entityId` 为键的记忆 **库** 下，从而为每个用户提供独立的记忆存储。

## 配置

```ts
createMemoraNexusPlugin({
  client,

  // Which memory bank to read/write. A string uses one fixed bank for all
  // messages; a function derives the bank per message. Defaults to
  // `message.entityId` (one bank per user).
  bank: (message) => message.entityId,

  recall: {
    enabled: true,            // set false to disable recall
    budget: "mid",            // "low" | "mid" | "high" — latency vs. depth
    types: ["world", "experience"], // restrict to fact types
    maxTokens: 1000,          // cap recalled tokens
    includeEntities: false,   // include entity observations
    heading: "# Relevant long-term memories", // prompt heading
  },

  retain: {
    enabled: true,            // set false to disable retain
    async: true,              // fire-and-forget; never adds turn latency
    tags: ["source:eliza"],   // tags on every retained memory
    metadata: { env: "prod" },
    includeAgentMessages: false, // also store the agent's own replies
  },
});
```

### 仅使用 recall 或仅使用 retain

通过设置 `recall.enabled: false` 或 `retain.enabled: false` 来禁用其中一侧。如果你希望自行将其接入插件，也可以直接使用 `createMemoraNexusProvider` 和 `createMemoraNexusEvaluator` 构建这些组件。

## 工作原理

| 组件 | elizaOS 接缝 | 运行时机 | 功能说明 |
| --- | --- | --- | --- |
| `MEMORANEXUS_MEMORY` | Provider（提供者） | 在提示词组合期间，模型调用之前 | 使用传入的消息调用 MemoraNexus `recall`，并将结果注入上下文 |
| `MEMORANEXUS_RETAIN` | Evaluator（评估器） | 智能体处理完该轮对话后 | 调用 MemoraNexus `retain` 以持久化保存消息（以及可选的智能体回复） |
