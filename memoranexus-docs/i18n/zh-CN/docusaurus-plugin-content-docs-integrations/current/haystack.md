---
sidebar_position: 34
title: "Haystack 持久化内存与 MemoraNexus | 集成"
description: "通过 MemoraNexus 为 Haystack 智能体添加持久化的长期记忆。提供 retain/recall/reflect 工具，以及带有可选自动 recall 和自动 retain 功能的 MemoraNexusMemoryWrapper。"
---

> **包可用性：** 目前尚未发布带 MemoraNexus 品牌标识的包。本页上的包管理器安装命令仅为历史示例，在配置可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何由 MemoraNexus 管理的云环境、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布的说明均描述了一个未经核实的历史工作流程。请使用您自行运营的服务器和凭据。


# Haystack

通过 MemoraNexus 为 [Haystack](https://haystack.deepset.ai/) 智能体提供持久化的长期记忆。`memoranexus-haystack` 包提供了两种互补的模式：

- **`create_memoranexus_tools(...)`** — 返回一个 Haystack `Tool`s（`retain_memory`, `recall_memory`, `reflect_on_memory`）列表，模型可以在单个回合内直接调用这些内容。
- **`MemoraNexusMemoryWrapper`** — 一个 Haystack `Toolset`，它捆绑了相同的工具，并添加了可选的 **自动 recall**（在每个回合前将相关记忆注入系统提示词）和 **自动 retain**（在每个回合后存储用户和助手消息）。

[查看更新日志 →](/changelog/integrations/haystack)

## 安装

```bash
pip install memoranexus-haystack
```

## 快速开始

```python
from memoranexus_client import MemoraNexus
from memoranexus_haystack import create_memoranexus_tools
from haystack.components.agents import Agent
from haystack.components.generators.chat import OpenAIChatGenerator
from haystack.dataclasses import ChatMessage

client = MemoraNexus(base_url="http://localhost:8888")

tools = create_memoranexus_tools(
    client=client,
    bank_id="user-123",
    mission="Track user preferences",
)

agent = Agent(
    chat_generator=OpenAIChatGenerator(model="gpt-4o-mini"),
    tools=tools,
    system_prompt=(
        "You are a helpful assistant with long-term memory. "
        "Use retain_memory to store important facts. "
        "Use recall_memory to search memory before answering."
    ),
)

result = agent.run(messages=[ChatMessage.from_user("Remember that I prefer dark mode")])
print(result["messages"][-1].text)
```

## 使用 MemoraNexusMemoryWrapper 实现自动记忆

无需依赖智能体调用工具即可实现自动 recall 和 retain：

```python
from memoranexus_haystack import MemoraNexusMemoryWrapper

toolset = MemoraNexusMemoryWrapper(
    client=client,
    bank_id="user-123",
    mission="Track user preferences",
    auto_recall=True,   # Inject memories into the system prompt before each turn
    auto_retain=True,   # Store user + assistant messages after each turn
)

agent = Agent(
    chat_generator=OpenAIChatGenerator(model="gpt-4o-mini"),
    tools=toolset,
    system_prompt="You are a helpful assistant with long-term memory.",
)

# Use toolset.run() for automatic memory behavior
result = toolset.run(agent, messages=[ChatMessage.from_user("I prefer dark mode")])
```

## 选择性工具

```python
# Only retain + recall (no reflect)
tools = create_memoranexus_tools(
    client=client,
    bank_id="user-123",
    include_reflect=False,
)
```

## 配置

调用一次 `configure()` 以设置连接默认值，从而在每次调用时省略 `client=`/`memoranexus_api_url=`：

```python
from memoranexus_haystack import configure

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key="your-api-key",
    budget="mid",
    tags=["source:haystack"],
    context="my-app",
    mission="Track user preferences",
)

tools = create_memoranexus_tools(bank_id="user-123")
```

API URL 默认为 `http://localhost:8888`，这是一个本地示例。请设置为您的进程可访问的地址；可选的 API 键会回退到 `MEMORANEXUS_API_KEY` 环境变量。

## 要求

- Python 3.10+
- `haystack-ai >= 2.12.0`
- `memoranexus-sdk >= 0.4.0`

## 前置条件

一个正在运行的 MemoraNexus 实例：

**托管服务：** 未配置。请使用您自行运营的服务器。

**自托管：**

```bash
pip install memoranexus-all
export MEMORANEXUS_API_LLM_API_KEY=your-api-key
memoranexus-api  # starts on http://localhost:8888
```
