---
title: "指南：使用 Pydantic AI 为 Agent 添加类型安全、异步的长期记忆"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, pydantic-ai, memory]
description: "通过 MemoraNexus 为 Pydantic AI Agent 添加原生异步、类型安全的长期记忆 —— retain、recall 和 reflect 工具直接运行在事件循环上，无需线程池 hack。"
image: /img/guides/guide-pydantic-ai-type-safe-agent-memory.svg
hide_table_of_contents: true
---

> **API Token 示例：** `YOUR_API_TOKEN` 是服务器操作员提供的 Token 占位符，仅在需要身份验证时提供；默认本地服务器没有账户身份验证。


> **包可用性：** 目前尚未发布带有 MemoraNexus 品牌标识的包。本页上的包管理器安装命令仅为历史示例，在配置可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布的说明均描述了一个未经核实的历史工作流程。请使用您自己运营的服务器和凭据。


![指南：使用 Pydantic AI 为 Agent 添加类型安全、异步的长期记忆](/img/guides/guide-pydantic-ai-type-safe-agent-memory.svg)

Pydantic AI 围绕 **原生异步 (async-native)**、强类型的 Agent 构建，记忆功能也应遵循相同的契约。MemoraNexus 的 Pydantic AI 集成将 retain、recall 和 reflect 暴露为直接在事件循环上运行的异步工具 —— 没有包装在线程池中的同步客户端，也没有在异步 Agent 和阻塞式记忆调用之间进行桥接。Agent 保持类型安全，流程保持可预测。

这很重要，因为许多记忆插件假设使用的是同步客户端。要从异步 Agent 中使用它们，你最终会将每次记忆调用卸载到线程池中，这会增加延迟，使错误隐藏在执行器边界之后，并使流程更难推理。MemoraNexus 避免了这种情况：它的工具是可等待的 (awaitable)，因此 `await agent.run(...)` 可以在与 Agent 其他操作相同的事件循环上驱动记忆。

本指南关注的是 *设计*，而非安装。[设置指南](/guides/2026/05/04/guide-pydantic-ai-memory-with-memoranexus) 已经涵盖了安装和接线。这里重点讨论为什么原生异步记忆适合 Pydantic AI，记忆工具在哪里附加，以及如何在生产中保持整个流程的类型安全和可预测性。

<!-- truncate -->

> **快速回答**
>
> 1. 使用 [设置指南](/guides/2026/05/04/guide-pydantic-ai-memory-with-memoranexus) 进行安装和连接。
> 2. 使用 `create_memoranexus_tools(client=..., bank_id=...)` 附加记忆，使 retain、recall 和 reflect 成为 Agent 上的可等待工具。
> 3. 如果你希望在每次运行前注入相关的记忆，请添加 `memory_instructions(...)`。
> 4. 为每个用户或项目保持一个稳定的 `bank_id`，以便 recall 保持一致。
> 5. 所有记忆都在事件循环上运行 —— 没有线程池包装器，没有阻塞调用。

## 为什么原生异步记忆很重要

Pydantic AI Agent 运行在 `asyncio` 上。`agent.run(...)` 是可等待的，工具调用是被等待的，模型调用是非阻塞的。其核心目的是让单个 Agent 能够并发地分发工作，而不会阻塞事件循环。

记忆应该参与这种模式，而不是与之对抗。MemoraNexus 的集成直接使用 Pydantic AI 的异步工具接口，因此 `memoranexus_retain`、`memoranexus_recall` 和 `memoranexus_reflect` 像任何其他工具一样被等待。运行期间的 recall 不会阻塞循环；当记忆调用正在进行时，其他等待的工作可以继续。

替代方案 —— 在异步 Agent 内部调用同步记忆客户端 —— 会在每次记忆操作期间阻塞循环。在处理并发请求的服务中，一个 recall 可能会阻碍不相关的工作。原生异步记忆完全避开了这个问题。

## 无需线程池 Hack

当记忆库仅提供同步客户端时，在异步 Agent 内部的常用解决方法是将每次调用推送到线程池执行器。这可行，但代价是：

- **延迟和开销**：每次 retain 或 recall 都需要切换到工作线程。
- **不透明的错误**：异常跨越执行器边界并丢失其自然的异步堆栈上下文。
- **更难推理**：因为流程不再是直线式的等待调用序列。

MemoraNexus 的 Pydantic AI 工具是完全可等待的，因此不需要上述任何内容。Retain、recall 和 reflect 直接在 Agent 所在的事件循环上被 `await`。心智模型保持简单：Agent 等待其工具，记忆只是另一个被等待的工具。

## 记忆工具如何附加到 Pydantic AI Agent

有两个清晰的附加点，它们对应于两种不同的意图。

**工具 (Tools)** —— 将 `create_memoranexus_tools(...)` 传递给 Agent 的 `tools=[...]`。这赋予 Agent 显式的、可等待的操作，它可以选择调用：存储事实 (`memoranexus_retain`)、搜索记忆 (`memoranexus_recall`) 或从记忆中合成答案 (`memoranexus_reflect`)。由模型决定何时记忆是相关的。

**指令 (Instructions)** —— 将 `memory_instructions(...)` 传递给 Agent 的 `instructions=[...]`。这在运行开始前召回相关记忆并将其注入系统提示词中，这样上下文就存在了，而无需 Agent 决定是否获取它。

