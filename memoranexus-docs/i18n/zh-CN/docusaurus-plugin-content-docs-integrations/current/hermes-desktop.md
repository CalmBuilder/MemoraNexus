---
sidebar_position: 39
title: "Hermes Desktop：历史记忆提供方示例"
description: "了解 Hermes Desktop 记忆提供方设置的历史示意；当前集成尚未验证。"
---

> **服务状态：**本项目尚未配置 MemoraNexus 官网、托管云、公开软件包仓库、镜像仓库或历史基准测试服务。请将示例值替换为自己管理的服务和配置。

> **历史示例：**下方图片和流程描述的是上游版本的 Hermes Desktop。MemoraNexus 记忆提供方是否出现在当前桌面端、插件目录是否可用，以及是否兼容本项目部署，均尚未验证。图片是根据历史资料绘制的示意图，不是当前应用的截图。

# Hermes Desktop {#hermes-desktop}

上游指南曾介绍在桌面应用的 **Settings → Memory & Context**（设置 → 记忆与上下文）中选择并配置记忆提供方。以下示意图保留了当时的流程，不能据此认定当前界面或接入方式相同。

:::tip
有关命令行和插件的背景，请参阅 [Hermes Agent 集成](/sdks/integrations/hermes)。请在自己的部署中分别验证客户端、服务端及权限控制。项目已单独验证的 MCP 连接方式见[接入 Hermes Agent](/developer/hermes-agent-integration)；该验证不代表桌面端已通过测试。
:::

## 设置 {#setup}

历史资料在 **Settings → Memory & Context** 下展示了 **Memory Provider**（记忆提供方）菜单。当时的示例选中 `None`，其他选项包括内置提供方、历史上游提供方和 Honcho；这不能证明当前菜单中存在 MemoraNexus。

![Hermes 记忆提供方菜单的历史示意图；非当前应用截图，当前集成尚未验证](/img/integrations/hermes-desktop-dropdown-brand.svg)

图中还展示了持久记忆、用户配置、记忆预算和自动压缩等历史示例设置，包括预算 `2200`、`1375`、压缩阈值 `0.5`、目标 `0.2` 和受保护消息数 `20`。这些数字仅用于说明旧界面，并非经过验证的当前默认值或推荐配置。

历史资料还展示了一个提供方配置面板，包含下列字段：

![Hermes 记忆提供方配置字段的历史示意图；包含模式、凭证、地址、记忆库与预算示例，非当前应用截图](/img/integrations/hermes-desktop-config-panel-brand.svg)

| 字段 | 历史示例 | 说明 |
| --- | --- | --- |
| **Mode（模式）** | 上游示例中的 `Cloud` | 这是历史上游服务的示例；本项目未配置 MemoraNexus 托管服务。 |
| **API key（API 密钥）** | 已遮挡 | 此处不包含密钥；是否需要凭证取决于你管理的服务端。 |
| **API URL（API 地址）** | 已省略上游地址 | 请使用自己的服务地址，并在实际客户端中验证能否连接。 |
| **Bank ID（记忆库 ID）** | `hermes-desktop` | 这只是示例库名。记忆库 ID 本身不能认证调用者，也不会自动实施权限控制。 |
| **Recall budget（召回预算）** | `mid` | 这是历史示例，不能认定为当前已验证的默认值。 |

原始资料还描述了保存设置的操作。当前客户端能否连接、配置能否持久保存以及工具能否使用，都需要分别验证。

## 连接方式 {#connection-modes}

### 托管服务 {#hosted-service}

本项目尚未配置 MemoraNexus 托管服务。历史云服务的注册或创建密钥说明不适合作为当前的配置步骤。

### Local External（外部服务） {#local-external}

上游指南曾介绍通过 `Local External` 模式连接独立运行的服务。请填写自己管理的服务地址和所需凭证，并验证当前 Hermes 客户端能否连接。

## 记忆如何存储 {#how-memory-is-stored}

历史资料称，API 密钥作为只写密钥保存，其他设置保存在 profile 配置中。请在实际使用的 Hermes 版本中核实当前凭证和配置的存储方式，不要仅凭历史示例作假设。

记忆库 ID 用于选择记忆库，不能认证调用者，也不能建立访问控制。请单独配置并验证身份认证和授权，尤其是在多个 profile 或用户共用服务时。

## 下一步 {#next-steps}

- **Hermes CLI 和插件背景：**[Hermes Agent 集成](/sdks/integrations/hermes)
- **Hermes Agent 项目：**[github.com/NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent)
