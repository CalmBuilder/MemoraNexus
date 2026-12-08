---
sidebar_position: 9
title: "Google ADK 持久化内存与 MemoraNexus | 集成"
description: "通过 MemoraNexus 为 Google ADK 代理添加长期记忆。实现 ADK 的 BaseMemoryService，以便在会话结束时自动 retain，并在 search_memory 时进行 recall，同时提供显式的 FunctionTool 包装器。"
---

> **包可用性：** 目前尚未发布带有 MemoraNexus 品牌标识的包。本页上的包管理器安装命令仅为历史示例，在配置可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布说明的内容均描述了一个未经核实的历史工作流程。请使用您自行运营的服务器和凭据。


> **API 令牌示例：** 仅在需要身份验证时，将 `YOUR_API_TOKEN` 替换为您的部署操作员提供的令牌。默认本地服务器没有账户身份验证。

# Google ADK

通过 MemoraNexus 为 [Google ADK](https://adk.dev/) 代理提供持久的长期记忆。`memoranexus-google-adk` 包为您提供两种互补的模式：

- **`MemoraNexusMemoryService`** — 实现 ADK 的 `BaseMemoryService`。将其传递给 `Runner(memory_service=...)`，会话结束时会自动保留；调用 `search_memory` 的代理将从 MemoraNexus 获取匹配的结果。
- **`create_memoranexus_tools(...)`** — 返回一组 ADK `FunctionTool`（`memoranexus_retain`、`memoranexus_recall`、`memoranexus_reflect`），模型可以在单个回合中直接调用它们。

:::note 部署
未配置任何 MemoraNexus 托管服务或注册流程。请使用您自行运营的服务器及其明确配置的凭据。
:::

[查看更新日志 →](/changelog/integrations/google-adk)

## 安装

```bash
pip install memoranexus-google-adk
```

## 自动内存 (BaseMemoryService)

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

当会话结束时，`add_session_to_memory` 会将其所有事件保留到源自 `(app_name, user_id)` 的 MemoraNexus 存储库中。当代理调用 `search_memory` 时，集成会对同一存储库运行 MemoraNexus recall，并将结果作为 ADK `MemoryEntry` 对象返回。

### 存储库 ID 派生

默认情况下，每个 `(app_name, user_id)` 对都会获得其自己的存储库：`"{app_name}::{user_id}"`。使用 `bank_id_template` 进行覆盖：

```python
# Per-user, shared across apps
MemoraNexusMemoryService.from_url(
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",
    bank_id_template="user::{user_id}",
)

# Static bank (shared across all users)
MemoraNexusMemoryService.from_url(
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",
    bank_id_template="my-shared-bank",
)
```

## 显式工具 (FunctionTool)

当您希望代理在回合中间自行决定何时调用工具时，为其提供直接的 retain / recall / reflect 工具：

```python
from google.adk.agents import LlmAgent
from memoranexus_google_adk import create_memoranexus_tools

tools = create_memoranexus_tools(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",
)

agent = LlmAgent(
    name="assistant",
    model="gemini-2.0-flash",
    tools=tools,
)
```

代理将获得三个工具（通过 `include_retain` / `include_recall` / `include_reflect` 切换）：

- **`memoranexus_retain(content)`** — 将信息存储到长期记忆中
- **`memoranexus_recall(query)`** — 搜索内存并返回匹配项的编号列表
- **`memoranexus_reflect(query)`** — 从记忆中合成连贯的答案

## 全局配置

对于应用范围的默认值，请在启动时调用一次 `configure(...)`。后续的 `MemoraNexusMemoryService.from_url()` / `create_memoranexus_tools()` 调用将使用它作为后备：

```python
from memoranexus_google_adk import configure

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key=None,           # falls back to MEMORANEXUS_API_KEY env var
    budget="mid",
    max_tokens=4096,
    bank_id_template="{app_name}::{user_id}",
)
```

## 配置参考

| 参数 | 默认值 | 描述 |
|---|---|---|
| `memoranexus_api_url` | `http://localhost:8888` | MemoraNexus API URL。显示的默认值为本地示例。 |
| `api_key` | `MEMORANEXUS_API_KEY` env | 如果服务器需要，则为 Bearer 令牌。 |
| `bank_id_template` | `"{app_name}::{user_id}"` | 用于从 ADK 的 `app_name` / `user_id` 派生存储库 ID 的格式字符串。 |
| `budget` | `"mid"` | Recall 预算级别：`low`/`mid`/`high`。 |
| `max_tokens` | `4096` | recall 结果的最大令牌数。 |
| `tags` | `None` | 添加到每个保留文档的标签。`app:<name>` 和 `user:<id>` 始终会被添加。 |
| `recall_tags` | `None` | 附加到 recall 查询的标签。`user:<id>` 始终会被添加。 |
| `recall_tags_match` | `"any"` | 标签匹配模式：`any` / `all` / `any_strict` / `all_strict`。 |
| `mission` | `None` | 如果设置，则在使用首次使用时以幂等方式创建存储库，并使用此事实提取任务。 |
| `context` | `"google-adk"` | 附加到保留内容的源标签。 |

## 生产模式

### 按环境标记记忆

```python
MemoraNexusMemoryService.from_url(
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",
    tags=["env:prod"],
    recall_tags=["env:prod"],
)
```

`app:` 和 `user:` 标签始终会在这些之上添加。

### 自托管 MemoraNexus

```python
MemoraNexusMemoryService.from_url(
    memoranexus_api_url="http://localhost:8888",
)
```

对于无需身份验证的本地服务器，不需要 `api_key`。

### 结合内存服务 + 工具

您可以同时使用两者 —— `Runner(memory_service=MemoraNexusMemoryService(...))` 用于会话结束时的自动 retain，以及 `tools=create_memoranexus_tools(...)` 用于回合中间的代理驱动型 recall。当存储库 ID 对齐时，它们共享一个存储库。

## 要求

- Python 3.10+
- `google-adk>=2.0`
- `memoranexus-sdk>=0.4.0`
