---
sidebar_position: 9
title: "Agno 智能体持久记忆 | MemoraNexus 集成"
description: "通过 Agno Toolkit 接入 MemoraNexus 写入、召回和反思工具。"
---

> **软件包状态：**[GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 包含 Python wheel 和源码包。本项目尚未配置可信的公开 PyPI 或 npm 仓库。使用包管理器安装示例可能需要自行配置可信软件源，或在本地构建产物并准备其依赖。在受支持的 Linux 系统上，可在源码仓库根目录运行 `./app.sh start` 启动服务。各集成的可用性仍需分别验证。

> **部署说明：**本项目尚未配置托管云服务、注册页面、公开软件包仓库或托管模型端点。涉及云服务注册、价格、托管 API 密钥或插件目录发布的内容属于尚未验证的历史流程。请使用自行管理的服务和凭证。

> **API 令牌示例：**只有在部署要求认证时，才需要将 `YOUR_API_TOKEN` 替换为运维人员提供的令牌。默认本地服务没有账号认证。

# Agno {#agno}

通过 Agno 原生的 Toolkit 方式，为 [Agno](https://github.com/agno-agi/agno) 智能体接入 MemoraNexus 持久记忆工具，包括写入、召回和反思。

[查看更新日志 →](/changelog/integrations/agno)

## 功能 {#features}

- **原生 Toolkit：**继承 Agno 的 `Toolkit` 基类，使用方式与 `Mem0Tools` 类似。
- **记忆指令：**在构建时预先召回一次记忆快照，放入 `Agent(instructions=[...])`。
- **三种记忆工具：**按需组合写入、召回和反思。
- **灵活选择记忆库：**支持静态库 ID、`RunContext.user_id` 或自定义解析函数。
- **统一配置：**可设置全局配置，也可直接传入客户端。

## 安装 {#installation}

以下是包管理器安装示例；本项目未配置可信的公开 PyPI 仓库，运行前需要准备可用的软件源或本地构建产物及依赖。

```bash
pip install memoranexus-agno
```

## 快速入门 {#quick-start}

固定的 `user-123` 只是示例。试用时请在隔离服务中使用唯一测试库，并另外验证认证和授权。调用可能产生模型费用。

:::note 部署前提
本项目没有配置托管服务或注册页面。请使用自行运行的服务及其实际配置的凭证。
:::

```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from memoranexus_agno import MemoraNexusTools

agent = Agent(
    model=OpenAIChat(id="gpt-4o-mini"),
    tools=[MemoraNexusTools(
        bank_id="user-123",
        memoranexus_api_url="http://localhost:8888",
        api_key="YOUR_API_TOKEN",  # pass a token when your server requires authentication
    )],
)

agent.print_response("Remember that I prefer dark mode")
agent.print_response("What are my preferences?")
```

### 自托管（本地开发） {#self-hosting-local-development}

在源码目录使用 `./app.sh start` 启动本地服务后，配置当前进程可访问的 API 地址，例如 `http://localhost:8888`。具体步骤参见[安装指南](/developer/installation)。

智能体可以调用三个工具：

- **`retain_memory`：**把信息写入长期记忆。
- **`recall_memory`：**在长期记忆中搜索相关事实。
- **`reflect_on_memory`：**结合记忆生成推理回答。

## 使用记忆指令 {#with-memory-instructions}

`memory_instructions()` 在调用时同步召回，并返回一个字符串。以下示例将该时刻的记忆快照放入智能体指令；之后的对话轮次不会自动刷新它。需要最新上下文时，应重新调用并检查结果：

```python
from memoranexus_agno import MemoraNexusTools, memory_instructions

agent = Agent(
    model=OpenAIChat(id="gpt-4o-mini"),
    tools=[MemoraNexusTools(
        bank_id="user-123",
        memoranexus_api_url="http://localhost:8888",
    )],
    instructions=[memory_instructions(
        bank_id="user-123",
        memoranexus_api_url="http://localhost:8888",
    )],
)
```

## 选择工具 {#selecting-tools}

只启用所需工具：

```python
tools = [MemoraNexusTools(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
    enable_retain=True,
    enable_recall=True,
    enable_reflect=False,  # Omit reflect
)]
```

## 记忆库解析 {#bank-resolution}

库 ID 按以下顺序确定：

1. **`bank_resolver`：**自定义函数 `(RunContext) -> str`。
2. **`bank_id`：**构造时指定的静态库 ID。
3. **`run_context.user_id`：**使用应用提供的用户 ID。

```python
# Per-user banks from RunContext
agent = Agent(
    model=OpenAIChat(id="gpt-4o-mini"),
    tools=[MemoraNexusTools(memoranexus_api_url="http://localhost:8888")],
    user_id="user-123",  # Used as bank_id
)

# Custom resolver
def resolve_bank(ctx):
    return f"team-{ctx.user_id}"

agent = Agent(
    model=OpenAIChat(id="gpt-4o-mini"),
    tools=[MemoraNexusTools(
        bank_resolver=resolve_bank,
        memoranexus_api_url="http://localhost:8888",
    )],
)
```

库 ID 只是数据选择器，不负责身份认证或访问授权。构造运行上下文之前，请在服务端验证用户身份及其对目标库的访问权限。工具首次使用时会尝试创建或更新所选库；初始化异常会被静默忽略，且该次尝试会被标记为已处理，因此应直接检查库状态和后续工具结果。

## 全局配置 {#global-configuration}

可以统一配置连接信息，而不必为每个 Toolkit 重复传参。未显式传入 `api_key` 时，`configure()` 会读取 `MEMORANEXUS_API_KEY`，其默认 API 地址为 `http://localhost:8888`。如果没有先调用 `configure()`，构造 Toolkit 时必须显式提供客户端或 API 地址；仅传 `memoranexus_api_url` 不会自动读取密钥环境变量，此时还需传入 `api_key` 或先调用 `configure()`。

Toolkit 构造函数的 `budget`、`max_tokens` 和 `recall_tags_match` 自带默认值，这些值会优先于相应的全局设置；需要其他值时请在构造函数中显式指定：

```python
from memoranexus_agno import configure, MemoraNexusTools

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key="your-api-key",       # Or set MEMORANEXUS_API_KEY env var
    budget="mid",                  # Recall budget: low/mid/high
    max_tokens=4096,               # Max tokens for recall results
    tags=["env:prod"],             # Tags for stored memories
    recall_tags=["scope:global"],  # Tags to filter recall
    recall_tags_match="any",       # Tag match mode: any/all/any_strict/all_strict
)

# Now create toolkit without passing connection details
tools = [MemoraNexusTools(bank_id="user-123")]
```

## 配置参考 {#configuration-reference}

### `MemoraNexusTools()` {#memoranexustools}

| 参数 | 默认值 | 说明 |
|---|---|---|
| `bank_id` | `None` | 静态 MemoraNexus 记忆库 ID |
| `bank_resolver` | `None` | 从 `(RunContext) -> str` 动态解析库 ID 的函数 |
| `client` | `None` | 已配置的 MemoraNexus 客户端 |
| `memoranexus_api_url` | `None` | API 地址，未提供客户端时使用 |
| `api_key` | `None` | API 密钥，未提供客户端时使用 |
| `budget` | `"mid"` | 召回和反思预算级别（low/mid/high） |
| `max_tokens` | `4096` | 召回结果的最大 token 数 |
| `tags` | `None` | 写入记忆时附加的标签 |
| `recall_tags` | `None` | 搜索时使用的标签过滤条件 |
| `recall_tags_match` | `"any"` | 标签匹配方式 |
| `enable_retain` | `True` | 是否包含写入工具 |
| `enable_recall` | `True` | 是否包含召回工具 |
| `enable_reflect` | `True` | 是否包含反思工具 |

### `memory_instructions()` {#memory_instructions}

| 参数 | 默认值 | 说明 |
|---|---|---|
| `bank_id` | 必填 | MemoraNexus 记忆库 ID |
| `client` | `None` | 已配置的 MemoraNexus 客户端 |
| `memoranexus_api_url` | `None` | API 地址，未提供客户端时使用 |
| `api_key` | `None` | API 密钥，未提供客户端时使用 |
| `query` | `"relevant context about the user"` | 用于记忆注入的召回查询 |
| `budget` | `"low"` | 召回预算级别 |
| `max_results` | `5` | 最多注入多少条记忆 |
| `max_tokens` | `4096` | 召回结果的最大 token 数 |
| `prefix` | `"Relevant memories:\n"` | 添加在记忆列表前的文本 |
| `tags` | `None` | 用于过滤召回结果的标签 |
| `tags_match` | `"any"` | 标签匹配方式 |

### `configure()` {#configure}

| 参数 | 默认值 | 说明 |
|---|---|---|
| `memoranexus_api_url` | `http://localhost:8888`（本地示例） | MemoraNexus API 地址 |
| `api_key` | `MEMORANEXUS_API_KEY` 环境变量 | 认证使用的 API 密钥 |
| `budget` | `"mid"` | 默认召回预算级别 |
| `max_tokens` | `4096` | 默认召回最大 token 数 |
| `tags` | `None` | 写入时使用的默认标签 |
| `recall_tags` | `None` | 召回时默认使用的标签过滤条件 |
| `recall_tags_match` | `"any"` | 默认标签匹配方式 |
| `verbose` | `False` | 是否启用详细日志 |

## 环境要求 {#requirements}

- Python >= 3.10
- agno
- memoranexus-sdk >= 0.4.0
- 运行中的 MemoraNexus API 服务
