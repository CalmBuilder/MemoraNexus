---
title: "指南：使用 MemoraNexus 为 AutoGen 添加记忆功能"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, autogen, agents, memory]
description: "使用 memoranexus-autogen 工具包，通过 MemoraNexus 为 AutoGen 添加记忆功能，使你的 AssistantAgent 能够在跨对话中保留、检索和反思长期记忆。"
image: /img/guides/guide-autogen-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **包可用性说明：** MemoraNexus 品牌的软件包目前尚未发布。本页面上的包管理器安装命令仅为历史示例，在配置可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录启动服务器 `./app.sh start`。各个集成需要单独验证。

> **部署通知：** 目前未配置任何 MemoraNexus 托管云服务、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布说明的内容均描述了一个未经核实的历史工作流程。请使用你自己运营的服务器和凭据。


![指南：使用 MemoraNexus 为 AutoGen 添加记忆功能](/img/guides/guide-autogen-memory-with-memoranexus.svg)

如果你希望**使用 MemoraNexus 为 AutoGen 添加记忆功能**，最简洁的设置方式是使用 `memoranexus-autogen` 包。它为 AutoGen 的 `AssistantAgent(tools=[...])` 提供了用于保留（retain）、检索（recall）和反思（reflect）的 `FunctionTool` 实例。这意味着你的代理可以存储它学到的内容，稍后搜索这些内容，并在跨对话的过程中对其进行推理，而不是在运行结束时丢失所有信息。

这非常适合 AutoGen，因为该框架是围绕工具构建的。记忆不再是插件或外部钩子，而是变成了代理决定调用的三个工具：`memoranexus_retain`、`memoranexus_recall` 和 `memoranexus_reflect`。该包原生支持异步，因此直接使用 MemoraNexus 的异步客户端方法，并能与 AutoGen 的异步运行时完美配合。

本指南将逐步介绍如何安装该包、创建记忆库、将工具连接到 `AssistantAgent`，以及一个快速验证流程，以便你确认记忆功能确实在使用中。在工作时，请随时查阅 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart)。

<!-- truncate -->

> **快速回答**
>
> 1. `pip install memoranexus-autogen autogen-agentchat "autogen-ext[openai]"`。
> 2. 让 `MemoraNexus` 客户端指向你的后端，并使用 `acreate_bank` 创建一个记忆库。
> 3. 使用 `create_memoranexus_tools(client=client, bank_id="user-123")` 构建工具。
> 4. 将这些工具传递给 `AssistantAgent(tools=tools)`。
> 5. 验证后续运行是否能够检索到先前运行所存储的内容。

## 前置条件

在开始之前，请确保你具备以下条件：

- Python 3.10 或更高版本
- 已安装 AutoGen（`autogen-agentchat` 和 `autogen-ext[openai]` 用于 OpenAI 模型客户端）
- 一个你可访问并运营的 MemoraNexus 服务器

## 步骤 1：安装软件包

将集成包与 AutoGen 本身一起安装。
```bash
pip install memoranexus-autogen autogen-agentchat "autogen-ext[openai]"
```
`memoranexus-autogen` 引入了 `autogen-core` 和 `memoranexus-sdk`。此外，你还需要 `autogen-agentchat` 用于 `AssistantAgent`，以及 `autogen-ext[openai]` 用于 OpenAI 模型客户端。

## 步骤 2：创建工具并将其连接到你的代理

创建一个 MemoraNexus 客户端，建立银行，构建工具，并将它们传递给你的代理：
```python
import asyncio
from autogen_agentchat.agents import AssistantAgent
from autogen_ext.models.openai import OpenAIChatCompletionClient
from memoranexus_client import MemoraNexus
from memoranexus_autogen import create_memoranexus_tools

async def main():
    client = MemoraNexus(base_url="http://localhost:8888")
    await client.acreate_bank(bank_id="user-123")

    model_client = OpenAIChatCompletionClient(model="gpt-4o")
    tools = create_memoranexus_tools(client=client, bank_id="user-123")

    agent = AssistantAgent(
        name="assistant",
        model_client=model_client,
        tools=tools,
    )

    # Store a memory
    result = await agent.run(task="Remember that I prefer dark mode")
    print(result.messages[-1].content)

    # MemoraNexus processes retained content asynchronously (fact extraction,
    # entity resolution, embeddings). A brief pause ensures memories are
    # searchable before the next recall.
    await asyncio.sleep(3)

    # Recall it later
    result = await agent.run(task="What are my UI preferences?")
    print(result.messages[-1].content)

    await client.aclose()
    await model_client.close()

asyncio.run(main())
```
如果您在 Jupyter Notebook 中运行，则不需要 `asyncio.run()` —— 只需直接在单元格中使用 `await`，因为 Notebook 已经具有活动的事件循环。

