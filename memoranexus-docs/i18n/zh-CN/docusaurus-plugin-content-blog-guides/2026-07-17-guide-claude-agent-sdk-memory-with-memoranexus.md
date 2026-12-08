---
title: "指南：使用 MemoraNexus 为 Claude Agent SDK 添加记忆功能"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, claude-agent-sdk, agents, memory]
description: "使用 memoranexus-claude-agent-sdk 包，通过 MemoraNexus 为 Claude Agent SDK 添加记忆功能，使代理在每一轮对话中都能回忆相关记忆并保留所学内容。"
image: /img/guides/guide-claude-agent-sdk-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **包可用性：** MemoraNexus 品牌的包目前尚未发布。本页面上的包管理器安装命令仅为历史示例，在配置了可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录启动服务器 `./app.sh start`。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云服务、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布的说明均描述了一个未经核实的历史工作流程。请使用您自行运营的服务器和凭据。


![指南：使用 MemoraNexus 为 Claude Agent SDK 添加记忆功能](/img/guides/guide-claude-agent-sdk-memory-with-memoranexus.svg)

如果您希望**通过 MemoraNexus 为 Claude Agent SDK 添加记忆功能**，`memoranexus-claude-agent-sdk` 包提供了两种向 Anthropic 的 Claude Agent SDK 添加持久长期记忆的方法。您可以将 retain（保留）/recall（回忆）/reflect（反思）暴露为 MCP 工具，让代理决定何时使用记忆；或者您可以设置钩子，在每轮对话前注入相关记忆并在之后保留对话内容——无需显式调用工具。

这非常适合 Claude Agent SDK，因为该 SDK 已经支持进程内 MCP 服务器和生命周期钩子。该包同时接入这两者：`create_memoranexus_server` 构建一个代理可以调用的 MCP 服务器，而 `create_memory_hooks` 构建自动回忆和保留记忆的钩子。通过 `bank_id`，每个代理或用户的记忆是隔离的，因此一个代理的记忆不会与另一个混淆。

本指南将逐步介绍如何安装该包、将其指向您的 MemoraNexus 后端、在工具和钩子方法之间进行选择，以及快速验证流程，以便您确认记忆功能确实在使用中。在工作时，请保持 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 在旁边备用。

<!-- truncate -->

> **快速答案**
>
> 1. `pip install memoranexus-claude-agent-sdk`。
> 2. 将 `memoranexus_api_url` 设置为您可访问的服务器，并且仅在需要时提供 `MEMORANEXUS_API_KEY`。
> 3. 使用 `create_memoranexus_server(bank_id="my-agent")` 构建服务器。
> 4. 将其作为 MCP 服务器传递给 `ClaudeAgentOptions`，或添加 `create_memory_hooks` 以实现自动记忆功能。
> 5. 验证后续轮次是否能回忆起早期轮次存储的内容。

## 前提条件

在开始之前，请确保您具备以下条件：

- 已安装并正常运行的 Claude Agent SDK（`claude-agent-sdk`）
- 您可访问的 MemoraNexus 服务器
- 用于将记忆范围限定给特定代理或用户的 `bank_id`

## 第 1 步：安装包

安装集成包。
```bash
pip install memoranexus-claude-agent-sdk
```
此操作添加了 `create_memoranexus_server`、`create_memory_hooks` 和 `configure` 辅助函数。它不会改变 Claude Agent SDK 的工作方式——它提供了一个进程内 MCP 服务器，以及你可以通过 `ClaudeAgentOptions` 附加的可选钩子。

## 步骤 2：将包指向 MemoraNexus

默认的 `http://localhost:8888` 是一个本地示例。请使用你的代理可以访问的端点；如果你的服务器需要令牌，请通过部署配置进行设置：
```bash
export MEMORANEXUS_API_KEY="your-api-key"
```
对于自托管的 MemoraNexus 服务器，在构建服务器时传入 URL：
```python
server = create_memoranexus_server(
    bank_id="my-agent",
    memoranexus_api_url="http://localhost:8888",
)
```
你还可以通过 `configure` 全局设置连接和默认配置：
```python
from memoranexus_claude_agent_sdk import configure

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key="your-api-key",
    budget="mid",
)
```
## 步骤 3：为智能体提供记忆工具

将 retain/recall/reflect 暴露为 MCP 工具，以便智能体可以决定何时使用记忆：
```python
from claude_agent_sdk import query, ClaudeAgentOptions
from memoranexus_claude_agent_sdk import create_memoranexus_server

server = create_memoranexus_server(
    bank_id="my-agent",
    memoranexus_api_url="http://localhost:8888",
)

async for msg in query(
    prompt="Remember that I prefer dark mode. Then check what you know about me.",
    options=ClaudeAgentOptions(
        mcp_servers={"memoranexus": server},
        allowed_tools=["mcp__memoranexus__*"],
    ),
):
    print(msg)
```
现在，智能体已具备 `retain`、`recall` 和 `reflect` 作为可用工具，并在其判断记忆相关时调用这些工具。

## 步骤 4：添加自动记忆钩子

