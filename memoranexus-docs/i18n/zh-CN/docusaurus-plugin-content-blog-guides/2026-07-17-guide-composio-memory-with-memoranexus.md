---
title: "指南：使用 MemoraNexus 添加 Composio 内存"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, composio, agents, memory]
description: "通过注册 retain、recall 和 reflect 为 Composio 自定义工具，使用 MemoraNexus 添加 Composio 内存，内存会自动按会话用户隔离。"
image: /img/guides/guide-composio-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **API token 示例：** `YOUR_API_TOKEN` 是占位符，仅当需要身份验证时由服务器操作员提供；默认的本地服务器没有账户身份验证。


> **包可用性：** 目前未发布带有 MemoraNexus 品牌标识的包。本页面上的包管理器安装命令仅为历史示例，在配置可信版本之前不应运行。请使用此仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。下面描述的任何云注册、定价、托管 API 密钥或目录发布说明均描述未经核实的历史工作流程。请使用您自己运营的服务器和凭据。


![指南：使用 MemoraNexus 添加 Composio 内存](/img/guides/guide-composio-memory-with-memoranexus.svg)

如果您希望获得 **带有 MemoraNexus 的 Composio 内存**，最简洁的设置是使用 `memoranexus-composio` 包。它将 MemoraNexus 的 retain、recall 和 reflect 操作作为 Composio 进程内自定义工具暴露出来，因此您的代理可以直接通过它已经调用的工具来存储和搜索长期内存。这赋予了 Composio 代理跨会话持久化的内存，而不是每次开始时都处于冷启动状态。

这对于 Composio 来说非常合适，因为该集成通过 `composio.experimental.tool()` 注册自定义工具并将它们绑定到会话。每次调用的内存库就是会话的 `user_id`，因此一组注册的工具有助于自动按用户隔离内存，并在调用没有 `user_id` 时提供可配置的后备库。

本指南将引导您完成安装包、将其指向您的 MemoraNexus 后端、在会话上注册工具以及快速验证流程的步骤，以便您可以确认内存确实在被使用。在工作时，请保留 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 在旁边。

<!-- truncate -->

> **快速回答**
>
> 1. `pip install memoranexus-composio`。
> 2. 设置 `MEMORANEXUS_API_KEY`（云端）或传递 `memoranexus_api_url`（自托管）。
> 3. 调用 `register_memoranexus_tools(composio, ...)` 构建设备集。
> 4. 使用 `user_id` 创建会话 — 它将成为 MemoraNexus `bank_id`。
> 5. 验证后续会话是否回忆起早期会话存储的内容。

## 前提条件

在开始之前，请确保您拥有：

- Python >= 3.10
- 已安装并正常工作 Composio (composio >= 0.13.1, < 1) 且具备一个 `COMPOSIO_API_KEY`
- 您可操作的可达 MemoraNexus 服务器

## 第 1 步：安装包

安装集成包。

```bash
pip install memoranexus-composio
```

这将引入 `memoranexus-sdk` (>= 0.4.0) 并提供给您 `register_memoranexus_tools` 和 `configure`，这两个函数用于将 MemoraNexus 连接到 Composio。

## 第 2 步：将工具指向 MemoraNexus

对于 MemoraNexus Cloud，将您的 API 密钥设置为环境变量或直接传递：

```bash
export MEMORANEXUS_API_KEY="YOUR_API_TOKEN"
```

然后在您的 `Composio` 实例上注册工具：

```python
from composio import Composio
from memoranexus_composio import register_memoranexus_tools

composio = Composio()  # uses COMPOSIO_API_KEY

tools = register_memoranexus_tools(
    composio,
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",  # or set MEMORANEXUS_API_KEY env var
)
```

对于自托管的 MemoraNexus 服务器，替换 URL：

```python
tools = register_memoranexus_tools(
    composio,
    memoranexus_api_url="http://localhost:8888",
)
```

请参阅 [安装指南](/developer/installation) 以获取自托管设置信息。

## 第 3 步：在会话上注册工具

创建一个 Composio 会话，并将工具作为自定义工具传入。`user_id` 将成为 MemoraNexus 库：

```python
session = composio.create(
    user_id="user-123",  # becomes the MemoraNexus bank_id
    experimental={"custom_tools": tools},
)

# Pass session.tools() to your agent/LLM as usual.
```

现在会话拥有代理可以调用的三个工具：

- **`MEMORANEXUS_RETAIN`** — 将信息存储到长期内存中
- **`MEMORANEXUS_RECALL`** — 在长期内存中搜索相关事实
- **`MEMORANEXUS_REFLECT`** — 从记忆中合成合理的回答

