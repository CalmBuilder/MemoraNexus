---
sidebar_position: 36
title: "Zapier 与 MemoraNexus 集成"
description: "通过 Zapier 连接 MemoraNexus 的记忆写入、召回和认知反思能力。"
---

> **部署与验证说明：** 本项目未配置 MemoraNexus 托管云、注册页面、公共包仓库或托管推理服务。请使用自己运营的服务器和所需凭据。仓库包含 Zapier 应用源码，但该应用的发布状态及本版本与第三方 Zapier 的端到端连接尚未验证；下方操作和示例需要在自己的环境中分别验证。

# Zapier {#zapier}

[Zapier](https://zapier.com) 可以连接不同应用；[MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) 为智能体提供持久记忆。仓库中的 Zapier 应用源码定义了 **Retain**、**Recall**、**Reflect** 三种操作，以及根据记忆事件启动 Zap 的触发器。

## 能做什么？ {#why-this-matters}

可以根据业务需要组合 Gmail、Slack、Sheets、HubSpot、Notion 和表单等应用，例如：

- **Retain（写入）**：将已关闭工单、表单内容或通话摘要写入记忆库。
- **Recall（召回）**：在 AI 步骤之前检索相关历史信息。
- **Reflect（认知反思）**：基于记忆生成回答，供后续步骤使用。
- **触发器**：在收到相应记忆事件时启动 Zap，例如整理结束后通知团队。

这些是集成思路，并非本项目已经完成第三方端到端验证的效果。模型调用可能产生费用；写入和检索效果取决于服务器配置、数据和模型。

## 配置 {#setup}

:::note 部署
未配置 MemoraNexus 托管服务或注册入口。请使用自己运营的服务器，并按部署要求配置凭据。
:::

1. 启动可用的 MemoraNexus 服务，准备 Zapier 能访问的 API 地址。
2. 如果服务器要求认证，请从服务器管理员处获取 Bearer 令牌。默认服务器不提供账户认证；对外开放前应配置认证和网络访问控制。
3. 要使用事实提取或 Reflect，请配置可用的 LLM。`app.sh` 首次生成的默认配置使用 `none`，Retain 会采用 `chunks` 模式；当 Reflect 使用的有效提供方也是 `none` 时，其 API 返回 400。

:::note 可用性
原生 Zapier 应用的发布状态及其与本版本的兼容性尚未验证。下方 Webhooks by Zapier 方式同样需要在你的 Zapier 环境中单独测试。
:::

### 使用 Webhooks by Zapier {#webhooks-by-zapier}

也可以使用 Zapier 内置的 **Webhooks by Zapier** 操作或 **API Request**，向 MemoraNexus 发送 REST 请求：

- **方法：** `POST`
- **URL：** 使用 Zapier 可访问的服务器地址，并在后面加上相应操作路径；将 `<bank>` 替换为实际记忆库 ID：
  - Retain：`/v1/default/banks/<bank>/memories`
  - Recall：`/v1/default/banks/<bank>/memories/recall`
  - Reflect：`/v1/default/banks/<bank>/reflect`
- **请求头：** `Content-Type: application/json`；仅当部署要求认证时，添加 `Authorization: Bearer YOUR_API_TOKEN` 并替换为实际令牌。
- **请求体：** 各操作对应的 JSON 数据，具体字段见 [API 参考](/api-reference)。

Zapier 托管运行环境中的 `localhost` 指向 Zapier 自身，不能借此访问你电脑上的服务器。请准备可访问的 HTTPS 端点，并在对外开放之前配置认证和网络访问控制。使用 MemoraNexus 的事件触发器时，服务器也必须能够向 Zapier 的回调地址发送请求。

## 操作 {#actions}

以下字段来自仓库中的原生 Zapier 应用源码；实际平台界面和连接仍需验证。

### Retain（写入） {#retain}

将内容写入指定记忆库。源码中的 **Process asynchronously** 默认关闭：默认等待同步 Retain 返回；开启后会提交后台处理，可使用返回的操作 ID 跟踪状态。异步请求被接受不代表记忆已处理完成。当前源码中尚未发布的修复支持布尔值 `true` 和精确字符串 `"true"`；v1.0.0 只接受布尔值 `true`。真实 Zapier 传入的值类型尚未验证。

| 字段 | 说明 |
| --- | --- |
| Bank | 要写入的记忆库。源码提供动态下拉框；部署允许时，首次写入可创建新库。 |
| Content | 要写入的文本。 |
| Context | 可选的来源或背景说明。 |
| Tags | 可选标签，使用逗号分隔。 |
| Timestamp | 内容发生时间；不填写时使用当前时间。 |
| Process asynchronously | 是否后台处理，默认为关闭。 |

### Recall（搜索） {#recall-search}

在记忆库中搜索与查询相关的记忆。

| 字段 | 说明 |
| --- | --- |
| Bank | 要搜索的记忆库。 |
| Query | 自然语言查询。 |
| Budget | 检索预算：`low`、`mid` 或 `high`；默认 `mid`。 |
| Tags / Tags Match | 可选标签与匹配方式；标签用逗号分隔。 |
| Max Tokens | 返回事实文本的可选目标 token 预算；正预算下如果没有事实能放入，实际可能超出。它也不是完整响应的硬上限。此封装不会转发数值 `0`，此时使用服务端默认值。 |

该集成在标签非空时才发送 `tags_match`，并提供 `any`、`all`、`any_strict`、`all_strict` 四种方式。默认 `any` 还会包含无标签记忆；需要排除它们时，可使用非空标签配合严格模式。标签为空时不会发送标签过滤。标签过滤不能代替服务端认证和授权。

### Reflect（搜索） {#reflect-search}

调用模型，根据记忆库中的内容生成回答；请核对结果，模型调用也可能产生费用。

| 字段 | 说明 |
| --- | --- |
| Bank | 要查询的记忆库。 |
| Query | 要回答的问题。 |
| Budget | 推理预算：`low`、`mid` 或 `high`；此集成默认 `mid`。 |

当前封装将 API 响应中的 `text` 映射为 Zapier 的 `answer`，但没有请求 `include.facts`；不要假定 `based_on` 证据一定存在。

## 触发器 {#triggers}

源码使用 REST Hook 订阅单个记忆库的事件；事件投递和 Zapier 接收链路尚未端到端验证。

| 触发器 | 对应事件 |
| --- | --- |
| **Retain Completed** | 收到 `retain.completed`；每篇文档的同步或异步 Retain 完成后都可能发送。 |
| **Consolidation Completed** | 收到 `consolidation.completed`；应检查事件 `status`，不能仅凭事件名称断定成功或心智模型已经刷新。 |

:::warning 验证事件来源
当前源码已修复该问题：订阅密钥缺失或为空、原始正文缺失或 HMAC 签名无效时会拒绝事件，并使用恒定时间比较。验证通过后，代码解析已验签的原始正文；JSON 无效或不是对象时也会拒绝。修复仅经过离线测试，尚未发布；v1.0.0 源码在密钥缺失时仍会跳过验证。真实 Zapier 平台能否按预期提供订阅密钥和原始正文、整体链路是否可用，尚未端到端验证。v1 HMAC 本身不提供时效或重放防护；下游应根据事件 ID 实施并验证持久的幂等处理。请先在部署环境核实，再信任触发事件。
:::

## Zap 示例 {#example-zaps}

- **客服助手：** 工单关闭（Zendesk）→ 用 MemoraNexus Retain 保存处理结果。收到新工单后 → 用 Recall 查找类似问题 → 交给模型起草回复，并由业务人员按需要审核。
- **记忆摘要：** 收到 **Consolidation Completed** 事件 → 检查状态；若需要具体观察结果，再通过 API 获取 → 整理后发送到 Slack。事件包含处理状态，可能包含计数或错误信息，不包含完整观察内容。
- **每日准备：** 日历触发 → 用 Reflect 回答“我们对这位潜在客户了解多少？”→ 核对后将答案追加到准备文档。

以上均为待验证的使用思路。请在隔离测试库中确认权限、事件、数据和模型费用后再接入实际业务。

## 来源 {#source}

- GitHub：[`memoranexus-integrations/zapier`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/zapier)
