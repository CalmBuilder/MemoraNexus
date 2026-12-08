---
sidebar_position: 13
title: "OpenAI Agents SDK 持久记忆 | MemoraNexus 集成"
description: "将 MemoraNexus 写入、召回和反思工具接入 OpenAI Agents SDK 智能体。"
---

> **软件包状态：**[GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 包含 Python wheel 和源码包。本项目尚未配置可信的公开 PyPI 或 npm 仓库。使用包管理器安装示例可能需要自行配置可信软件源，或在本地构建产物并准备其依赖。在受支持的 Linux 系统上，可在源码仓库根目录运行 `./app.sh start` 启动服务。各集成的可用性仍需分别验证。

# OpenAI Agents SDK {#openai-agents-sdk}

通过 MemoraNexus 为 [OpenAI Agents SDK](https://github.com/openai/openai-agents-python) 智能体提供持久长期记忆。集成提供可直接传入 Agents SDK `Agent` 的 `FunctionTool` 工具。

[查看更新日志 →](/changelog/integrations/openai-agents)

## 功能 {#features}

- **记忆工具：**将写入、召回和反思封装为 OpenAI Agents SDK `FunctionTool`，可传入 `Agent(tools=[...])`。
- **原生异步：**直接调用 `aretain`、`arecall` 和 `areflect`，配合 Agents SDK 的异步运行方式。
- **自动注入记忆：**使用 `memory_instructions()` 将相关记忆加入智能体的系统指令。
- **选择工具：**通过 `include_retain`、`include_recall` 和 `include_reflect` 只启用需要的工具。
- **标签过滤：**按主题、会话或用户等标签筛选记忆。
- **全局配置：**使用 `configure()` 配置一次，再在其他位置创建工具。

## 安装 {#installation}

以下是包管理器安装示例；本项目尚未配置可信的公开 PyPI 仓库，运行前需要准备可用的软件源或本地构建产物及其依赖。

```bash
pip install memoranexus-openai-agents openai-agents
```

`memoranexus-openai-agents` 的依赖包括 `openai-agents` 和 `memoranexus-sdk`。

## 快速入门 {#quick-start}

示例会创建并打印唯一的记忆库 ID，保留该库供检查，不会自动删除。运行前请配置智能体使用的模型和 MemoraNexus 使用的大模型；调用可能产生模型费用。请在自己的环境中检查工具调用和召回结果，固定等待时间不能保证一定召回某条记忆。 后续片段中的固定 ID 请替换为自己的隔离测试库，并验证访问身份与权限。

```python
import asyncio
import os
import uuid
from agents import Agent, Runner
from memoranexus_client import MemoraNexus
from memoranexus_openai_agents import create_memoranexus_tools

async def main():
    bank_id = f"openai-agents-example-{uuid.uuid4().hex}"
    print(f"Example bank: {bank_id}")
    client = MemoraNexus(
        base_url=os.getenv("MEMORANEXUS_API_URL", "http://localhost:8888"),
        api_key=os.getenv("MEMORANEXUS_API_KEY"),
    )
    try:
        await client.acreate_bank(bank_id=bank_id)
        tools = create_memoranexus_tools(client=client, bank_id=bank_id)
        agent = Agent(
            name="assistant",
            instructions="You are a helpful assistant with long-term memory. Use memoranexus_retain to store important facts. Use memoranexus_recall to search memory before answering.",
            tools=tools,
        )
        result = await Runner.run(agent, "Remember that I prefer dark mode")
        print(result.final_output)
        result = await Runner.run(agent, "What are my UI preferences?")
        print(result.final_output)
    finally:
        await client.aclose()

asyncio.run(main())
```

:::tip Jupyter Notebook
Jupyter Notebook 已运行事件循环，可以在单元格中直接使用 `await`，不需要调用 `asyncio.run()`。
:::

智能体可以调用三个工具：

- **`memoranexus_retain`：**把信息写入长期记忆。
- **`memoranexus_recall`：**在长期记忆中搜索相关事实。
- **`memoranexus_reflect`：**结合记忆生成推理回答。

## 使用 `memory_instructions()` 自动注入记忆 {#auto-inject-memories-with-memory_instructions}

除了让智能体显式调用 `memoranexus_recall`，还可以在运行智能体时将相关记忆自动加入系统指令：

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

`memory_instructions()` 返回可用于 `Agent(instructions=...)` 的异步函数。它会召回相关记忆并附加到基础指令之后；如果召回失败或没有结果，则只返回 `base_instructions`。

## 选择工具 {#selecting-tools}

只启用所需工具：

```python
tools = create_memoranexus_tools(
    client=client,
    bank_id="user-123",
    include_retain=True,
    include_recall=True,
    include_reflect=False,  # Omit reflect
)
```

## 全局配置 {#global-configuration}

可以统一配置一次，而不必在每次调用时传入客户端：

```python
from memoranexus_openai_agents import configure, create_memoranexus_tools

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

## 使用标签筛选记忆 {#memory-scoping-with-tags}

可以按主题、会话或用户等标签过滤记忆。**标签不是授权边界**：仍需验证调用者身份，并确认其有权访问所选记忆库。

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

## 生产使用 {#production-patterns}

### 错误处理 {#error-handling}

集成会将工具调用失败包装为 `MemoraNexusError`。请在应用中处理错误，并核对所安装的 Agents SDK 版本如何处理工具异常：

```python
from memoranexus_openai_agents.errors import MemoraNexusError

# The agent will see error messages and can decide how to proceed
result = await Runner.run(agent, "What do you remember about me?")
print(result.final_output)
```

### 记忆库生命周期 {#bank-lifecycle}

首次使用前创建唯一的示例记忆库。确认打印出的 ID 后，如不再需要，可使用已认证的客户端显式删除该库；不要对已有业务库执行示例清理。

```python
import os
import uuid
from memoranexus_client import MemoraNexus
from memoranexus_openai_agents import create_memoranexus_tools

async def main():
    bank_id = f"openai-agents-example-{uuid.uuid4().hex}"
    print(f"Example bank: {bank_id}")
    client = MemoraNexus(
        base_url=os.getenv("MEMORANEXUS_API_URL", "http://localhost:8888"),
        api_key=os.getenv("MEMORANEXUS_API_KEY"),
    )
    try:
        await client.acreate_bank(bank_id=bank_id)
        tools = create_memoranexus_tools(client=client, bank_id=bank_id)
        # ... use tools ...
        # After checking the ID, optionally run: await client.adelete_bank(bank_id=bank_id)
    finally:
        await client.aclose()
```

### 多智能体工作流 {#multi-agent-workflows}

可以为不同智能体分别选择记忆库，也可以让它们使用共享库。下面的固定 ID 仅用于说明；测试时请替换为隔离环境中的专用库，并根据用户身份和权限控制访问。

```python
# Per-agent memory
researcher_tools = create_memoranexus_tools(client=client, bank_id="researcher-memory")
writer_tools = create_memoranexus_tools(client=client, bank_id="writer-memory")

# Shared memory
shared_tools = create_memoranexus_tools(
    client=client,
    bank_id="team-shared",
    tags=["team:content"],
)
```

## API 参考 {#api-reference}

### `create_memoranexus_tools()` {#create_memoranexus_tools}

| 参数 | 默认值 | 说明 |
|---|---|---|
| `bank_id` | 必填 | MemoraNexus 记忆库 ID |
| `client` | `None` | 已配置的 MemoraNexus 客户端 |
| `memoranexus_api_url` | `None` | API 地址，未提供客户端时使用 |
| `api_key` | `None` | API 密钥，未提供客户端时使用 |
| `budget` | `"mid"` | 召回和反思预算级别（low/mid/high） |
| `max_tokens` | `4096` | 召回结果的最大 token 数 |
| `tags` | `None` | 写入记忆时附加的标签 |
| `recall_tags` | `None` | 搜索时使用的标签过滤条件 |
| `recall_tags_match` | `"any"` | 标签匹配方式（any/all/any\_strict/all\_strict） |
| `retain_metadata` | `None` | 写入操作默认使用的元数据字典 |
| `retain_document_id` | `None` | 写入时默认使用的 `document_id`，用于分组或更新文档 |
| `recall_types` | `None` | 要搜索的事实类型（world、experience、observation） |
| `recall_include_entities` | `False` | 召回结果是否包含实体信息 |
| `reflect_context` | `None` | 反思操作的附加上下文 |
| `reflect_max_tokens` | `None` | 反思结果的最大 token 数；默认使用 `max_tokens` |
| `reflect_response_schema` | `None` | 约束反思输出格式的 JSON Schema |
| `reflect_tags` | `None` | 过滤反思所用记忆的标签；默认使用 `recall_tags` |
| `reflect_tags_match` | `None` | 反思标签匹配方式；默认使用 `recall_tags_match` |
| `include_retain` | `True` | 是否包含写入工具 |
| `include_recall` | `True` | 是否包含召回工具 |
| `include_reflect` | `True` | 是否包含反思工具 |

### `memory_instructions()` {#memory_instructions}

| 参数 | 默认值 | 说明 |
|---|---|---|
| `bank_id` | 必填 | 用于召回的 MemoraNexus 记忆库 |
| `base_instructions` | `""` | 放在记忆之前的基础指令 |
| `client` | `None` | 已配置的 MemoraNexus 客户端 |
| `memoranexus_api_url` | `None` | API 地址，未提供客户端时使用 |
| `api_key` | `None` | API 密钥，未提供客户端时使用 |
| `query` | `"relevant context about the user"` | 查找相关记忆时使用的召回问题 |
| `budget` | `"mid"` | 召回预算级别（low/mid/high） |
| `max_results` | `5` | 最多注入多少条记忆 |
| `max_tokens` | `4096` | 召回结果的最大 token 数 |
| `prefix` | `"\n\nRelevant memories:\n"` | 记忆列表前添加的文本 |
| `tags` | `None` | 搜索时使用的标签过滤条件 |
| `tags_match` | `"any"` | 标签匹配方式 |

### `configure()` {#configure}

| 参数 | 默认值 | 说明 |
|---|---|---|
| `memoranexus_api_url` | `http://localhost:8888` | MemoraNexus API 地址 |
| `api_key` | `MEMORANEXUS_API_KEY` 环境变量 | 认证使用的 API 密钥 |
| `budget` | `"mid"` | 默认召回预算级别 |
| `max_tokens` | `4096` | 默认召回最大 token 数 |
| `tags` | `None` | 写入时使用的默认标签 |
| `recall_tags` | `None` | 召回时默认使用的标签过滤条件 |
| `recall_tags_match` | `"any"` | 默认标签匹配方式 |

## 环境要求 {#requirements}

- Python >= 3.10
- openai-agents >= 0.7.0
- memoranexus-sdk >= 0.4.0
