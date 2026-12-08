---
title: "指南：使用 MemoraNexus 为 Gemini Spark 添加记忆功能"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, gemini-spark, agents, memory]
description: "通过注册 MemoraNexus 的 MCP 服务器，将 Gemini Spark 的记忆功能与 MemoraNexus 集成，使 Spark 能够 recall 相关上下文并在会话之间 retain 其学到的内容。"
image: /img/guides/guide-gemini-spark-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **部署说明：** 未配置任何 MemoraNexus 托管云服务、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布说明的内容均描述了一个未经验证的历史工作流程。请使用您自行运营的服务器和凭据。


![指南：使用 MemoraNexus 为 Gemini Spark 添加记忆功能](/img/guides/guide-gemini-spark-memory-with-memoranexus.svg)

如果您希望 **Gemini Spark 具备与 MemoraNexus 集成的记忆功能**，设置方法是在 Spark 的配置中注册 MemoraNexus 的 MCP 服务器。Spark 运行在 Google 的云基础设施上，因此不存在一个插件主机来让 MemoraNexus 代码与 Spark 的智能体循环并行运行。唯一的第三方扩展表面是 MCP，而 Spark 内置了一个 MCP 客户端，可以调用 MemoraNexus 的 `recall` 和 `retain` 工具。

这非常适合 Spark，因为其提示词组装和转录内容是私有的——第三方无法看到它们——因此基于钩子的自动 recall 和自动 retain 不可用。相反，当 Spark 的计划器判断过去的上下文有用时，它会调用 `recall`；当它学到值得保留的内容时，会调用 `retain`。这使得 Spark 能够通过它已经知道如何调用的工具，在不同会话间实现长期记忆。

本指南将引导您完成注册（或自托管）、在 Spark 的 MCP 配置中注册 MemoraNexus，以及快速验证流程，以便您可以确认记忆工具确实在被调用。在工作期间，请保持 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 在旁边。

<!-- truncate -->

> **快速回答**
>
> 1. 启动您运营的 MemoraNexus 服务器并保护其端点。
> 2. 如果身份验证是必需的，请从其运营商处获取 Bearer 令牌。
> 3. 在 Spark 的配置中将 MemoraNexus 注册为 MCP 服务器，并提供您的端点和 Bearer 令牌。
> 4. 将占位符 URL 替换为您可访问的端点或 OAuth 代理 URL。
> 5. 通过提示 Spark 使其计划器调用 `recall` 或 `retain` 来进行验证。

## 前提条件

在开始之前，请确保您拥有：

- Gemini Spark 的访问权限（通过 Antigravity 2.0）
- 您运营的可访问 MemoraNexus 服务器
- 仅当您的服务器运营商要求时才需要 Bearer 令牌

## 第 1 步：获取 MemoraNexus 后端

没有配置托管注册。请使用您自行运营的服务器。

对于自托管的 MemoraNexus：

1. 部署一个 MemoraNexus 实例，并运行指向它的 `memoranexus-embed` MCP 服务器，该服务器暴露在公共 HTTPS 端点上。
2. 部署 [`cloudflare-oauth-proxy`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/cloudflare-oauth-proxy)，因为 Spark 仅支持与 MCP 服务器的 OAuth 2.1 通信。

## 第 2 步：在 Spark 中注册 MemoraNexus

Spark（通过 Antigravity 2.0）根据 Spark 运行的位置，从两个地方之一读取 MCP 服务器。

**Antigravity 桌面 / IDE** 读取 `~/.gemini/antigravity/mcp_config.json`。在那里将 MemoraNexus 添加为 MCP 服务器：

```json
{
  "mcpServers": {
    "memoranexus": {
      "serverUrl": "http://localhost:8888/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_MEMORANEXUS_API_KEY"
      }
    }
  }
}
```

**托管智能体 / Spark 云** 读取 `antigravity.yaml` 清单。将 `tools.mcp_servers` 块放入您现有的清单中：

