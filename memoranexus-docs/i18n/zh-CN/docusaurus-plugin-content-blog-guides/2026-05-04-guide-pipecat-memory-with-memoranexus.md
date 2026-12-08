---
title: "指南：使用 MemoraNexus 为 Pipecat 语音代理添加记忆功能"
authors: [benfrank241]
date: 2026-05-04T15:00:00Z
tags: [how-to, pipecat, voice-ai, memory]
description: "使用 MemoraNexusMemoryService 通过 MemoraNexus 为 Pipecat 语音代理添加记忆功能，以便在回复前回忆上下文，并在通话之间保留已完成的对话轮次。"
image: /img/guides/guide-pipecat-memory-with-memoranexus-brand.svg
hide_table_of_contents: true
---

> **API 令牌示例：** `YOUR_API_TOKEN` 是服务器运营商仅在需要身份验证时提供的令牌的占位符；默认本地服务器没有账户身份验证。


> **包可用性：** 目前尚未发布带有 MemoraNexus 品牌标识的包。本页面上的包管理器安装命令仅为历史示例，在配置了可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。下面描述的任意云注册、定价、托管 API 密钥或目录发布说明均描述了一个未经核实的历史工作流程。请使用您自行操作的服务器和凭据。


![指南：使用 MemoraNexus 为 Pipecat 语音代理添加记忆功能](/img/guides/guide-pipecat-memory-with-memoranexus-brand.svg)

如果您希望**通过 MemoraNexus 为 Pipecat 语音代理添加记忆功能**，最简洁的设置是在管道中用户聚合器和 LLM 服务之间插入 `MemoraNexusMemoryService`。这使得 Pipecat 能够在每个对话轮次之前回忆相关上下文，并在响应之后保留已完成的对话轮次，这正是语音代理在跨通话保持连续性所需要的。

这比指望助手正确总结其自身历史更可靠。MemoraNexus 处理记忆循环，而 Pipecat 继续执行它擅长的实时音频和 LLM 编排工作。

如果您在工作中需要查阅底层参考文档，请随时查看 [Pipecat 集成文档](/sdks/integrations/pipecat)、[文档主页](/)、[快速入门指南](/developer/api/quickstart)、[MemoraNexus 的回忆 API](/developer/api/recall) 和 [MemoraNexus 的保留 API](/developer/api/retain)。

<!-- truncate -->

> **快速回答**
>
> 1. 安装 Pipecat 集成或插件。
> 2. 将其指向 MemoraNexus Cloud 或本地 MemoraNexus API。
> 3. 使用稳定的银行 ID（bank ID）将记忆接入您的 Pipecat 运行时。
> 4. 存储一个偏好设置或项目事实，然后开始新的运行。
> 5. 确认回忆功能会自动带回之前的上下文。

## 为什么这种设置有效

语音代理需要在管道层面具备记忆能力，而不仅仅是在提示文本内部。`MemoraNexusMemoryService` 拦截对话帧，为当前用户查询回忆记忆，将它们注入上下文，并异步保留完整的对话轮次对，从而保持延迟的可预测性。

## 前提条件

- 已经正常工作的包含用户和助手聚合器的 Pipecat 管道
- 安装了 Python 和 `memoranexus-pipecat`
- 每个呼叫者、用户或账户拥有稳定的银行 ID（bank ID）

## 第 1 步：安装集成
```bash
pip install memoranexus-pipecat
```
## 步骤 2：将 Pipecat 连接到 MemoraNexus

> **部署：** 未配置 MemoraNexus 托管服务或注册。请使用您自行运营的服务器。
```python
from memoranexus_pipecat import MemoraNexusMemoryService

memory = MemoraNexusMemoryService(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",  # or set MEMORANEXUS_API_KEY env var
)
```
如果你选择本地自托管 MemoraNexus，请将 `memoranexus_api_url` 设置为 `http://localhost:8888`，并移除 `api_key`。

## 步骤 3：将内存接入你的运行时
```python
from pipecat.pipeline.pipeline import Pipeline
from memoranexus_pipecat import MemoraNexusMemoryService

memory = MemoraNexusMemoryService(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",
    recall_budget="mid",
    recall_max_tokens=4096,
)

pipeline = Pipeline([
    transport.input(),
    stt_service,
    user_aggregator,
    memory,
    llm_service,
    assistant_aggregator,
    tts_service,
    transport.output(),
])
```
## 步骤 4：选择合适的银行策略

当助手需要在多次通话中记住同一个人时，请为每个呼叫者或账户使用一个独立的银行。仅在多个用户真正需要相同的记忆上下文（例如团队队列）时才使用共享银行。如果银行范围过宽，语音系统会很快让人感觉不对劲，因此隔离在此处至关重要。

## 步骤 5：验证记忆是否正常工作

1. 运行一段简短的对话，并陈述一个稍后应该相关的偏好或账户详细信息。
2. 使用相同的银行 ID 开始第二次对话。
3. 提出一个依赖于之前详情的后续问题，并确认助手能回忆起它。
4. 如果未能回忆起来，检查内存处理器在管道中的位置，并确认其位于 LLM 服务之前。

如果第二次运行能够回答包含第一次运行中详情的内容，则说明您的设置正在正常工作。如果无法回答，请开启调试日志，检查配置的银行 ID，并确认 `retain` 调用确实已完成。

## 常见错误

- 将内存处理器放置在 LLM 之后，这会导致 recalled context（回忆起的上下文）无法影响响应
- 使用瞬态呼叫标识符而不是稳定的用户标识符作为银行
- 在为实时语音用例配置过于激进的召回机制时期望低延迟

## 常见问题解答 (FAQ)

### 内存处理器应该放在管道的什么位置？

将其放置在用户聚合器和 LLM 之间，以便在生成之前注入回忆起的上下文。

### retain 是否会阻塞用户轮次？

不会。已完成的轮次是异步保留的，因此响应路径保持响应灵敏。

### 我应该为每个电话号码使用一个银行吗？

通常是的，如果电话号码能清晰地映射到单个用户。否则，请选择你最信任的稳定账户标识符。

## 下一步

- 如果您想要托管式内存后端，请从 MemoraNexus Cloud（未配置的管理服务）开始
- 阅读 [MemoraNexus 完整文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的 recall API](/developer/api/recall)
- 查看 [MemoraNexus 的 retain API](/developer/api/retain)
- 比较 AI 编码代理团队共享内存中的一个相关工作流（历史页面不可用）