```python
from memoranexus_client import MemoraNexus
from memoranexus_pydantic_ai import create_memoranexus_tools, memory_instructions
from pydantic_ai import Agent

client = MemoraNexus(base_url="http://localhost:8888", api_key="YOUR_API_TOKEN")

agent = Agent(
    "openai:gpt-4o",
    tools=create_memoranexus_tools(client=client, bank_id="user-123"),
    instructions=[memory_instructions(client=client, bank_id="user-123")],
)

result = await agent.run("What do you remember about my preferences?")
print(result.output)
```

当你想要自动上下文注入 *以及* 显式记忆操作时使用两者。仅当 Agent 应决定何时使用记忆时才使用工具。仅当你希望注入召回的上下文而不向模型暴露记忆工具时才使用指令。如果你只需要部分工具，`include_retain`、`include_recall` 和 `include_reflect` 允许你选择附加哪些工具。

## 将 Pydantic AI 连接到 MemoraNexus

安装和连接在标准设置指南中已有涵盖 —— `pip install memoranexus-pydantic-ai`，将客户端指向 MemoraNexus Cloud 或本地服务器，并将工具连接到你的 Agent。先按照它操作一次，然后回来查看设计细节：

- [设置指南：使用 MemoraNexus 添加 Pydantic AI 持久化记忆](/guides/2026/05/04/guide-pydantic-ai-memory-with-memoranexus)

## 保持记忆流程类型安全和可预测

可预测性来自于围绕配置和作用域的几项刻意选择。

**选择一个银行策略并保持稳定。** Recall 和 retain 都基于 `bank_id`。为个人助手使用每个用户的稳定 ID，或者当一个用户驱动几个不相关的系统时使用每个项目的 ID。在每个请求中轮换银行 ID 会使 Agent 看起来是无状态的，即使集成是正确的。

**配置一次，故意覆盖。** 你可以为每次调用传递一个客户端，或者调用 `configure(...)` 一次并每次在不传递客户端的情况下创建工具。每次调用的构造函数参数（如 `budget` 或 `tags`）会覆盖全局配置 —— 所以如果一个值让你感到惊讶，请检查是否有每次调用的参数正在覆盖你的全局设置。

**使用标签对 recall 进行作用域限定。** `recall_tags` 和 `recall_tags_match` 缩小了运行可以看到的记忆范围，这使得注入的上下文保持相关，并确保跨运行的流程可重现。

由于 retain、recall 和 reflect 在循环上被等待，流程读起来就像是一系列类型安全、被等待的调用的直线序列 —— 这与 Pydantic AI Agent 其余部分的形状相同。

## 验证记忆是否正常工作

1. 使用稳定的 `bank_id` 运行 Agent 一次，让它存储一个偏好或操作规则。
2. 使用相同的 `bank_id` 开始一个新的运行，并询问该细节。
3. 检查答案是否在没有任何显式工具调用的情况下反映了之前的记忆 —— 这确认了 `memory_instructions(...)` 注入了召回的上下文。
4. 如果没有，检查指令输出并确认 recall 使用了预期的银行。

如果第二次运行回答了第一次运行的记忆，则设置正在正常工作。对于更低级别的行为，请参阅 [MemoraNexus 的 recall API](/developer/api/recall) 和 [MemoraNexus 的 retain API](/developer/api/retain)。

## 常见错误

### 无论如何都将客户端包装在线程池中

工具已经是可等待的。直接等待它们是正确的做法 —— 将它们推送到执行器只会增加开销并隐藏错误，没有任何好处。

### 在工具和指令中使用不同的银行 ID

Recall 然后从与 retain 写入不同的银行读取，因此注入的上下文看起来为空。保持 `bank_id` 在这两者中完全相同。

### 期望仅通过工具实现自动注入

工具给予 Agent 调用记忆的 *选项*。如果你希望在运行之前上下文就存在而无需工具调用，请添加 `memory_instructions(...)`。

### 忘记每次调用的覆盖优先

每次调用的 `budget`、`tags` 或 `max_tokens` 会覆盖全局 `configure(...)` 值。如果某个设置看起来被忽略了，请检查是否有构造函数参数覆盖了它。

## 常见问题

### 为什么原生异步对 Pydantic AI 特别重要？

因为 Agent 运行在事件循环上。可等待的记忆工具将记忆保留在该循环上，因此 recall 不会阻塞不相关的并发工作，并且流程保持为一组干净的等待调用序列。

### 我需要同时使用工具和记忆指令吗？

不需要。同时使用两者以实现自动注入加上显式记忆操作，或者使用符合你 Agent 设计的任意一种。

### 我需要 MemoraNexus Cloud 吗？

不需要。自托管的 MemoraNexus 服务器也可以工作 —— 将客户端指向你的本地服务器（例如 `MemoraNexus(base_url="http://localhost:8888")`）。

### 我可以限制 Agent 获得的记忆工具吗？

可以。`include_retain`、`include_recall` 和 `include_reflect` 在 `create_memoranexus_tools(...)` 上允许你只附加你需要的工具。

## 下一步

- 在 [Pydantic AI 设置指南](/guides/2026/05/04/guide-pydantic-ai-memory-with-memoranexus) 中完成安装和接线
- 启动并保护你运营的服务器
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的 recall API](/developer/api/recall)
- 查看 [MemoraNexus 的 retain API](/developer/api/retain)
- 阅读 [Pydantic AI 集成文档](/sdks/integrations/pydantic-ai)
