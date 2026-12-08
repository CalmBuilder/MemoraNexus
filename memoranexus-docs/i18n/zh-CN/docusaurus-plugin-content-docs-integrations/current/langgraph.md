---
sidebar_position: 7
title: "LangGraph 与 LangChain 持久记忆 | MemoraNexus 集成"
description: "通过 MemoraNexus 工具和图节点，为 LangGraph 与 LangChain 智能体接入长期记忆。"
---

> **软件包状态：**[GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 包含 Python wheel 和源码包。本项目尚未配置可信的公开 PyPI 或 npm 仓库。使用包管理器安装示例可能需要自行配置可信软件源，或在本地构建产物并准备其依赖。在受支持的 Linux 系统上，可在源码仓库根目录运行 `./app.sh start` 启动服务。各集成的可用性仍需分别验证。

# LangGraph / LangChain {#langgraph--langchain}

通过 MemoraNexus 为 [LangGraph](https://langchain-ai.github.io/langgraph/) 和 [LangChain](https://python.langchain.com/) 智能体提供持久长期记忆。工具方式适用于 LangChain 和 LangGraph；图节点方式适用于 LangGraph。

[查看更新日志 →](/changelog/integrations/langgraph)

## 功能 {#features}

- **记忆工具：**将写入、召回和反思封装为 LangChain `@tool` 函数，可与 `bind_tools()` 和 `ToolNode` 配合使用。这一方式同时支持 **LangChain 和 LangGraph**，不要求安装 LangGraph。
- **图节点**（LangGraph）：在模型调用前注入记忆，并在回答后写入消息的预置节点。
- **记忆指令：**异步召回记忆并将其附加到基础指令的辅助函数。
- **动态记忆库：**从每次请求的 `RunnableConfig` 中解析库 ID，支持按用户选择记忆库。
- **原生异步：**直接调用 `aretain`、`arecall` 和 `areflect`，不需要通过线程池包装。

## 安装 {#installation}

下面是包管理器安装示例；本项目未配置可信的公开 PyPI 仓库，运行前需要准备可用的软件源或本地构建产物及依赖。

```bash
pip install memoranexus-langgraph
```

## 快速入门：工具（LangChain 与 LangGraph） {#quick-start-tools-langchain--langgraph}

工具方式创建标准 LangChain `@tool` 函数，可通过 `bind_tools()` 与兼容的 LangChain 模型配合使用。它既可用于 LangGraph 智能体，也可单独用于 LangChain。

下方固定的 `user-123` 只是示例。实际试用时，请在隔离服务中使用唯一测试库。库 ID 仅用于选择记忆库，不能代替调用者身份认证或授权。

**使用 LangGraph：**

```python
from memoranexus_client import MemoraNexus
from memoranexus_langgraph import create_memoranexus_tools
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

client = MemoraNexus(base_url="http://localhost:8888")
tools = create_memoranexus_tools(client=client, bank_id="user-123")

agent = create_react_agent(ChatOpenAI(model="gpt-4o"), tools=tools)

result = await agent.ainvoke(
    {"messages": [{"role": "user", "content": "Remember that I prefer dark mode"}]}
)
```

**单独使用 LangChain：**

```python
from memoranexus_client import MemoraNexus
from memoranexus_langgraph import create_memoranexus_tools
from langchain_openai import ChatOpenAI

client = MemoraNexus(base_url="http://localhost:8888")
tools = create_memoranexus_tools(client=client, bank_id="user-123")

model = ChatOpenAI(model="gpt-4o").bind_tools(tools)
response = await model.ainvoke("Remember that I prefer dark mode")
```

单独使用 LangChain 时，需要自行实现工具调用循环：调用模型、检查 `tool_calls`、执行工具，再把结果返回给模型。LangGraph 可以自动处理这一循环。

智能体可以调用三个工具：

- **`memoranexus_retain`：**把信息写入长期记忆。
- **`memoranexus_recall`：**在长期记忆中搜索相关事实。
- **`memoranexus_reflect`：**结合记忆生成推理回答。

## 快速入门：记忆节点（LangGraph） {#quick-start-memory-nodes-langgraph}

在图中加入召回和写入节点，以自动注入和保存记忆：

```python
from memoranexus_client import MemoraNexus
from memoranexus_langgraph import create_recall_node, create_retain_node
from langgraph.graph import StateGraph, MessagesState, START, END

client = MemoraNexus(base_url="http://localhost:8888")

recall = create_recall_node(client=client, bank_id="user-123")
retain = create_retain_node(client=client, bank_id="user-123")

builder = StateGraph(MessagesState)
builder.add_node("recall", recall)
builder.add_node("agent", agent_node)  # your LLM node
builder.add_node("retain", retain)

builder.add_edge(START, "recall")
builder.add_edge("recall", "agent")
builder.add_edge("agent", "retain")
builder.add_edge("retain", END)

graph = builder.compile()
```

召回节点读取最新一条用户消息，搜索 MemoraNexus，并将匹配记忆作为 `SystemMessage` 注入。写入节点在回答后保存用户消息，也可选择保存 AI 消息。

## 快速入门：BaseStore（LangGraph） {#quick-start-basestore-langgraph}

当前集成没有实现 LangGraph `BaseStore` 适配器，也没有导出 `MemoraNexusStore`。请使用上面的工具或图节点方式。

## 动态记忆库 ID {#dynamic-bank-ids}

未指定静态 `bank_id` 时，工具和节点可以从 `RunnableConfig` 解析库 ID。在构建配置之前，应先验证调用者身份并确认其有权访问目标库：

```python
recall = create_recall_node(client=client, bank_id_from_config="user_id")
retain = create_retain_node(client=client, bank_id_from_config="user_id")

# Bank ID resolved at runtime from config
result = await graph.ainvoke(
    {"messages": [{"role": "user", "content": "hello"}]},
    config={"configurable": {"user_id": "user-456"}},
)
```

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
from memoranexus_langgraph import configure, create_memoranexus_tools

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key="your-api-key",       # Or set MEMORANEXUS_API_KEY env var
    budget="mid",                  # Recall budget: low/mid/high
    max_tokens=4096,               # Max tokens for recall results
    tags=["env:prod"],             # Tags for stored memories
    recall_tags=["scope:global"],  # Tags to filter recall
    recall_tags_match="any",       # Tag match mode: any/all/any_strict/all_strict
)

# Now create tools without passing client — uses global config
tools = create_memoranexus_tools(bank_id="user-123")
```

## 写入节点选项 {#retain-node-options}

```python
retain = create_retain_node(
    client=client,
    bank_id="user-123",
    retain_human=True,    # Store human messages (default: True)
    retain_ai=False,      # Store AI responses (default: False)
    tags=["source:chat"], # Tags applied to stored memories
)
```

## 召回节点选项 {#recall-node-options}

```python
recall = create_recall_node(
    client=client,
    bank_id="user-123",
    budget="low",          # Recall budget: low/mid/high
    max_results=10,        # Max memories injected
    max_tokens=4096,       # Max tokens for recall
    tags=["scope:user"],   # Filter by tags
    tags_match="all",      # Tag match mode
)
```

### 使用 `output_key` 控制提示词 {#using-output_key-for-prompt-control}

默认情况下，召回节点会向 `messages` 添加一条 `SystemMessage`。也可以使用 `output_key` 将记忆文本写入自定义状态字段，再由应用自行决定其在提示词中的位置：

```python
from typing import Optional
from langgraph.graph import MessagesState

class AgentState(MessagesState):
    memory_context: Optional[str] = None

recall = create_recall_node(
    client=client,
    bank_id="user-123",
    output_key="memory_context",
)

# In your agent node, read state["memory_context"] and prepend it
# to the system prompt before calling the model.
```

## 限制和注意事项 {#limitations-and-notes}

### MemoraNexusStore {#memoranexusstore}

当前集成不提供 `MemoraNexusStore`。不要依赖旧文档中的 BaseStore 示例或行为描述。

### 记忆节点 {#memory-nodes}

- **SystemMessage 顺序：**召回节点会加入包含记忆的 `SystemMessage`。由于 `MessagesState` 使用追加消息的 `add_messages`，该消息位于现有消息之后，而非第一个位置。消息使用固定 ID `memoranexus_memory_context`，因此多次调用时会更新而非重复添加。如果模型服务要求系统消息在前，请在智能体节点调用模型之前调整消息顺序或筛选消息。

### 错误处理 {#error-handling}

- **工具：**失败时抛出 `MemoraNexusError`，向智能体呈现为工具错误。
- **节点：**API 调用失败时记录日志并抛出 `MemoraNexusError`；没有库 ID 或适用消息时跳过相应操作。
- **`memory_instructions`：**召回失败时记录日志，原样返回基础指令。

## API 参考 {#api-reference}

### `create_memoranexus_tools()` {#create_memoranexus_tools}

| 参数 | 默认值 | 说明 |
|---|---|---|
| `bank_id` | `None` | 静态库 ID；省略时从 `RunnableConfig` 解析 |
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
| `bank_id_from_config` | `"user_id"` | 未指定 `bank_id` 时，用于解析库 ID 的配置键 |
| `reflect_context` | `None` | 反思操作的附加上下文 |
| `reflect_max_tokens` | `None` | 反思结果的最大 token 数；默认使用 `max_tokens` |
| `reflect_response_schema` | `None` | 约束反思输出格式的 JSON Schema |
| `reflect_tags` | `None` | 过滤反思所用记忆的标签；默认使用 `recall_tags` |
| `reflect_tags_match` | `None` | 反思标签匹配方式；默认使用 `recall_tags_match` |
| `include_retain` | `True` | 是否包含写入工具 |
| `include_recall` | `True` | 是否包含召回工具 |
| `include_reflect` | `True` | 是否包含反思工具 |

### `create_recall_node()` {#create_recall_node}

| 参数 | 默认值 | 说明 |
|---|---|---|
| `bank_id` | `None` | 静态库 ID，也可使用 `bank_id_from_config` |
| `client` | `None` | 已配置的 MemoraNexus 客户端 |
| `memoranexus_api_url` | `None` | API 地址，未提供客户端时使用 |
| `api_key` | `None` | API 密钥，未提供客户端时使用 |
| `budget` | `"mid"` | 召回预算级别 |
| `max_tokens` | `4096` | 召回结果的最大 token 数 |
| `max_results` | `10` | 最多注入多少条记忆 |
| `tags` | `None` | 用于过滤召回结果的标签 |
| `tags_match` | `"any"` | 标签匹配方式 |
| `bank_id_from_config` | `"user_id"` | 运行时解析库 ID 所用的配置键 |
| `output_key` | `None` | 设置后将记忆文本写入此状态字段，不再向 `messages` 添加 SystemMessage |

### `create_retain_node()` {#create_retain_node}

| 参数 | 默认值 | 说明 |
|---|---|---|
| `bank_id` | `None` | 静态库 ID，也可使用 `bank_id_from_config` |
| `client` | `None` | 已配置的 MemoraNexus 客户端 |
| `memoranexus_api_url` | `None` | API 地址，未提供客户端时使用 |
| `api_key` | `None` | API 密钥，未提供客户端时使用 |
| `tags` | `None` | 写入记忆时附加的标签 |
| `bank_id_from_config` | `"user_id"` | 运行时解析库 ID 所用的配置键 |
| `retain_human` | `True` | 是否保存用户消息 |
| `retain_ai` | `False` | 是否保存 AI 消息 |

### `MemoraNexusStore()` {#memoranexusstore-1}

当前集成不提供此类。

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
| `verbose` | `False` | 是否启用详细日志 |

## 环境要求 {#requirements}

- Python >= 3.10
- langchain-core >= 0.3.0
- memoranexus-sdk >= 0.4.0
- langgraph >= 0.3.0（仅图节点需要；安装示例为 `pip install memoranexus-langgraph[langgraph]`）
