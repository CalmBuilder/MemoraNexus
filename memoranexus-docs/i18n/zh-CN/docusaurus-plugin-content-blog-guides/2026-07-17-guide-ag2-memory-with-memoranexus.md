---
title: "指南：使用 MemoraNexus 为 AG2 添加记忆功能"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, ag2, agents, memory]
description: "使用 MemoraNexus 和 memoranexus-ag2 包为 AG2 添加记忆功能，该包会在你的 AG2 智能体上注册 retain、recall 和 reflect 工具，使它们能够在对话之间保持记忆。"
image: /img/guides/guide-ag2-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **包可用性：** 目前尚未发布带有 MemoraNexus 品牌标识的包。本页上的包管理器安装命令仅为历史示例，在配置可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布的说明均描述了一个未经核实的历史工作流程。请使用你自己运营的服务器和凭据。


![指南：使用 MemoraNexus 为 AG2 添加记忆功能](/img/guides/guide-ag2-memory-with-memoranexus.svg)

如果你希望 **AG2 具备 MemoraNexus 的记忆功能**，最简洁的设置方式是使用 `memoranexus-ag2` 包。它通过一次调用即可在你的 AG2 智能体上注册三个由 MemoraNexus 支持的工具 —— retain、recall 和 reflect。这让你的智能体能够在跨对话中拥有长期记忆，而不是在聊天结束的那一刻就忘记一切。

这对于 AG2（社区 AutoGen 分支）来说非常合适，因为 AG2 已经内置了工具调用模式。这些工具是带有 `Annotated` 类型提示的纯 Python 函数，因此 AG2 会使用这些提示来生成 LLM 看到的 schema。智能体会决定何时存储事实、搜索过去的记忆或对已知信息进行推理。

本指南将逐步介绍如何安装该包、注册工具、在 GroupChat 中共享记忆库，以及一个快速验证流程，以便你确认记忆功能确实在使用中。在工作时，请随时查阅 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart)。

<!-- truncate -->

> **快速回答**
>
> 1. `pip install memoranexus-ag2`。
> 2. 使用 `memoranexus_api_url` 将其指向 MemoraNexus（自托管）或使用 API 密钥（Cloud）。
> 3. 调用 `register_memoranexus_tools(assistant, user_proxy, bank_id="my-bank")`。
> 4. 现在智能体拥有了 `memoranexus_retain`、`memoranexus_recall` 和 `memoranexus_reflect`。
> 5. 验证后续对话是否能回忆起早期对话中存储的内容。

## 前置条件

在开始之前，请确保你拥有：

- Python 3.10 或更高版本
- 已安装的 AG2（`ag2 >= 0.9.0`）
- 正在运行的 MemoraNexus 后端、MemoraNexus Cloud（未配置托管服务）或自托管服务器

## 步骤 1：安装包

安装集成包。

```bash
pip install memoranexus-ag2
```

这将为你提供 `register_memoranexus_tools` 和 `create_memoranexus_tools`，从而将 MemoraNexus 的 retain、recall 和 reflect 操作接入 AG2 的工具系统。

## 步骤 2：在智能体上注册工具

通过一次调用在助手和执行智能体上注册 MemoraNexus 工具：

```python
from autogen import AssistantAgent, UserProxyAgent, LLMConfig
from memoranexus_ag2 import register_memoranexus_tools

llm_config = LLMConfig(api_type="openai", model="gpt-4o-mini")

with llm_config:
    assistant = AssistantAgent(
        name="assistant",
        system_message="You are a helpful assistant with long-term memory.",
    )
    user_proxy = UserProxyAgent(
        name="user",
        human_input_mode="NEVER",
    )

# Register MemoraNexus memory tools on both agents
register_memoranexus_tools(
    assistant, user_proxy,
    bank_id="my-bank",
    memoranexus_api_url="http://localhost:8888",
)

result = user_proxy.initiate_chat(
    assistant,
    message="Remember that I prefer Python over JavaScript.",
)
```

现在助手可以使用 `memoranexus_retain`、`memoranexus_recall` 和 `memoranexus_reflect`。

## 步骤 3：配置连接

你可以一次性全局配置连接，而无需在每次调用时传递它：

```python
from memoranexus_ag2 import configure

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key="your-key",       # or set MEMORANEXUS_API_KEY env var
    budget="mid",              # low / mid / high
    max_tokens=4096,
    tags=["source:ag2"],       # default tags for retain
)
```

