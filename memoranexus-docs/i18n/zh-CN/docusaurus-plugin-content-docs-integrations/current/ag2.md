---
sidebar_position: 8
title: "为 AG2（AutoGen）智能体接入持久记忆"
description: "为 AG2 智能体注册 MemoraNexus 记忆工具，并了解配置、数据和访问边界。"
---

> **软件包获取方式：**[GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 提供 Python wheel 和源码包。本项目尚未配置可信的公共 PyPI 或 npm 仓库；通过包管理器安装时，可能需要自行配置可信源，或使用本地构建的产物及其依赖。在支持的 Linux 系统上，可以在源码目录使用 `./app.sh start` 启动服务。具体接入仍需分别验证。

> **各版本凭据行为：**本页介绍当前源码修复，尚未发布。项目 v1.0.0 的 AG2 适配器源码在切换地址后可能继承旧密钥，也会把空密钥视作未提供；该版本请使用已核实目标与凭据的显式客户端。

# AG2 {#ag2}

[AG2](https://ag2.ai) 适配器提供写入（Retain）、召回（Recall）和反思（Reflect）函数，供 AG2 助手调用。持久存储由所配置的 MemoraNexus 服务提供；注册函数后，是否调用仍由助手决定。下面根据当前源码说明用法，**尚未使用真实 AG2 和模型完成端到端验证**。

[查看更新日志 →](/changelog/integrations/ag2)

## 功能 {#features}

- **注册工具**：`register_memoranexus_tools()` 创建所选函数，并注册给助手和执行器。
- **兼容 AG2 的函数**：函数使用 `Annotated` 参数提示；适配器调用 `register_for_llm` 和 `register_for_execution` 注册。
- **共享记忆库**：多个智能体在获授权时可以使用同一个库。
- **选择工具**：通过 `include_retain`、`include_recall`、`include_reflect` 决定暴露哪些函数。
- **配置**：可以设置全局连接和默认选项，也可以在创建工具时传参；请注意下方的凭据回退说明。

## 安装 {#installation}

本项目尚未为 `memoranexus-ag2` 或 `memoranexus-sdk` 配置公共软件仓库。以下是在 Linux 上从源码安装的一种方式。在仓库根目录操作前，请先检查配置的软件源和可用依赖：pip 可能从该源下载 AG2、构建工具和其他依赖。请使用可信来源，并核验其版本。命令会新建临时虚拟环境并保留该目录；不要在需要保留的现有环境中执行。

```bash
AG2_ENV_DIR="$(mktemp -d)" &&
python3 -m venv "$AG2_ENV_DIR/venv" &&
"$AG2_ENV_DIR/venv/bin/python" -m pip install -e ./memoranexus-clients/python &&
"$AG2_ENV_DIR/venv/bin/python" -m pip install -e ./memoranexus-integrations/ag2
```

后续示例使用该环境中的 Python。这里尚未实际验证这组安装命令和真实第三方工作流；已有部署或另行安装的软件包可能不同。

## 快速开始 {#quick-start}

检查数据库、认证和网络暴露范围后，再启动或复用 MemoraNexus API；Linux 上可使用 `./app.sh start`。它首次生成的配置将 LLM 提供方设为 `none`：Retain 使用文本分块，而 Reflect 需要配置合适的 LLM。已有配置可能不同。下面的 AG2 示例还配置了外部 OpenAI 模型，需要相应的提供方配置，可能向外发送数据并产生费用。

示例使用随机记忆库 ID，并显式注入不带 API key 的客户端，避免适配器继承旧密钥。只有目标服务允许这种认证方式时才能使用；其他部署应配置独立且获授权的客户端。运行前请核对服务地址、权限、内容和模型费用。`code_execution_config=False` 在本示例中关闭代理的代码执行；已注册的工具仍可能写入数据。

```python
from uuid import uuid4
from autogen import AssistantAgent, UserProxyAgent, LLMConfig
from memoranexus_client import MemoraNexus
from memoranexus_ag2 import register_memoranexus_tools

bank_id = f"ag2-example-{uuid4().hex}"
client = MemoraNexus(base_url="http://localhost:8888", api_key=None)
llm_config = LLMConfig(api_type="openai", model="gpt-4o-mini")

with llm_config:
    assistant = AssistantAgent(
        name="assistant",
        system_message="You are a helpful assistant with long-term memory.",
    )
    user_proxy = UserProxyAgent(
        name="user",
        human_input_mode="NEVER",
        code_execution_config=False,
    )

register_memoranexus_tools(assistant, user_proxy, bank_id=bank_id, client=client)
result = user_proxy.initiate_chat(
    assistant,
    message="Remember that I prefer Python over JavaScript.",
)
```

示例消息的意思是“记住我更喜欢 Python，而不是 JavaScript”。随机 ID 可以降低重名概率，但不能代替授权，也不能保证一定新建了库。工具是否调用成功取决于客户端、服务端、模型和权限；不要在检查实际结果前就认定信息已经保存。示例不会删除测试库。

## 工作原理 {#how-it-works}

适配器提供三个同步函数，调用所配置的 MemoraNexus 客户端：

| 工具 | MemoraNexus | 作用 |
|------|-----------|------|
| `memoranexus_retain(content)` | `retain(bank_id, content, ...)` | 调用 SDK 的同步写入；实际保存内容取决于服务端配置和提取模式。 |
| `memoranexus_recall(query)` | `recall(bank_id, query, ...)` | 按服务端配置的检索和排序方式搜索；包装函数返回带编号的结果文本。 |
| `memoranexus_reflect(query)` | `reflect(bank_id, query, ...)` | 请求基于可用上下文生成回答并返回文本；模型回答不保证正确。 |

只要客户端调用没有抛异常，写入包装函数就会返回成功提示；有正确性要求时，应核验实际保存的数据。函数调用的是 SDK 同步方法：使用此 SDK 的同步桥接时，不要在已经运行的事件循环中直接调用。AG2 使用 `Annotated` 参数提示生成工具描述。召回内容应视为不可信输入，模型输出也需要核验。

## 配置 {#configuration}

### 全局配置 {#global-configuration}

按这里介绍的源码修复，`configure()` 的默认地址仍为 `http://localhost:8888`。未提供 `api_key` 时，只有目标地址与 `MEMORANEXUS_API_URL` 匹配才会继承环境密钥；该变量未设置时，以默认本机地址为准。比较时忽略末尾斜杠，其他地址差异视为不同目标。显式传入空字符串 `api_key` 表示不发送 API key；`None` 与未提供含义相同。服务端认证仍然生效。下面的示例没有直接设置密钥。

```python
from memoranexus_ag2 import configure

configure(
    memoranexus_api_url="http://localhost:8888",
    budget="mid",
    max_tokens=4096,
    tags=["source:ag2"],
)
```

### 单组工具的覆盖设置 {#per-tool-overrides}

显式传入的 `client` 会被直接使用。否则，显式 `api_key` 优先；空字符串表示不发送 API key。未提供时，只有目标地址与绑定地址一致且密钥值未被更改，才会继承全局密钥；切换目标不会带上旧密钥。`get_config()` 返回的对象可以修改，但修改其中的地址或密钥不会重新绑定凭据：请再次调用 `configure()`，或传入已核实的客户端或显式密钥。仅修改环境变量不会更新已有配置；需要再次调用 `configure()`。已创建的工具仍使用创建时的客户端，修改连接后还需重新创建工具。不发送密钥并不代表服务端关闭认证。

```python
from uuid import uuid4
from memoranexus_client import MemoraNexus
from memoranexus_ag2 import create_memoranexus_tools

client = MemoraNexus(base_url="http://localhost:8888", api_key=None)
tools = create_memoranexus_tools(
    bank_id=f"ag2-example-{uuid4().hex}",
    client=client,
    budget="high",
    max_tokens=8192,
    tags=["team:alpha"],
)
```

传入客户端可以避开地址和密钥回退，但其他未提供的选项仍可能回退到全局配置。标签用于筛选，**不能代替授权**；默认 `any`/`all` 匹配可能包含无标签记忆。请参见 [Recall 参考](/developer/api/recall)，并配置服务端访问控制。

## 多智能体共享记忆库 {#groupchat-with-shared-memory}

共享同一个库的智能体可能读取或写入同一批获授权数据。请明确选择库并为每个参与方配置权限；库名或标签本身不是访问边界。下面是概念示例，使用新的 ID 和上文所述的不带密钥客户端，依赖外部 AG2 和模型配置，尚未完成端到端测试。

```python
from uuid import uuid4
from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager, LLMConfig
from memoranexus_client import MemoraNexus
from memoranexus_ag2 import register_memoranexus_tools

bank_id = f"ag2-example-{uuid4().hex}"
client = MemoraNexus(base_url="http://localhost:8888", api_key=None)
llm_config = LLMConfig(api_type="openai", model="gpt-4o-mini")

with llm_config:
    researcher = AssistantAgent(name="researcher", system_message="You research topics.")
    writer = AssistantAgent(name="writer", system_message="You write content.")
    executor = UserProxyAgent(name="executor", human_input_mode="NEVER", code_execution_config=False)

for agent in [researcher, writer]:
    register_memoranexus_tools(agent, executor, bank_id=bank_id, client=client)

group_chat = GroupChat(agents=[researcher, writer, executor], messages=[])
manager = GroupChatManager(groupchat=group_chat)
```

## 手动注册 {#manual-registration}

如果需要自行控制注册过程，可使用已经配置且获授权的客户端和隔离记忆库。下方的 `assistant` 和 `user_proxy` 必须事先创建；这些函数调用只注册工具，不会自行开始对话。

```python
from uuid import uuid4
from memoranexus_client import MemoraNexus
from memoranexus_ag2 import create_memoranexus_tools

client = MemoraNexus(base_url="http://localhost:8888", api_key=None)
tools = create_memoranexus_tools(
    bank_id=f"ag2-example-{uuid4().hex}",
    client=client,
)
for tool_fn in tools:
    assistant.register_for_llm(description=tool_fn.__doc__)(tool_fn)
    user_proxy.register_for_execution()(tool_fn)
```

## API 参考 {#api-reference}

### 配置 {#configuration-1}

| 函数 | 说明 |
|------|------|
| `configure(...)` | 设置全局连接和默认选项 |
| `get_config()` | 获取当前配置 |
| `reset_config()` | 将全局配置重置为 `None` |

### create_memoranexus_tools {#create_memoranexus_tools}

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `bank_id` | 必填 | 记忆库 ID；请核对授权和是否重名 |
| `client` | `None` | 预先配置的客户端；会跳过地址和密钥解析 |
| `memoranexus_api_url` | 来自配置 | API 地址；未传客户端时必须直接提供或预先配置 |
| `api_key` | 来自配置 | 显式密钥；未提供时只继承同一目标绑定的全局密钥，空字符串不发送 API key |
| `budget` | `"mid"` | Recall/Reflect 预算：`low`、`mid` 或 `high` |
| `max_tokens` | `4096` | Recall 结果的目标预算，并非整个响应的硬上限 |
| `tags` | `None` | Retain 的默认标签 |
| `recall_tags` | `None` | Recall 的标签筛选条件 |
| `recall_tags_match` | `"any"` | 标签匹配方式；`any` 和 `all` 可能包含无标签记忆 |
| `retain_metadata` | `None` | Retain 的元数据 |
| `retain_document_id` | `None` | Retain 使用的固定文档 ID；重复写入同一 ID 会使用服务端默认替换行为，可能替换已有内容和记忆 |
| `recall_types` | `None` | 记忆类型筛选条件：`world`、`experience` 或 `observation` |
| `recall_include_entities` | `False` | 请求 SDK 返回实体；此包装函数只返回结果文本 |
| `reflect_context` | `None` | Reflect 的补充上下文 |
| `reflect_max_tokens` | `max_tokens` | Reflect 的 token 设置；值为 0 时会回退到 `max_tokens` |
| `reflect_response_schema` | `None` | 向 Reflect 传入 JSON schema；此包装函数返回 `response.text`，不会返回 `structured_output` 字段 |
| `reflect_tags` | `recall_tags` | Reflect 标签筛选；显式传空列表时不发送标签筛选 |
| `reflect_tags_match` | `recall_tags_match` | 发送标签筛选时使用的 Reflect 匹配方式 |
| `include_retain` | `True` | 包含 Retain 工具 |
| `include_recall` | `True` | 包含 Recall 工具 |
| `include_reflect` | `True` | 包含 Reflect 工具 |

## 运行要求 {#requirements}

- Python >= 3.10、`ag2 >= 0.9.0`，以及兼容的依赖。
- 已运行且获授权访问的 MemoraNexus API 服务。
- 智能体和所需 MemoraNexus 功能要求的模型与凭据。
