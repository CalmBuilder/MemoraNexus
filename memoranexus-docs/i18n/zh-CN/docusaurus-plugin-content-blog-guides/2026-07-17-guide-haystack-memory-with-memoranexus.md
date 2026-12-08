---
title: "指南：使用 MemoraNexus 为 Haystack 添加记忆功能"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, haystack, agents, memory]
description: "使用 memoranexus-haystack 包通过 MemoraNexus 为 Haystack 添加记忆功能，使您的智能体能够在多轮对话中回忆相关记忆并保留新事实。"
image: /img/guides/guide-haystack-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **软件包可用性：** MemoraNexus 品牌的软件包目前尚未发布。本页上的软件包管理器安装命令仅为历史示例，在配置可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录启动服务器 `./app.sh start`。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共软件包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布说明的内容均描述了一个未经验证的历史工作流程。请使用您自行运营的服务器和凭据。


![指南：使用 MemoraNexus 为 Haystack 添加记忆功能](/img/guides/guide-haystack-memory-with-memoranexus.svg)

如果您希望**通过 MemoraNexus 为 Haystack 添加记忆功能**，最简洁的设置方式是使用 `memoranexus-haystack` 软件包。它为任何 Haystack `Agent` 提供了由 MemoraNexus 的 retain（保留）、recall（回忆）和 reflect（反思）API 支持的持久长期记忆。这意味着您的智能体可以在跨轮次和会话的过程中记住事实，而不是每次都从零开始。

该软件包提供了两种互补的模式。`create_memoranexus_tools(...)` 返回一个 Haystack `Tool` 列表 —— `retain_memory`、`recall_memory` 和 `reflect_on_memory` —— 模型可以在单轮对话中直接调用这些工具。`MemoraNexusMemoryWrapper` 是一个 Haystack `Toolset`，它捆绑了相同的工具，并添加了可选的自动回忆（在每轮对话前将相关记忆注入系统提示词）和自动保留（在每轮对话后存储用户和助手消息）。

本指南将逐步介绍如何安装该软件包、将其指向您的 MemoraNexus 后端、将工具连接到 `Agent`，以及进行快速验证流程，以便您可以确认记忆功能确实在使用中。在工作时，请随时参考 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart)。

<!-- truncate -->

> **快速答案**
>
> 1. `pip install memoranexus-haystack`。
> 2. 创建一个指向您后端的 `MemoraNexus` 客户端（`base_url` 或 `MEMORANEXUS_API_KEY` 用于 Cloud）。
> 3. 使用 `create_memoranexus_tools(client=client, bank_id="user-123")` 构建工具。
> 4. 将工具传递给 Haystack `Agent`，或者使用 `MemoraNexusMemoryWrapper` 实现自动回忆/保留。
> 5. 验证后续轮次是否回忆了早期轮次存储的内容。

## 前置条件

在开始之前，请确保您具备以下条件：

- Python 3.10+
- 使用 `haystack-ai >= 2.12.0` 的 Haystack 项目
- `memoranexus-sdk >= 0.4.0`（作为 `memoranexus-haystack` 的依赖项安装）
- 您可访问并运营的 MemoraNexus 服务器

## 第 1 步：安装软件包

安装集成软件包：
```bash
pip install memoranexus-haystack
```
这将引入 MemoraNexus 客户端，以便您可以为 Haystack `Agent` 构建记忆工具。

## 步骤 2：指向 MemoraNexus

为您的后端创建一个 `MemoraNexus` 客户端。对于自托管服务器，请传递 `base_url`：
```python
from memoranexus_client import MemoraNexus

client = MemoraNexus(base_url="http://localhost:8888")
```
API URL 默认为 `http://localhost:8888`（一个本地示例），可选的 API 密钥则回退到 `MEMORANEXUS_API_KEY` 环境变量。你也可以通过 `configure()` 一次性设置连接默认值，从而在每次调用时省略 `client=` / `memoranexus_api_url=`：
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
```
完成 `configure()` 后，你只需使用 `bank_id` 即可构建工具。

## 步骤 3：将记忆工具添加到你的 Agent

创建 MemoraNexus 工具并将它们传递给 Haystack `Agent`：
```python
from memoranexus_haystack import create_memoranexus_tools
from haystack.components.agents import Agent
from haystack.components.generators.chat import OpenAIChatGenerator
from haystack.dataclasses import ChatMessage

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
如果你只想保留和回忆，请移除 reflect 工具：
```python
# Only retain + recall (no reflect)
tools = create_memoranexus_tools(
    client=client,
    bank_id="user-123",
    include_reflect=False,
)
```
## 内存如何工作

