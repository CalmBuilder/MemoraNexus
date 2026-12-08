---
title: "指南：使用 MemoraNexus 为 OpenAI Agents SDK 添加记忆功能"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, openai-agents, agents, memory]
description: "使用 memoranexus-openai-agents 包，通过 MemoraNexus 为 OpenAI Agents SDK 添加记忆功能，使您的智能体能够以原生 FunctionTool 实例的形式保留、检索和反思长期记忆。"
image: /img/guides/guide-openai-agents-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **包可用性：** MemoraNexus 品牌的包目前尚未发布。本页面上的包管理器安装命令仅为历史示例，在配置可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录启动服务器，执行 `./app.sh start`。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云服务、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布的说明均描述了一个未经核实的历史工作流程。请使用您自行操作的服务器和凭据。


![指南：使用 MemoraNexus 为 OpenAI Agents SDK 添加记忆功能](/img/guides/guide-openai-agents-memory-with-memoranexus.svg)

如果您希望**将 MemoraNexus 的记忆功能与 OpenAI Agents SDK 结合使用**，最简洁的设置方式是使用 `memoranexus-openai-agents` 包。它提供了 `FunctionTool` 实例，用于保留（retain）、检索（recall）和反思（reflect），这些实例可以直接插入到 `Agent(tools=[...])` 中。这使您的智能体能够在跨对话的过程中拥有长期记忆，而不是迫使每次新运行都从零开始。

这与 OpenAI Agents SDK 非常契合，因为该 SDK 是异步原生且基于工具的。该包直接使用异步 MemoraNexus 客户端（`aretain`、`arecall`、`areflect`），因此可以在 Agents SDK 运行时无缝工作。您可以让智能体自行调用记忆工具，或者使用 `memory_instructions()` 在每个回合中自动将相关记忆注入系统提示词。

本指南将逐步介绍如何安装该包、将其指向您的 MemoraNexus 后端、将工具连接到智能体，以及一个快速验证流程，以便您确认记忆功能确实在使用中。在工作时，请保持 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 在旁边备用。

<!-- truncate -->

> **快速答案**
>
> 1. `pip install memoranexus-openai-agents openai-agents`。
> 2. 创建一个指向您后端的 `MemoraNexus` 客户端并创建存储库（bank）。
> 3. 使用 `create_memoranexus_tools(client=client, bank_id="...")` 构建工具。
> 4. 将它们传递给 `Agent(tools=tools)` —— 智能体将获得保留、检索和反思功能。
> 5. 验证后续运行是否检索到了早期运行所存储的内容。

## 前置条件

在开始之前，请确保您具备以下条件：

- Python 3.10 或更高版本
- 一个可访问的、由您运营的 MemoraNexus 服务器
- 已安装的 OpenAI Agents SDK（`openai-agents`）

## 第 1 步：安装包

将集成包与 Agents SDK 本身一起安装。
```bash
pip install memoranexus-openai-agents openai-agents
```
`memoranexus-openai-agents` 引入了 `openai-agents` 和 `memoranexus-sdk`，因此你可以在一次安装中同时获得内存工具和 MemoraNexus 客户端。

## 步骤 2：创建客户端和银行

将 `MemoraNexus` 客户端指向你的后端，然后创建代理将使用的内存库。`acreate_bank` 具有幂等性，因此在每次启动时调用都是安全的。
```python
from memoranexus_client import MemoraNexus

client = MemoraNexus(base_url="http://localhost:8888")
await client.acreate_bank(bank_id="user-123")
```
对于 MemoraNexus Cloud，请通过 `MEMORANEXUS_API_KEY` 环境变量配置您的 API 密钥，或通过 `configure()` 显式传递（请参阅第 4 步）。

## 第 3 步：构建工具并将其附加到智能体

使用 `create_memoranexus_tools()` 创建记忆工具，并将它们传递给您的 `Agent`：
```python
import asyncio
from agents import Agent, Runner
from memoranexus_client import MemoraNexus
from memoranexus_openai_agents import create_memoranexus_tools

async def main():
    client = MemoraNexus(base_url="http://localhost:8888")
    await client.acreate_bank(bank_id="user-123")

    tools = create_memoranexus_tools(client=client, bank_id="user-123")

    agent = Agent(
        name="assistant",
        instructions=(
            "You are a helpful assistant with long-term memory. "
            "Use memoranexus_retain to store important facts. "
            "Use memoranexus_recall to search memory before answering."
        ),
        tools=tools,
    )

    result = await Runner.run(agent, "Remember that I prefer dark mode")
    print(result.final_output)

    # MemoraNexus processes retained content asynchronously (fact extraction,
    # entity resolution, embeddings). A brief pause ensures memories are
    # searchable before the next recall. In production, this delay is only
    # needed when retain and recall happen back-to-back in the same script.
    await asyncio.sleep(3)

    result = await Runner.run(agent, "What are my UI preferences?")
    print(result.final_output)

    await client.aclose()

asyncio.run(main())
```
智能体拥有三个可调用的工具：

