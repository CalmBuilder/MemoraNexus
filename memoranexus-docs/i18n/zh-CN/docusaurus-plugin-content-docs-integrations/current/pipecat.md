---
sidebar_position: 22
title: "Pipecat 持久内存与 MemoraNexus | 集成"
description: "通过 MemoraNexus 为 Pipecat 语音 AI 管道添加持久的长期记忆。一个 FrameProcessor 插槽位于用户聚合器和 LLM 之间，在每轮对话前 recall 上下文，并在之后 retain 对话内容。"
---

> **包可用性：** 目前未发布带有 MemoraNexus 品牌标识的包。本页上的包管理器安装命令仅为历史示例，在配置了可信版本之前不应运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布的说明均描述了一个未经验证的历史工作流程。请使用您自行运营的服务器和凭据。


> **API 令牌示例：** 仅在需要身份验证时，将 `YOUR_API_TOKEN` 替换为您的部署操作员提供的令牌。默认本地服务器没有账户身份验证。

# Pipecat

通过 [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) 为 [Pipecat](https://github.com/pipecat-ai/pipecat) 语音 AI 管道提供持久的长期记忆。一个 `FrameProcessor` 插槽位于您的用户上下文聚合器和 LLM 服务之间——在每轮对话前回忆相关记忆，并在之后保留对话内容。

[查看更新日志 →](/changelog/integrations/pipecat)

## 快速开始

:::note 部署
未配置任何 MemoraNexus 托管服务或注册流程。请使用您自行运营的服务器及其明确配置的凭据。
:::

```bash
pip install memoranexus-pipecat
```

```python
from pipecat.pipeline.pipeline import Pipeline
from memoranexus_pipecat import MemoraNexusMemoryService

memory = MemoraNexusMemoryService(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",  # or set MEMORANEXUS_API_KEY env var
)

pipeline = Pipeline([
    transport.input(),
    stt_service,
    user_aggregator,
    memory,           # ← add between user_aggregator and LLM
    llm_service,
    assistant_aggregator,
    tts_service,
    transport.output(),
])
```

### 自托管（本地开发）

如果您更愿意自托管：

```bash
# 1. Start MemoraNexus
pip install memoranexus-all
export MEMORANEXUS_API_LLM_API_KEY=your-openai-key
memoranexus-api
```

```python
# 2. Point pipecat at the local server
memory = MemoraNexusMemoryService(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
)
```

## 工作原理

```
New turn starts
  └─ OpenAILLMContextFrame arrives
       ├─ Retain previous complete turn (user+assistant) — fire-and-forget
       └─ Recall relevant memories for current user query
            └─ Inject as <memoranexus_memories> system message
                 └─ Forward enriched context to LLM
```

在每个 `OpenAILLMContextFrame` 上：

1. **Retain** — 任何新的完整用户+助手回合对都会异步（非阻塞）发送到 MemoraNexus
2. **Recall** — 最新用户消息用作搜索查询；结果放入该用户消息之前的 `<memoranexus_memories>` 系统消息中，替换上一轮的块（或在未召回任何内容时移除它）。您自己的系统提示词仍排在首位，因此它仍能作为系统指令到达 LLM
3. **转发** — 增强后的上下文帧被推送到下游

内存会在调用中累积。到第三或第四轮时，recall 开始浮现出有用的上下文，而管道无需重新建立这些上下文。

## 配置

```python
MemoraNexusMemoryService(
    bank_id="user-123",              # Required: memory bank to use
    memoranexus_api_url="...",         # MemoraNexus API URL
    api_key="YOUR_API_TOKEN",               # bearer token if the server requires one
    recall_budget="mid",             # "low", "mid", or "high"
    recall_max_tokens=4096,          # Max tokens for recall results
    enable_recall=True,              # Inject memories before LLM
    enable_retain=True,              # Store turns after each exchange
    memory_prefix="Relevant memories from past conversations:\n",
)
```

### 全局配置

```python
from memoranexus_pipecat import configure

configure(
    memoranexus_api_url="http://localhost:8888",  # local example; use an address reachable by this process
    api_key="YOUR_API_TOKEN",
    recall_budget="mid",
)

# Now create services without repeating connection details
memory = MemoraNexusMemoryService(bank_id="user-123")
```

## 兼容性

已与 Pipecat `v0.0.108` 测试。该处理器同时处理新的 `LLMContextFrame` 和已弃用的 `OpenAILLMContextFrame`，以实现向前兼容。

## 手动测试

`examples/` 目录包含一个基于文本的交互式聊天模拟器，用于在不依赖 Daily/Deepgram/Cartesia API 密钥的情况下测试内存 recall/retain：

```bash
python examples/interactive_chat.py --bank demo-user
```

`examples/basic_pipeline.py` 展示了包含 Daily + Deepgram + OpenAI + Cartesia 的完整语音管道。

## 先决条件

一个正在运行的 MemoraNexus 实例：

**自托管：**
```bash
pip install memoranexus-all
export MEMORANEXUS_API_LLM_API_KEY=your-api-key
memoranexus-api  # starts on http://localhost:8888
```

**托管服务：** 未配置。请使用您自行运营的服务器。
