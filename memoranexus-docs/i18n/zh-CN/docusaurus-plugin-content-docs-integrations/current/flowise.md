---
sidebar_position: 23
title: "Flowise 持久内存与 MemoraNexus | 集成"
description: "通过 MemoraNexus 为任何 Flowise 聊天流或代理添加持久的长期记忆。三个 Tool 节点 — Retain、Recall、Reflect — 可与其他 LangChain 工具一起放入任何流程中。"
---

> **包可用性：** 目前尚未发布带有 MemoraNexus 品牌标识的包。本页上的包管理器安装命令仅为历史示例，在配置了可信版本之前不应运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

# Flowise

通过 [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) 为 [Flowise](https://flowiseai.com) 聊天流和代理提供持久化记忆。三个 Tool 节点 — **MemoraNexus Retain**、**MemoraNexus Recall**、**MemoraNexus Reflect** — 可与其他 LangChain 工具一起放入任何流程中。

[查看更新日志 →](/changelog/integrations/flowise)

## 为什么这很重要

Flowise 是源自 LangChain 的可视化构建器，适用于非开发人员以及开发人员。在此之前，Flowise 聊天流在会话之间是**无状态的**。借助 MemoraNexus 工具节点，您可以：

- **Retain** 每次关闭的对话、支持工单或表单提交到记忆库中
- **Recall** LLM 步骤之前的相关上下文，以便模型能够看到先前的历史记录
- **Reflect** 以在流程内提出综合问题（例如“关于这个客户我们知道什么？”）

## 安装

Flowise 仅在其主 monorepo 内分发节点，因此今天的安装意味着使用带有 MemoraNexus 节点复制进来的 Flowise 签出副本。面向用户的发行版将是上游 PR 到 `FlowiseAI/Flowise`。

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

## 设置

1. 启动您自己的 MemoraNexus 服务器，例如从仓库根目录使用 `./app.sh start`。
2. 在 Flowise 中创建类型为 **MemoraNexus API** 的凭据，并输入服务器 URL，例如当 Flowise 和 MemoraNexus 共享同一主机时，使用 `http://localhost:8888`。
3. 仅在您的部署需要时才提供 API 密钥。默认的本地设置没有托管云注册或密钥创建服务。


## 工具

每个 MemoraNexus 工具节点返回一个 LangChain `DynamicStructuredTool`，因此它可以插入任何接受工具的代理中。

### MemoraNexus Retain

将内容存储在记忆库中。MemoraNexus 在调用返回后异步提取事实。

| 字段 | 描述 |
|---|---|
| 默认银行 ID | 当代理未传递银行 ID 时，向其 retain 的记忆库 |

工具输入模式（代理传递这些参数）：`bankId`、`content`、可选的 `tags`。

### MemoraNexus Recall

搜索与查询相关的记忆库中的记忆。返回排序后的结果。

| 字段 | 描述 |
|---|---|
| 默认银行 ID | 当代理未传递银行 ID 时，要搜索的记忆库 |
| 默认预算 | `low` / `mid` / `high` |

工具输入模式：`bankId`、`query`、可选的 `budget`、`maxTokens`、`tags`。

### MemoraNexus Reflect

返回基于记忆库的 LLM 合成答案。

| 字段 | 描述 |
|---|---|
| 默认银行 ID | 当代理未传递银行 ID 时，在其上 reflect 的记忆库 |
| 默认预算 | `low` / `mid` / `high` |

工具输入模式：`bankId`、`query`、可选的 `budget`。

## 示例聊天流

**对话式支持代理**

1. **ChatOpenAI**（或任何聊天 LLM）
2. **Conversational Agent**，附加三个工具：MemoraNexus Retain + MemoraNexus Recall + MemoraNexus Reflect，所有工具共享相同的 `memoranexusApi` 凭据
3. 在每个工具上将默认银行 ID 设置为类似 `user-${sessionId}` 的值
4. 代理学会在回答之前调用 Recall，并在有意义的交互之后调用 Retain。对于“关于这个用户我们知道什么？”之类的提示，使用 Reflect。

## 源码

- GitHub：[`memoranexus-integrations/flowise`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/flowise)
