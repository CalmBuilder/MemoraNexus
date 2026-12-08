---
title: "指南：使用 MemoraNexus 添加 Google ADK 内存"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, google-adk, agents, memory]
description: "使用 memoranexus-google-adk 包，通过 MemoraNexus 添加 Google ADK 内存，使代理能够自动 retain 会话并通过 ADK 自身的内存服务 recall 相关内存。"
image: /img/guides/guide-google-adk-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **API token 示例：** `YOUR_API_TOKEN` 是服务器运营商仅在需要身份验证时提供的 token 占位符；默认的本地服务器没有账户身份验证。


> **包可用性：** 目前尚未发布带有 MemoraNexus 品牌标识的包。本页上的包管理器安装命令仅为历史示例，在配置可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。下面描述的任何云注册、定价、托管 API 密钥或目录发布说明均描述了一个未经核实的历史工作流程。请使用您自己运营的服务器和凭据。


![指南：使用 MemoraNexus 添加 Google ADK 内存](/img/guides/guide-google-adk-memory-with-memoranexus.svg)

如果您希望为 **MemoraNexus 添加 Google ADK 内存**，最简洁的设置是使用 `memoranexus-google-adk` 包。它实现了 ADK 的 `BaseMemoryService`，因此您可以将其传递给 `Runner(memory_service=...)`，当会话结束时会自动保留会话，而调用 `search_memory` 的代理将从 MemoraNexus 获取匹配的结果。这赋予了 ADK 代理跨会话的长期记忆，而不是每次都从零开始。

这符合 ADK 的设计，因为 ADK 已经内置了内存服务接口。该集成直接将 MemoraNexus 插入到该接口中，而不是从外部附加内存功能。默认情况下，内存是按 `(app_name, user_id)` 范围划分的，因此每个应用程序和用户都有自己独立的存储库。

如果您希望代理在中间轮次决定何时存储或 recall，而不是依赖自动会话保留，该包还提供了显式的 `FunctionTool` 包装器。本指南涵盖了这两种模式，以及一个快速验证流程。在工作时，请保持 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 在旁边。

<!-- truncate -->

> **快速回答**
>
> 1. `pip install memoranexus-google-adk`。
> 2. 创建 `MemoraNexusMemoryService.from_url(memoranexus_api_url=..., api_key="YOUR_API_TOKEN")`。
> 3. 将其传递给 `Runner(memory_service=memory)` — 会话在结束时会自动 retain。
> 4. 调用 `search_memory` 的代理将从同一个存储库中 recall，键由 `(app_name, user_id)` 确定。
> 5. 验证后续会话是否能回忆起早期会话存储的内容。

## 前置条件

在开始之前，请确保您拥有：

- Python 3.10+
- 已安装 `google-adk>=2.0` 并拥有一个可用的 ADK 代理
- 一个可访问的、由您运营的 MemoraNexus 服务器

## 步骤 1：安装包

```bash
pip install memoranexus-google-adk
```

这将拉入 `memoranexus-sdk>=0.4.0`，集成使用该包与您的 MemoraNexus 后端进行通信。

## 步骤 2：连接内存服务

主要模式实现了 ADK 的 `BaseMemoryService`。使用 `from_url` 构造它并将其传递给 `Runner`：

```python
import asyncio
from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService

from memoranexus_google_adk import MemoraNexusMemoryService

memory = MemoraNexusMemoryService.from_url(
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",
)

agent = LlmAgent(name="assistant", model="gemini-2.0-flash")

runner = Runner(
    app_name="my-app",
    agent=agent,
    session_service=InMemorySessionService(),
    memory_service=memory,
)

# ... use runner.run_async(...) as normal. Memory is automatic.
```

对于自托管的 MemoraNexus 服务器，指向您自己的 URL 并省略 API 密钥：

```python
MemoraNexusMemoryService.from_url(memoranexus_api_url="http://localhost:8888")
```

对于未经身份验证的本地服务器，不需要 `api_key`。

## 内存服务如何使用内存

该集成挂钩到 ADK 内存服务接口暴露的两个点：

- **Retain（在会话结束时）：** 当会话结束时，`Runner` 调用 `add_session_to_memory`，这将所有会话事件保留到按 `(app_name, user_id)` 键控的 MemoraNexus 存储库中。
- **Recall（在搜索时）：** 当代理（或其他任何调用）调用 `search_memory(app_name, user_id, query)` 时，集成会对同一个存储库执行 MemoraNexus recall，并将结果作为 ADK `MemoryEntry` 对象返回。

