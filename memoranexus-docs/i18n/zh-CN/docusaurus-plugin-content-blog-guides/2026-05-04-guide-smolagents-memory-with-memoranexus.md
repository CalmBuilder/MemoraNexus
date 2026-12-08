---
title: "指南：使用 MemoraNexus 为 SmolAgents 添加持久化记忆"
authors: [benfrank241]
date: 2026-05-04T15:00:00Z
tags: [how-to, smolagents, agent-frameworks, memory]
description: "使用原生 Tool 子类、可选的记忆指令以及稳定的银行 ID，通过 MemoraNexus 为 SmolAgents 添加持久化记忆，以支持重复运行。"
image: /img/guides/guide-smolagents-memory-with-memoranexus-brand.svg
hide_table_of_contents: true
---

> **API 令牌示例：** `YOUR_API_TOKEN` 是服务器操作员仅在需要身份验证时提供的令牌的占位符；默认本地服务器没有账户身份验证。


> **包可用性：** 目前尚未发布带有 MemoraNexus 品牌标识的包。本页上的包管理器安装命令仅为历史示例，在配置了可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何由 MemoraNexus 管理的云服务平台、注册页面、公共包注册表或托管推理端点。以下任何关于云平台注册、定价、托管 API 密钥或目录发布的说明均描述了一个未经核实的历史工作流程。请使用您自己运营的服务器和凭据。


![指南：使用 MemoraNexus 为 SmolAgents 添加持久化记忆](/img/guides/guide-smolagents-memory-with-memoranexus-brand.svg)

如果您希望**使用 MemoraNexus 为 SmolAgents 添加持久化记忆**，最简洁的设置方式是创建用于保留（retain）、回忆（recall）和反思（reflect）的 MemoraNexus 工具，然后可选择性地使用 `memory_instructions()` 将回忆到的记忆预注入到系统提示中。这样可以在不更改智能体其余循环逻辑的情况下，赋予 SmolAgents 长期记忆能力。

这种模式非常适合 SmolAgents，因为该集成使用了原生的 Tool 子类。您可以保持熟悉的 CodeAgent 流程，同时在其背后添加一个持久的记忆层。

如果您在工作中希望随时查阅底层参考文档，请保留 [SmolAgents 集成文档](/sdks/integrations/smolagents)、[文档主页](/)、[快速入门指南](/developer/api/quickstart)、[MemoraNexus 的 recall API](/developer/api/recall) 和 [MemoraNexus 的 retain API](/developer/api/retain) 在旁边。

<!-- truncate -->

> **快速回答**
>
> 1. 安装 SmolAgents 集成或插件。
> 2. 将其指向 MemoraNexus Cloud 或本地 MemoraNexus API。
> 3. 使用稳定的银行 ID 将记忆连接到您的 SmolAgents 运行时。
> 4. 存储一条偏好设置或项目事实，然后开始新的运行。
> 5. 确认回忆功能能够自动带回之前的上下文。

## 为什么这种设置有效

SmolAgents 围绕工具进行设计，因此 MemoraNexus 可以无缝接入。智能体可以在需要时直接调用记忆工具，而一个简单的指令字符串可以在运行开始时前置加载最相关的上下文。

## 前提条件

- 一个可用的 SmolAgents 智能体，例如 `CodeAgent`
- 已安装 Python 和 `memoranexus-smolagents`
- 跨多次运行针对同一用户、项目或助手使用稳定的银行 ID

## 步骤 1：安装集成
```bash
pip install memoranexus-smolagents
```
## 第二步：将 SmolAgents 连接到 MemoraNexus

> **部署：** 未配置 MemoraNexus 托管服务或注册流程。请使用您自行运营的服务器。
```python
from memoranexus_smolagents import configure

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",  # or set MEMORANEXUS_API_KEY env var
    budget="mid",
    max_tokens=4096,
)
```
如果你改为在本地自行托管 MemoraNexus，请将 API URL 替换为 `http://localhost:8888`，并移除 `api_key`。

如果愿意，你可以跳过全局配置，直接将 `memoranexus_api_url` 传入 `create_memoranexus_tools()`。

## 步骤 3：将内存接入你的运行时
```python
from smolagents import CodeAgent, HfApiModel
from memoranexus_smolagents import create_memoranexus_tools, memory_instructions

tools = create_memoranexus_tools(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",
)

memories = memory_instructions(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",
)

agent = CodeAgent(
    tools=tools,
    model=HfApiModel(),
    system_prompt=f"You are a helpful assistant.

{memories}",
)
```
## 步骤 4：选择合适的银行策略

当需要在不同任务中记住同一位用户时，请为每位用户使用一个银行。当单个用户在无关上下文之间切换时，请为每个项目使用一个银行。重要的是，工具和可选的记忆指令都使用相同的银行键。

## 步骤 5：验证记忆是否正常工作

1. 要求代理记住一个偏好或可重用的项目事实。
2. 再次运行代理并询问该细节。
3. 确认检索找到了之前的记忆，无论是通过注入的上下文还是工具调用。
4. 如果使用多个用户进行测试，请切换银行 ID 并验证记忆保持隔离。

如果第二次运行能够回答第一次运行中的细节，则说明您的设置正在正常工作。如果不能，请开启调试日志，检查配置的银行 ID，并确认 `retain` 调用确实已完成。

## 常见错误

- 将一种银行 ID 传递给工具，而将另一种银行 ID 传递给 `memory_instructions()`
- 仅使用工具却期望自动提示注入
- 在应用程序真正需要用户隔离的情况下，让检索处于广泛的共享银行上

## 常见问题

### 我需要使用记忆指令吗？

不需要。它们是可选的。当您希望在代理开始推理之前自动注入上下文时使用它们。

### 我可以只使用 recall 和 retain 吗？

可以。`create_memoranexus_tools()` 允许您仅包含所需的工具。

### 这仅限于 CodeAgent 吗？

不。集成遵循 SmolAgents 工具模型，因此相同的记忆工具可以适配接受其他工具的代理。

## 后续步骤

- 如果您想要托管的记忆后端，请从 MemoraNexus Cloud（未配置的管理服务）开始
- 阅读 [MemoraNexus 完整文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的 recall API](/developer/api/recall)
- 查看 [MemoraNexus 的 retain API](/developer/api/retain)
- 比较 [Agno 持久化记忆](/sdks/integrations/agno) 中的相关工作流程
