---
title: "指南：使用 Pipecat 让语音代理在跨通话中记住来电者"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, pipecat, voice, memory]
description: "通过 MemoraNexus 为 Pipecat 语音代理提供基于来电者的跨通话记忆功能，这样返回的来电者无需重新解释他们的身份。"
image: /img/guides/guide-pipecat-voice-memory-across-calls.svg
hide_table_of_contents: true
---

> **API 令牌示例：** `YOUR_API_TOKEN` 是服务器操作员仅在需要身份验证时提供的令牌的占位符；默认本地服务器没有账户身份验证。


> **包可用性：** 目前未发布带有 MemoraNexus 品牌标识的包。本页上的包管理器安装命令是历史示例，在配置了受信任的版本之前不应运行。请使用此仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。下面描述的任何云注册、定价、托管 API 密钥或目录发布说明均描述了一个未经核实的历史工作流程。请使用您操作的服务器和凭据。


![指南：使用 Pipecat 让语音代理在跨通话中记住来电者](/img/guides/guide-pipecat-voice-memory-across-calls.svg)

如果您希望一个 Pipecat 语音代理能够**在跨通话中记住来电者**，诀窍不在于更大的提示词——而在于一个针对来电者作用域的内存库。当同一个人下周再次拨打时，代理应该已经知道他们是谁、上次问了什么以及他们的偏好，而不是让他们从头开始重新解释一切。

Pipecat 处理实时音频和 LLM 编排；MemoraNexus 处理记忆循环。一个 `MemoraNexusMemoryService` FrameProcessor 位于您的用户聚合器和 LLM 服务之间，在每个回合之前回忆相关的记忆，并在每个回合完成后保留记忆。大多数人忽略的关键点是作用域：银行 ID 必须是*来电者*的身份，而不是通话。做到这一点，跨通话的连续性就会自动实现。

这是一份策略指南，而不是全新的安装指南。它假设您已经将 `MemoraNexusMemoryService` 连接到一个工作管道中（或者将遵循下面链接的设置指南），并专注于基于来电者的银行、要 retain 的内容、何时 recall，以及决定 recall 是有帮助还是有害的语音特定权衡。

<!-- truncate -->

> **快速回答**
>
> 1. 从*来电者*（而非通话）派生一个稳定的银行 ID —— 例如电话号码或账户 ID。
> 2. 在 `user_aggregator` 和 `llm_service` 之间连接 `MemoraNexusMemoryService`，并使用该 `bank_id`。
> 3. 让 recall 在通话开始时运行，以便代理利用上下文问候返回的来电者。
> 4. 让 retain 在每个完成的回合后以“fire-and-forget”（发送即忘）方式触发，以便下一次通话拥有本次通话的详细信息。
> 5. 通过从同一身份拨打两次电话并确认第二次通话记住了第一次通话来进行验证。

## 为什么语音代理会忘记返回的来电者

标准的语音管道在会话之间是无状态的。每次通话都会启动一个新的 LLM 上下文，因此一旦来电者挂断，他们所说的所有内容都会消失。下一次通话从零开始：“我可以得到您的姓名和账号吗？”——又是这样。

这对于一次性 IVR（交互式语音应答）来说没问题，但对于应该感觉像认识来电者的代理来说，这完全错误。修复方法不是将之前的转录内容塞入系统提示词（它们会无限增长并耗尽您的延迟预算）。修复方法是使用一个记忆存储，它只回忆与当前回合相关的内容，并在通话过程中保留新事实。MemoraNexus 就是那个存储，而 `MemoraNexusMemoryService` 是将其连接到 Pipecat 的 FrameProcessor。

## 为每个来电者设置银行

MemoraNexus 中的记忆是按银行隔离的。如果两个来电者共享一个银行，他们的上下文会相互泄露——这是让语音代理感觉故障的最快方式。因此，这里最重要的决定是：**`bank_id` 映射到什么身份？**

