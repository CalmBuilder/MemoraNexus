---
sidebar_position: 8
title: "LlamaIndex 持久记忆 | MemoraNexus 集成"
description: "通过工具或 LlamaIndex BaseMemory 接口，将 MemoraNexus 记忆接入智能体。"
---

> **软件包状态：**[GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 包含 Python wheel 和源码包。本项目尚未配置可信的公开 PyPI 或 npm 仓库。使用包管理器安装示例可能需要自行配置可信软件源，或在本地构建产物并准备其依赖。在受支持的 Linux 系统上，可在源码仓库根目录运行 `./app.sh start` 启动服务。各集成的可用性仍需分别验证。

# LlamaIndex {#llamaindex}

通过 MemoraNexus 为 [LlamaIndex](https://docs.llamaindex.ai/) 智能体提供持久长期记忆。`memoranexus-llamaindex` 提供两种互补方式：

- **`MemoraNexusToolSpec`：**由智能体选择调用写入、召回和反思工具。
- **`MemoraNexusMemory`：**通过 LlamaIndex 的 `BaseMemory` 接口接入记忆。

[查看更新日志 →](/changelog/integrations/llamaindex)

## 安装 {#installation}

以下是包管理器安装示例；本项目未配置可信的公开 PyPI 仓库，运行前需要准备可用的软件源或本地构建产物及依赖。

```bash
pip install memoranexus-llamaindex
```

---

## 自动记忆（BaseMemory） {#automatic-memory-basememory}

此方式将 MemoraNexus 接入 LlamaIndex 的记忆接口。当所安装的框架调用 `aget()` 或 `aput()` 时，可以召回上下文并保存消息；请在自己的环境中验证智能体的实际调用流程。

下方固定的 `user-123` 只是示例。试用时请在隔离服务中使用唯一测试库，并验证认证和授权。调用可能产生模型费用。

```python
import asyncio
from memoranexus_client import MemoraNexus
from memoranexus_llamaindex import MemoraNexusMemory
from llama_index.core.agent import ReActAgent
from llama_index.llms.openai import OpenAI

async def main():
    client = MemoraNexus(base_url="http://localhost:8888")

    memory = MemoraNexusMemory.from_client(
        client=client,
        bank_id="user-123",
        mission="Track user preferences and project context",
    )

    agent = ReActAgent(tools=[], llm=OpenAI(model="gpt-4o"))
    response = await agent.run("Remember that I prefer dark mode", memory=memory)
    print(response)

asyncio.run(main())
```

### 工作方式 {#how-it-works}

| 事件 | 处理方式 |
|------|----------|
| 智能体收到输入 | `aget(input)` 从 MemoraNexus 召回相关记忆，并作为系统消息放在前面。 |
| 智能体产生输出 | `aput(message)` 将消息写入 MemoraNexus，供后续召回。 |
| 新会话开始 | 可以召回此前保存的记忆；本地对话缓冲区从空状态开始。 |

### `MemoraNexusMemory.from_client()` {#memoranexusmemoryfrom_client}

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `client` | `MemoraNexus` | 必填 | MemoraNexus 客户端实例 |
| `bank_id` | `str` | 必填 | 记忆库 ID |
| `mission` | `str` | `None` | 设置后，首次使用时尝试创建或更新该库的任务说明 |
| `context` | `str` | `"llamaindex"` | 写入操作的来源标签 |
| `budget` | `str` | `"mid"` | 召回预算级别 |
| `max_tokens` | `int` | `4096` | 召回结果最大 token 数 |
| `tags` | `list[str]` | `None` | 写入操作的标签 |
| `recall_tags` | `list[str]` | `None` | 用于过滤召回结果的标签 |
| `recall_tags_match` | `str` | `"any"` | 标签匹配方式 |
| `system_prompt` | `str` | 内置值 | 记忆系统消息模板，必须包含 `{memories}` |
| `chat_history_limit` | `int` | `100` | 本地缓冲区的最大消息数 |

还可以使用 `MemoraNexusMemory.from_url(memoranexus_api_url, bank_id, ...)`，无需事先创建客户端。

---

## 智能体主动调用工具（BaseToolSpec） {#agent-driven-tools-basetoolspec}

如果需要显式控制，可将写入、召回和反思作为工具提供给智能体，由它决定是否调用。

### 快速入门：工具规格 {#quick-start-tool-spec}

```python
import asyncio
from memoranexus_client import MemoraNexus
from memoranexus_llamaindex import MemoraNexusToolSpec
from llama_index.llms.openai import OpenAI
from llama_index.core.agent import ReActAgent

async def main():
    client = MemoraNexus(base_url="http://localhost:8888")

    spec = MemoraNexusToolSpec(
        client=client,
        bank_id="user-123",
        mission="Track user preferences",
    )
    tools = spec.to_tool_list()

    agent = ReActAgent(tools=tools, llm=OpenAI(model="gpt-4o"))
    response = await agent.run("Remember that I prefer dark mode")
    print(response)

asyncio.run(main())
```

### 快速入门：工厂函数 {#quick-start-factory-function}

```python
from memoranexus_llamaindex import create_memoranexus_tools

tools = create_memoranexus_tools(
    client=client,
    bank_id="user-123",
    mission="Track user preferences",
)
```

### 选择工具 {#selecting-tools}

```python
# Via to_tool_list()
tools = spec.to_tool_list(spec_functions=["recall_memory", "reflect_on_memory"])

# Via factory flags
tools = create_memoranexus_tools(
    client=client,
    bank_id="user-123",
    include_retain=True,
    include_recall=True,
    include_reflect=False,
)
```

### 配置 {#configuration}

使用 `configure()` 设置默认值，也可以在单次调用时覆盖：

```python
from memoranexus_llamaindex import configure

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key="your-api-key",  # or set MEMORANEXUS_API_KEY env var
    budget="mid",
    tags=["source:llamaindex"],
    context="my-app",
    mission="Track user preferences",
)

# Now create tools without passing client/url
tools = create_memoranexus_tools(bank_id="user-123")
```

### `MemoraNexusToolSpec()` {#memoranexustoolspec}

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `bank_id` | `str` | 必填 | MemoraNexus 记忆库 ID |
| `client` | `MemoraNexus` | `None` | 已配置的 MemoraNexus 客户端 |
| `memoranexus_api_url` | `str` | `None` | API 地址，未提供客户端时使用 |
| `api_key` | `str` | `None` | API 密钥，未提供客户端时使用 |
| `budget` | `str` | `None` → `"mid"` | 召回和反思预算：`low`、`mid`、`high` |
| `max_tokens` | `int` | `None` → `4096` | 召回结果最大 token 数 |
| `tags` | `list[str]` | `None` | 写入记忆时附加的标签 |
| `recall_tags` | `list[str]` | `None` | 用于过滤召回结果的标签 |
| `recall_tags_match` | `str` | `None` → `"any"` | 标签匹配：`any`、`all`、`any_strict`、`all_strict` |
| `retain_metadata` | `dict[str, str]` | `None` | 写入操作的默认元数据 |
| `retain_document_id` | `str` | `None` | 写入的文档 ID；未设置时由会话 ID 和随机后缀生成 |
| `retain_context` | `str` | `"llamaindex"` | 写入操作的来源标签 |
| `recall_types` | `list[str]` | `None` | 事实类型：`world`、`experience`、`observation` |
| `recall_include_entities` | `bool` | `False` | 召回结果是否包含实体信息 |
| `reflect_context` | `str` | `None` | 反思使用的附加上下文 |
| `reflect_max_tokens` | `int` | `None` | 反思的最大 token 数，默认使用 `max_tokens` |
| `reflect_response_schema` | `dict` | `None` | 约束反思输出的 JSON Schema |
| `reflect_tags` | `list[str]` | `None` | 反思使用的标签，默认使用 `recall_tags` |
| `reflect_tags_match` | `str` | `None` | 反思标签匹配方式，默认使用 `recall_tags_match` |
| `mission` | `str` | `None` | 设置后，首次使用时尝试创建或更新该库的任务说明 |

---

## 生产使用 {#production-patterns}

### 记忆库任务说明 {#bank-mission}

可以通过任务说明为记忆引擎提供事实提取的背景：

```python
# Tools
spec = MemoraNexusToolSpec(
    client=client,
    bank_id="user-123",
    mission="Track user coding preferences, project context, and technical decisions",
)

# Memory
memory = MemoraNexusMemory.from_client(
    client=client,
    bank_id="user-123",
    mission="Track user coding preferences, project context, and technical decisions",
)
```

设置 `mission` 后，集成首次使用时会尝试创建或更新该记忆库，因此已有同名库的配置也可能被更新。初始化错误会被记录，并且本次尝试会被标记为已完成；请检查日志并验证库配置。试用示例时请使用唯一测试库。

### 使用标签筛选记忆 {#memory-scoping-with-tags}

```python
spec = MemoraNexusToolSpec(
    client=client,
    bank_id="user-123",
    tags=["source:chat", "session:abc"],        # applied to all retains
    recall_tags=["source:chat"],                 # filter recalls to chat memories
    recall_tags_match="any",
)
```

### 错误处理 {#error-handling}

工具方法记录错误并返回失败文本。记忆适配器会记录写入或召回失败；召回失败时不注入记忆上下文，但本地对话缓冲区仍可继续使用。请检查日志和结果，不要仅凭对话继续就认定记忆已保存或找到。

### 组合工具与记忆 {#combining-tools--memory}

可以同时使用两种方式：

```python
from memoranexus_llamaindex import create_memoranexus_tools, MemoraNexusMemory

# Automatic memory for context enrichment
memory = MemoraNexusMemory.from_client(client=client, bank_id="user-123")

# Explicit tools for agent-driven reflect
tools = create_memoranexus_tools(
    client=client,
    bank_id="user-123",
    include_retain=False,   # memory handles retain automatically
    include_recall=False,   # memory handles recall automatically
    include_reflect=True,   # agent can still explicitly reflect
)

agent = ReActAgent(tools=tools, llm=llm)

# Pass memory to run()
response = await agent.run("What should I prioritize?", memory=memory)
```

## 环境要求 {#requirements}

- Python 3.10+
- `llama-index-core >= 0.11.0`
- `memoranexus-sdk >= 0.4.0`
