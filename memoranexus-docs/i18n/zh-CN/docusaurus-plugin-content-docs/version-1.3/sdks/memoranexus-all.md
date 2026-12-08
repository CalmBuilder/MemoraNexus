---
sidebar_position: 2
---

> **软件包来源：** [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 提供 Python wheel 和源码包。本项目尚未配置可信的公共 PyPI 或 npm 仓库。页面中的包管理器示例可能需要另行配置可信索引，或准备本地构建的软件包及其依赖。在受支持的 Linux 系统上，可以从源码目录使用 `./app.sh start` 启动服务。请分别验证各项集成。

> **历史版本说明：** 本页保留旧版本的功能描述，不能保证适用于当前版本。下方进程说明和示例已对照当前仓库核查，示例使用唯一标识避免影响已有数据。运行前请核对已安装的软件包版本和部署配置；调用已配置的大语言模型可能产生费用。

# Python 编程接口 {#programmatic-api-python}

`memoranexus-all` Python 软件包用于在应用代码中启动和管理本机 MemoraNexus 守护进程，无需另行部署服务。该软件包将 API 服务、嵌入式 PostgreSQL 和 Python 客户端作为依赖组合安装；下面的安装命令需要有可信、可用的发布版本。

`MemoraNexusServer` 在当前 Python 进程的后台线程中运行 API 服务；`MemoraNexusEmbedded` 则管理监听 `127.0.0.1` 的独立守护进程。两种客户端都通过 HTTP 与服务通信。

如果已有正在运行的 MemoraNexus 服务，只需要客户端，请使用 [Python 客户端（memoranexus-sdk）](./python.mdx)。

## 工作方式 {#how-it-works}

`memoranexus-all` 提供两个主要接口：

- **`MemoraNexusServer`**：显式管理生命周期。适合作为上下文管理器使用，在测试等场景中明确控制启动和停止。
- **`MemoraNexusEmbedded`**：自动管理。首次使用时启动守护进程，后续调用复用它，适合不希望手动管理服务生命周期的应用。

两种方式都通过 HTTP 接口访问服务，但 `MemoraNexusServer` 在当前进程的线程中运行，`MemoraNexusEmbedded` 管理独立守护进程。

## 安装 {#installation}

```bash
pip install memoranexus-all
```

`memoranexus-all` 将 `memoranexus-core`、`memoranexus-sdk` 和 `memoranexus-embed` 声明为依赖；安装前应确认所用软件包来源可信且发布版本可用。

Intel（x86_64）Mac 应使用 `memoranexus-all-slim`：完整包的本地机器学习模型没有适用于 Intel Mac 的 wheel。详见[支持的平台](../developer/installation)。

## `MemoraNexusServer`：显式控制生命周期 {#memoranexusserver--explicit-lifecycle}

将 `MemoraNexusServer` 用作上下文管理器时，进入代码块启动服务，在代码块执行期间保持运行，退出时清理并停止，适合测试和短期脚本。

```python
import os
import uuid
from memoranexus import MemoraNexusServer, MemoraNexusClient

bank_id = f"example-{uuid.uuid4().hex[:12]}"
with MemoraNexusServer(
    llm_provider="openai",
    llm_model="gpt-4o-mini",
    llm_api_key=os.environ["OPENAI_API_KEY"],
) as server:
    client = MemoraNexusClient(base_url=server.url)

    client.retain(bank_id=bank_id, content="Alice works at Google")
    results = client.recall(bank_id=bank_id, query="What does Alice do?")
    for r in results.results:
        print(r.text)

    answer = client.reflect(bank_id=bank_id, query="Tell me about Alice")
    print(answer.text)
    # Optional: remove only this example bank after you finish inspecting it.
    # client.delete_bank(bank_id=bank_id)
# Server is stopped here
```

## `MemoraNexusEmbedded`：自动管理 {#memoranexusembedded--auto-managed}

`MemoraNexusEmbedded` 自动管理后台守护进程：首次使用时启动，并在后续调用之间复用。

```python
from memoranexus import MemoraNexusEmbedded
import os
import uuid

# A unique profile and bank keep this example apart from existing data.
example_id = f"example-{uuid.uuid4().hex[:12]}"
client = MemoraNexusEmbedded(
    profile=example_id,
    llm_provider="openai",
    llm_model="gpt-4o-mini",
    llm_api_key=os.environ["OPENAI_API_KEY"],
)

client.retain(bank_id=example_id, content="Alice works at Google")
results = client.recall(bank_id=example_id, query="What does Alice do?")

# Optional: remove only this example bank after you finish inspecting it.
# client.banks.delete(bank_id=example_id)
# This stops only the daemon for the unique profile used by this example.
client.close(stop_daemon=True)
```

### 什么是 Profile？ {#whats-a-profile}

Profile 是一组相互区分的本机运行环境。使用默认数据库配置时，各 Profile 有自己的嵌入式 PostgreSQL 数据目录，位于 `~/.pg0/instances/memoranexus-embed-{profile}/`，并使用各自的 API 服务。可用不同 Profile 区分开发和生产环境或不同应用；如果显式指定相同的外部 `database_url`，数据库隔离取决于该外部配置。Profile 命名本身不代替用户认证和权限控制。

### 如何选择 {#when-to-use-which}

| 场景 | 选择 |
| --- | --- |
| 测试、短期脚本，需要明确控制启动和停止 | `MemoraNexusServer` 上下文管理器 |
| 长期运行的应用，希望首次调用时自动启动 | `MemoraNexusEmbedded` |
| 已有其他位置运行的 MemoraNexus 服务 | 直接使用 [`memoranexus-sdk`](./python.mdx) |

## API 命名空间 {#api-namespaces}

`MemoraNexusEmbedded` 和 `MemoraNexusClient` 按记忆库、心智模型、指令和记忆等功能提供 API 命名空间。使用 `source_query` 指定心智模型需要回答的问题；创建或刷新心智模型可能调用已配置的 LLM。

:::caution 版本兼容性
下方 `mental_models.create(..., source_query=...)` 命名空间示例依赖**尚未发布**的当前源码修复。已发布的 v1.0.0 `memoranexus-all` wheel 中，`mental_models.create` 和 `mental_models.update` 封装会向底层传入已失效的 `content` 参数，与 v1.0.0 SDK 一起使用会报错。使用已发布 wheel 时，请直接调用 `embedded.create_mental_model(..., source_query=...)` 和 `embedded.update_mental_model(..., source_query=...)`，或自行构建修复后的源码。旧版第三个位置参数名为 `content`，不能把它当成兼容的现成摘要；`source_query` 是用于生成心智模型的问题。
:::

:::caution 示例数据与清理
以下示例使用随机 Profile 和记忆库 ID，降低与已有数据冲突的风险。所有调用完成后可以选择执行注释中的清理命令；删除前请确认 ID 指向本次示例，且不再需要其中的数据。
:::

```python
from memoranexus import MemoraNexusEmbedded
import os
import uuid

example_id = f"example-{uuid.uuid4().hex[:12]}"
embedded = MemoraNexusEmbedded(
    profile=example_id,
    llm_provider="openai",
    llm_api_key=os.environ["OPENAI_API_KEY"],
)

# Bank management
embedded.banks.create(bank_id=example_id, name="Example Bank", mission="Help users")
embedded.banks.set_mission(bank_id=example_id, mission="Updated mission")

# Core operations
embedded.retain(bank_id=example_id, content="Alice prefers dark mode.")
results = embedded.recall(bank_id=example_id, query="What does Alice prefer?")

# Mental models
embedded.mental_models.create(
    bank_id=example_id,
    name="User Preferences",
    source_query="What are Alice's interface preferences?"
)
models = embedded.mental_models.list(bank_id=example_id)

# Directives
embedded.directives.create(
    bank_id=example_id,
    name="Response Style",
    content="Be concise and friendly"
)
directives = embedded.directives.list(bank_id=example_id)

# List memories
memories = embedded.memories.list(bank_id=example_id, type="world", limit=50)
```

通过 API 命名空间调用时，客户端会在每次请求前确保守护进程正在运行，因此可以处理守护进程意外退出后的重启；直接访问底层客户端则没有这一层保障：

```python
# GOOD - Uses API namespace (daemon restarts handled)
embedded.banks.create(bank_id=example_id, name="Example Bank")

# Direct client access does not handle daemon restarts automatically.
client = embedded.client
client.create_bank(bank_id=example_id, name="Example Bank")

# Optional cleanup, after all examples: delete only the randomly named bank.
# embedded.banks.delete(bank_id=example_id)
# embedded.close(stop_daemon=True)
```

Retain、Recall、Reflect 的方法及选项不因客户端获取方式不同而改变。完整参考请查看 [Python 客户端](./python.mdx)。
