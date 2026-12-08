---
title: "指南：使用 MemoraNexus 添加 Microsoft Agent Framework 内存"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, agent-framework, agents, memory]
description: "使用 memoranexus-agent-framework 上下文提供程序，通过 MemoraNexus 添加 Microsoft Agent Framework 内存，以便每次代理运行前都能回忆相关上下文，并在运行后保留对话。"
image: /img/guides/guide-agent-framework-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **包可用性：** MemoraNexus 品牌包目前尚未发布。本页上的包管理器安装命令仅为历史示例，在配置可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布说明的内容均描述了一个未经核实的历史工作流程。请使用您自行运营的服务器和凭据。


![指南：使用 MemoraNexus 添加 Microsoft Agent Framework 内存](/img/guides/guide-agent-framework-memory-with-memoranexus.svg)

如果您希望**使用 MemoraNexus 的 Microsoft Agent Framework 内存**，最简洁的设置方式是使用 `memoranexus-agent-framework` 上下文提供程序。您将一个 `MemoraNexusProvider` 传递给代理的 `context_providers`，从此之后，每次代理运行前都会将相关的记忆召回到代理上下文中，并在运行后保留对话。这使您的代理能够在多次运行之间拥有长期记忆和处理能力，而不是在会话之间遗忘所有内容。

这对于 Agent Framework 来说是一个很好的选择，因为该集成作为上下文提供程序接入——无需运行 MCP 服务器，也无需模型记住调用任何工具。Recall 和 retain 在框架的 `before_run` 和 `after_run` 钩子上自动发生，且均为尽力而为（best-effort），因此内存故障永远不会阻塞代理。

本指南将引导您完成安装提供程序、将其指向您的 MemoraNexus 后端、理解银行如何限定内存范围，以及快速验证流程，以便您可以确认内存确实在被使用。在工作时，请保持 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 在旁边。

<!-- truncate -->

> **快速答案**
>
> 1. `pip install memoranexus-agent-framework`。
> 2. 设置 `MEMORANEXUS_API_KEY`（云端）或传递 `memoranexus_api_url=`（自托管）。
> 3. 将 `MemoraNexusProvider(bank_id="user-123")` 添加到代理的 `context_providers` 中。
> 4. 正常运行代理 —— recall 和 retain 将在每次运行时自动发生。
> 5. 验证后续运行是否记住了早期运行存储的内容。

## 前提条件

在开始之前，请确保您具备：

- 一个可以添加上下文提供程序的 Microsoft Agent Framework 代理
- 一个您可操作的可达 MemoraNexus 服务器
- 一个 MemoraNexus API 密钥（云端）或自托管服务器 URL

## 步骤 1：安装提供程序

安装集成包。

```bash
pip install memoranexus-agent-framework
```

`memoranexus-agent-framework` 添加了一个 `MemoraNexusProvider`，您可以将其附加到代理上。它不会改变您构建或运行代理的方式——它会包装每次运行，以便在运行前后分别召回和保留内存。

## 步骤 2：将提供程序指向 MemoraNexus

对于 MemoraNexus Cloud，只需设置一次您的 API 密钥：

```bash
export MEMORANEXUS_API_KEY=your-memoranexus-key
```

然后将提供程序附加到您的代理：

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

对于自托管的 MemoraNexus 服务器，在本地运行一个并将提供程序指向它：

```bash
pip install memoranexus-all
export MEMORANEXUS_API_LLM_API_KEY=your-openai-key
memoranexus-api  # http://localhost:8888
```

```python
MemoraNexusProvider(bank_id="user-123", memoranexus_api_url="http://localhost:8888")
```

## 提供程序如何使用内存

由于提供程序接入了 Agent Framework 的运行生命周期，它在框架暴露的两个点上工作：

- **Recall (`before_run`):** 它查询 MemoraNexus 以获取与用户消息相关的记忆，并将其作为 `## Memories` 块注入代理指令中，以便模型在该次运行中看到它们。
- **Retain (`after_run`):** 当运行结束时，它保留用户输入加上代理响应，以便未来的运行基于这些内容进行构建。

这里没有 MCP，也没有模型必须记住调用的工具——recall 和 retain 是自动发生的。两者均为尽力而为，因此内存故障永远不会阻塞代理。

对于更低级别的行为，请参阅 [MemoraNexus 的 recall API](/developer/api/recall) 和 [MemoraNexus 的 retain API](/developer/api/retain)。

## 内存银行

记忆存储在 MemoraNexus **银行** 中，您可以通过 `bank_id` 选择范围——每个用户、代理或会话一个银行。在上面的示例中，`bank_id="user-123"` 为该用户提供了独立的内存存储。

该提供程序不仅接受 `bank_id`。`MemoraNexusProvider(bank_id, ...)` 还接受 `client`、`memoranexus_api_url`、`api_key`、`budget`（低/中/高）、`max_tokens`、`context`、`tags`、`recall_tags`、`recall_tags_match`、`mission`（使用事实提取人格创建银行）、`auto_recall`、`auto_retain` 和 `source_id`。您可以使用 `configure(...)` 设置进程级默认值。

有关完整选项列表，请参阅 [集成源代码](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/agent-framework)。

## 验证内存是否正常工作

一个好的测试序列是：

1. 将 `MemoraNexusProvider(bank_id="user-123")` 附加到代理
2. 运行代理并让它记录偏好或事实
3. 针对相同的 `bank_id` 再次运行代理
4. 询问关于早期事实的问题

例如：

- 第一次运行告诉代理“记住我更喜欢素食。”
- 第二次运行要求它“推荐一个食谱。”

如果第二次运行反映了早期的偏好，则设置正在正常工作。由于 retain 持久化到银行中，即使跨不同进程也能保持有效。

## 常见错误

### 在运行之间使用不同的 `bank_id`

内存是按 `bank_id` 限定的。如果第二次运行使用了不同的银行，它将无法 recall 第一次运行存储的内容。

### 期望模型调用工具

模型没有用于调用的内存工具。Recall 和 retain 在运行钩子上自动发生——您只需附加提供程序即可。

### 忘记设置凭据

为云端设置 `MEMORANEXUS_API_KEY`，或者为自托管向提供程序传递 `memoranexus_api_url=`（如果需要则传递 `api_key=`）。

### 未将提供程序附加到代理

提供程序必须在代理的 `context_providers` 列表中。如果不附加就构建它，意味着不会运行 recall 或 retain。

## 常见问题

### 我需要 MemoraNexus Cloud 吗？

不需要。自托管的 MemoraNexus 服务器也可以工作——运行 `memoranexus-api` 并向提供程序传递 `memoranexus_api_url=`。

### 这会改变我构建代理的方式吗？

不会。您只需附加一个上下文提供程序并正常运行代理。没有 MCP 服务器，也没有模型必须调用的工具。

### 内存是如何限定的？

通过您传递给 `MemoraNexusProvider` 的 `bank_id` ——每个用户、代理或会话一个银行。

### 我可以关闭 recall 或 retain 吗？

可以。提供程序接受 `auto_recall` 和 `auto_retain` 选项，因此您可以独立控制每一项。

## 下一步

- 启动并保护您运营的服务器
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的 recall API](/developer/api/recall)
- 查看 [MemoraNexus 的 retain API](/developer/api/retain)
- 阅读 [Microsoft Agent Framework 集成文档](/sdks/integrations/agent-framework)
