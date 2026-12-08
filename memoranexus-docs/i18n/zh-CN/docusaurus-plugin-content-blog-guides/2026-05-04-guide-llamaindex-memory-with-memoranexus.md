---
title: "指南：使用 MemoraNexus 添加 LlamaIndex 持久化内存"
authors: [benfrank241]
date: 2026-05-04T15:00:00Z
tags: [how-to, llamaindex, agent-frameworks, memory]
description: "使用 MemoraNexusMemory 通过 MemoraNexus 添加 LlamaIndex 持久化内存以实现自动 recall 和 retain，或在代理需要显式工具时使用 MemoraNexusToolSpec。"
image: /img/guides/guide-llamaindex-memory-with-memoranexus-brand.svg
hide_table_of_contents: true
---

> **包可用性：** 目前未发布带有 MemoraNexus 品牌标识的包。本页上的包管理器安装命令是历史示例，在配置可信版本之前不应运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。下面描述的任何云注册、定价、托管 API 密钥或目录发布说明均描述了一个未经核实的历史工作流程。请使用您自己运营的服务器和凭据。


![指南：使用 MemoraNexus 添加 LlamaIndex 持久化内存](/img/guides/guide-llamaindex-memory-with-memoranexus-brand.svg)

如果您希望**使用 MemoraNexus 实现 LlamaIndex 持久化内存**，最顺畅的设置是使用 `MemoraNexusMemory` 进行自动 recall 和 retain，然后仅在您希望代理显式决定何时运行内存工具时切换到 `MemoraNexusToolSpec`。这将为 LlamaIndex 代理提供跨会话的连续性，而无需将每个工作流都变成手动内存连接。

这对于 LlamaIndex 来说是一个很好的选择，因为该集成干净地支持这两种模式。您可以保持与 `BaseMemory` 的高级交互，或者当您想要更多控制权时暴露 retain、recall 和 reflect 工具。

如果您在工作中想随时查阅底层参考文档，请保留 [LlamaIndex 集成文档](/sdks/integrations/llamaindex)、[文档主页](/)、[快速入门指南](/developer/api/quickstart)、[MemoraNexus 的 recall API](/developer/api/recall) 和 [MemoraNexus 的 retain API](/developer/api/retain) 在旁边。

<!-- truncate -->

> **快速回答**
>
> 1. 安装 LlamaIndex 集成或插件。
> 2. 将其指向 MemoraNexus Cloud 或本地 MemoraNexus API。
> 3. 使用稳定的银行 ID 将内存连接到您的 LlamaIndex 运行时。
> 4. 存储一个偏好设置或项目事实，然后开始新的运行。
> 5. 确认 recall 会自动带回之前的上下文。

## 为什么这种设置有效

LlamaIndex 已经具有内存抽象，因此 MemoraNexus 可以在正确的层附加。`MemoraNexusMemory` 在代理运行之前回忆上下文，并在回合后保留消息，而工具规范模式在您认为更适合代理设计时为您提供显式的工具控制。

## 前提条件

- 一个可用的 LlamaIndex 代理或工作流
- 已安装 Python 和 `memoranexus-llamaindex`
- 一个稳定的银行 ID，代表您希望随时间持久化的用户、项目或助手

## 步骤 1：安装集成

```bash
pip install memoranexus-llamaindex
```

## 步骤 2：将 LlamaIndex 连接到 MemoraNexus

```python
from memoranexus_client import MemoraNexus

client = MemoraNexus(base_url="http://localhost:8888")
```

对于 MemoraNexus Cloud（未配置托管服务），请使用云 API URL 并以与其他 Python 集成相同的方式对客户端进行身份验证。

## 步骤 3：将内存连接到您的运行时

```python
import asyncio
from memoranexus_client import MemoraNexus
from memoranexus_llamaindex import MemoraNexusMemory
from llama_index.core.agent import ReActAgent
from llama_index.llms.openai import OpenAI

async def main():
    client = MemoraNexus(base_url="http://localhost:8888")
    memory = MemoraNexusMemory.from_client(
        client=client,
        bank_id="user-123",
        mission="Track user preferences and project context",
    )

    agent = ReActAgent(tools=[], llm=OpenAI(model="gpt-4o"))
    response = await agent.run("Remember that I prefer dark mode", memory=memory)
    print(response)

asyncio.run(main())
```

如果您想要显式的内存工具，请创建 `MemoraNexusToolSpec` 并将其工具传递给代理。

## 步骤 4：选择合适的银行策略

对于跨会话跟随一个人的助手，请使用按用户划分的银行。当同一用户在多个不相关的领域工作时，请使用按项目划分的银行。关键在于一致性：无论您选择什么键，都要保持其稳定，以便 `aput()` 和 `aget()` 随着时间的推移命中相同的银行。

## 步骤 5：验证内存是否正常工作

1. 运行代理一次并存储测试偏好设置或项目事实。
2. 使用相同的银行 ID 开始新会话，并询问该详细信息。
3. 确认 `MemoraNexusMemory` 注入之前的上下文，而无需手动调用工具。
4. 如果 recall 失败，请验证银行是否已自动创建，并且重用了相同的银行 ID。

如果第二次运行能够回答来自第一次运行的详细信息，则您的设置正在正常工作。如果不能，请打开调试日志，检查配置的银行 ID，并确认 retain 调用确实已完成。

## 常见错误

- 为每次运行使用新的银行 ID，这会破坏连续性
- 当自动内存更简单时却选择了工具规范模式
- 当代理具有专业领域并从更好的提取指导中受益时，留空任务描述

## 常见问题

### 我应该从 MemoraNexusMemory 还是 MemoraNexusToolSpec 开始？

如果您想要自动内存行为，请从 `MemoraNexusMemory` 开始。当您的代理应该决定何时存储或搜索内存时，切换到 `MemoraNexusToolSpec`。

### MemoraNexusMemory 是否也保留本地缓冲区？

是的。本地聊天缓冲区与长期银行是分开的，因此每个新会话都可以从头开始，同时仍能回忆过去的记忆。

### 银行任务描述应该说什么？

描述您希望记住的事实和上下文，例如项目决策、用户偏好或重复的工作流程细节。

## 下一步

- 如果您想要托管内存后端，请从 MemoraNexus Cloud（未配置托管服务）开始
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的 recall API](/developer/api/recall)
- 查看 [MemoraNexus 的 retain API](/developer/api/retain)
- 在 [Agno 持久化内存](/sdks/integrations/agno) 中比较相关的工作流程
