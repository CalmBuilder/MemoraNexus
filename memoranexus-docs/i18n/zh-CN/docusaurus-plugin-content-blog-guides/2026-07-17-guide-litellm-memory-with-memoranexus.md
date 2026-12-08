---
title: "指南：使用 MemoraNexus 添加 LiteLLM 记忆功能"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, litellm, agents, memory]
description: "使用 memoranexus-litellm 包通过 MemoraNexus 添加 LiteLLM 记忆功能，以便在每次 LLM 调用前检索相关记忆，并在调用后存储对话内容。"
image: /img/guides/guide-litellm-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **包可用性：** MemoraNexus 品牌包目前尚未发布。本页上的包管理器安装命令仅为历史示例，在配置可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录启动服务器 `./app.sh start`。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云服务、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布的说明均描述未经核实的历史工作流程。请使用您自行运营的服务器和凭据。


![指南：使用 MemoraNexus 添加 LiteLLM 记忆功能](/img/guides/guide-litellm-memory-with-memoranexus.svg)

如果您希望**通过 MemoraNexus 为 LiteLLM 添加记忆功能**，最简洁的设置方式是使用 `memoranexus-litellm` 包。它位于您的 LiteLLM 补全请求之前，在每次调用前将相关记忆注入提示词中，并在之后存储对话内容。这使得任何 LLM 应用程序都能跨会话拥有长期记忆，而不是迫使每次新调用都从零开始。

LiteLLM 非常适合此方案，因为 LiteLLM 已经在一个 `completion()` 接口背后标准化了 100 多家提供商。`memoranexus-litellm` 包在同一接口处添加了记忆层：它与 OpenAI、Anthropic、Groq、Azure、AWS Bedrock、Google Vertex AI 以及任何其他 LiteLLM 支持的提供商兼容，只需几行设置代码即可。记忆按银行（bank）范围隔离，因此不同的代理或用户保持独立。

本指南将逐步介绍如何安装该包、将其指向您的 MemoraNexus 后端、设置银行和记忆模式，以及进行快速验证流程，以确认记忆功能正在实际使用。在工作期间，请保留 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 以备查阅。

<!-- truncate -->

> **快速答案**
>
> 1. `pip install memoranexus-litellm`。
> 2. `memoranexus_litellm.configure(memoranexus_api_url="http://localhost:8888")`（如果您的部署需要身份验证，请添加 bearer token）。
> 3. `memoranexus_litellm.set_defaults(bank_id="my-agent", use_reflect=True)`。
> 4. `memoranexus_litellm.enable()`，然后像往常一样调用 `memoranexus_litellm.completion(...)`。
> 5. 验证后续调用是否回忆起了先前调用所存储的内容。

## 前提条件

在开始之前，请确保您具备以下条件：

- Python >= 3.10 且 `litellm` >= 1.83.0
- 您可访问的 MemoraNexus 服务器
- 至少一个 LiteLLM 支持的 LLM 提供商的凭据

## 第 1 步：安装包
```bash
pip install memoranexus-litellm
```
该软件包封装了 LiteLLM 的 `completion()`，以便在每次调用前召回记忆，并在之后存储对话。它不会改变你与 LLM 提供商交互的方式。

## 步骤 2：配置并指向 MemoraNexus

使用 `configure()` 来设置那些在会话期间不会改变的静态配置，包括 MemoraNexus API URL 和（可选）API 密钥：
```python
import memoranexus_litellm

memoranexus_litellm.configure(
    memoranexus_api_url="http://localhost:8888",  # MemoraNexus API server URL
    api_key="your-api-key",                     # optional — for MemoraNexus authentication
    verbose=True,                               # optional — verbose logging and debug info
)
```
对于 MemoraNexus Cloud（未配置托管服务），设置 Cloud API URL 并将你的密钥作为 `api_key` 传递。对于自托管服务器，将 `memoranexus_api_url` 指向你的实例（例如 `http://localhost:8888`）。

## 步骤 3：设置你的银行和记忆模式

使用 `set_defaults()` 进行每次调用的默认设置。需要一个 `bank_id` —— 它用于选择记忆库，这是确保每个代理或用户的记忆保持隔离的方式：
```python
memoranexus_litellm.set_defaults(
    bank_id="my-agent",   # required — memory bank ID
    use_reflect=True,     # reflect = synthesized context; False = raw recall
)
```
选择一种记忆模式：

- **回忆模式**（`use_reflect=False`，默认）：检索原始记忆事实，并将其作为编号列表注入。适用于需要精确、独立记忆的场景。
- **反思模式**（`use_reflect=True`）：将记忆综合为连贯的上下文段落。适用于自然、对话式的记忆上下文。

你还可以通过默认值调整检索行为，例如 `budget`（`"low"`、`"mid"`、`"high"`）、`max_memories`、`max_memory_tokens` 和 `fact_types`。完整列表请参阅 [LiteLLM 集成文档](/sdks/integrations/litellm)。

## 第 4 步：启用并调用补全

