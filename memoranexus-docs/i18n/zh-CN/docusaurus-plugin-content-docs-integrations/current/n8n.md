---
sidebar_position: 32
title: "n8n 持久记忆 | MemoraNexus 接入"
description: "将 MemoraNexus 的记忆写入、召回和反思能力接入 n8n 工作流。"
---

> **软件包说明：** [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 提供 Python 安装包和源代码压缩包。本项目尚未配置可信的公共 PyPI 或 npm 仓库。包管理器示例可能需要自行配置可信的软件源，或使用本地构建的制品及其依赖。在受支持的 Linux 系统上，可在源码目录运行 `./app.sh start` 启动服务。各个集成需要分别验证。

> **部署说明：** 目前没有配置 MemoraNexus 托管云服务、注册页面、公共软件包仓库或托管模型服务。历史资料中的云服务注册、价格、托管 API 密钥和应用目录发布流程均未经验证。请使用自己管理的服务及其凭据。

# n8n

使用 [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) 为 [n8n](https://n8n.io) 工作流增加持久记忆。源码中的 `@memoranexus/n8n-nodes-memoranexus` 社区节点提供 **Retain（写入）**、**Recall（召回）**和 **Reflect（反思）**三个操作，可与其他 n8n 节点组合。

[查看更新日志 →](/changelog/integrations/n8n)

## 为什么需要它 {#why-this-matters}

n8n 可以把 Gmail、Slack、Sheets、Stripe、Notion 等应用连接成自动化流程。加入记忆节点后，你可以让后续流程利用此前保存的信息，例如：

- **Retain**：将已解决的客服工单、销售通话摘要或表单内容写入记忆库。
- **Recall**：在调用 OpenAI、Anthropic 或 Cohere 等模型前，找出与当前问题相关的历史信息。
- **Reflect**：在工作流中提出综合性问题，例如“我们对这位客户了解多少？”。

## 安装 {#installation}

集成源码位于 `memoranexus-integrations/n8n`。MemoraNexus 品牌的 npm 包尚未发布，本版本也尚未完成该集成的安装或运行验证；请先在自己的 n8n 环境中构建源码并验证。

## 配置 {#setup}

:::note 部署
本项目尚未配置托管服务或注册入口。请使用自己管理的服务，以及为该服务明确配置的凭据。
:::

1. 启动自己管理的 MemoraNexus 服务，并确认 n8n 能访问其 API 地址。如果 n8n 运行在容器中，`localhost` 指的是 n8n 容器本身。
2. 在 n8n 中创建 **MemoraNexus API** 凭据，填写 API 地址。如果你的部署要求认证，还需填写服务管理员提供的 Bearer 令牌。默认服务没有账户认证，请自行配置合适的访问控制。

## 操作 {#operations}

### Retain（记忆写入） {#retain}

将内容保存到记忆库。此节点没有设置 `async`，因此 API 使用默认的同步方式，等待本次写入处理完成。若服务端启用了 `MEMORANEXUS_API_RETAIN_BATCH_ENABLED=true`，API 要求异步请求，会对该节点的 Retain 请求返回 HTTP 400。是否提取事实取决于服务端配置的提取模式和模型。

| 字段 | 说明 |
|---|---|
| Bank ID | 要保存到的记忆库；首次写入时能否创建，取决于 ID 是否有效和是否有创建权限 |
| Content | 要保存的文本 |
| Tags | 以英文逗号分隔的标签 |

### Recall（记忆召回） {#recall}

在记忆库中查找与问题相关的记忆，响应中包含 `results` 数组。

| 字段 | 说明 |
|---|---|
| Bank ID | 要搜索的记忆库 |
| Query | 用自然语言描述的问题 |
| Budget | 检索预算：`low`、`mid` 或 `high` |
| Max Tokens | 返回记忆的目标 token 预算；第一条结果可能超过该预算 |
| Tags Filter | 可选标签筛选；留空时不筛选。API 默认的 `any` 模式还可能返回无标签记忆，此节点没有严格匹配选项 |

### Reflect（认知反思） {#reflect}

让大语言模型结合记忆库中的信息生成回答，响应中的 `text` 是回答内容。服务端需要配置可用的模型；如果 Reflect 实际使用的提供方为 `none`，则无法执行。

| 字段 | 说明 |
|---|---|
| Bank ID | 要查询的记忆库 |
| Query | 要回答的问题 |
| Budget | `low`、`mid` 或 `high`，控制检索与反思工作量；默认 `mid` |

如果 n8n 开启 **Continue On Fail**，失败的数据项可能包含 `error` 字段，而不是成功的 API 响应；使用 `results` 或 `text` 前应先处理错误分支。

## 工作流示例 {#example-workflows}

**客服助手**：工单关闭时保存解决方案；新工单进入时先召回相似问题，再把检索到的上下文交给模型生成回复草稿。

**销售通话助手**：收到 Gong 的 Webhook 后保存通话摘要；准备下一次通话时，用客户名称召回此前的沟通记录，再整理进准备文档。

**Slack 私聊助手**：收到私聊消息后，按用户的问题召回相关记忆，交给模型生成回答，再回复 Slack。若希望保存本轮对话，还需要在流程中增加 Retain 节点，并配置适当的用户隔离和访问权限。

这些示例用于说明流程，尚未在真实 n8n 环境中完成端到端验证。标签只是筛选条件，不能代替身份认证或权限控制。

## 源码 {#source}

- npm：`@memoranexus/n8n-nodes-memoranexus`（尚未配置发布）
- GitHub：[`memoranexus-integrations/n8n`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/n8n)