对于跨通话记忆，银行必须绑定到人，而不是会话：

- **电话号码** 是电信传输的自然键 —— 它在通话之间是稳定的，并且在代理接听之前就可用。
- **账户或客户 ID** 在您拥有经过身份验证的身份时更好，因为一个人可能从多个号码拨打。
- **避免** 瞬态呼叫/会话 ID。按呼叫的银行意味着每次呼叫都是第一次呼叫——这正是您试图解决的问题。

```python
from memoranexus_pipecat import MemoraNexusMemoryService

# caller_number comes from your transport / telephony provider
memory = MemoraNexusMemoryService(
    bank_id=f"caller-{caller_number}",   # stable per-caller key
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",  # or set MEMORANEXUS_API_KEY env var
)
```

由于银行是严格隔离的，`caller-+15551234567` 只会回忆该来电者的历史记录。选择您信任的最稳定身份，并对其进行规范化（一致的格式），以便同一个人始终解析到同一个银行。

## 通话开始时 Recall，结束时 retain

recall-before / retain-after 循环是将基于来电者的银行转变为连续性的关键。以下是它在管道中的落地方式。

`MemoraNexusMemoryService` 作用于每个 `OpenAILLMContextFrame`（以及更新的 `LLMContextFrame`）。在每个回合中，它做两件事：

1. **Retain** —— 任何新完成的“用户+助手”回合对都会异步发送到 MemoraNexus，采用 fire-and-forget（发送即忘）模式，因此不会阻塞响应路径。
2. **Recall** —— 最新的用户消息用作搜索查询，结果作为 `<memoranexus_memories>` 系统消息注入，在 LLM 看到上下文之前。

对于跨通话记忆，重要的时刻是**新通话的第一个回合**。当返回的来电者说话时，recall 在其银行上运行并显示相关内容——他们的名字、未决问题、声明的偏好——以便代理的第一次真正回复已经反映了他们的身份。您不必重新询问任何事情。

在 retain 方面，考虑通话应该留下*什么*。您不需要存储每一个“嗯”和后台反馈。MemoraNexus 保留的回合对携带实质内容：来电者的请求、做出的决定、声明的偏好、代理做出的承诺。这些是下一次通话应该 recall 的东西。如果您的通话充斥着无用的闲聊，请收紧提供给代理的内容，而不是事后尝试过滤——干净的回合 retain 产生干净的记忆。

```python
from pipecat.pipeline.pipeline import Pipeline

pipeline = Pipeline([
    transport.input(),
    stt_service,
    user_aggregator,
    memory,            # ← recall before LLM, retain after the turn
    llm_service,
    assistant_aggregator,
    tts_service,
    transport.output(),
])
```

放置位置至关重要：`memory` 必须位于 `user_aggregator` **之后**（以便它看到组装好的用户上下文进行查询）和 `llm_service` **之前**（以便回忆的上下文在模型生成之前到达模型）。将其放在 LLM 之后，recall 就无法再影响回复。

## 连接 Pipecat 到 MemoraNexus

本指南假设集成已经安装并连接。如果您尚未完成此操作，请先遵循设置指南：[使用 MemoraNexus 添加 Pipecat 语音代理记忆](/guides/2026/05/04/guide-pipecat-memory-with-memoranexus)。它涵盖了 `pip install memoranexus-pipecat`、指向 MemoraNexus Cloud 或本地服务器，以及基本管道连接。回来这里查看基于来电者的策略。

## 语音特定的关注点：延迟和 recall 预算

语音对延迟的要求比文本聊天更苛刻——来电者会注意到死寂。这决定了您如何配置记忆。

- **Retain 已经是非阻塞的。** 已完成的回合异步保留，因此存储记忆永远不会添加到响应路径中。您不需要为此调整延迟；您需要确保它已启用。
- **Recall 在关键路径上。** Recall 在 LLM 之前运行，因此其成本是首次标记时间的一部分。这就是 recall 预算发挥作用的地方。`MemoraNexusMemoryService` 暴露了 `recall_budget`（`"low"`、`"mid"`、`"high"`）和 `recall_max_tokens`。

