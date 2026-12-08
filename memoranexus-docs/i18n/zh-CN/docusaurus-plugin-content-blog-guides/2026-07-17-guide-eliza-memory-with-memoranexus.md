---
title: "指南：使用 MemoraNexus 为 elizaOS 添加记忆功能"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, eliza, agents, memory]
description: "使用 @memoranexus/eliza 插件，通过 MemoraNexus 为 elizaOS 添加记忆功能，使您的代理在每次模型调用前回忆相关记忆，并在每轮对话后保留聊天记录。"
image: /img/guides/guide-eliza-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **包可用性说明：** MemoraNexus 品牌的包目前尚未发布。本页面上的包管理器安装命令仅为历史示例，在配置好可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录启动服务器，使用 `./app.sh start`。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云服务、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布的说明均描述了一个未经核实的历史工作流程。请使用您自行运营的服务器和凭据。


![指南：使用 MemoraNexus 为 elizaOS 添加记忆功能](/img/guides/guide-eliza-memory-with-memoranexus.svg)

如果您希望**使用 MemoraNexus 实现 elizaOS 记忆功能**，最简洁的设置方式是使用 `@memoranexus/eliza` 插件。只需将其添加到角色的插件列表中，它便会在代理上注册两个组件：一个提供者在每次模型调用前将相关记忆注入到提示词中，另一个评估器在每轮对话后保留聊天消息。这将为您的 elizaOS 代理提供跨对话的长期记忆，而不是在每轮之间遗忘所有内容。

这非常适合 elizaOS，因为该框架已经暴露了提供者和评估器的接口（seams）。该插件同时接入这两者：`MEMORANEXUS_MEMORY` 在提示词构建期间运行以注入回忆起的记忆，而 `MEMORANEXUS_RETAIN` 在回合结束后运行以持久化所发生的内容。两者默认启用，叠加在 elizaOS 现有的记忆之上，并且具备故障安全机制 —— MemoraNexus 的服务中断绝不会阻止代理响应。

本指南将引导您完成插件的安装、连接 MemoraNexus 客户端、理解按用户划分的存储库策略，以及快速验证流程，以便您可以确认记忆功能确实在使用中。在工作时，请保持 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 在旁边备用。

<!-- truncate -->

> **快速回答**
>
> 1. `npm install @memoranexus/eliza memoranexus-sdk`。
> 2. 使用您的 `MEMORANEXUS_API_KEY` 创建一个 `MemoraNexus` 客户端。
> 3. 使用 `createMemoraNexusPlugin({ client, ... })` 构建插件。
> 4. 将插件添加到角色的 `plugins` 列表中 —— 记忆默认按每个用户一个存储库划分。
> 5. 验证后续轮次是否记住了早期轮次存储的内容。

## 前置条件

在开始之前，请确保您拥有：

- 一个使用 `@elizaos/core` `^1.7.2` 的 elizaOS 代理（该插件将其声明为对等依赖项）
- 一个您可访问的 MemoraNexus 服务器
- 一个 MemoraNexus API 密钥，或者用于自托管服务器的基础 URL，供客户端使用

## 第 1 步：安装插件

将插件与 MemoraNexus 客户端一起安装。

```bash
npm install @memoranexus/eliza memoranexus-sdk
```

该软件包针对 `@elizaos/core` `^1.7.2`，并将其声明为对等依赖项，因此请将其安装到现有的 elizaOS 项目中。

## 第 2 步：创建插件并添加到角色

使用 MemoraNexus 客户端创建插件，并将其添加到角色的 `plugins` 列表中：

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

这就是整个设置过程。recall 提供者和 retain 评估器默认均已启用，因此代理一旦运行便会开始回忆和保留记忆。

## 第 3 步：调整 recall 和 retain（可选）

该插件接受两方面的选项。以下是记录的选项及其默认值：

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

如果要仅运行其中一侧，请设置 `recall.enabled: false` 或 `retain.enabled: false`。如果您想自己将它们连接到插件中，也可以直接使用 `createMemoraNexusProvider` 和 `createMemoraNexusEvaluator` 构建组件。