启用集成后，像使用 LiteLLM 一样直接调用 `completion()`：
```python
memoranexus_litellm.enable()

response = memoranexus_litellm.completion(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "What did we discuss about AI?"}],
    memoranexus_query="What do I know about AI discussions?",
)
```
当 `inject_memories=True`（默认值）时，你可以传递 `memoranexus_query` 来指定在内存中搜索的内容。如果省略它，将使用最后一条用户消息作为查询。

由于 LiteLLM 对提供商进行了标准化处理，相同的调用可以在任何地方工作——只需更改 `model`：
```python
messages = [{"role": "user", "content": "Hello!"}]

memoranexus_litellm.completion(model="gpt-4o", messages=messages, memoranexus_query="greeting")
memoranexus_litellm.completion(model="claude-sonnet-4-20250514", messages=messages, memoranexus_query="greeting")
memoranexus_litellm.completion(model="groq/llama-3.1-70b-versatile", messages=messages, memoranexus_query="greeting")
```
## 集成如何使用记忆

当你调用 `completion()` 时，会自动发生以下过程：

- **记忆检索（之前）：** MemoraNexus 会根据对话（或你的 `memoranexus_query`）查询相关记忆。
- **提示注入（之前）：** 记忆被注入到提示中——默认情况下注入到系统消息中。
- **LLM 调用：** 增强后的提示通过 LiteLLM 发送给 LLM。
- **对话存储（之后）：** 对话被存储到 MemoraNexus 以供将来回忆——默认异步执行以保证性能。

你也可以直接调用记忆 API，而不经过 `completion()`：使用 `recall()` 获取原始记忆，使用 `reflect()` 获取合成上下文，并使用 `retain()` 存储内容。每个 API 都有对应的异步变体（`arecall()`、`areflect()`、`aretain()`）。如需了解更低层级的行为，请阅读 [MemoraNexus 的召回 API](/developer/api/recall) 和 [MemoraNexus 的保留 API](/developer/api/retain)。

## 按银行（Bank）隔离的记忆

记忆的作用域由你在 `set_defaults()` 中设置的 `bank_id` 决定。这确保了不同代理或用户的记忆相互隔离。你可以通过 `memoranexus_bank_id` 关键字参数在单次调用中覆盖银行设置，这在多用户应用中非常有用，因为每个用户都可以拥有自己的独立银行。

为了塑造一个银行随时间学习的内容和记忆，请使用 `set_bank_mission()` 为其指定任务——MemoraNexus 会利用该任务为银行构建心智模型。

## 验证记忆是否正常工作

一个良好的测试序列如下：

1. 调用 `memoranexus_litellm.completion(...)` 并在消息中分享一个事实或偏好
2. 等待对话存储完成
3. 再次调用 `completion()`，询问关于上述早期事实的问题
4. 确认回答反映了你所存储的内容

例如：

- 第一次调用提到“我正在用 Python 进行一个机器学习项目”
- 后续调用问“我正在进行哪些项目？”

如果后续回复中提到了那个机器学习项目，则说明设置正在正常工作。借助 `verbose=True`，你还可以调用 `get_last_injection_debug()` 来检查具体注入了什么内容——包括模式、是否注入了记忆、结果数量以及记忆上下文本身。

## 常见错误

### 忘记调用 `enable()`

`configure()` 和 `set_defaults()` 仅用于准备集成。你必须先调用 `enable()`，`completion()` 才会注入并存储记忆。

### 未设置 `bank_id`

`bank_id` 是 `set_defaults()` 中的必填项。如果没有它，就没有可供召回或存储记忆的银行。

### 在存储完成前测试召回

对话存储默认是异步的。如果你立即检查，之前的对话可能尚未存储完毕。当需要存储阻塞并立即暴露错误时，请在 `configure()` 中设置 `sync_storage=True`。

### 期望错误的记忆形状

召回模式（recall mode）会将原始事实作为列表注入；反思模式（reflect mode）会将合成段落注入。请选择与你希望 LLM 使用记忆的方式相匹配的模式。

## 常见问题

### 我需要 MemoraNexus Cloud 吗？

不需要。自托管的 MemoraNexus 服务器也可以工作——只需将 `memoranexus_api_url` 指向你的实例即可。

### 这会改变我使用 LiteLLM 的方式吗？

不会。你仍然使用已有的 `model` 和 `messages` 调用 `memoranexus_litellm.completion()`。记忆层是围绕调用添加的。

### 支持哪些提供商？

任何 LiteLLM 支持的提供商均可——OpenAI、Anthropic、Groq、Azure、AWS Bedrock、Google Vertex AI 等。你只需更改 `model` 字符串。

### 我可以不使用 LiteLLM 回调路径吗？

可以。有原生客户端包装器 `wrap_openai()` 和 `wrap_anthropic()`，可以直接将这些 SDK 客户端添加相同的记忆行为。

## 下一步

- 启动并保护你自己运营的服务器
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查阅 [MemoraNexus 的召回 API](/developer/api/recall)
- 查阅 [MemoraNexus 的保留 API](/developer/api/retain)
- 阅读 [LiteLLM 集成文档](/sdks/integrations/litellm)