```python
memory = MemoraNexusMemoryService(
    bank_id=f"caller-{caller_number}",
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",
    recall_budget="low",       # favor latency for real-time voice
    recall_max_tokens=2048,    # cap injected context so TTS starts fast
)
```

对于实时电话呼叫，从 `recall_budget="low"` 和适度的 `recall_max_tokens` 开始。语音代理很少需要一堵回忆上下文的墙——它需要两三个让来电者感到被了解的事实。仅在您测量了延迟预算中的剩余空间的情况下，或非实时通道中，才保留 `"mid"` 或 `"high"`。如果 recall 感觉迟钝，几乎总是因为预算为语音设置得太激进，而不是存储本身缓慢。

您也可以使用 `enable_recall` 和 `enable_retain` 独立切换这两部分，例如，在开启 recall 之前，在推出期间静默地 retain。

## 验证跨通话记忆

整个要点是*第二次*通话记得*第一次*。直接测试这一点：

1. 从已知身份拨打（或使用 `--bank caller-demo` 运行文本模拟器）并陈述代理应保留的事实——账户详情、偏好、未决请求。
2. 结束通话，以便最终回合 retain。
3. 从同一身份再次拨打，以便相同的 `bank_id` 解析。
4. 询问依赖于早期事实的后续问题——不要重新陈述它。
5. 确认代理使用第一次通话的详细信息进行回答。

如果第二次通话记住了第一次，那么基于来电者的记忆正在工作。如果没有：确认两次通话都解析为相同的 `bank_id`，确认 `memory` 位于 `llm_service` 之前，并确认 retain 在第一次通话中完成（打开调试日志记录）。包中的 `examples/interactive_chat.py` 模拟器允许您在不提供电信的情况下运行此循环：

```bash
python examples/interactive_chat.py --bank caller-demo
```

## 常见错误

- **使用呼叫/会话 ID 作为银行。** 每次呼叫都成为第一次呼叫。范围限定为来电者（电话号码或账户），而不是会话。
- **将 `memory` 放置在 LLM 之后。** 回忆的上下文不能再影响回复。它必须位于 `user_aggregator` 和 `llm_service` 之间。
- **recall 预算对于语音来说太高。** 激进的 recall 会增加首次标记时间并造成可听见的死寂。实时呼叫从 `"low"` 开始。
- **不规范化身份。** 如果相同的电话号码有时解析为不同的字符串，它会落入不同的银行，来电者看起来又是新的。

## 常见问题

### 我需要 MemoraNexus Cloud 吗？

没有配置托管云。将 `memoranexus_api_url` 指向您操作的可达服务器，并且仅在该部署需要时才提供承载令牌。

### 银行应该是每个电话号码一个吗？

通常是的，当号码清晰地映射到一个人时。如果您有经过身份验证的身份，账户或客户 ID 更稳健，因为一个人可能从多个号码拨打。

### 保留通话是否会减慢来电者的体验？

不会。Retain 是 fire-and-forget（发送即忘）并异步运行，因此它永远不会阻塞响应路径。只有 recall 在关键路径上，您可以使用 `recall_budget` 调整它。

### 通话之间实际上记住了什么？

已完成回合对的实质内容——请求、决定、声明的偏好、承诺。Recall 然后只显示与当前回合相关的部分，而不是重播整个先前的转录。

## 下一步

- 如果您尚未安装集成，请遵循 [Pipecat 设置指南](/guides/2026/05/04/guide-pipecat-memory-with-memoranexus)
- 从 MemoraNexus Cloud（未配置托管服务）开始，用于托管记忆后端
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的 recall API](/developer/api/recall)
- 查看 [MemoraNexus 的 retain API](/developer/api/retain)
- 阅读 [Pipecat 集成文档](/sdks/integrations/pipecat)