通过 `create_memoranexus_tools(...)`，模型可以决定何时调用内存。它使用 `retain_memory` 来存储重要事实，使用 `recall_memory` 在回答之前搜索内存，并使用 `reflect_on_memory` 对其已存储的内容进行推理。`bank_id` 对这些内存进行范围限定，因此每个用户或每个代理的存储库保持隔离。

如果您不希望依赖模型来调用工具，可以使用 `MemoraNexusMemoryWrapper`，这是一个 `Toolset`，它将相同的工具以及自动行为捆绑在一起：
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
通过 `auto_recall=True`，在每一轮对话之前，相关的记忆会被注入到系统提示中。通过 `auto_retain=True`，用户和助手的消息会在每一轮对话后被存储。要实现这种自动行为，请调用 `toolset.run(agent, ...)` 而不是 `agent.run(...)`。

对于更低层级的行为，请参阅 [MemoraNexus 的回忆 API](/developer/api/recall) 和 [MemoraNexus 的保留 API](/developer/api/retain)。

## 验证记忆是否正常工作

一个良好的测试序列如下：

1. 运行代理并告诉它一些需要记住的内容（例如，“记住我更喜欢深色模式”）
2. 让代理保留该事实 —— 可以通过 `retain_memory` 工具调用或 `auto_retain` 实现
3. 开始新的一轮对话（或新的运行），并询问关于之前的事实
4. 确认代理能够回忆起该内容

例如：

- 第一轮存储了用户偏好深色模式的信息
- 第二轮询问用户的 UI 偏好是什么

如果代理展示了之前的偏好设置，则说明配置已生效。

## 常见错误

### 期望从 `agent.run()` 获得自动行为

自动回忆和自动保留是通过 `MemoraNexusMemoryWrapper.run()` 运行的。如果你直接使用包装器调用 `agent.run(...)`，你只会得到工具，而不会获得自动回忆/保留功能 —— 请使用 `toolset.run(agent, ...)`。

### 为所有用户重用同一个存储库

记忆是按 `bank_id` 进行作用域划分的。如果每个用户共享同一个存储库，他们的记忆会混合在一起。请使用不同的 `bank_id`（例如按用户或按代理区分）来保持存储隔离。

### 假设模型始终会调用工具

仅使用 `create_memoranexus_tools(...)` 时，记忆是由模型驱动的。如果系统提示未指示模型存储和搜索记忆，它可能会跳过这些调用。请在提示中引导它，或者切换到 `MemoraNexusMemoryWrapper` 以实现自动行为。

### 忘记指向正确的后端

API URL 默认为 `http://localhost:8888`，这是一个本地示例。请在客户端传递可访问的服务器作为 `base_url`，或传递给 `memoranexus_api_url` 到 `configure()`。

## 常见问题

### 我需要 MemoraNexus Cloud 吗？

不需要。自托管的 MemoraNexus 服务器也可以工作 —— 将其 `base_url` 传递给 `MemoraNexus` 客户端（或传递给 `memoranexus_api_url` 到 `configure()`）。

### 工具和包装器之间有什么区别？

`create_memoranexus_tools(...)` 提供模型可以自行调用的记忆工具。`MemoraNexusMemoryWrapper` 捆绑了相同的工具，并添加了可选的自动回忆和自动保留功能，使得无需模型调用工具即可发生记忆操作。

### 记忆是如何作用域划分的？

通过 `bank_id` 进行划分。每个存储库都是一个独立的记忆存储，因此请为每个用户或代理使用不同的存储库。

### 我可以只使用保留和回忆功能吗？

可以。将 `include_reflect=False` 传递给 `create_memoranexus_tools(...)` 以仅获取 `retain_memory` 和 `recall_memory`。

## 后续步骤

- 启动并保护你自己运营的服务器
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查阅 [MemoraNexus 的回忆 API](/developer/api/recall)
- 查阅 [MemoraNexus 的保留 API](/developer/api/retain)
- 阅读 [Haystack 集成文档](/sdks/integrations/haystack)
