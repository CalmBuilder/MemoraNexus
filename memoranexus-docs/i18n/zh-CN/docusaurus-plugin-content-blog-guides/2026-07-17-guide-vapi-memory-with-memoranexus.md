---
title: "指南：使用 MemoraNexus 添加 Vapi 记忆"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, vapi, voice, memory]
description: "使用 memoranexus-vapi webhook 处理器，通过 MemoraNexus 添加 Vapi 记忆，以便在通话开始时让语音 AI 调用 recall 呼叫者上下文，并在通话结束时 retain 转录内容。"
image: /img/guides/guide-vapi-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **API token 示例：** `YOUR_API_TOKEN` 是占位符，代表仅当需要身份验证时才由服务器运营商提供的 token；默认本地服务器没有账户身份验证。


> **包可用性：** MemoraNexus 品牌包目前尚未发布。本页上的包管理器安装命令是历史示例，在配置了可信版本之前不应运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。下面描述的任何云注册、定价、托管 API 密钥或目录发布说明均描述了一个未经核实的历史工作流程。请使用您运营的服务器和凭据。


![指南：使用 MemoraNexus 添加 Vapi 记忆](/img/guides/guide-vapi-memory-with-memoranexus.svg)

如果您希望 **Vapi 记忆与 MemoraNexus** 配合使用，最简洁的设置是使用 `memoranexus-vapi` webhook 处理器。单个处理器在通话开始时回忆相关记忆并将其作为 `assistantOverrides` 注入，然后在通话结束时保留完整的转录内容。这使您的 Vapi 语音助手能够在跨通话中拥有长期记忆，而不是迫使每次通话都从零开始。

这非常适合 Vapi，因为 Vapi 没有暴露每轮对话的钩子，但它会在每次通话周围触发服务器 webhooks。该处理器利用这两个事件：它在 `assistant-request` webhook 上回忆记忆，并在通话开始前将其合并到助手配置中，然后在通话结束后的 `end-of-call-report` webhook 上保留转录内容。记忆是按银行（bank）范围限定的，因此您可以控制呼叫者的历史记录是每个用户隔离还是共享的。

本指南将逐步介绍如何安装包、将其连接到 HTTP 服务器、将其指向您的 MemoraNexus 后端、理解银行范围限定选项，以及一个快速验证流程，以便您可以确认记忆确实在被使用。在工作时，请保持 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 在旁边。

<!-- truncate -->

> **快速回答**
>
> 1. `pip install memoranexus-vapi`。
> 2. 创建一个包含 `bank_id`、`memoranexus_api_url` 和 `api_key`（云端）或本地 URL（自托管）的 `MemoraNexusVapiWebhook`。
> 3. 在 HTTP 服务器的 `/webhook` 路由中提供 `memory.handle(event)`。
> 4. 将 Vapi 的 **Server URL** 指向该端点，并启用 `assistant-request` 和 `end-of-call-report` 事件。
> 5. 验证后续通话是否记住了早期通话存储的内容。

## 前提条件

在开始之前，请确保您拥有：

- 一个带有助手并可访问仪表板 **Server URL** 设置的 Vapi 账户
- 一个您可操作的可达 MemoraNexus 服务器
- 一个您可以将 Vapi 指向的 HTTP 服务器（以下示例使用 FastAPI）

## 步骤 1：安装包

将 `memoranexus-vapi` 安装到运行 webhook 服务器的环境中。

```bash
pip install memoranexus-vapi
```

该软件包提供了一个 `MemoraNexusVapiWebhook` 处理器，您可以将其连接到任何 HTTP 服务器。它不运行自己的服务器——您从自己控制的路由中提供它。

## 步骤 2：将处理器连接到您的服务器

创建一个 webhook 处理器并从 POST 路由提供它。一个使用 MemoraNexus Cloud 的 FastAPI 示例：

```python
from fastapi import FastAPI, Request
from memoranexus_vapi import MemoraNexusVapiWebhook

app = FastAPI()
memory = MemoraNexusVapiWebhook(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",
)

@app.post("/webhook")
async def vapi_webhook(request: Request):
    event = await request.json()
    response = await memory.handle(event)
    return response or {}
```

对于自托管的 MemoraNexus 服务器，将 `memoranexus_api_url` 指向您的本地实例，并省略 `api_key`：

```python
memory = MemoraNexusVapiWebhook(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
)
```

如果您运行许多 webhooks，可以使用 `configure()` 一次性设置连接详细信息，而无需重复它们：

```python
from memoranexus_vapi import configure

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",
    recall_budget="mid",
)

# Now create webhooks without repeating connection details
memory = MemoraNexusVapiWebhook(bank_id="user-123")
```

## 步骤 3：将 Vapi 指向您的 webhook

在 Vapi 仪表板中：

