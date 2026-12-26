---
sidebar_position: 8
title: "Microsoft Agent Framework 接入 MemoraNexus 持久记忆"
description: "通过上下文提供器，在 Microsoft Agent Framework 中按需召回和保存记忆。"
---

> **软件包与部署：** [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 提供 Python wheel 和源码包；本项目尚未配置公开 PyPI、npm 或托管云。下面的包管理命令需要你自行提供可信的软件源或本地构建产物。支持的 Linux 环境可从源码目录使用 `./app.sh start` 启动服务。

# Microsoft Agent Framework {#microsoft-agent-framework}

[查看更新日志](/changelog/integrations/agent-framework)

本集成将 [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) 的上下文提供器连接到 [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus)。框架调用钩子时，提供器可以在运行前尝试召回相关记忆，在运行后尝试保存对话；此路径不依赖 MCP 工具选择。

:::warning 验证与数据范围
本页依据当前源码整理，尚未在真实 Microsoft Agent Framework 服务与模型上完成端到端验证。模型调用可能产生费用。示例使用固定的 `user-123` 记忆库，运行前请改为你有权使用的一次性测试库；记忆库名称和标签不能代替身份认证或授权。
:::

## 快速开始 {#quick-start}

:::note 部署
没有配置 MemoraNexus 托管服务或注册入口。请使用自己运行的服务，并在需要时配置对应凭据。
:::

下面的安装命令是历史示例，需要可信软件源中确实提供相应包；请先核对包来源和版本。

```bash
pip install memoranexus-agent-framework
export MEMORANEXUS_API_KEY=your-memoranexus-key
```

下面展示了框架钩子的调用方式。`await` 需要放在异步函数中执行；OpenAI 客户端还需自行配置服务、模型与凭据。示例属于用法说明，结果取决于实际框架和服务配置。

```python
from agent_framework.openai import OpenAIChatClient
from memoranexus_agent_framework import MemoraNexusProvider

agent = OpenAIChatClient().as_agent(
    name="assistant",
    instructions="You are a helpful assistant.",
    context_providers=[MemoraNexusProvider(bank_id="user-123")],
)

session = agent.create_session()
await agent.run("Remember that I prefer vegetarian food.", session=session)
await agent.run("Suggest a recipe.", session=session)  # recalls the preference
```

## 工作原理 {#how-it-works}

| 钩子 | 当前源码中的行为 |
| --- | --- |
| `before_run` | 从本轮输入构造查询，尝试 Recall；有结果时将其加入智能体指令。 |
| `after_run` | 从输入和响应构造对话文本，尝试通过 Retain 写入记忆库。 |

两个钩子可分别通过 `auto_recall` 和 `auto_retain` 关闭。空输入可能不会触发对应操作。建库与召回请求失败会写入调试日志，保存失败会记录警告，但构造输入或注入上下文等其他步骤的异常仍可能向外传播。智能体正常回复也不代表记忆一定已写入或召回，应检查目标库、文档和请求日志。召回文本会注入智能体指令：请将记忆视为不可信数据，限制写入权限，并在应用侧做好授权与提示注入防护。

### 按用户选择记忆库 {#one-bank-per-user}

`bank_id` 可以是固定库名，也可以传入函数，例如 `lambda session, state: f"user-{state['user_id']}"`。请从经过认证的会话读取用户标识，并确保同一轮内标识稳定。开启 `session_tag=True` 后，有会话 ID 的写入会带上 `session:<session_id>` 标签。访问权限仍由服务端校验。

自动保存根据会话 ID 和本轮文本生成文档 ID。重复提交相同内容会复用同一份文档。默认的 `retain_async=True` 只等待服务器接收任务，内容可能要稍后才能召回。需要紧接着查询时，请使用 `retain_async=False`。

### 记忆工具 {#memory-tools}

设置 `enable_tools=True` 后，智能体可以调用绑定到本轮记忆库的 `memoranexus_retain`、`memoranexus_recall` 和 `memoranexus_reflect`。如只需要工具，可关闭两个自动钩子。

## 配置 {#configuration}

`MemoraNexusProvider(bank_id, ...)` 支持 `client`、`memoranexus_api_url`、`api_key`、`budget`、`max_tokens`、`tags`、`recall_tags`、`mission` 等参数，也可以通过 `configure(...)` 设置进程级默认值。启用 `mission` 时，每个库的首次操作可能调用创建或更新记忆库，请先核对库 ID 和权限。即使初始化尝试失败，该提供器实例也会将其标记为已完成，不会自动重试；重试前请检查日志和目标库。

:::warning 地址与凭据
如果没有传入预先构造的客户端，地址来自显式参数、`configure(...)` 或默认的 `http://localhost:8888`；本集成不读取 `MEMORANEXUS_API_URL`。当前客户端解析逻辑会分别选择 URL 和密钥：更改 URL 时，即使未为新地址提供密钥，仍可能沿用全局配置或 `MEMORANEXUS_API_KEY` 环境变量中的密钥。请确认密钥属于目标服务；如需明确控制凭据，可自行构造客户端并通过 `client=` 传入。不要把生产密钥写入文档或示例代码。
:::

默认标签匹配方式可能包含无标签记忆；如果需要限制检索范围，请了解并选择适合的严格匹配方式，并在服务端单独实施授权。

## 自行部署 {#self-hosting}

在支持的 Linux 环境中，可从本项目根目录执行 `./app.sh start`。以下包管理命令保留为历史资料，需要先确认可信软件源和运行环境：

```bash
pip install memoranexus-all
export MEMORANEXUS_API_LLM_API_KEY=your-openai-key
memoranexus-api  # http://localhost:8888
```

连接自行维护的服务时，设置实际可访问的地址，并根据服务要求传入凭据：

```python
MemoraNexusProvider(bank_id="user-123", memoranexus_api_url="http://localhost:8888")
```

完整接口请参考[集成源码](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/agent-framework)。
