---
sidebar_position: 24
title: "Gemini Spark 持久记忆接入 | MemoraNexus"
description: "了解如何通过 MCP 将自建的 MemoraNexus 记忆服务接入 Gemini Spark。"
---

> **部署说明：**目前没有配置 MemoraNexus 托管云服务、注册页面、公共软件包仓库或托管模型接口。请使用自己管理的服务和凭据。
>
> **验证状态：**本页根据项目内的历史集成资料整理；本次尚未对 Gemini Spark、OAuth 代理及自动记忆流程做端到端验证。第三方产品的配置和支持能力可能变化，请先核对其当前文档，再用测试数据验证。

# Gemini Spark {#gemini-spark}

项目提供了一份通过 [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) MCP 服务连接 [Gemini Spark](https://blog.google/products/gemini/gemini-spark/) 的集成示例，目标是在会话之间保存和查找相关记忆。

:::info 托管服务
目前没有配置托管服务，请使用自己部署的服务地址。
:::

## 工作方式 {#how-it-works}

历史集成资料将 Spark 描述为 Google 云端智能体，并提到通过 MCP 接入；以下钩子能力和工具调用是否适用于当前第三方版本仍需验证：

| 能力 | 原资料中的说明 |
|---|---|
| 基于钩子的自动召回：在提示词前添加上下文 | 历史资料称没有此钩子；客户端和模型是否调用 `recall` 需要验证。 |
| 基于钩子的自动写入：在对话轮次结束时保存对话记录 | 历史资料称没有此钩子；客户端和模型是否调用 `retain` 需要验证。 |
| MCP 工具，如 `recall` 和 `retain` | 历史资料描述了 MCP 客户端；工具是否可用及调用结果需要端到端验证。 |

## 架构 {#architecture}

### 使用托管服务（未配置） {#with-a-hosted-service-not-configured}

下图仅为历史示意；目前没有配置托管端点，第三方连接也未验证。

```
Gemini Spark (Google Cloud)
        |
        | HTTPS + MCP (Streamable HTTP)
        v
Operator-configured hosted endpoint (not provided by default)
```

### 使用自建 MemoraNexus {#with-self-hosted-memoranexus}

下图仅说明可能的部署方式，网关与客户端兼容性尚未端到端验证。

```
Gemini Spark / compatible MCP client (not verified)
        |
        | HTTPS + deployment-specific authentication
        v
Authenticated gateway (if needed)
        |
        | MCP (Streamable HTTP)
        v
MemoraNexus API /mcp/{bank_id}/
```

## 配置 {#setup}

### 方式一：托管服务（未配置） {#option-1-hosted-service-not-configured}

项目目前没有配置托管服务的注册入口。如需使用外部服务，需要先自行部署或明确配置兼容的服务。

### 方式二：自建服务 {#option-2-self-hosted}

1. 部署 MemoraNexus API。MCP 已内置于 API：单库使用 `/mcp/{bank_id}/`，多库使用 `/mcp/`，无需另起一个 `memoranexus-embed` MCP 进程。详见 [MCP 服务配置](/developer/mcp-server)。
2. 开放远程访问前，请配置并验证服务端认证与授权。使用默认租户扩展且未设置静态 MCP 令牌时，操作请求无需认证。远程客户端需要可访问的 HTTPS 网关和适当的网络访问限制；选择记忆库本身不提供授权。
3. 如果客户端要求 OAuth，可评估 [`cloudflare-oauth-proxy`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/cloudflare-oauth-proxy) 这个可选的单用户示例；本项目尚未验证它与 Spark 联通。代理默认的浏览器 CORS 允许列表只包含 Claude 来源，请在部署时核实客户端兼容性、源站访问控制、令牌处理和代理路径。

### 在 Spark 中注册 MemoraNexus {#register-memoranexus-in-spark}

原集成资料列出了两种可能的 MCP 配置位置，是否适用于当前版本需要核对：

- **托管智能体／Spark 云端：**使用 `antigravity.yaml` 清单，参考 [`manifest.example.yaml`](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-integrations/gemini-spark/manifest.example.yaml)。
- **Antigravity 桌面端／IDE：**使用 `~/.gemini/antigravity/mcp_config.json`，参考 [`mcp_config.example.json`](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-integrations/gemini-spark/mcp_config.example.json)。

将示例中的占位地址替换为你管理、且客户端能够访问的服务地址或 OAuth 代理地址。

## 验证配置 {#verifying-setup}

在隔离测试库中先写入虚构信息，再尝试让 Spark 调用记忆工具，例如：

- “上周有哪些尚未决定的 API 事项？”→ `recall`
- “请记住：新项目中我偏好使用 TypeScript 严格模式。”→ `retain`

模型是否选择调用工具以及具体结果并不保证一致；请检查工具调用、目标记忆库和返回结果。

## 示例配置 {#example-configs}

两份示例均位于[集成目录](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/gemini-spark)：

- [`manifest.example.yaml`](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-integrations/gemini-spark/manifest.example.yaml)：Antigravity 2.0 智能体清单示例。
- [`mcp_config.example.json`](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-integrations/gemini-spark/mcp_config.example.json)：供桌面端或 IDE 本地开发使用的 MCP 配置示例。