如果你更希望不依赖智能体选择调用工具，可以添加钩子。它们会在每个提示之前召回相关记忆，并在每个会话之后保留结果，无需显式工具调用：
```python
from claude_agent_sdk import query, ClaudeAgentOptions
from memoranexus_claude_agent_sdk import create_memoranexus_server, create_memory_hooks

server = create_memoranexus_server(bank_id="my-agent", memoranexus_api_url="http://localhost:8888")
hooks = create_memory_hooks(bank_id="my-agent", memoranexus_api_url="http://localhost:8888")

async for msg in query(
    prompt="Help me refactor the auth module.",
    options=ClaudeAgentOptions(
        mcp_servers={"memoranexus": server},
        allowed_tools=["mcp__memoranexus__*"],
        hooks=hooks,
    ),
):
    print(msg)
```
你可以使用 `MemoryHookConfig` 来微调自动行为：
```python
from memoranexus_claude_agent_sdk import MemoryHookConfig, create_memory_hooks

hooks = create_memory_hooks(
    bank_id="my-agent",
    hook_config=MemoryHookConfig(
        auto_recall=True,           # inject memories before each prompt
        auto_retain=True,           # save results after each session
        retain_on_tools=["Bash"],   # also retain notable Bash outputs
        recall_max_results=5,       # max memories to inject
        retain_tags=["source:my-app"],
    ),
)
```
对于更低层的行为，请阅读 [MemoraNexus 的 recall API](/developer/api/recall) 和 [MemoraNexus 的 retain API](/developer/api/retain)。

## 你获得的内容：工具与钩子

该软件包提供了两条通往同一内存后端的路径：

- **工具（显式记忆）：** `retain`、`recall` 和 `reflect` 作为 MCP 工具暴露出来，当代理决定记忆相关时，它可以自行调用这些工具。
- **钩子（自动记忆）：** 在每个回合之前，相关的记忆会被注入到上下文中；在回合之后，对话内容会被保留，而无需代理调用工具。

你可以单独使用其中一种，也可以同时使用两者——工具和钩子共享同一个 `bank_id`，因此一条路径存储的内容，另一条路径可以召回。

## 每个代理的记忆库

内存的作用域由你传递的 `bank_id` 决定。为每个代理或用户分配一个独立的库以保持其记忆隔离，并在会话之间重用相同的库，从而使记忆随时间持久化。

如果你希望多个代理共享一个库，请将它们指向同一个 `bank_id`。有关所有配置选项的完整列表，请参阅 [软件包 README](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/claude-agent-sdk)。

## 验证记忆是否正常工作

一个好的测试序列是：

1. 运行一个存储事实的查询，例如 `"Remember that I prefer dark mode."`
2. 让代理保留它（通过 retain 工具或自动保留钩子）
3. 在同一个库中运行第二个查询，例如 `"What do you know about me?"`
4. 确认代理召回了之前的那个事实

如果第二个回合展示了第一个回合中存储的事实，则说明设置正在正常工作。

## 常见错误

### 忘记允许使用工具

这些工具位于 `mcp__memoranexus__*` 命名空间下。如果你注册了服务器但未在 `allowed_tools` 中包含该模式，代理将无法调用 retain/recall/reflect。

### 在会话之间更改 bank_id

内存是按 `bank_id` 作用域的。如果你在第二次运行时使用了不同的库，它将无法召回第一次运行所存储的内容。

### 期望有钩子但未注册它们

仅添加 `create_memoranexus_server` 会给代理提供工具，而不是自动记忆。如果你希望自动进行 recall 和 retain，请将 `create_memory_hooks(...)` 传递给 `hooks=`。

### 指向错误的后端

默认情况下，该软件包针对 MemoraNexus Cloud。对于自托管服务器，请设置 `memoranexus_api_url`（或 `configure(...)`），以便 retain 和 recall 能够访问你的部署。

## 常见问题

### 我需要 MemoraNexus Cloud 吗？

不需要。自托管的 MemoraNexus 服务器也可以工作——将 `memoranexus_api_url` 传递给 `create_memoranexus_server`（或 `configure`），指向你的部署即可。

### 我应该使用工具还是钩子？

如果你希望代理自行决定何时使用记忆，请使用工具；如果你希望每个回合都自动进行 recall 和 retain，请使用钩子。你可以将两者一起使用，并共享同一个 `bank_id`。

### 内存是如何作用域的？

按 `bank_id` 作用域。为每个代理或用户分配一个独立的库以保持记忆隔离，或者让应该共享记忆的代理共享一个库。

### 我可以微调自动行为吗？

可以。向 `create_memory_hooks` 传递一个 `MemoryHookConfig`，以控制自动召回、自动保留、哪些工具输出需要保留、注入多少记忆以及保留标签。

## 下一步

- 启动并保护你自己运营的服务器
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查阅 [MemoraNexus 的 recall API](/developer/api/recall)
- 查阅 [MemoraNexus 的 retain API](/developer/api/retain)
- 阅读 [Claude Agent SDK 集成文档](/sdks/integrations/claude-agent-sdk)