构造函数参数会覆盖全局配置，因此你可以设置一次默认值，并在需要时为每个工具集调整 `budget`、`max_tokens` 或 `tags`。

## 工具如何使用记忆

该集成提供了三个由 MemoraNexus 的 API 支持的 AG2 兼容工具函数：

- **`memoranexus_retain(content)`** 用于存储内容。MemoraNexus 从原始文本中提取事实、实体和关系。
- **`memoranexus_recall(query)`** 运行语义搜索、BM25、图遍历和重排序，然后返回匹配记忆的编号列表。
- **`memoranexus_reflect(query)`** 利用记忆库的处置特征，综合所有相关记忆以生成合理的回答。

由于这些是带有 `Annotated` 类型提示的纯 Python 函数，AG2 会自动生成 LLM 看到的工具 schema。智能体选择何时调用每个工具。

对于更低级别的行为，请阅读 [MemoraNexus 的 recall API](/developer/api/recall) 和 [MemoraNexus 的 retain API](/developer/api/retain)。

## GroupChat 中的共享记忆

多个智能体可以通过使用相同的 `bank_id` 注册工具来共享单个记忆库：

```python
from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager, LLMConfig
from memoranexus_ag2 import register_memoranexus_tools

llm_config = LLMConfig(api_type="openai", model="gpt-4o-mini")

with llm_config:
    researcher = AssistantAgent(name="researcher", system_message="You research topics.")
    writer = AssistantAgent(name="writer", system_message="You write content.")
    executor = UserProxyAgent(name="executor", human_input_mode="NEVER")

# All agents share the same memory bank
for agent in [researcher, writer]:
    register_memoranexus_tools(agent, executor, bank_id="team-memory")

group_chat = GroupChat(agents=[researcher, writer, executor], messages=[])
manager = GroupChatManager(groupchat=group_chat)
```

每个注册了 `bank_id="team-memory"` 的智能体都会读取并写入同一个共享记忆，因此一个智能体学到的事实对其他智能体也是可用的。

## 验证记忆是否正常工作

一个好的测试序列是：

1. 注册工具并开始聊天
2. 告诉智能体一些需要记住的内容，使其调用 `memoranexus_retain`
3. 结束该对话
4. 使用相同的 `bank_id` 开始一个新的对话
5. 询问智能体你之前告诉过它的内容

例如：

- 第一次对话说“记住我更喜欢 Python 而不是 JavaScript。”
- 第二次对话问“我更喜欢哪种语言？”

如果智能体回忆起了之前的偏好，则说明设置正在正常工作。

## 常见错误

### 在不同运行中使用不同的记忆库

记忆的作用域限定于 `bank_id`。如果你在对话之间更改了记忆库，第二次运行将无法 recall 第一次运行存储的内容。

### 忘记在执行器上也进行注册

`register_memoranexus_tools` 同时接受 LLM 侧的智能体和执行智能体。LLM 侧的智能体提议工具调用，而执行器运行它，因此两者都需要注册工具。

### 未指向正在运行的后端

这些工具调用的是实时的 MemoraNexus API。在运行之前，请确保 `memoranexus_api_url`（或你的 Cloud 凭据）指向一个可访问的服务器。

### 期望 recall 而不主动询问

智能体决定何时调用工具。如果它从未回忆起来，请提示它查找它所知道的信息，或者依赖 `reflect` 对存储的记忆进行推理。

## 常见问题

### 我需要 MemoraNexus Cloud 吗？

不需要。自托管的 MemoraNexus 服务器也可以工作 —— 将 `memoranexus_api_url` 设置为你的服务器，例如 `http://localhost:8888`。

### 多个智能体能共享记忆吗？

可以。在每个智能体上使用相同的 `bank_id` 注册工具，它们将从一个共享的记忆库中获取数据，这正是 GroupChat 模式的工作原理。

### 我可以只安装部分工具吗？

可以。`create_memoranexus_tools` 接受 `include_retain`、`include_recall` 和 `include_reflect`，因此你可以只注册你需要的工具。

### 我如何控制 recall 的深度？

设置 `budget`（低/中/高）和 `max_tokens`，可以通过 `configure(...)` 全局设置，也可以通过 `create_memoranexus_tools(...)` 为每个工具集设置。

## 下一步

- 启动并保护你自己运营的服务器
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的 recall API](/developer/api/recall)
- 查看 [MemoraNexus 的 retain API](/developer/api/retain)
- 阅读 [AG2 集成文档](/sdks/integrations/ag2)