- **`memoranexus_retain`** — 将信息存储到长期记忆中
- **`memoranexus_recall`** — 在长期记忆中搜索相关事实
- **`memoranexus_reflect`** — 从记忆中有依据地合成答案

## 工具如何使用记忆

这些工具直接映射到 MemoraNexus 的核心操作，OpenAI Agents SDK 会根据你的指令决定何时调用它们：

- **保留（Retain）：** 当智能体调用 `memoranexus_retain` 时，内容会被存储到知识库中。MemoraNexus 会异步提取事实、解析实体并生成嵌入向量。
- **回忆（Recall）：** 当智能体调用 `memoranexus_recall` 时，它会在回答之前搜索知识库以查找相关事实。
- **反思（Reflect）：** 当智能体调用 `memoranexus_reflect` 时，MemoraNexus 会从已存储的记忆中合成一个有依据的答案。

如果你更希望不依赖智能体显式调用回忆功能，可以使用 `memory_instructions()` 在每个回合中自动将相关记忆注入系统提示词。它返回一个与 `Agent(instructions=...)` 兼容的异步可调用对象；在每个回合中，它会回忆相关记忆并将其追加到你的基础指令中，如果回忆失败或没有返回任何内容，则回退到仅使用 `base_instructions`：
```python
from memoranexus_openai_agents import create_memoranexus_tools, memory_instructions

agent = Agent(
    name="assistant",
    instructions=memory_instructions(
        client=client,
        bank_id="user-123",
        base_instructions="You are a helpful assistant with long-term memory.",
    ),
    tools=create_memoranexus_tools(
        client=client,
        bank_id="user-123",
        include_recall=False,  # recall handled by memory_instructions
    ),
)
```
对于更低层级的行为，请阅读 [MemoraNexus 的 recall API](/developer/api/recall) 和 [MemoraNexus 的 retain API](/developer/api/retain)。

## 选择工具与限定内存范围

你可以使用 `include_retain`、`include_recall` 和 `include_reflect` 标志仅包含所需的工具：
```python
tools = create_memoranexus_tools(
    client=client,
    bank_id="user-123",
    include_retain=True,
    include_recall=True,
    include_reflect=False,  # omit reflect
)
```
使用标签按主题、会话或用户划分记忆：
```python
tools = create_memoranexus_tools(
    client=client,
    bank_id="user-123",
    tags=["source:chat", "session:abc"],
    recall_tags=["source:chat"],
    recall_tags_match="any",
)
```
您可以使用 `configure()` 进行一次配置，然后在创建工具时无需传递客户端——有关完整的参数参考，请参阅 [OpenAI Agents SDK 集成文档](/sdks/integrations/openai-agents)。

## 验证内存是否正常工作

一个良好的测试序列如下：

1. 构建工具并将其附加到智能体上
2. 让智能体运行并包含值得记住的事实
3. 等待几秒钟，以便保留的内容变得可搜索
4. 再次让智能体运行并提出关于该事实的问题
5. 确认答案反映了您存储的内容

例如：

- 第一次运行：“记住我更喜欢深色模式”
- 第二次运行：“我的 UI 偏好是什么？”

如果第二次运行的回答中包含了之前的偏好设置，则说明设置正在正常工作。

## 常见错误

### 忘记创建银行

在首次使用前，请使用 `acreate_bank` 创建银行。它是幂等的，因此每次启动时调用它是安全的。

### 过早测试回忆

保留的内容是异步处理的。如果在同一个脚本中连续执行保留和回忆操作，请添加短暂的暂停，以便在回忆之前使内存可搜索。

### 期望在不指示智能体的情况下进行回忆

如果您依赖这些工具，智能体仅在决定时才进行回忆。请在回答问题之前告诉它进行回忆，或使用 `memory_instructions()` 在每个回合自动注入记忆。

### 在一个银行中混合不相关的记忆

每个银行都是一个独立的内存存储。为每个智能体或用户分配自己的 `bank_id`，或者在共享银行中使用标签来划分记忆。

## 常见问题解答

### 我需要 MemoraNexus Cloud 吗？

不需要。自托管的 MemoraNexus 服务器也可以工作——将 `MemoraNexus` 客户端指向您的服务器的 `base_url`。

### 我必须向每次调用传递客户端吗？

不需要。使用您的 API URL 和密钥调用一次 `configure()`，然后创建工具时无需传递客户端——它们使用全局配置。

### 这是否与异步 Agents SDK 运行时兼容？

是的。这些工具直接使用异步 MemoraNexus 客户端（`aretain`、`arecall`、`areflect`），因此它们可以在 Agents SDK 异步运行时中无缝运行。

### 如何在多个智能体之间限制内存范围？

为每个智能体分配自己的 `bank_id` 以获取私有内存，或在智能体之间共享 `bank_id` 以获取共享内存。标签可以进一步在银行内划分记忆。

## 后续步骤

- 启动并保护您操作的服务器
- 阅读 [MemoraNexus 完整文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的回忆 API](/developer/api/recall)
- 查看 [MemoraNexus 的保留 API](/developer/api/retain)
- 阅读 [OpenAI Agents SDK 集成文档](/sdks/integrations/openai-agents)