## 代理获得的能力

接入这些工具后，代理可以自行调用三种记忆操作：

- **`memoranexus_retain`** — 将信息存储到长期记忆中
- **`memoranexus_recall`** — 在长期记忆中搜索相关事实
- **`memoranexus_reflect`** — 从记忆中综合推理出答案

由于这些是普通的 AutoGen `FunctionTool` 实例，模型会自主决定何时调用它们，就像它决定调用任何其他工具一样。有关其底层行为，请参阅 [MemoraNexus 的 recall API](/developer/api/recall) 和 [MemoraNexus 的 retain API](/developer/api/retain)。

如果您只需要其中部分功能，仅包含您需要的即可：
```python
tools = create_memoranexus_tools(
    client=client,
    bank_id="user-123",
    include_retain=True,
    include_recall=True,
    include_reflect=False,  # Omit reflect
)
```
## 步骤 3：一次性配置，或使用标签进行作用域限定

无需每次调用都传递客户端，您可以一次性配置全局默认值，然后在任意位置创建工具：
```python
from memoranexus_autogen import configure, create_memoranexus_tools

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key="your-api-key",       # Or set MEMORANEXUS_API_KEY env var
    budget="mid",                  # Recall budget: low/mid/high
    max_tokens=4096,
    tags=["env:prod"],             # Tags for stored memories
    recall_tags=["scope:global"],  # Tags to filter recall
    recall_tags_match="any",
)

tools = create_memoranexus_tools(bank_id="user-123")
```
标签允许你按主题、会话或用户来划分记忆。使用 `tags` 进行存储，通过 `recall_tags` 过滤回忆，并利用 `recall_tags_match` 控制匹配：
```python
tools = create_memoranexus_tools(
    client=client,
    bank_id="user-123",
    tags=["source:chat", "session:abc"],
    recall_tags=["source:chat"],
    recall_tags_match="any",
)
```
对于多智能体团队，可以为每个智能体分配独立的存储库，或在团队内共享一个存储库——有关完整的模式列表，请参阅 [集成文档](/sdks/integrations/autogen)。

## 验证记忆是否正常工作

一个好的测试序列如下：

1. 运行一个智能体回合以存储某些内容，例如 `agent.run(task="Remember that I prefer dark mode")`
2. 等待片刻，以便 MemoraNexus 完成处理保留的内容
3. 运行后续回合并询问相关内容，例如 `agent.run(task="What are my UI preferences?")`
4. 确认回答反映了之前的事实

如果第二次运行能够检索到第一次运行中的偏好设置，则说明记忆功能已正确配置。

## 常见错误

### 忘记创建存储库

在首次使用前，请使用 `acreate_bank(bank_id=...)` 创建存储库。该操作具有幂等性，因此每次运行时调用都是安全的。

### 在保留后立即召回

MemoraNexus 异步处理保留的内容。当 `retain`（保留）和 `recall`（召回）在同一脚本中连续发生时，请添加短暂的暂停，以确保在查询前记忆已被索引并可搜索。

### 未处理记忆错误

工具在失败时会抛出 `MemoraNexusError`，AutoGen 会将其作为工具错误呈现给智能体。如果您希望实现优雅降级而非硬性失败，请对智能体调用进行包装处理。

### 标签不匹配

如果您使用一组 `tags` 进行存储，但使用不重叠的 `recall_tags` 过滤召回，则召回结果可能为空。请保持存储和召回标签约定的一致性。

## 常见问题解答

### 我需要 MemoraNexus Cloud 吗？

不需要。自托管的 MemoraNexus 服务器同样适用——将 `MemoraNexus` 客户端指向其 `base_url`（或通过 `configure()` 设置 `memoranexus_api_url`）。

### 这在 AutoGen 的异步运行时中有效吗？

有效。这些工具是原生异步的，并直接使用 MemoraNexus 的异步客户端方法（`aretain`、`arecall`、`areflect`）。

### 我可以仅使用召回而不使用反射吗？

可以。在 `create_memoranexus_tools` 上使用 `include_retain`、`include_recall` 和 `include_reflect` 标志，仅包含您需要的工具。

### 如何在智能体团队间共享记忆？

让多个智能体指向同一个 `bank_id`，或者为每个智能体分配独立的存储库。标签允许您进一步限定每个智能体存储和召回的范围。

## 下一步

- 启动并保护您运营的服务器
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的召回 API](/developer/api/recall)
- 查看 [MemoraNexus 的保留 API](/developer/api/retain)
- 阅读 [AutoGen 集成文档](/sdks/integrations/autogen)
