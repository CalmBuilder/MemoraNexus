---
sidebar_position: 13
title: "Composio 持久记忆接入指南 | MemoraNexus"
description: "为 Composio 配置 MemoraNexus 记忆工具，了解记忆库选择与访问权限边界。"
---

# Composio {#composio}

本项目源码提供一个适配器，尝试将 MemoraNexus 的 Retain（记忆写入）、Recall（记忆召回）和 Reflect（认知反思）注册为进程内的 [Composio](https://composio.dev) 自定义工具。本项目尚未验证真实 Composio 客户端的安装和端到端流程；请在隔离的测试环境中自行验证 Composio SDK 版本、凭据、工具注册和调用。

适配器根据调用上下文选择记忆库 ID。**选择记忆库不等于身份认证、访问授权或租户隔离。**应用必须先验证调用者身份、确认其允许使用的记忆库，并由 MemoraNexus 服务端执行访问控制。不要信任不可信请求中任意提供的 `user_id`。目前没有配置 MemoraNexus 托管云服务或公开的软件包仓库。

[查看更新日志 →](/changelog/integrations/composio)

## 功能 {#features}

- 使用 `composio.experimental.tool()` 为 Composio 会话注册选定的工具。
- 优先使用有效的 `ctx.user_id` 作为记忆库 ID；该值缺失或为空时可能使用 `default_bank`。
- Retain 用于保存记忆，Recall 用于检索，Reflect 让模型根据记忆生成回答。实际调用可能失败，也可能根据服务端配置产生模型费用。
- 可以传入已有客户端，或传入地址和可选 API 密钥；`configure()` 可保存当前进程内的默认配置。

## 安装 {#installation}

在仓库根目录下，把当前源码中的 SDK 和适配器安装到 Python 环境。下面是从源码安装的示例，不表示该适配器已发布到公开软件包仓库：

```bash
python -m pip install -e ./memoranexus-clients/python -e ./memoranexus-integrations/composio
```

安装时还需从可信来源取得第三方依赖，包括 `composio>=0.13.1,<1` 和 `pydantic>=2`。请使用自己运行、可以访问的 MemoraNexus 服务；在支持的 Linux 系统上，可在源码目录执行 `./app.sh start` 启动本地服务。`app.sh` 初始的 LLM 提供方是 `none`；使用 Reflect 前需要配置可用模型。

## 快速开始 {#quick-start}

请使用隔离的测试服务和经过授权的测试账号。示例生成新的会话 ID，以减少名称冲突。创建 Composio 会话可能访问 Composio；调用工具可能向 MemoraNexus 写入数据或调用模型。示例不会自动清理创建的资源。

```python
import os
from uuid import uuid4

from composio import Composio
from memoranexus_client import MemoraNexus
from memoranexus_composio import register_memoranexus_tools

composio = Composio(api_key=os.environ["COMPOSIO_API_KEY"])
test_user_id = f"composio-demo-{uuid4().hex}"
print("Example session and bank ID:", test_user_id)

client = MemoraNexus(
    base_url=os.environ.get("MEMORANEXUS_API_URL", "http://localhost:8888"),
    api_key=os.environ.get("MEMORANEXUS_API_KEY") or None,
)
tools = register_memoranexus_tools(
    composio,
    client=client,
    default_bank="",  # do not inherit a previously configured fallback
    enable_reflect=False,
)

session = composio.create(
    user_id=test_user_id,
    experimental={"custom_tools": tools},
)
# Supply session.tools() to an agent only after verifying the installed Composio SDK.
```

上面的代码向客户端明确传入 `MEMORANEXUS_API_KEY`。如果直接向注册函数传地址，该函数本身不会自动读取这个环境变量；而调用 `configure()` 时，省略 `api_key` 参数会读取该环境变量。只有当你的服务要求认证时才需要 MemoraNexus API 密钥；Composio 凭据需要另外配置。

**凭据范围和版本边界：**当前尚未发布的源码修复只在目标地址与 `configure()` 的地址去掉末尾斜杠后相同时继承其密钥。显式指定其他地址时不会继承旧密钥；如果新地址需要密钥，应明确传入它自己的密钥。显式设置 `api_key=""` 会禁用继承。这会改变原有兼容行为：以前依赖跨地址复用密钥的调用必须显式传入；除末尾斜杠以外的地址写法差异也会被视为不同目标。

`configure(api_key=None)` 即使指定新地址，仍会读取 `MEMORANEXUS_API_KEY` 环境变量。请确认环境变量中的密钥属于该地址，或者使用 `configure(api_key="")` 禁止读取。显式提供的 `client` 仍然优先。v1.0.0 源码早于此修复，可能把旧密钥发送到另一个显式地址，即使注册时传入 `api_key=""` 也是如此。使用旧版本且不应发送凭据时，请单独构造并传入 `client=MemoraNexus(base_url=..., api_key=None)`。该修复尚未发布，也没有用真实 Composio 客户端验证。

适配器调用的是同步 SDK 方法。如果在已有 asyncio 事件循环运行的线程中直接调用，同步封装可能失败；请把同步调用安排到适当的非事件循环执行环境，并验证客户端实际如何调度。本项目尚未测试真实 Composio 的调度方式。

## 记忆库如何选择 {#bank-selection}

每次调用时，适配器按以下顺序选择第一个非空值：

1. Composio 调用上下文提供的 `ctx.user_id`。
2. 注册时传入的 `default_bank`；没有显式指定时，使用已配置的默认记忆库。

两者均不可用时会抛出 `MemoraNexusError`。注册时传入 `default_bank=None` 会继承 `configure()` 中已有的默认库；显式传入空字符串会阻止继承，并被视为没有可用默认库。因此，多个没有用户 ID 的调用可能进入同一个默认库。面向多用户的系统应避免共享默认库，在调用前验证用户和所选记忆库，并在服务端执行同样的授权边界。标签也不能代替访问控制。

在每组已注册工具中，某个记忆库首次执行 Retain 时，适配器会调用 `create_bank(bank_id=bank, name=bank)`。当前服务端会创建或更新同名库，所以已有库的显示名称可能被改成其 ID。适配器会捕获建库异常，即使失败也会缓存该 ID，随后仍尝试 Retain。示例请使用隔离服务和唯一 ID；启用写入前要确认实际目标库与权限。Recall 和 Reflect 不会调用这个建库辅助方法。

### 自托管（本地开发） {#self-hosting-local-development}

下面沿用快速开始中的 `composio`、`client` 和 `os` 变量。请配置运行工具的进程实际能够访问的 API 地址；`localhost` 指该进程所在的主机或容器，不一定是宿主机。可参考[安装指南](/developer/installation)部署自己的服务并配置认证。

```python
tools = register_memoranexus_tools(
    composio,
    client=client,
    default_bank="",
)
```

## 选择需要的工具 {#selecting-tools}

下面也沿用快速开始的变量。例如，在模型和访问控制验证完成前，可以先不启用 Reflect：

```python
tools = register_memoranexus_tools(
    composio,
    client=client,
    default_bank="",
    enable_retain=True,
    enable_recall=True,
    enable_reflect=False,
)
```

`tags` 会随 Retain 发送；`recall_tags` 和 `recall_tags_match` 只传给 Recall。**适配器调用 Reflect 时不会传入这些标签。**如果服务端的 Reflect 范围默认未过滤，启用 Reflect 可能访问所选记忆库中的其他记忆。请在服务端或应用中执行访问控制，标签过滤不是授权机制。尤其是 `any` 匹配也可能包含未打标签的记忆。

## 全局配置 {#global-configuration}

以下代码沿用快速开始中的 `composio` 变量。`configure()` 为当前整个进程保存默认值，不会配置服务端，也不会验证用户身份。在共享进程中，应避免在其他会话使用时修改全局配置。

```python
from memoranexus_composio import configure, register_memoranexus_tools

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key=os.environ.get("MEMORANEXUS_API_KEY") or None,
    default_bank=None,
    tags=["scope:demo"],
    recall_tags=["scope:demo"],
)

tools = register_memoranexus_tools(
    composio,
    default_bank="",
    budget="mid",
    max_tokens=4096,
    recall_tags_match="any_strict",
    enable_reflect=False,
)
```

当前实现中，注册函数自带的非空默认值 `budget`、`max_tokens` 和 `recall_tags_match` 会覆盖仅在 `configure()` 中设置的对应值。请在 `register_memoranexus_tools()` 中显式传入期望值。示例中的严格标签过滤只缩小 Recall 范围，不能作为安全边界。

如需手动准备提示词上下文，`memory_instructions(bank_id=..., client=...)` 会同步执行 Recall 并返回格式化文本。没有结果和 Recall 抛出异常都会得到空字符串；它不会自动注入上下文。Recall 之前解析客户端时出现的错误仍可能抛出 `MemoraNexusError`。

## 配置参考 {#configuration-reference}

### `register_memoranexus_tools()` {#register_memoranexus_tools}

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `composio` | 必填 | 提供 `experimental.tool` 的实例 |
| `client` | `None` | 已有客户端，优先于地址和密钥 |
| `memoranexus_api_url` | `None` | 显式指定的 API 地址或已配置地址 |
| `api_key` | `None` | 当前未发布修复中，仅相同目标继承配置密钥；空字符串禁用继承 |
| `default_bank` | `None` | `None` 继承已配置默认库；空字符串禁用默认库 |
| `budget` | `"mid"` | Recall 和 Reflect 的预算 |
| `max_tokens` | `4096` | Recall 的 token 预算，不传给 Reflect |
| `tags` | `None` | Retain 标签 |
| `recall_tags` | `None` | Recall 过滤条件，不传给 Reflect |
| `recall_tags_match` | `"any"` | Recall 的标签匹配方式 |
| `enable_retain`、`enable_recall`、`enable_reflect` | `True` | 选择要注册的工具 |

### `configure()` {#configure}

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `memoranexus_api_url` | `http://localhost:8888` | 保存在当前进程配置中的地址 |
| `api_key` | 如已设置则使用 `MEMORANEXUS_API_KEY` | 保存在当前进程配置中的密钥 |
| `default_bank` | `None` | 默认记忆库 ID |
| `budget`、`max_tokens`、`recall_tags_match` | `"mid"`、`4096`、`"any"` | 除非注册时显式传值，否则注册函数自身的默认值优先 |
| `tags`、`recall_tags` | `None` | 注册时未传入对应参数则使用这些默认值 |

## 运行要求 {#requirements}

- Python 3.10 或更高版本、`composio>=0.13.1,<1`、`pydantic>=2` 和本地 MemoraNexus Python SDK。
- 一个独立执行访问控制的 MemoraNexus API 服务。
- 兼容的 Composio 凭据与 SDK；本项目尚未验证真实第三方工具注册和端到端执行。
