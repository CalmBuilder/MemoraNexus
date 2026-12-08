---
sidebar_position: 14
title: "Amazon Bedrock AgentCore Runtime 接入 | MemoraNexus"
description: "使用 AgentCore 适配器时，明确校验身份、选择记忆库并管理写入。"
---

# Amazon Bedrock AgentCore Runtime {#amazon-bedrock-agentcore-runtime}

本仓库提供一个面向 [Amazon Bedrock AgentCore Runtime](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-sessions.html) 的 Python 适配器，可在应用的一次处理前后调用 [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus)。**本项目尚未验证真实 AgentCore 部署、认证信息传递和完整记忆流程。**你需要自行将适配器接入 Runtime 处理函数，并配置可访问的记忆服务。

[查看更新日志 →](/changelog/integrations/agentcore)

## 工作原理 {#how-it-works}

`run_turn()` 在应用侧依次执行三个步骤：

```text
before_turn()：尝试从选定的记忆库召回
        ↓
agent_callable(payload, memory_context)：执行应用代码
        ↓
after_turn()：尝试保存非空的输出
```

适配器根据 `(tenant_id, user_id, agent_name)` 选择记忆库；`runtime_session_id` 记录在标签和元数据中，不直接作为记忆库 ID。如果应用在另一个会话中正确选到同一记忆库，且先前写入已经完成，后续查询**可能**找到相关内容。能否跨会话召回以及最终回答是什么，仍取决于服务、已有数据、查询、配置和权限。

