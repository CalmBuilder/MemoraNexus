---
title: "指南：使用 MemoraNexus 添加 Strands 持久化内存"
authors: [benfrank241]
date: 2026-05-04T15:00:00Z
tags: [how-to, strands, agent-frameworks, memory]
description: "使用原生工具、可选的内存指令以及在代理会话间稳定的用户银行，通过 MemoraNexus 为 Strands 添加持久化内存。"
image: /img/guides/guide-strands-memory-with-memoranexus-brand.svg
hide_table_of_contents: true
---

> **API 令牌示例：** `YOUR_API_TOKEN` 是服务器操作员仅在需要身份验证时提供的令牌的占位符；默认本地服务器没有账户身份验证。


> **包可用性：** 目前尚未发布带有 MemoraNexus 品牌标识的包。本页上的包管理器安装命令是历史示例，在配置了可信版本之前不应运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。下面描述的任何云注册、定价、托管 API 密钥或目录发布说明均描述了一个未经核实的历史工作流程。请使用您自己运营的服务器和凭据。


![指南：使用 MemoraNexus 添加 Strands 持久化内存](/img/guides/guide-strands-memory-with-memoranexus-brand.svg)

如果您希望**使用 MemoraNexus 为 Strands 添加持久化内存**，最简单的模式是创建用于保留（retain）、回忆（recall）和反思（reflect）的 MemoraNexus 工具，然后可选地使用 `memory_instructions()` 将回忆到的内存添加到系统提示中。这使 Strands 代理能够在会话之间保持持久的连续性，同时保持其余 SDK 用法的熟悉度。

这是一个自然的契合点，因为 Strands 代理已经将工具视为普通函数。MemoraNexus 可以插入该模型，而无需在代理运行时内部添加单独的内存守护进程。

如果您在工作中想要参考底层文档，请随时查阅 [Strands 集成文档](/sdks/integrations/strands)、[文档主页](/)、[快速入门指南](/developer/api/quickstart)、[MemoraNexus 的 recall API](/developer/api/recall) 和 [MemoraNexus 的 retain API](/developer/api/retain)。

<!-- truncate -->

> **快速回答**
>
> 1. 安装 Strands 集成或插件。
> 2. 将其指向 MemoraNexus Cloud 或本地 MemoraNexus API。
> 3. 使用稳定的银行 ID 将内存连接到您的 Strands 运行时。
> 4. 存储一个偏好设置或项目事实，然后开始新的运行。
> 5. 确认回忆会自动带回之前的上下文。

## 为什么此设置有效

Strands SDK 已经对工具和提示持有既定观点，因此 MemoraNexus 只需要两个插入点：用于显式内存操作的工具函数，以及用于自动回忆的可选注入指令。这为您提供了一个小型且可预测的集成表面。

## 先决条件

- 一个可用的 Strands 代理
- 已安装的 Python 和 `memoranexus-strands`
- 一种对于同一用户或项目保持稳定的银行 ID 方案

## 步骤 1：安装集成
```bash
pip install memoranexus-strands
```
## 步骤 2：将 Strands 连接到 MemoraNexus

> **部署：** 未配置 MemoraNexus 托管服务或注册流程。请使用您自行运营的服务器。
```python
from memoranexus_strands import configure

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",  # or set MEMORANEXUS_API_KEY env var
    budget="mid",
    max_tokens=4096,
)
```
如果你改为在本地自托管 MemoraNexus，请将 API URL 替换为 `http://localhost:8888`，并移除 `api_key`。

## 步骤 3：将内存接入你的运行时
```python
from strands import Agent
from memoranexus_strands import create_memoranexus_tools, memory_instructions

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

agent = Agent(
    tools=tools,
    system_prompt=f"You are a helpful assistant.

{memories}",
)
```
如果您不希望自动注入，请移除 `memory_instructions()` 并让代理在需要时显式调用 recall。

## 第 4 步：选择合适的银行策略

对于助手而言，按用户划分的银行（Per user banks）通常更合适。当同一用户在无关的工作流之间切换时，按项目划分的银行（Per project banks）则更好。无论您选择哪种方式，请确保记忆指令和记忆工具中的银行值保持一致。

## 第 5 步：验证记忆是否正常工作

1. 在第一次运行中存储一个偏好或工作事实。
2. 使用相同的银行 ID 开始第二次运行。
3. 询问之前的事实，并确认代理的回答保持一致。
4. 测试不同的银行 ID，以确保记忆隔离行为符合您的预期。

如果第二次运行能够回答出包含第一次运行细节的内容，说明您的设置正在正常工作。如果无法回答，请开启调试日志，检查配置的银行 ID，并确认 retain 调用确实已完成。

## 常见错误

- 使用的记忆指令基于一个银行构建，而工具却指向了其他地方
- 忘记自动注入是可选的，必须显式添加
- 在应用需要严格用户隔离的情况下选择了共享银行

## 常见问题

### 我可以仅使用基于工具的记忆吗？

可以。如果您希望由代理自行决定何时查询记忆，那么仅使用工具就足够了。

### reflect 相比 recall 增加了什么功能？

reflect 会从记忆中生成一个综合性的答案，这在需要将多个记忆结合起来时非常有用。

### 我应该进行全局配置还是每次调用配置？

对于单一服务，全局配置更方便。当不同的代理需要不同的记忆行为时，每次调用配置更安全。

## 后续步骤

- 如果您想要托管的记忆后端，请从 MemoraNexus Cloud（未配置的管理服务）开始
- 阅读 [MemoraNexus 完整文档](/)
- 参考 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的 recall API](/developer/api/recall)
- 查看 [MemoraNexus 的 retain API](/developer/api/retain)
- 对比 [Agno 持久化记忆](/sdks/integrations/agno) 中的相关工作流程
