---
sidebar_position: 33
title: "Dify 持久记忆 | MemoraNexus 集成"
description: "通过 Dify 插件的 Retain、Recall 和 Reflect 工具，为工作流接入自行管理的 MemoraNexus 记忆服务。"
---

> **部署说明：**本项目尚未配置 MemoraNexus 托管云服务、注册页面、可信的公开 PyPI 或 npm 仓库，也没有配置托管模型端点。请使用自行管理的服务和凭证。插件市场发布和 Dify 端到端兼容性均尚未验证。

# Dify {#dify}

[MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) 的 Dify 插件提供 **Retain**、**Recall** 和 **Reflect** 三种工具，供 [Dify](https://dify.ai) 工作流、对话流和智能体应用使用。请在自己的环境中验证集成是否可用。

[查看更新日志 →](/changelog/integrations/dify)

## 使用场景 {#why-this-matters}

Dify 提供可视化工作流和工具、插件生态。MemoraNexus 工具可用于以下场景：

- **Retain：**将选定的客服工单、销售通话记录或表单内容写入记忆库。
- **Recall：**在调用大模型前查找相关记忆，为模型提供历史上下文。
- **Reflect：**在工作流中提出需要综合回答的问题，例如“我们对这位客户了解多少？”。

## 安装 {#installation}

插件源码位于 `memoranexus-integrations/dify`。其 `requirements.txt` 依赖 `memoranexus-sdk>=0.4.0`；本项目尚未配置可信的公开 PyPI 仓库，请从 Dify 环境可访问的可信来源准备该依赖及其他依赖。项目的本地打包脚本可以生成归档文件，但归档文件本身并不证明插件可以安装。插件市场发布、可下载的 `.difypkg` 和该集成与本版本 MemoraNexus 的端到端兼容性尚未验证。

## 配置 {#setup}

:::note 部署前提
本项目没有配置托管服务或注册页面。请使用自行运行的服务及其实际配置的凭证。
:::

1. 启动自行管理的 MemoraNexus 服务，确定 Dify 插件能够访问的 API 地址。如果 Dify 运行在容器中，`localhost` 指的是该容器，而不是宿主机。
2. 在 Dify 的 **API URL** 中填写可访问的服务地址。插件默认的 `http://localhost:8888` 只是本地示例，不代表本项目提供托管云服务。
3. 只有部署要求 Bearer 令牌时，才填写 **API Key**。默认自托管服务不提供账号认证，请为网络配置适当的访问控制。

插件会请求 `GET /health`；如果填写了令牌，也会在请求中发送。健康检查成功只说明该检查可访问，并不能证明令牌有权执行记忆操作。请使用部署时的凭证和访问控制验证实际记忆操作。

## 工具 {#tools}

当缺少必填字段，或 SDK 调用抛出被插件捕获的异常时，工具会返回文本错误，而不是通常的 JSON 结果。请检查 Retain 的 `success` 和 `bank_id`、Recall 的 `results` 和 `count`，或 Reflect 的 `text`（可能为空），并在工作流中处理错误文本。Dify 是否将节点标记为失败，需要在所用版本中验证；不要仅凭节点状态判断。

### Retain {#retain}

将内容写入记忆库。使用当前仓库的 SDK 时，插件调用的是同步 `retain`，会等待服务端的写入响应；插件没有设置 `retain_async`，也不会返回异步操作 ID。启用观察结果及自动归纳后，后续的观察归纳可以在 Retain 完成后另行于后台执行。插件的 JSON 响应包含 `success` 和 `bank_id`；文本提示中的“一条记忆”指提交的一项内容，不代表提取出的事实数量。

使用此插件时，服务端必须关闭 Retain 批处理模式，即配置 `MEMORANEXUS_API_RETAIN_BATCH_ENABLED=false`（默认值）。如果设置为 `MEMORANEXUS_API_RETAIN_BATCH_ENABLED=true`，服务端会以 HTTP 400 拒绝同步 Retain。该设置影响整个服务，请与服务运维人员协调后再调整。

插件为 SDK 请求设置了 30 秒超时。超时或报错本身不能证明写入是否已经提交；重试前请检查记忆库，避免重复提交。

| 字段 | 说明 |
|---|---|
| Bank ID | 必填，要写入的记忆库。库不存在时，ID 校验通过且已配置的创建授权检查允许，首次 Retain 才可能创建该库。 |
| Content | 必填，要写入的自由文本。 |
| Tags | 可选标签，多个标签用英文逗号分隔。 |

### Recall {#recall}

在记忆库中查找与查询相关的记忆。JSON 响应包含 `results` 数组和 `count`，插件还会返回一条文本消息。

| 字段 | 说明 |
|---|---|
| Bank ID | 必填，要搜索的记忆库。 |
| Query | 必填，自然语言查询。 |
| Budget | 可选 `low`、`mid` 或 `high`；默认为 `mid`。 |
| Max Tokens | 可选的事实文本 token 预算，默认为 `4096`；插件也会把 `0` 按 `4096` 处理。其他响应字段不计入该预算，最相关的单条事实可能超过预算。 |
| Tags | 可选标签筛选，多个标签用英文逗号分隔；默认 `any` 匹配也可能返回没有标签的记忆。 |

标签和记忆库 ID 用于选择数据，不构成授权边界。应在服务端或其外围基础设施中另行实施访问限制。

### Reflect {#reflect}

根据记忆库中的内容，由大模型综合生成回答。JSON 响应包含 `text`。

| 字段 | 说明 |
|---|---|
| Bank ID | 必填，要使用的记忆库。 |
| Query | 必填，要回答的问题。 |
| Budget | 可选 `low`、`mid` 或 `high`；默认为 `low`。 |

Retain 和 Reflect 可能调用所配置的模型并产生服务商费用。取决于部署配置，Recall 也可能调用收费的远程嵌入、重排序或决策模型服务；请结合原始资料核查生成结果。

## 工作流示例 {#example-workflows}

以下仅为场景示例，需要自行配置相关服务；本项目尚未验证这些端到端流程。

**客服助手：**将已解决的 Zendesk 工单写入记忆库；处理新工单时，召回可能相关的历史问题，并把上下文交给大模型节点生成回复草稿。

**销售通话助手：**通过 Gong Webhook 将通话摘要交给 Retain。准备后续通话时，根据潜在客户的姓名使用 Recall，再将相关结果整理成准备文档。

**知识库助手：**写入选定的文档文本，然后在 Dify 对话流中使用 Recall 提供可能相关的记忆。请针对实际应用评估召回覆盖率和准确性。

## 源码 {#source}

- GitHub：[`memoranexus-integrations/dify`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/dify)
