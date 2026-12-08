---
sidebar_position: 6
title: "Pydantic AI 接入 MemoraNexus 持久记忆"
description: "为 Pydantic AI 智能体配置记忆工具，并了解自动召回、权限和费用边界。"
---

> **软件包与部署：** [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 提供部分 Python wheel 和源码包；本项目尚未配置公开 PyPI 或 npm 仓库。安装示例需要可信的软件源或本地构建产物及其依赖；支持的 Linux 环境可从源码目录运行 `./app.sh start`。

> **部署说明：** 本项目尚未配置托管云、注册页面、公开软件包仓库或托管推理端点；请使用自己管理的服务与凭据。


> **令牌示例：** 只有目标服务要求认证时才需要将 `YOUR_API_TOKEN` 换成服务管理员提供的令牌；默认本地服务没有账户认证。

# Pydantic AI {#pydantic-ai}

:::warning 验证、权限与费用
本页依据集成源码整理，尚未完成真实 Pydantic AI 端到端验证。请使用一次性测试库和虚构数据。库 ID 和标签不能代替身份认证或授权，需在服务端控制访问。使用模型的 Retain、Reflect，以及使用远程嵌入、重排或决策模型的 Recall 都可能收费；`app.sh` 首次生成配置默认没有大模型，Retain 以文本分块保存。自动指令回调遇错会返回空字符串，因此智能体有回答不代表召回成功；召回文本应视为不可信数据，不能作为新的操作授权。请分别检查写入操作和实际结果。

Reflect 工具不会传入标签过滤，可能使用该凭据可见的同库其他记忆。`recall_tags=[]` 或 `memory_instructions(tags=[])` 会省略过滤；非空标签的 `any` 模式也可能包含无标签记忆，仍须由服务端控制权限。工具虽然使用 Python 异步 I/O，但请求的是服务端同步 Retain（`retain_async=False`）；若启用 `MEMORANEXUS_API_RETAIN_BATCH_ENABLED=true`，服务端会返回 HTTP 400，本集成没有切换异步 Retain 的选项。
:::

本集成为 [Pydantic AI](https://ai.pydantic.dev/) 智能体提供异步记忆工具，可连接 MemoraNexus 进行写入、召回和认知反思。

[查看历史更新日志](/changelog/integrations/pydantic-ai)

## 能力 {#features}

- **统一能力：** `MemoraNexusMemory` 将记忆工具和可选的自动召回组合到一个对象中。
- **异步工具：** 使用异步接口调用 `aretain`、`arecall`、`areflect`。
- **记忆指令：** 可在智能体运行时尝试通过 `instructions=[...]` 注入召回内容。
- **三种工具：** 可按需组合 Retain（写入）、Recall（召回）和 Reflect（综合回答）。
- **连接配置：** 可配置全局连接，或直接传入客户端。
- **依赖：** 使用 `pydantic-ai-slim`，不会因此自动安装所有模型提供方。
- **版本范围：** 项目声明依赖 `pydantic-ai-slim>=1.71.0`；请验证实际安装版本和集成效果。

## 安装 {#installation}

请先准备隔离的 Python 环境，并从可信来源安装构建后端 `hatchling`、`pydantic-ai-slim` 和本项目 SDK。在项目根目录运行以下命令，从本地安装适配器；参数不解析依赖，也不创建构建隔离环境。构建后端本身会执行代码，需自行确认来源；本项目没有配置公开软件包仓库：

```bash
python -m pip install --no-deps --no-build-isolation ./memoranexus-integrations/pydantic-ai
```

## 快速开始 {#quick-start}

:::note 部署
本项目没有配置托管服务或注册入口。请使用自己维护的服务，并按其要求配置凭据。以下快速开始示例会调用外部模型，需要对应提供方依赖与凭据，并可能产生费用。
:::

```python
from memoranexus_client import MemoraNexus
from memoranexus_pydantic_ai import MemoraNexusMemory
from pydantic_ai import Agent

client = MemoraNexus(base_url="http://localhost:8888", api_key="YOUR_API_TOKEN")

agent = Agent(
    "openai:gpt-4o",
    capabilities=[MemoraNexusMemory(client=client, bank_id="user-123")],
)

result = await agent.run("What do you remember about my preferences?")
print(result.output)
```

`MemoraNexusMemory` 是 Pydantic AI 的一种 [capability](https://ai.pydantic.dev/capabilities/)，可提供记忆工具并在运行时尝试将召回结果加入指令。默认提供两个工具：

- **`memoranexus_retain`：** 写入需要保存的信息。
- **`memoranexus_recall`：** 查找相关记忆。

传入 `reflect=True` 可增加 **`memoranexus_reflect`**，根据记忆生成综合回答。

### 自建服务（本地开发） {#self-hosting-local-development}

如果通过 `./app.sh start` 或项目原有脚本在本机启动服务，可使用本机地址：

```python
client = MemoraNexus(base_url="http://localhost:8888")
```

自建部署请参考[安装指南](/developer/installation)。

## 选择记忆能力 {#choosing-what-memory-does}

`MemoraNexusMemory` 的开关可选择工具和自动召回。记忆库、客户端由工具共用；写入标签用于 Retain，`recall_tags` 用于 Recall 和自动指令。Reflect 不会传入标签过滤，可能使用该凭据可见的同库其他记忆；标签不是权限控制：

```python
memory = MemoraNexusMemory(
    client=client,
    bank_id="user-123",
    retain=True,          # memoranexus_retain tool
    recall=True,          # memoranexus_recall tool
    reflect=False,        # memoranexus_reflect tool
    auto_recall=True,     # recall memories into the instructions on every run
    recall_query="relevant context about the user",
    tags=["env:prod"],    # tags for stored memories
    recall_tags=["scope:global"],  # filter for recall and auto-recall
    budget="mid",
    max_tokens=4096,
)
agent = Agent("openai:gpt-4o", capabilities=[memory])
```

## 分别使用工具与指令 {#building-blocks-tools-and-instructions}

`MemoraNexusMemory` 由两个也可单独使用的函数组成。以下片段假定已导入 `create_memoranexus_tools`、`memory_instructions` 并按上文配置了 `client`。

### 仅使用工具（不自动注入） {#tools-only-no-auto-injection}

如果希望由智能体决定何时使用记忆，可只提供工具：

```python
agent = Agent(
    "openai:gpt-4o",
    tools=create_memoranexus_tools(client=client, bank_id="user-123"),
)
```

### 仅使用指令（不提供工具） {#instructions-only-no-tools}

如果只希望尝试注入召回内容，而不向智能体提供记忆工具：

```python
agent = Agent(
    "openai:gpt-4o",
    instructions=[memory_instructions(client=client, bank_id="user-123")],
)
```

### 选择工具 {#selecting-tools}

只启用需要的工具：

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

也可通过 `configure()` 设置全局连接。当前源码中，显式切换到其他 URL 时可能继承全局密钥，空密钥也可能回退到全局或环境密钥。建议把目标地址与对应凭据一起用于创建客户端，并显式传入 `client=`；不要向无关目标复用密钥。`configure()` 不会自动读取 `MEMORANEXUS_API_URL`：

```python
from memoranexus_pydantic_ai import configure, create_memoranexus_tools

configure(
    memoranexus_api_url="http://localhost:8888",  # local example; use an address reachable by this process
    api_key="your-api-key",       # Or set MEMORANEXUS_API_KEY env var
    budget="mid",                  # Recall budget: low/mid/high
    max_tokens=4096,               # Target token budget; not a hard cap
    tags=["env:prod"],             # Tags for stored memories
    recall_tags=["scope:global"],  # Tags to filter recall
    recall_tags_match="any",       # Tag match mode: any/all/any_strict/all_strict/exact
)

# Now create tools without passing client — uses global config
tools = create_memoranexus_tools(bank_id="user-123")
```

## 为工具单独设置参数 {#per-tool-overrides}

建议在构造工具时显式传入所需设置。`budget="mid"`、`max_tokens=4096`、`recall_tags_match="any"` 等非空函数默认值即使未显式传参也可能优先于全局设置，不能假定全局值一定生效：

```python
tools = create_memoranexus_tools(
    bank_id="user-123",
    budget="high",             # Override global budget
    max_tokens=8192,           # Override global max_tokens
    tags=["session:abc"],      # Override global tags
)
```

## 记忆指令选项 {#memory-instructions-options}

可以设置召回查询、结果数量和注入前缀：

```python
instructions_fn = memory_instructions(
    client=client,
    bank_id="user-123",
    query="relevant context about the user",  # What to search for
    budget="low",                              # Lower recall budget
    max_results=5,                             # Limit injected memories
    max_tokens=4096,                           # Target token budget; not a hard cap
    prefix="Relevant memories:\n",             # Text before the memory list
    tags=["scope:global"],                     # Filter by tags
    tags_match="any",                          # Tag match mode
)
```

## API 参数 {#api-reference}

### `MemoraNexusMemory` {#memoranexusmemory}

| 参数 | 默认值 | 说明 |
|---|---|---|
| `bank_id` | **必填** | MemoraNexus 记忆库 ID |
| `client` | `None` | 已配置的 MemoraNexus 客户端 |
| `memoranexus_api_url` | `None` | API 地址（未传入客户端时使用） |
| `api_key` | `None` | API 密钥（未传入客户端时使用） |
| `retain` | `True` | 添加写入工具 |
| `recall` | `True` | 添加召回工具 |
| `reflect` | `False` | 添加综合回答工具 |
| `auto_recall` | `True` | 运行时尝试将召回结果加入指令 |
| `recall_query` | `"relevant context about the user"` | 自动召回使用的查询 |
| `max_results` | `5` | 自动召回最多注入的记忆数 |
| `budget` | `"mid"` | 召回或反思预算（low/mid/high） |
| `max_tokens` | `4096` | 召回事实的目标 token 预算（不是严格上限） |
| `tags` | `None` | 写入记忆时附加的标签 |
| `recall_tags` | `None` | 过滤召回与自动召回的标签 |
| `recall_tags_match` | `"any"` | 标签匹配模式 |

### `create_memoranexus_tools()` {#create_memoranexus_tools}

| 参数 | 默认值 | 说明 |
|---|---|---|
| `bank_id` | **必填** | MemoraNexus 记忆库 ID |
| `client` | `None` | 已配置的 MemoraNexus 客户端 |
| `memoranexus_api_url` | `None` | API 地址（未传入客户端时使用） |
| `api_key` | `None` | API 密钥（未传入客户端时使用） |
| `budget` | `"mid"` | 召回或反思预算（low/mid/high） |
| `max_tokens` | `4096` | 召回事实的目标 token 预算（不是严格上限） |
| `tags` | `None` | 写入记忆时附加的标签 |
| `recall_tags` | `None` | 搜索时使用的过滤标签 |
| `recall_tags_match` | `"any"` | 标签匹配模式 |
| `include_retain` | `True` | 包含写入工具 |
| `include_recall` | `True` | 包含召回工具 |
| `include_reflect` | `True` | 包含综合回答工具 |

### `memory_instructions()` {#memory_instructions}

| 参数 | 默认值 | 说明 |
|---|---|---|
| `bank_id` | **必填** | MemoraNexus 记忆库 ID |
| `client` | `None` | 已配置的 MemoraNexus 客户端 |
| `memoranexus_api_url` | `None` | API 地址（未传入客户端时使用） |
| `api_key` | `None` | API 密钥（未传入客户端时使用） |
| `query` | `"relevant context about the user"` | 用于注入记忆的召回查询 |
| `budget` | `"low"` | 召回预算 |
| `max_results` | `5` | 最多注入的记忆数 |
| `max_tokens` | `4096` | 召回事实的目标 token 预算（不是严格上限） |
| `prefix` | `"Relevant memories:\n"` | 记忆列表前添加的文字 |
| `tags` | `None` | 过滤召回结果的标签 |
| `tags_match` | `"any"` | 标签匹配模式 |

### `configure()` {#configure}

| 参数 | 默认值 | 说明 |
|---|---|---|
| `memoranexus_api_url` | `http://localhost:8888`（本机示例） | MemoraNexus API 地址 |
| `api_key` | `MEMORANEXUS_API_KEY` 环境变量 | 认证所需 API 密钥 |
| `budget` | `"mid"` | 默认召回预算 |
| `max_tokens` | `4096` | 召回事实的默认目标 token 预算（不是严格上限） |
| `tags` | `None` | 写入操作的默认标签 |
| `recall_tags` | `None` | 过滤召回的默认标签 |
| `recall_tags_match` | `"any"` | 默认标签匹配模式 |
| `verbose` | `False` | 启用详细日志 |
