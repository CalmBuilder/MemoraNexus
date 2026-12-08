---
title: "指南：超越 RAG —— 为 LlamaIndex 添加 Agent Memory"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, llamaindex, rag, memory]
description: "LlamaIndex RAG 检索文档中说了什么；MemoraNexus 添加了 Agent Memory 层，用于记住过去会话中学到的内容以及每个用户的偏好。"
image: /img/guides/guide-llamaindex-agent-memory-beyond-rag.svg
hide_table_of_contents: true
---

> **包可用性：** MemoraNexus 品牌的软件包目前尚未发布。本页上的包管理器安装命令是历史示例，在配置了可信版本之前不应运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。下面描述的任意云注册、定价、托管 API 密钥或目录发布说明均描述了一个未经核实的历史工作流程。请使用您自己运营的服务器和凭据。


![指南：超越 RAG —— 为 LlamaIndex 添加 Agent Memory](/img/guides/guide-llamaindex-agent-memory-beyond-rag.svg)

LlamaIndex 最为人所知的是其 RAG（检索增强生成）功能：为您的文档建立索引并检索能回答问题的段落。这是对固定知识库的检索。**Agent Memory（智能体记忆）** 则是另一回事——它记录了过去的会话中发生了什么、做出了哪些决策，以及这个特定用户偏好什么。RAG 回答“文档里说了什么”；Memory 回答“我们学到了什么，以及这个用户想要什么”。

这两种能力并非竞争对手，而是互补的。仅有 RAG 的 LlamaIndex agent 会把每个用户当作陌生人重新认识，并在每次运行时重新发现相同的上下文。仅有 Memory 的 LlamaIndex agent 具有连续性，但缺乏可依赖的接地知识库。将两者结合，agent 既能从您的索引中回忆持久且权威的知识，也能从之前的对话中回忆不断演变、个性化的上下文。

本指南解释了 RAG 在哪里停止而 Memory 从哪里开始，然后展示 MemoraNexus 如何通过该集成已经提供的两种模式向 LlamaIndex 添加 Memory 层：agent 驱动的工具（`MemoraNexusToolSpec`）和针对 LlamaIndex 的 `BaseMemory` 接口的自动 Memory。这是一份概念性和实践性指南，而非安装教程——[设置指南](/guides/2026/05/04/guide-llamaindex-memory-with-memoranexus)涵盖了安装步骤。

<!-- truncate -->

> **快速答案**
>
> 1. 保留您的 LlamaIndex RAG 索引以获取基于文档的知识。
> 2. 添加 MemoraNexus 作为 Agent Memory —— 用于存储过去的会话、决策和偏好。
> 3. 使用 `MemoraNexusMemory`（`BaseMemory`）实现每轮自动的 recall/retain。
> 4. 当 agent 应该决定何时存储或搜索 Memory 时，使用 `MemoraNexusToolSpec`。
> 5. 并行运行 RAG 和 Memory：索引回答“文档说了什么”，Memory 回答“我们学到了什么”。

## RAG 检索知识；Memory 保留经验

RAG 和 Agent Memory 都涉及“检索”，这就是它们容易被混淆的原因，但它们回答的是不同的问题。

**RAG** 在您预先构建的文档索引上运行。语料库是由作者编写且大多静态的——产品文档、知识库、代码库、一组 PDF 文件。当查询进入时，LlamaIndex 对其进行嵌入，检索最相关的块，并将其交给模型。答案扎根于*文档所说的内容*。如果文档没有改变，明天的相同查询将返回相同的上下文。

**Agent Memory** 在 agent 运行时积累的体验流上运行。没有人预先编写它——它是随着会话的发生而写入的。它捕获用户告诉 agent 的内容、做出的决策及其原因，以及仅通过交互浮现的偏好（“我喜欢深色模式”，“总是使用 TypeScript”，“我们已经尝试过那种方法并且失败了”）。这正是普通 RAG 索引无处存储的材料，因为它不在您的文档中——它*源于*使用情况。