1. 转到 **Settings → Server URL**
2. 将其指向您的 webhook 端点（例如，`https://your-domain.com/webhook`）
3. 启用 `assistant-request` 和 `end-of-call-report` 事件类型

有关详细信息，请参阅 [Vapi 的服务器事件文档](https://docs.vapi.ai/server-url)。一旦设置了 Server URL，传入调用的记忆功能即处于活动状态。

## 处理器如何使用记忆

Vapi 没有暴露每轮对话的钩子，因此记忆在通话开始时 **每次通话注入一次**：

- **Recall（之前）：** 当 Vapi 触发 `assistant-request` webhook 时，处理器回忆记忆（查询 = 呼叫者的电话号码），并以 `assistantOverrides` 和 `<memoranexus_memories>` 系统消息的形式返回它们。Vapi 在通话开始前将这些内容合并到助手配置中。
- **Retain（之后）：** 当 Vapi 触发 `end-of-call-report` webhook 时，处理器保留完整的转录内容。Retain 是 fire-and-forget（发送即忘）模式，因此 webhook 会立即响应。

记忆在通话之间累积。在与同一呼叫者的第二次或第三次通话中，MemoraNexus 会自动显示相关的历史记录——之前的决策、账户详情、声明的偏好。

对于更低级别的行为，请阅读 [MemoraNexus 的 recall API](/developer/api/recall) 和 [MemoraNexus 的 retain API](/developer/api/retain)。

## 外呼

没有用于外呼的 `assistant-request` webhook，因此 recall 无法自动发生。相反，请在创建呼叫时使用 `build_assistant_overrides()` 构建覆盖：

```python
overrides = await memory.build_assistant_overrides("Ben from Acme")
vapi.calls.create(
    assistant_id="...",
    assistant_overrides=overrides,
    customer={"number": "+15555550100"},
)
```

## 银行范围限定

您可以通过 `bank_id` 选择记忆的范围限定方式。常见模式：

- **每个用户一个银行** — 按电话号码（`user-+15551234567`）或您自己的账户 ID 进行范围限定
- **共享银行** — 所有呼叫者共用一个银行，适用于小团队或共享记忆
- **每个助手一个银行** — 如果您有多个具有不同个性或范围的 Vapi 助手，则使用单独的银行

选择与您希望历史记录在呼叫者和助手之间流动的方式相匹配的模式。

## 验证记忆是否正常工作

该软件包附带了一个交互式 webhook 模拟器，以便您可以在没有真实 Vapi 账户的情况下进行测试：

```bash
python examples/interactive_webhook.py --bank demo-user
```

它支持诸如 `:script`（引导式演示）、`:end <transcript>`、`:call <number>`、`:memories` 和 `:quit` 等命令。

使用真实助手的端到端测试序列如下：

1. 拨打一个电话，让助手记录一个决策或偏好
2. 结束通话以保留转录内容
3. 从同一个号码拨打第二个电话
4. 询问关于之前的决策

如果第二次通话显示了第一次通话存储的内容，则设置正在正常工作。

## 常见错误

### 忘记启用两个事件

Recall 运行于 `assistant-request`，retain 运行于 `end-of-call-report`。如果您只启用其中一个，循环的一半就缺失了。

### 期望通话期间的 recall

记忆在通话开始时每次通话注入一次。Vapi 没有每轮对话的钩子，因此 recall 在通话期间不会刷新。

### 期望外呼时的自动 recall

外呼没有 `assistant-request` webhook。相反，请在创建呼叫时使用 `build_assistant_overrides()`。

### 过早测试 retain

转录内容在 `end-of-call-report` webhook 上保留。如果在通话结束前检查，它可能尚未存储。

## 常见问题

### 我需要 MemoraNexus Cloud 吗？

不需要。自托管的 MemoraNexus 服务器也可以工作——将 `memoranexus_api_url` 设置为您的本地实例（例如 `http://localhost:8888`），并省略 `api_key`。

### 该软件包运行自己的服务器吗？

不。`MemoraNexusVapiWebhook` 是一个处理器，您从自己的 HTTP 路由中提供它。您调用 `memory.handle(event)` 并返回响应。

### 记忆是如何范围限定的？

通过您设置的 `bank_id`。您可以为每个用户使用一个银行（例如按电话号码范围限定），为所有呼叫者使用一个共享银行，或为每个助手使用一个银行。

### 如何在没有真实 Vapi 账户的情况下进行测试？

使用软件包 `examples/` 目录中的交互式 webhook 模拟器：`python examples/interactive_webhook.py --bank demo-user`。

## 下一步

- 启动并保护您运营的服务器
- 阅读 [完整 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 回顾 [MemoraNexus 的 recall API](/developer/api/recall)
- 回顾 [MemoraNexus 的 retain API](/developer/api/retain)
- 阅读 [Vapi 集成文档](/sdks/integrations/vapi)