```yaml
tools:
  mcp_servers:
    - name: memoranexus
      endpoint: http://localhost:8888/mcp
      auth: bearer
      description: >
        Long-term memory across sessions. Call recall whenever the user
        references past work, decisions, or preferences from earlier
        conversations. Call retain whenever the user shares a fact,
        preference, or decision worth remembering.
```

将占位符 URL 替换为您运营且客户端可以访问的端点或 `cloudflare-oauth-proxy` URL。

## Spark 如何使用记忆

与直接挂钩提示词的编辑器集成不同，Spark 的提示词组装和转录内容是私有的，因此 recall 和 retain 是通过 Spark 的计划器进行的，而不是通过钩子：

- **Recall：** 当 Spark 的计划器判断过去的上下文——决策、偏好或早期工作——对当前轮次有用时，Spark 会调用 MemoraNexus 的 `recall` 工具。
- **Retain：** 当 Spark 学到值得保留的内容（如事实、偏好或决策）时，它会调用 MemoraNexus 的 `retain` 工具。

由于两者都是模型驱动的工具调用而非自动钩子，因此 MCP 配置中的描述文本很重要——它告诉 Spark 的计划器何时使用每个工具。

对于更低级别的行为，请参阅 [MemoraNexus 的 recall API](/developer/api/recall) 和 [MemoraNexus 的 retain API](/developer/api/retain)。

## 验证记忆是否正常工作

用应该触发记忆工具的提示词提示 Spark：

1. 让 Spark 记住某事，例如：“记住我在新项目上更喜欢 TypeScript 严格模式。” 这将触发 `retain`。
2. 在随后的轮次中询问相关内容，例如：“我上周开放的 API 决策是什么？” 这将触发 `recall`。

如果 Spark 调用了工具并展示了之前的信息，则设置正在正常工作。

## 常见错误

### 保留占位符 URL

示例配置使用了本地占位符端点。将其替换为您的客户端可以访问的端点或 OAuth 代理 URL。

### 期望自动 recall 或 retain

Spark 没有插件主机，且其转录内容是私有的，因此不存在自动 recall 或自动 retain 钩子。两者都是 Spark 的计划器决定进行的模型驱动工具调用。

### 自托管时跳过 OAuth 代理

Spark 仅支持与 MCP 服务器的 OAuth 2.1 通信。如果您自托管，请在您的 `memoranexus-embed` MCP 服务器前面部署 `cloudflare-oauth-proxy`，而不是直接将 Spark 指向它。

### 在错误的配置位置注册

桌面/IDE 读取 `~/.gemini/antigravity/mcp_config.json`，而托管智能体读取 `antigravity.yaml` 清单。将 MemoraNexus 添加到与 Spark 运行位置匹配的那个中。

## 常见问题

### 我需要 MemoraNexus Cloud 吗？

不需要。自托管的 MemoraNexus 服务器也可以工作——在 `cloudflare-oauth-proxy` 后面运行 `memoranexus-embed` MCP 服务器，并将 Spark 指向您的代理 URL。

### 为什么记忆不会自动 recall？

Spark 的提示词组装和转录内容是私有的，因此第三方无法挂钩它们。Recall 和 retain 是 Spark 的计划器在判断其有用时进行的工具调用。

### 我如何向 MemoraNexus Cloud 进行身份验证？

使用 Bearer 令牌——将您的 MemoraNexus API 密钥放入 MCP 配置的 `Authorization` 标头中。

### 我在哪里注册 MCP 服务器？

在桌面/IDE 的 `~/.gemini/antigravity/mcp_config.json` 中，或在托管智能体的 `antigravity.yaml` 清单中。

## 后续步骤

- 启动并保护您运营的服务器
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的 recall API](/developer/api/recall)
- 查看 [MemoraNexus 的 retain API](/developer/api/retain)
- 阅读 [Gemini Spark 集成文档](/sdks/integrations/gemini-spark)