故障具有弹性：`add_*` 和 `search_memory` 方法中的 MemoraNexus 错误会被记录但永远不会传播到 `Runner`，因此内存问题不会导致代理崩溃。

有关更低级别的行为，请阅读 [MemoraNexus 的 recall API](/developer/api/recall) 和 [MemoraNexus 的 retain API](/developer/api/retain)。

## 按用户隔离的内存存储库

默认情况下，每对 `(app_name, user_id)` 都会获得自己的存储库：`"{app_name}::{user_id}"`。这将一个用户的内存与另一个用户的内存隔离开来。使用 `bank_id_template` 可以覆盖此方案：

```python
# Per-user bank, shared across apps
MemoraNexusMemoryService.from_url(
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",
    bank_id_template="user::{user_id}",
)

# Static bank, shared across all users
MemoraNexusMemoryService.from_url(
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",
    bank_id_template="my-shared-bank",
)
```

每个保留的事件还携带 `app:<app_name>` 和 `user:<user_id>` 标签，并且 recall 查询会自动包含 `user:<user_id>`，因此用户永远看不到彼此的内存。

## 可选：显式的 retain / recall / reflect 工具

如果您希望模型决定在中间轮次何时存储或 recall，请添加显式工具，而不是（或与）内存服务一起使用：

```python
from google.adk.agents import LlmAgent
from memoranexus_google_adk import create_memoranexus_tools

tools = create_memoranexus_tools(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",
)

agent = LlmAgent(name="assistant", model="gemini-2.0-flash", tools=tools)
```

代理将获得三个工具（通过 `include_retain` / `include_recall` / `include_reflect` 切换）：

- **`memoranexus_retain(content)`** — 将信息存储到长期内存中
- **`memoranexus_recall(query)`** — 搜索内存并返回匹配项
- **`memoranexus_reflect(query)`** — 从内存中合成连贯的答案

您可以同时使用这两种模式 — 内存服务用于会话结束时的自动保留，工具用于代理驱动的中间轮次 recall。当存储库 ID 对齐时，它们共享一个存储库。

## 验证内存是否正常工作

一个好的测试序列是：

1. 在带有 `MemoraNexusMemoryService` 附加的 `Runner` 下运行代理轮次
2. 让代理记录决策、事实或偏好
3. 结束会话以保留其事件
4. 使用相同的 `app_name` 和 `user_id` 开始新会话
5. 询问之前的细节，以便代理调用 `search_memory`

如果回忆出的结果展示了之前的细节，则设置正在正常工作。

## 常见错误

### 在会话之间更改 `app_name` 或 `user_id`

默认情况下，存储库是从 `(app_name, user_id)` 派生的。如果任一值发生变化，新会话将读取不同的存储库，并且无法看到早期的内存。

### 过早测试 retain

会话事件在会话结束时保留。如果您在会话完成之前进行检查，内容可能尚未存储。

### 假设内存是全局的

默认情况下，每对 `(app_name, user_id)` 都会获得自己的存储库。这通常是您想要的，但不要期望一个用户能 recall 另一个用户的上下文，除非您设置了共享的 `bank_id_template`。

### 向本地服务器传递 API 密钥

MemoraNexus Cloud 需要一个 `api_key`。自托管的、未经身份验证的服务器不需要 — 只需将 `memoranexus_api_url` 设置为您的本地 URL 即可。

## 常见问题

### 我需要 MemoraNexus Cloud 吗？

不需要。自托管的 MemoraNexus 服务器也可以工作 — 将其 URL 传递给 `memoranexus_api_url` 并省略 `api_key`。

### 我必须使用显式工具吗？

不需要。`MemoraNexusMemoryService` 自动处理 retain（在会话结束时）和 recall（在 `search_memory` 时）。`FunctionTool` 包装器是可选的，适用于您希望代理在中间轮次控制内存的情况。

### 内存是如何分区的？

默认情况下按 `(app_name, user_id)` 分区，使用模板 `"{app_name}::{user_id}"`。使用 `bank_id_template` 覆盖它。

### 我可以一次性设置应用范围的默认值吗？

可以。在启动时调用 `configure(...)`，之后 `MemoraNexusMemoryService.from_url()` / `create_memoranexus_tools()` 调用会将其用作后备。

## 下一步

- 启动并保护您运营的服务器
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的 recall API](/developer/api/recall)
- 查看 [MemoraNexus 的 retain API](/developer/api/retain)
- 阅读 [Google ADK 集成文档](/sdks/integrations/google-adk)