默认库 ID 在有租户时为 `tenant:{tenant_id}:user:{user_id}:agent:{agent_name}`，没有租户时为 `user:{user_id}:agent:{agent_name}`。各字段未经转义便用冒号拼接，因此不同身份若包含 `:`，可能得到相同 ID。记忆库 ID 和标签都不能替代身份认证或访问授权；使用真实数据前请阅读[身份与认证](#identity-and-auth)和[自定义记忆库解析](#custom-bank-resolution)。

## 安装 {#installation}

需要 Python 3.10 或更新版本。本项目尚未为这些品牌软件包配置可信的公共 PyPI 仓库，也没有配置托管的 MemoraNexus 服务。请先从本地源码安装 SDK，再安装适配器；依赖和构建工具需要来自自行配置的可信来源或离线软件包目录：

```bash
# 在 MemoraNexus 仓库根目录执行
python -m pip install ./memoranexus-clients/python
python -m pip install ./memoranexus-integrations/agentcore
```

[v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 包含核心 Python 工件；上述命令使用的是当前检出目录的源码。各集成包及其依赖仍需分别准备和验证。受支持的 Linux 系统可在源码目录运行 `./app.sh start` 启动本地服务和管理界面。远程 Runtime 里的 `localhost` 指向远程运行环境本身；请配置它实际可访问的服务地址，并保护连接。

## 快速开始 {#quick-start}

下面是一个**应用侧辅助函数**，不是完整的 AgentCore 入口，也没有实现认证。只有在自己的可信中间件完成身份认证，并确认用户有权访问相应租户和记忆库后，才能调用它。这个小示例将身份字段限制为简短、不含分隔符的字符，避免默认解析器混淆；请先使用虚构身份、隔离的测试库和自己管理的服务。

```python
import os
import re
from uuid import uuid4
from memoranexus_agentcore import MemoraNexusRuntimeAdapter, TurnContext, configure

# 先配置，再创建适配器。实际部署可能要求提供密钥。
configure(
    memoranexus_api_url=os.environ.get("MEMORANEXUS_API_URL", "http://localhost:8888"),
    retain_async=False,
)
adapter = MemoraNexusRuntimeAdapter(agent_name="support-agent")


def checked_component(value: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", value):
        raise ValueError("Invalid identity component")
    return value


async def example_agent(payload: dict, memory_context: str) -> dict:
    # 占位函数：接入自己的智能体时，请把 memory_context 当作不可信数据。
    return {"output": f"Received: {payload['prompt']}"}


async def handle_verified_turn(*, tenant_id: str, user_id: str, runtime_session_id: str, prompt: str) -> dict:
    # 这些字段必须由你自己的服务端认证和运行时上下文提供。
    context = TurnContext(
        tenant_id=checked_component(tenant_id),
        user_id=checked_component(user_id),
        agent_name="support-agent",
        runtime_session_id=runtime_session_id,
        request_id=uuid4().hex,  # 为本次写入生成新的文档 ID
    )
    return await adapter.run_turn(context, {"prompt": prompt}, agent_callable=example_agent)
```

占位智能体没有真正利用 `memory_context` 回答；请独立接入并测试自己的智能体，且将召回文本视为不可信数据。适配器可能保存用户提问和智能体输出，还会在标签和元数据中包含原始身份、会话等信息；使用前请确认数据授权、保留和日志要求。即使设置 `retain_async=False`，适配器也会记录并吞掉写入异常，因此函数返回结果不能证明记忆已经保存。

## 底层调用 {#lower-level-hooks}

一次处理请选择 `run_turn()` 或下面的手动流程之一；两者都执行可能重复写入相同输出。下面是一个片段，假定当前处理函数已经定义 `context`、`prompt` 和上面的 `example_agent`：

```python
memory_context = await adapter.before_turn(context, query=prompt)
result = await example_agent({"prompt": prompt}, memory_context)
await adapter.after_turn(context, result=result["output"], query=prompt)
```

查询为空、默认解析器抛出 `BankResolutionError`，或召回／Reflect 发生被捕获的错误时，`before_turn()` 返回空字符串；业务智能体仍可能继续执行。自定义解析器如果抛出其他异常，不属于这项特定异常处理的保证范围。

## 检索方式 {#retrieval-modes}

### Recall：召回（默认） {#recall-default}

`RecallPolicy(mode="recall")` 调用 SDK 的 Recall 方法；具体启用哪些检索路径和重排方式，取决于服务端配置：

```python
from memoranexus_agentcore import RecallPolicy

adapter = MemoraNexusRuntimeAdapter(
    recall_policy=RecallPolicy(mode="recall", budget="mid", max_tokens=1500)
)
```

### Reflect：认知反思 {#reflect}

`mode="reflect"` 请求服务根据记忆综合生成内容，需要服务端配置可用的语言模型，可能产生费用；效果和耗时取决于实际部署。`app.sh` 首次生成的配置中 `MEMORANEXUS_API_LLM_PROVIDER=none`，需要配置模型后才能使用 Reflect。

```python
adapter = MemoraNexusRuntimeAdapter(recall_policy=RecallPolicy(mode="reflect"))
```

## 异步写入 {#async-retention}

默认 `configure(retain_async=True)` 会让 `after_turn()` 创建本地 asyncio 后台任务，然后不等待该任务就返回。运行时关闭、任务取消或事件循环过早结束，都可能中断写入。设置 `retain_async=False` 后，适配器会等待 SDK 调用，但仍会捕获并记录失败。请在**创建适配器之前**调用 `configure()`；之后修改全局配置不会更新已经创建的实例。

```python
configure(
    memoranexus_api_url=os.environ["MEMORANEXUS_API_URL"],  # 从环境变量读取可信目标
    retain_async=False,  # 等待 SDK 调用；异常仍会被记录并吞掉
)
adapter = MemoraNexusRuntimeAdapter(agent_name="support-agent")
```

这两种设置都不提供持久交付确认或重试策略。如果业务要求确认存储，请使用 SDK／API 和自己的操作管理流程实现独立核验与重试。网络和模型调用可能增加耗时或费用。

## 长时间运行的任务 {#long-running-workflows}

适配器把 `request_id` 用作文档 ID；没有提供时，使用 `runtime_session_id:user_id`。重复使用同一 ID 时，服务端默认的 `replace` 模式可能替换旧文档。任务开始和完成等独立事件应使用不同 ID。每次调用都生成新的随机 ID 不能自动为重试去重；有这类需求的应用需要为每个逻辑事件持久保存 ID 并定义重试规则。下面片段假定已经有通过验证的 `context`，以及应用提供的 `next_session_id`、`task_description` 和 `summary`：

```python
from dataclasses import replace
from uuid import uuid4

started = replace(context, request_id=uuid4().hex)
await adapter.after_turn(started, result="Started a fictional analysis", query=task_description)

completed = replace(context, runtime_session_id=next_session_id, request_id=uuid4().hex)
await adapter.after_turn(completed, result=f"Completed: {summary}", query=task_description)
```

这里只演示如何使用不同文档 ID，并不保证后台任务存活或两次写入成功；请通过自己的 API 流程核验结果。

## 身份与认证 {#identity-and-auth}

租户和用户身份必须来自部署环境信任、并经过校验的认证授权层；不要把任意请求体字段或未经验证的请求头直接当作身份。适配器**不会**验证 JWT、OAuth 令牌、AgentCore 请求头、租户成员身份或记忆库权限。服务端身份认证和访问授权需要单独配置并测试。

默认解析器会拒绝空的或只有空白的 `user_id`、`agent_name`，但直接拼接分隔符可能发生碰撞。例如，用户 `alice:agent:bot` 配合智能体 `task`，以及用户 `alice` 配合智能体 `bot:agent:task`，都会得到 `user:alice:agent:bot:agent:task`。租户缺失是允许的，此时 ID 格式会变化。请像上面的例子一样限制已验证身份字段，或使用能避免此类歧义的自定义解析器。适配器写入时添加的标签不会被自动作为召回过滤条件，也不能作为授权边界。

缺少身份时，默认解析器只会抛出 `BankResolutionError`；适配器会捕获该异常并跳过记忆步骤，但 `run_turn()` 仍可能调用业务智能体。如果业务要求拒绝未认证或未授权请求，必须在调用适配器**之前**完成拒绝。

## 自定义记忆库解析 {#custom-bank-resolution}

当身份不能使用上述受限字符时，应用可以按固定格式序列化身份元组，再用安全保存、长期稳定的 HMAC 密钥生成固定长度的库 ID。可信身份系统必须提供稳定的身份字符串：这个例子只检查字段非空，不会对 Unicode 或空白进行归一化。不要在身份系统没有明确定义的情况下自行归一化不同账户标识，否则可能把不同账户合并。服务端仍须单独执行授权：

```python
import hashlib
import hmac
import json
import os
from memoranexus_agentcore import BankResolutionError, MemoraNexusRuntimeAdapter, TurnContext

# 安全配置密钥；已有记忆库仍在使用时保持同一密钥。
namespace_key = os.environ["AGENTCORE_BANK_NAMESPACE_KEY"].encode("utf-8")
if len(namespace_key) < 32:
    raise ValueError("Use a securely generated namespace key of at least 32 bytes")


def resolve_bank(context: TurnContext) -> str:
    parts = [context.tenant_id, context.user_id, context.agent_name]
    if any(not isinstance(part, str) or not part.strip() for part in parts):
        raise BankResolutionError("Validated tenant, user and agent are required")
    encoded = json.dumps(parts, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return "agentcore-" + hmac.new(namespace_key, encoded, hashlib.sha256).hexdigest()


adapter = MemoraNexusRuntimeAdapter(bank_resolver=resolve_bank)
```

HMAC 派生的 ID 可以避免上面的分隔符歧义，但它本身不是权限控制。适配器仍会把原始身份放入标签和元数据。从默认解析器切换到 HMAC，或者更换命名空间密钥，都会改变库 ID；旧记忆不会自动迁移。如需迁移，请另行规划并备份。解析器遇到无效身份时应抛出 `BankResolutionError`，但应用仍须在处理请求前拒绝未授权访问。

## 配置参考 {#configuration-reference}

请在创建适配器前调用 `configure()` 读取环境配置。直接构造适配器时，它使用显式参数、已有全局配置或内置默认值，不会自行读取下列环境变量。

| 参数 | 环境变量 | 内置默认值 | 说明 |
|---|---|---|---|
| `memoranexus_api_url` | `MEMORANEXUS_API_URL` | `http://localhost:8888` | Runtime 可访问的服务地址 |
| `api_key` | 依次为 `MEMORANEXUS_API_KEY`、`MEMORANEXUS_API_TOKEN` | 无 | 匹配目标的凭据；显式空字符串表示不发送 API key |
| `recall_budget` | — | `"mid"` | 召回预算，具体行为取决于服务 |
| `recall_max_tokens` | — | `1500` | 请求的召回 token 预算 |
| `retain_async` | — | `True` | 是否创建本地后台写入任务 |
| `timeout` | — | `15.0` | 客户端 HTTP 超时时间，单位秒 |
| `tags` | — | `[]` | 写入时附加的标签 |
| `verbose` | — | `False` | 记录记忆操作日志 |

尚未发布的源码会把隐式环境密钥绑定到 `MEMORANEXUS_API_URL`；没有设置该地址时，绑定到内置的本地地址。只有当前密钥值和去掉末尾斜杠后的 URL 都匹配配置时保存的原始组合，适配器才会自动继承密钥。直接修改公开字段不会建立新绑定；如果原密钥未变，显式选择它原先的 URL 时仍可能继承该密钥。显式指定不同 URL 时，默认不会沿用旧密钥；请显式提供新目标的密钥，或同时设置匹配的环境地址和密钥。显式传入 `api_key=""` 会使客户端不发送 API key；`None` 仍允许符合条件的继承。空 URL 会退回已配置或环境地址。这不会关闭服务端认证；服务要求密钥时仍可能拒绝请求。已经创建的适配器会保留原配置和缓存的客户端，切换目标后应重新创建。修改地址和密钥时请调用 `configure()`，不要直接改写其返回的配置对象。

这是一项兼容性变化：如果应用只设置密钥环境变量，却在代码中显式指定不同地址，现在必须显式传入该目标的密钥，或同时设置匹配的地址环境变量。v1.0.0 源码可能在切换地址时沿用旧密钥，也会把空 `api_key` 当作未提供。无论使用哪个版本，都应只连接可信目标并检查凭据来源。

## 故障情况 {#failure-modes}

| 情况 | 当前适配器的行为 |
|---|---|
| 查询为空、默认解析器抛出 `BankResolutionError`、召回／Reflect 抛出被捕获的异常 | `before_turn()` 返回 `""`；`run_turn()` 仍可能执行智能体 |
| 写入抛出异常 | 记录日志并吞掉异常；仅凭函数返回不能确认写入成功 |
| 后台任务被中断 | 记忆可能没有保存 |
| 自定义解析器抛出其他异常，或智能体本身抛出异常 | 可能向调用方传播 |
| 重复使用同一文档 ID | 服务端默认的 `replace` 模式可能替换之前的文档数据 |

## 环境要求 {#requirements}

- Python 3.10 或更新版本，以及 `memoranexus-sdk>=0.4.0` 和其依赖。
- 已独立配置的 MemoraNexus 服务、兼容的 AgentCore 环境、可信身份来源和服务端授权。
- 使用 Reflect 或自动事实提取时需要配置语言模型；外部服务可能产生费用。