## 插件如何使用记忆

elizaOS 暴露了提供者和评估器的接口，该插件同时使用了这两者：

- **Recall（之前）：** `MEMORANEXUS_MEMORY` 提供者在提示词构建期间运行，即在模型调用之前。它使用传入的消息调用 MemoraNexus `recall`，并将结果注入到配置的标题下的上下文中。
- **Retain（之后）：** `MEMORANEXUS_RETAIN` 评估器在代理处理完回合后运行。它调用 MemoraNexus `retain` 来持久化消息 —— 当设置 `includeAgentMessages` 时，还会持久化代理自己的回复。

由于默认开启 `retain.async`，retain 是“发后即忘”（fire-and-forget）模式，因此它不会增加回合的延迟。

对于更低级别的行为，请参阅 [MemoraNexus 的 recall API](/developer/api/recall) 和 [MemoraNexus 的 retain API](/developer/api/retain)。

## 按用户划分的记忆存储库

默认情况下，每条代理消息都存储在以其消息 `entityId` 为键的记忆 **存储库（bank）** 下，从而为每个用户提供独立的记忆存储。这样可以防止一个用户的记忆泄露到另一个用户中。

如果您想要不同的策略，可以将 `bank` 作为固定字符串传递，以便所有消息使用一个共享存储库，或者使用 `(message) => string` 函数来为每条消息派生存储库。有关完整的选项列表，请参阅 [集成文档](/sdks/integrations/eliza)。

## 验证记忆是否正常工作

一个好的测试序列如下：

1. 运行安装了插件的代理
2. 在一轮对话中，告诉代理一些需要记住的具体内容
3. 让该轮对话结束，以便消息被保留
4. 在后续的轮次中，询问代理关于您之前告诉它的内容

例如：

- 第一轮告诉代理您偏好的编程语言
- 后续轮次询问代理您偏好哪种语言

如果回忆起的记忆展示了早期的细节，则说明设置正在正常工作。

## 常见错误

### 忘记客户端依赖项

该插件需要一个 MemoraNexus 客户端，因此请安装并导入 `memoranexus-sdk`，并将其实例作为 `client` 传递。

### 未将插件添加到角色

`createMemoraNexusPlugin(...)` 仅构建插件。在您将其添加到角色的 `plugins` 列表之前，它不会产生任何效果。

### 过早测试 retain

消息是在回合处理后保留的。如果您在回合中途检查，它可能尚未存储 —— 并且由于开启了 `retain.async`，retain 在后台运行。

### 假设记忆在用户间共享

默认情况下，每个用户都获得一个基于 `entityId` 的独立存储库。这通常是您想要的，但除非您设置了固定的 `bank`，否则不要期望一个用户能 recall 另一个用户的上下文。

## 常见问题解答

### 我需要 MemoraNexus Cloud 吗？

不需要。自托管的 MemoraNexus 服务器也可以工作 —— 只需将您的 MemoraNexus 客户端指向您的服务器，而不是 MemoraNexus Cloud。

### 我可以只运行 recall 或只运行 retain 吗？

可以。设置 `recall.enabled: false` 或 `retain.enabled: false`。您也可以使用 `createMemoraNexusProvider` 和 `createMemoraNexusEvaluator` 组装自己的插件。

### 记忆的作用域是如何定义的？

默认按用户划分，使用消息 `entityId` 作为存储库。传递一个 `bank` 字符串或 `(message) => string` 函数可以更改此行为。

### 它会降低我的代理速度吗？

不会。两个组件都具有故障安全机制，并且默认情况下 retain 是“发后即忘”模式（`retain.async`），因此记忆服务的任何小插曲都不会阻塞或延迟响应。

## 下一步

- 启动并保护您运营的服务器
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的 recall API](/developer/api/recall)
- 查看 [MemoraNexus 的 retain API](/developer/api/retain)
- 阅读 [elizaOS 集成文档](/sdks/integrations/eliza)