MemoraNexus 正是为这项第二项工作而构建的。它将 Memory 组织为世界事实（通用知识）、经验事实（发生过什么）和心理模型（整合的偏好和模式）——这是静态文档索引所不具备的结构。

## RAG 停止与 Memory 开始的地方

判断信息属于哪一层的一个简单方法：

- **“API 引用关于分页说了什么？”** → RAG。答案存在于您的文档中。
- **“我们上周关于分页决定了什么？”** → Memory。答案存在于过去的会话中。
- **“我们的退款政策是什么？”** → RAG。这是已编写的知识。
- **“这个用户通常想要简洁还是详细的解释？”** → Memory。这是一种习得的偏好。

RAG 止步于您的语料库边缘。当一个有用的事实是 agent *学到*的东西而不是作者*写*的东西的那一刻，你就进入了 Memory 领域。LlamaIndex 为您提供第一层的检索引擎；MemoraNexus 为您提供第二层的 Memory 引擎。

## 添加 Memory 层（工具 + 自动 BaseMemory）

`memoranexus-llamaindex` 包提供了两种互补的模式。您可以单独使用其中一种，或者同时使用两者。

**自动 Memory（`MemoraNexusMemory`）** 实现了 LlamaIndex 的 `BaseMemory` 接口，因此 Memory 的发生不需要 agent 进行思考。在每一轮中，`aget(input)` 从 MemoraNexus 召回相关的 Memory 并将其作为系统消息前置；`aput(message)` 保留该消息以供未来的 recall 使用。将其作为 `memory=` 传递给 agent：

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

**Agent 驱动的工具（`MemoraNexusToolSpec`）** 暴露了 retain、recall 和 reflect 作为 agent 可以选择调用的工具。这适用于您希望模型决定*何时*值得写入或搜索 Memory，而不是在每一轮都这样做的时候：

```python
from memoranexus_client import MemoraNexus
from memoranexus_llamaindex import MemoraNexusToolSpec
from llama_index.core.agent import ReActAgent
from llama_index.llms.openai import OpenAI

client = MemoraNexus(base_url="http://localhost:8888")

spec = MemoraNexusToolSpec(
    client=client,
    bank_id="user-123",
    mission="Track user preferences",
)
tools = spec.to_tool_list()

agent = ReActAgent(tools=tools, llm=OpenAI(model="gpt-4o"))
```

您可以使用 `spec.to_tool_list(spec_functions=["recall_memory", "reflect_on_memory"])` 或通过带有 `include_retain` / `include_recall` / `include_reflect` 标志的 `create_memoranexus_tools(...)` 工厂来限制暴露哪些工具。这两种模式共享同一个银行（bank），因此自动存储的事实可用于显式的 recall 工具，反之亦然。完整的参数表请参阅 [LlamaIndex 集成文档](/sdks/integrations/llamaindex)。

## 连接 LlamaIndex 到 MemoraNexus

安装和首次运行接线已在 [LlamaIndex 设置指南](/guides/2026/05/04/guide-llamaindex-memory-with-memoranexus) 中涵盖。简而言之：`pip install memoranexus-llamaindex`，将 `MemoraNexus` 客户端指向 MemoraNexus Cloud 或本地 API，并传递一个稳定的 `bank_id`。一旦完成此操作，请回到此处了解 Memory 如何与您的 RAG 索引并存。

## 一起使用 RAG 和 Memory

清晰的架构保持这两层分离，并允许 agent 利用两者：

- 您的 **LlamaIndex 查询引擎 / 检索器** 保持不变——基于您的文档索引提供接地答案。
- **MemoraNexus Memory** 通过 `MemoraNexusMemory` 叠加，实现每轮自动的 recall 和 retain。
- 可选地，暴露一个显式的 `reflect` 工具，以便 agent 可以根据需要处理累积的 Memory。

该集成正是为此组合而设计的。您可以同时附加自动 Memory 和一部分工具——让 `MemoraNexusMemory` 处理 recall/retain，而工具规范仅暴露 `reflect`：