如果您只需要其中一些工具，请将 `enable_retain`、`enable_recall` 或 `enable_reflect` 传递给 `register_memoranexus_tools`：

```python
tools = register_memoranexus_tools(
    composio,
    memoranexus_api_url="http://localhost:8888",
    enable_retain=True,
    enable_recall=True,
    enable_reflect=False,  # omit reflect
)
```

## 工具如何使用内存

该集成将 MemoraNexus 的三个核心操作作为 Composio 自定义工具暴露出来：

- **Retain：** 代理调用 `MEMORANEXUS_RETAIN` 将信息存储到长期内存中。
- **Recall：** 代理调用 `MEMORANEXUS_RECALL` 在长期内存中搜索相关事实。
- **Reflect：** 代理调用 `MEMORANEXUS_REFLECT` 从记忆中合成合理的回答。

由于工具直接注册在会话上，代理决定何时存储以及何时搜索 — 内存已成为其现有工具调用循环的一部分。

对于更低级别的行为，请阅读 [MemoraNexus 的 recall API](/developer/api/recall) 和 [MemoraNexus 的 retain API](/developer/api/retain)。

## 按用户隔离的内存库

库是按调用解析的：

1. 会话的 `user_id`（推荐 — 一套工具，按用户隔离）。
2. `default_bank`（传递给 `register_memoranexus_tools` 或 `configure`），当调用没有 `user_id` 时使用。

如果两者都不可用，工具会引发错误。要设置后备库：

```python
tools = register_memoranexus_tools(
    composio,
    memoranexus_api_url="http://localhost:8888",
    default_bank="shared",  # used only when a session has no user_id
)
```

您还可以一次性全局配置连接详细信息、预算和标签，而不是每次都传递它们：

```python
from memoranexus_composio import configure, register_memoranexus_tools

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key="your-api-key",       # or set MEMORANEXUS_API_KEY env var
    default_bank="shared",         # fallback bank when no user_id
    budget="mid",                  # recall/reflect budget: low/mid/high
    max_tokens=4096,               # max tokens for recall results
    tags=["env:prod"],             # tags for stored memories
    recall_tags=["scope:global"],  # tags to filter recall
    recall_tags_match="any",       # any/all/any_strict/all_strict
)

tools = register_memoranexus_tools(composio)
```

## 验证内存是否正常工作

一个好的测试序列是：

1. 注册工具并使用一个 `user_id` 创建会话
2. 让代理调用 `MEMORANEXUS_RETAIN` 存储一个事实
3. 使用相同的 `user_id` 开始新会话
4. 让代理调用 `MEMORANEXUS_RECALL` 获取该事实
5. 确认早期事实返回

例如：

- 会话一在对话期间存储用户偏好
- 会话二，针对同一用户，在后续请求中回忆该偏好

如果 recall 显示了早期会话存储的内容，则设置正在正常工作。

## 常见错误

### 忘记设置 `user_id`

库是从会话的 `user_id` 解析的。如果没有它并且没有 `default_bank`，工具会引发错误。

### 期望跨用户 recall

每个 `user_id` 映射到自己的库。默认情况下，在一个用户下存储的内存对其他用户不可见 — 这种隔离正是其目的所在。

### 定位错误的 Composio SDK

此集成针对的是 Composio 0.13.x SDK (`from composio import Composio`)，并有意排除进行中的 `1.0.0` 重写，后者的 API 不同。

### 注册了不希望代理调用的工具

默认情况下启用所有三个工具。如果代理不应存储或合成，请使用 `enable_retain`、`enable_recall` 或 `enable_reflect` 禁用它们。

## 常见问题

### 我需要 MemoraNexus Cloud 吗？

不需要。自托管的 MemoraNexus 服务器也可以工作 — 将 `memoranexus_api_url="http://localhost:8888"`（或您的服务器 URL）传递给 `register_memoranexus_tools`。

### 内存的作用域是如何定义的？

按会话 `user_id`，它映射到 MemoraNexus `bank_id`。一套注册的工具有助于自动按用户隔离内存。

### 代理获得了哪些工具？

默认情况下为 `MEMORANEXUS_RETAIN`、`MEMORANEXUS_RECALL` 和 `MEMORANEXUS_REFLECT`。通过 `enable_*` 标志包含任意组合。

### Composio 的实验性自定义工具 API 会影响这个吗？

Composio 的自定义工具 API 目前是实验性的。此集成针对的是 Composio 0.13.x SDK，并基于该实验性表面构建。

## 下一步

- 启动并保护您运营的服务器
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的 recall API](/developer/api/recall)
- 查看 [MemoraNexus 的 retain API](/developer/api/retain)
- 阅读 [Composio 集成文档](/sdks/integrations/composio)
