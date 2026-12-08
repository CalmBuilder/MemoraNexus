---
sidebar_position: 12
title: "使用 MemoraNexus 为 AutoGen 添加持久化记忆 | 集成指南"
description: "通过 MemoraNexus 为 AutoGen 智能体添加长期记忆。提供 retain、recall 和 reflect 的 FunctionTool 实例，可直接插入 AutoGen 的 AssistantAgent。"
---

> **包可用性：** 目前尚未发布带有 MemoraNexus 品牌标识的软件包。本页上的软件包管理器安装命令仅为历史示例，在配置了可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录启动服务器 `./app.sh start`。各个集成需要单独验证。

# AutoGen

通过 MemoraNexus 为 [AutoGen](https://microsoft.github.io/autogen/) 智能体提供持久化的长期记忆。提供 `FunctionTool` 实例，可直接插入 AutoGen 的 `AssistantAgent`。

[查看更新日志 →](/changelog/integrations/autogen)

## 功能特性

- **记忆工具** — retain、recall 和 reflect 作为 AutoGen `FunctionTool` 实例，与 `AssistantAgent(tools=[...])` 兼容
- **原生异步支持** — 直接使用 `aretain`、`arecall`、`areflect` —— 在 AutoGen 的异步运行时中无缝工作
- **选择性工具** — 使用 `include_retain/recall/reflect` 标志仅包含您需要的工具
- **基于标签的作用域** — 通过标签按主题、会话或用户划分记忆
- **全局配置** — 使用 `configure()` 进行一次配置，随处创建工具

## 安装
```bash
pip install memoranexus-autogen autogen-agentchat "autogen-ext[openai]"
```
`memoranexus-autogen` 引入了 `autogen-core` 和 `memoranexus-sdk`。此外，你还需要 `autogen-agentchat` 用于 `AssistantAgent`，以及 `autogen-ext[openai]` 用于 OpenAI 模型客户端。

## 快速开始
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
    # searchable before the next recall. In production, this delay is only
    # needed when retain and recall happen back-to-back in the same script.
    await asyncio.sleep(3)

    # Recall it later
    result = await agent.run(task="What are my UI preferences?")
    print(result.messages[-1].content)

    # Clean up
    await client.aclose()
    await model_client.close()

asyncio.run(main())
```
:::tip Jupyter Notebooks
如果您在 Jupyter Notebook 中运行，则不需要 `asyncio.run()` — 只需直接在单元格中使用 `await`，因为 Notebook 已经具有活动的事件循环。
:::

智能体拥有三个可调用的工具：

- **`memoranexus_retain`** — 将信息存储到长期记忆中
- **`memoranexus_recall`** — 在长期记忆中搜索相关事实
- **`memoranexus_reflect`** — 从记忆中综合推理出答案

## 选择工具

仅包含您需要的工具：
```python
tools = create_memoranexus_tools(
    client=client,
    bank_id="user-123",
    include_retain=True,
    include_recall=True,
    include_reflect=False,  # Omit reflect
)
```
## 全局配置

无需每次调用时都传递客户端，只需进行一次配置：
```python
from memoranexus_autogen import configure, create_memoranexus_tools

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key="your-api-key",       # Or set MEMORANEXUS_API_KEY env var
    budget="mid",                  # Recall budget: low/mid/high
    max_tokens=4096,               # Max tokens for recall results
    tags=["env:prod"],             # Tags for stored memories
    recall_tags=["scope:global"],  # Tags to filter recall
    recall_tags_match="any",       # Tag match mode
)

# Now create tools without passing client — uses global config
tools = create_memoranexus_tools(bank_id="user-123")
```
## 使用标签进行内存作用域划分

使用标签按主题、会话或用户来划分记忆：
```python
# Store memories tagged by source
tools = create_memoranexus_tools(
    client=client,
    bank_id="user-123",
    tags=["source:chat", "session:abc"],
    recall_tags=["source:chat"],
    recall_tags_match="any",
)
```
## 生产模式

### 错误处理

工具在失败时抛出 `MemoraNexusError`，AutoGen 会将其作为工具错误暴露给代理。包装代理调用以实现优雅降级：
```python
from memoranexus_autogen.errors import MemoraNexusError

