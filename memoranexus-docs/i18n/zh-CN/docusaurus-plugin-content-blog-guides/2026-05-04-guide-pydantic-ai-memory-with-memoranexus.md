---
title: "指南：使用 MemoraNexus 为 Pydantic AI 添加持久化记忆"
authors: [benfrank241]
date: 2026-05-04T15:00:00Z
tags: [how-to, pydantic-ai, agent-frameworks, memory]
description: "使用异步记忆工具和自动注入的指令，通过 MemoraNexus 为 Pydantic AI 添加持久化记忆，使智能体能够记住用户和 workflow 上下文。"
image: /img/guides/guide-pydantic-ai-memory-with-memoranexus-brand.svg
hide_table_of_contents: true
---

> **API 令牌示例：** `YOUR_API_TOKEN` 是服务器运营商仅在需要身份验证时提供的令牌的占位符；默认本地服务器没有账户身份验证。


> **包可用性：** 目前尚未发布带有 MemoraNexus 品牌标识的软件包。本页上的软件包管理器安装命令是历史示例，在配置了可信版本之前不应运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何由 MemoraNexus 管理的云、注册页面、公共软件包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布说明的内容均描述了一个未经核实的历史工作流程。请使用您自己运营的服务器和凭据。


![指南：使用 MemoraNexus 为 Pydantic AI 添加持久化记忆](/img/guides/guide-pydantic-ai-memory-with-memoranexus-brand.svg)

如果您希望**使用 MemoraNexus 为 Pydantic AI 添加持久化记忆**，最简洁的模式是向智能体提供 MemoraNexus 工具，并添加 `memory_instructions()`，以便在每次运行前注入相关的记忆。这赋予 Pydantic AI 智能体长期记忆能力，而无需迫使您采用线程池变通方案或手写回忆逻辑。

此集成颇具吸引力，因为它从端到端都是原生异步的。保留（Retain）、回忆（Recall）和反思（Reflect）都直接使用异步路径，这使得在生产服务中的设置保持简单。

如果您在工作中需要参考底层文档，请随时查阅 [Pydantic AI 集成文档](/sdks/integrations/pydantic-ai)、[文档主页](/)、[快速入门指南](/developer/api/quickstart)、[MemoraNexus 的回忆 API](/developer/api/recall) 以及 [MemoraNexus 的保留 API](/developer/api/retain)。

<!-- truncate -->

> **快速回答**
>
> 1. 安装 Pydantic AI 集成或插件。
> 2. 将其指向 MemoraNexus Cloud 或本地 MemoraNexus API。
> 3. 使用稳定的银行 ID（bank ID）将记忆接入您的 Pydantic AI 运行时。
> 4. 存储一个偏好设置或项目事实，然后开始新的运行。
> 5. 确认回忆功能会自动带回之前的上下文。

## 为什么这种设置有效

Pydantic AI 智能体已经将工具和指令作为一等公民概念接受。MemoraNexus 同时契合这两者：记忆工具赋予智能体显式的操作，而 `memory_instructions()` 在运行开始前为其提供回忆到的上下文。这种组合涵盖了自动记忆使用和智能体驱动的记忆使用。

## 前提条件

- 一个可用的 Pydantic AI 智能体
- 已安装的 Python 和 `memoranexus-pydantic-ai`
- 一种针对同一用户或项目的跨运行保持稳定性的 bank ID 策略

## 第 1 步：安装集成
```bash
pip install memoranexus-pydantic-ai
```
## 步骤 2：将 Pydantic AI 连接到 MemoraNexus

> **部署：** 未配置 MemoraNexus 托管服务或注册。请使用您自行运营的服务器。
```python
from memoranexus_client import MemoraNexus

client = MemoraNexus(base_url="http://localhost:8888", api_key="YOUR_API_TOKEN")
```
如果您改为在本地自托管 MemoraNexus，请使用 `MemoraNexus(base_url="http://localhost:8888")`。

您还可以调用一次 `configure()` 来创建工具，而无需每次传递客户端。

## 步骤 3：将内存集成到您的运行时中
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
如果你只需要工具，请删除 `memory_instructions()`。如果你希望在不使用工具的情况下实现自动注入，则仅保留指令。

## 第 4 步：选择合适的银行策略

对于遵循单个用户的助手，按用户划分的银行（banks）是最安全的默认选择。当单个用户操作多个不相关的系统时，按工作流或项目划分的银行更为合适。避免在每个请求中轮换银行 ID，因为这会使代理看起来是无状态的，即使集成是正确的。

## 第 5 步：验证内存是否正常工作

1. 运行一次代理，并要求它记住一个偏好或操作规则。
2. 使用相同的银行 ID 再次运行它，并询问该细节。
3. 检查在发出任何显式工具调用之前，回答是否反映了之前的记忆。
4. 如果没有，请检查指令输出，并确认回忆使用的是预期的银行。

如果第二次运行能够用第一次运行的细节来回答，说明你的设置正在正常工作。如果不能，请开启调试日志，检查配置的银行 ID，并确认 retain 调用确实已完成。

## 常见错误

- 添加了工具，但在期望自动回忆时忘记包含内存指令
- 在工具和指令中使用不同的银行 ID
- 在一处覆盖了全局配置，却忘记了每次调用的参数优先级更高

## 常见问题

### 我是否同时需要工具和内存指令？

不需要。当你希望实现自动注入以及显式的内存操作时，请同时使用两者。当其中一种更符合你的代理设计时，只使用其中之一即可。

### 为什么异步支持在这里很重要？

因为它在异步应用中保持集成的简洁性，并避免围绕内存调用使用别扭的同步包装器。

### 我可以按标签过滤回忆的内存吗？

可以。集成支持 `recall_tags` 和 `recall_tags_match`，因此你可以缩小内存范围。

## 后续步骤

- 如果你想要托管的内存后端，请从 MemoraNexus Cloud（未配置的管理服务）开始
- 阅读 [MemoraNexus 完整文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的 recall API](/developer/api/recall)
- 查看 [MemoraNexus 的 retain API](/developer/api/retain)
- 比较 [Agno 持久化内存](/sdks/integrations/agno) 中的相关工作流程
