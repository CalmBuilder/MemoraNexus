---
sidebar_position: 21
title: "Vapi 持久内存与 MemoraNexus | 集成"
description: "通过 MemoraNexus Webhook 为 Vapi 语音 AI 通话添加持久化长期记忆。在通话开始时自动召回呼叫者上下文，并在通话结束时保留完整转录文本。"
---

> **包可用性：** 目前尚未发布带有 MemoraNexus 品牌标识的包。本页面上的包管理器安装命令仅为历史示例，在配置可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布的说明均描述了一个未经核实的历史工作流程。请使用您自行运营的服务器和凭据。


> **API 令牌示例：** 仅在需要身份验证时，将 `YOUR_API_TOKEN` 替换为您的部署运营商提供的令牌。默认本地服务器没有账户身份验证。

# Vapi

通过 [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) 为 [Vapi](https://vapi.ai) 语音 AI 通话提供持久化长期记忆。单个 Webhook 处理程序在通话开始时注入相关记忆（作为 `assistantOverrides`），并在通话结束时保留完整的转录文本。

[查看更新日志 →](/changelog/integrations/vapi)

## 快速开始

:::info 托管服务
未配置托管服务。请使用您自己部署的端点。
:::

```bash
pip install memoranexus-vapi
```

将其接入任何 HTTP 服务器。以下是使用您自行运营的服务器的 FastAPI 示例：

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

将 Vapi 的 **Server URL** 指向您的 Webhook 端点，内存功能即可生效。

**自托管替代方案：** [本地安装 MemoraNexus](/developer/installation) 并使用 `memoranexus_api_url="http://localhost:8888"`（省略 `api_key`）。

## 工作原理

与 Pipecat 集成（每轮 `FrameProcessor`）不同，Vapi 不暴露每轮钩子，因此内存仅在通话开始时**注入一次**：

```
Incoming call
  └─ Vapi fires "assistant-request" webhook
       └─ Recall memories (query = caller's phone number)
            └─ Return as assistantOverrides with <memoranexus_memories> system message
                 └─ Vapi merges into assistant config before the call begins

Call ends
  └─ Vapi fires "end-of-call-report" webhook
       └─ Retain full transcript (fire-and-forget — webhook responds immediately)
```

内存会在多次通话中累积。在与同一呼叫者的第二次或第三次通话中，MemoraNexus 会自动显示相关的历史记录——之前的决策、账户详情、已声明的偏好等。

## Vapi Server URL 设置

在 Vapi 仪表板中：

1. 转到 **Settings → Server URL**
2. 将其指向您的 Webhook 端点（例如，`https://your-domain.com/webhook`）
3. 启用 `assistant-request` 和 `end-of-call-report` 事件类型

有关详细信息，请参阅 [Vapi 的服务器事件文档](https://docs.vapi.ai/server-url)。

## 外呼

外呼没有 `assistant-request` Webhook。请在创建通话时使用 `build_assistant_overrides()`：

```python
overrides = await memory.build_assistant_overrides("Ben from Acme")
vapi.calls.create(
    assistant_id="...",
    assistant_overrides=overrides,
    customer={"number": "+15555550100"},
)
```

## 配置

```python
MemoraNexusVapiWebhook(
    bank_id="user-123",              # Required: memory bank to use
    memoranexus_api_url="...",         # MemoraNexus API URL
    api_key="YOUR_API_TOKEN",               # bearer token if the server requires one
    recall_budget="mid",             # "low", "mid", or "high"
    recall_max_tokens=4096,          # Max tokens for recall results
    enable_recall=True,              # Inject memories at call start
    enable_retain=True,              # Store transcript at call end
    memory_prefix="Relevant memories from past conversations:\n",
)
```

### 全局配置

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

## 银行范围限定

`bank_id` 的典型模式：

- **每个用户一个银行** — 按电话号码（`user-+15551234567`）或您自己的账户 ID 进行范围限定
- **共享银行** — 所有呼叫者共用一个银行（适用于小团队或共享内存）
- **每个助手一个银行** — 如果您有多个具有不同个性或范围的 Vapi 助手

## 先决条件

正在运行的 MemoraNexus 实例：

**自托管：**
```bash
pip install memoranexus-all
export MEMORANEXUS_API_LLM_API_KEY=your-api-key
memoranexus-api  # starts on http://localhost:8888
```

**托管服务：** 未配置。请使用您自行运营的服务器。