try:
    result = await agent.run(task="What do you remember about me?")
except MemoraNexusError as e:
    print(f"Memory operation failed: {e}")
```
### 银行生命周期

在使用前创建银行，并在完成后进行清理：
```python
async def main():
    client = MemoraNexus(base_url="http://localhost:8888")

    # Create bank (idempotent)
    await client.acreate_bank(bank_id="user-123")

    tools = create_memoranexus_tools(client=client, bank_id="user-123")
    # ... use tools ...

    # Optional: delete bank when no longer needed
    await client.adelete_bank(bank_id="user-123")
```
### 多智能体团队

为每个智能体提供独立的记忆库，或在团队中共享一个记忆库：
```python
# Per-agent memory
researcher_tools = create_memoranexus_tools(client=client, bank_id="researcher-memory")
writer_tools = create_memoranexus_tools(client=client, bank_id="writer-memory")

# Shared team memory
shared_tools = create_memoranexus_tools(
    client=client,
    bank_id="team-shared",
    tags=["team:content"],
)
```
## API 参考

### `create_memoranexus_tools()`

| 参数 | 默认值 | 描述 |
|---|---|---|
| `bank_id` | *必填* | MemoraNexus 记忆库 ID |
| `client` | `None` | 预配置的 MemoraNexus 客户端 |
| `memoranexus_api_url` | `None` | API URL（若未提供客户端时使用） |
| `api_key` | `None` | API 密钥（若未提供客户端时使用） |
| `budget` | `"mid"` | 回忆/反思预算级别（低/中/高） |
| `max_tokens` | `4096` | 回忆结果的最大令牌数 |
| `tags` | `None` | 存储记忆时应用的标签 |
| `recall_tags` | `None` | 搜索时要过滤的标签 |
| `recall_tags_match` | `"any"` | 标签匹配模式（any/all/any\_strict/all\_strict） |
| `retain_metadata` | `None` | 保留操作的默认元数据字典 |
| `retain_document_id` | `None` | 保留操作的默认 document\_id（用于分组/更新记忆） |
| `recall_types` | `None` | 要过滤的事实类型（world, experience, observation） |
| `recall_include_entities` | `False` | 在回忆结果中包含实体信息 |
| `reflect_context` | `None` | 反思操作的额外上下文 |
| `reflect_max_tokens` | `None` | 反思结果的最大令牌数（默认为 `max_tokens`） |
| `reflect_response_schema` | `None` | 用于约束反思输出格式的 JSON 模式 |
| `reflect_tags` | `None` | 用于反思的记忆过滤标签（默认为 `recall_tags`） |
| `reflect_tags_match` | `None` | 反思的标签匹配（默认为 `recall_tags_match`） |
| `include_retain` | `True` | 包含保留（存储）工具 |
| `include_recall` | `True` | 包含回忆（搜索）工具 |
| `include_reflect` | `True` | 包含反思（综合）工具 |

### `configure()`

| 参数 | 默认值 | 描述 |
|---|---|---|
| `memoranexus_api_url` | Production API | MemoraNexus API URL |
| `api_key` | `MEMORANEXUS_API_KEY` env | 用于身份验证的 API 密钥 |
| `budget` | `"mid"` | 默认回忆预算级别 |
| `max_tokens` | `4096` | 默认回忆最大令牌数 |
| `tags` | `None` | 保留操作的默认标签 |
| `recall_tags` | `None` | 回忆过滤的默认标签 |
| `recall_tags_match` | `"any"` | 默认标签匹配模式 |

## 要求

- Python >= 3.10
- autogen-core >= 0.4.0
- memoranexus-sdk >= 0.4.0