```python
from memoranexus_llamaindex import create_memoranexus_tools, MemoraNexusMemory

# Automatic memory for context enrichment
memory = MemoraNexusMemory.from_client(client=client, bank_id="user-123")

# Explicit reflect tool only; memory handles recall/retain
tools = create_memoranexus_tools(
    client=client,
    bank_id="user-123",
    include_retain=False,
    include_recall=False,
    include_reflect=True,
)

agent = ReActAgent(tools=tools, llm=llm)
response = await agent.run("What should I prioritize?", memory=memory)
```

您的 RAG 工具就在这个相同的 `tools` 列表中。现在，agent 在同一运行中从索引检索接地知识并从 Memory 回忆习得的上下文——文档告诉它*什么是真实的*，Memory 告诉它*这个用户和项目决定了什么*。

## 验证 Memory 是否正常工作

因为 Memory 关乎跨会话的连续性，所以请在两次运行中进行验证，而不是一次：

1. 使用稳定的 `bank_id` 运行 agent 一次，并陈述一个偏好或决策（“我喜欢深色模式”）。
2. 使用*相同*的 `bank_id` 开始一个新的会话。
3. 询问依赖于早期回合的问题（“你应该如何格式化我的输出？”）。
4. 确认 `MemoraNexusMemory` 在没有手动工具调用的情况下注入了早期的上下文。

如果第二次运行使用了第一次运行的细节来回答，则 Memory 层正在工作。为了确认它与 RAG 是分开的，请询问一个您的文档无法回答但过去的会话可以回答的问题——如果 agent 仍然答对了，那么答案来自 Memory。

## 常见错误

### 将 RAG 视为 Memory

将对话历史或用户偏好塞入您的文档索引是脆弱的，并且会模糊已编写的知识与涌现的经验。让索引用于文档，并让 MemoraNexus 持有 Memory。

### 每次运行使用新的 Bank ID

连续性取决于重用相同的 `bank_id`。每次运行都使用一个新的 bank 会给 agent 带来健忘症——recall 和 retain 永远不会命中同一个存储。

### 期望 Memory 回答文档问题

Memory 保存的是 agent 学到的东西，而不是您的完整语料库。“手册的第 4 节说了什么”是一个 RAG 问题；不要期望 Memory 替代索引。

### 在专用 agent 上留空 Mission

Bank `mission` 指导事实提取。对于领域特定的 agent，描述性的 Mission（“跟踪项目决策和编码偏好”）比默认值能产生更精确的 Memory。

## 常见问题

### 我需要 MemoraNexus Cloud 吗？

没有配置托管云。将 `MemoraNexus` 客户端指向您运营的服务器；`http://localhost:8888` 只是一个本地示例。

### 添加 Memory 会替换我的 RAG 管道吗？

不会。它们是独立的层。您的 LlamaIndex 检索器继续回答文档问题；MemoraNexus 在顶层添加了过去的会话和偏好 recall。

### 我应该使用 MemoraNexusMemory 还是 MemoraNexusToolSpec？

从 `MemoraNexusMemory` 开始，以实现每轮自动的 recall 和 retain。当 agent 应该明确决定何时存储、搜索或 reflect 时，使用 `MemoraNexusToolSpec`——当您想要自动 Memory 加上按需的 `reflect` 工具时，可以将两者结合使用。

### 偏好和决策实际上存储在哪里？

存储在由您的 `bank_id` 键控的 MemoraNexus bank 中，组织为世界事实、经验事实和心理模型——而不是在您的文档索引中。

## 下一步

- 遵循 [LlamaIndex 设置指南](/guides/2026/05/04/guide-llamaindex-memory-with-memoranexus) 进行安装和首次运行接线
- 如果您想要托管 Memory 后端，从 MemoraNexus Cloud 开始（托管服务未配置）
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的 recall API](/developer/api/recall)
- 查看 [MemoraNexus 的 retain API](/developer/api/retain)
- 阅读 [LlamaIndex 集成文档](/sdks/integrations/llamaindex)
