---
title: "指南：使用 MemoraNexus 添加 Agno 内存"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, agno, agents, memory]
description: "使用 memoranexus-agno 工具包通过 MemoraNexus 添加 Agno 内存，使您的代理能够 recall 相关事实并在会话之间 retain 其所学内容。"
image: /img/guides/guide-agno-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **API 令牌示例：** `YOUR_API_TOKEN` 是服务器操作员仅在需要身份验证时提供的令牌的占位符；默认本地服务器没有账户身份验证。


> **软件包可用性：** 目前未发布带有 MemoraNexus 品牌标识的软件包。本页上的软件包管理器安装命令仅为历史示例，在配置了受信任的发布版本之前不应运行。请使用此仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共软件包注册表或托管推理端点。下面描述的任意云注册、定价、托管 API 密钥或目录发布说明均描述了一个未经核实的历史工作流程。请使用您自行操作的服务器和凭据。


![指南：使用 MemoraNexus 添加 Agno 内存](/img/guides/guide-agno-memory-with-memoranexus.svg)

如果您希望为 **Agno** 添加 **MemoraNexus** 内存，最简洁的设置是使用 `memoranexus-agno` 工具包。它扩展了 Agno 的原生 `Toolkit` 基类，并为您的代理提供了三个内存工具 — retain、recall 和 reflect — 以便代理可以存储其学到的内容、搜索相关事实，并在跨会话的情况下对其自身的内存进行推理。

这对于 Agno 来说非常合适，因为 Agno 代理已经是基于工具的。您无需附加单独的内存系统，而是像添加任何其他工具包一样，将 `MemoraNexusTools` 添加到代理的 `tools` 列表中，由模型决定何时存储或 recall。您还可以预先 recall 内存，并通过 `memory_instructions` 将其注入系统提示中，从而在第一个回合之前就提供上下文。

本指南将逐步介绍如何安装工具包、将其指向您的 MemoraNexus 后端、连接按用户划分的内存库，以及一个快速验证流程，以便您可以确认内存确实在被使用。在工作期间，请保持 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 在旁边。

<!-- truncate -->

> **快速回答**
>
> 1. `pip install memoranexus-agno`。
> 2. 设置 `MEMORANEXUS_API_KEY`（Cloud）或将 `memoranexus_api_url` 指向您的自托管服务器。
> 3. 将 `MemoraNexusTools(bank_id="user-123", memoranexus_api_url="...")` 添加到代理的 `tools` 列表中。
> 4. 内存库从 `bank_id`、自定义解析器或 `RunContext.user_id` 中解析。
> 5. 验证后续运行是否回忆起了早期运行所存储的内容。

## 前提条件

在开始之前，请确保您拥有：

- Python >= 3.10 且已安装 `agno`
- 您可操作的可达 MemoraNexus 服务器
- 为您的 Agno 代理配置的模型（例如 `OpenAIChat`）

## 第 1 步：安装工具包

将工具包与 Agno 一起安装。

```bash
pip install memoranexus-agno
```

`MemoraNexusTools` 扩展了 Agno 的原生 `Toolkit` 基类，就像 `Mem0Tools` 一样，因此它可以无缝插入现有代理中，而不会改变 Agno 的工作方式。

## 第 2 步：将工具包指向 MemoraNexus

对于 MemoraNexus Cloud，请将您的 API 密钥设置为环境变量（或直接传递 `api_key=`）：

```bash
export MEMORANEXUS_API_KEY="YOUR_API_TOKEN"
```

然后将工具包添加到您的代理中：

```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from memoranexus_agno import MemoraNexusTools

agent = Agent(
    model=OpenAIChat(id="gpt-4o-mini"),
    tools=[MemoraNexusTools(
        bank_id="user-123",
        memoranexus_api_url="http://localhost:8888",
        api_key="YOUR_API_TOKEN",  # or set MEMORANEXUS_API_KEY env var
    )],
)

agent.print_response("Remember that I prefer dark mode")
agent.print_response("What are my preferences?")
```

对于自托管的 MemoraNexus 服务器，请将 URL 替换为您的本地端点（例如，当使用 `./scripts/dev/start-api.sh` 运行时使用 `http://localhost:8888`）。

## 第 3 步：全局配置一次（可选）

与其向每个工具包传递连接详细信息，不如一次性配置它们：

```python
from memoranexus_agno import configure, MemoraNexusTools

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key="your-api-key",       # Or set MEMORANEXUS_API_KEY env var
    budget="mid",                  # Recall budget: low/mid/high
    max_tokens=4096,               # Max tokens for recall results
    tags=["env:prod"],             # Tags for stored memories
    recall_tags=["scope:global"],  # Tags to filter recall
    recall_tags_match="any",       # Tag match mode: any/all/any_strict/all_strict
)

# Now create the toolkit without passing connection details
tools = [MemoraNexusTools(bank_id="user-123")]
```

## 工具包如何使用内存

添加 `MemoraNexusTools` 后，代理可以调用以下三个工具：

- **`retain_memory`** — 将信息存储到长期内存中
- **`recall_memory`** — 在长期内存中搜索相关事实
- **`reflect_on_memory`** — 从记忆中合成合理的回答

您可以通过切换 `enable_retain`、`enable_recall` 和 `enable_reflect` 来仅包含您需要的工具：

```python
tools = [MemoraNexusTools(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
    enable_retain=True,
    enable_recall=True,
    enable_reflect=False,  # Omit reflect
)]
```

如果您希望在第一个回合之前就存在内存，请使用 `memory_instructions` 预先 recall 相关内存并将其注入系统提示中：

```python
from memoranexus_agno import MemoraNexusTools, memory_instructions

agent = Agent(
    model=OpenAIChat(id="gpt-4o-mini"),
    tools=[MemoraNexusTools(
        bank_id="user-123",
        memoranexus_api_url="http://localhost:8888",
    )],
    instructions=[memory_instructions(
        bank_id="user-123",
        memoranexus_api_url="http://localhost:8888",
    )],
)
```

对于更低级别的行为，请阅读 [MemoraNexus 的 recall API](/developer/api/recall) 和 [MemoraNexus 的 retain API](/developer/api/retain)。

## 按用户划分的内存库

内存库 ID 的解析顺序如下：

1. **`bank_resolver`** — 自定义可调用的 `(RunContext) -> str`
2. **`bank_id`** — 传递给构造函数的静态内存库 ID
3. **`run_context.user_id`** — 自动按用户划分的内存库

这意味着您可以通过向代理传递 `user_id` 来为每个用户提供独立的内存，或者通过自定义解析器在团队间共享一个内存库：

```python
# Per-user banks from RunContext
agent = Agent(
    model=OpenAIChat(id="gpt-4o-mini"),
    tools=[MemoraNexusTools(memoranexus_api_url="http://localhost:8888")],
    user_id="user-123",  # Used as bank_id
)

# Custom resolver
def resolve_bank(ctx):
    return f"team-{ctx.user_id}"

agent = Agent(
    model=OpenAIChat(id="gpt-4o-mini"),
    tools=[MemoraNexusTools(
        bank_resolver=resolve_bank,
        memoranexus_api_url="http://localhost:8888",
    )],
)
```

## 验证内存是否正常工作

一个好的测试序列是：

1. 创建一个带有 `MemoraNexusTools` 的代理
2. 告诉它一些值得记住的事情
3. 针对同一个内存库开始一个新的运行
4. 询问关于之前的事实

例如：

```python
agent.print_response("Remember that I prefer dark mode")
agent.print_response("What are my preferences?")
```

如果第二个响应显示了之前的偏好，则说明设置正在正常工作。

## 常见错误

### 未提供内存库

如果没有 `bank_resolver`、`bank_id` 或 `user_id` 进行解析，工具包就没有可供读取或写入的内存库。请确保至少设置了这三个中的一个。

### 期望跨内存库的 recall

每个内存库都是隔离的。在一个内存库 ID 下存储的内存不会出现在另一个内存库中，因此在整个运行过程中请保持您的内存库策略一致。

### 忘记设置 API 密钥

对于 MemoraNexus Cloud，请设置 `MEMORANEXUS_API_KEY` 或将 `api_key=` 传递给工具包或 `configure()`。如果没有它，对 Cloud 的调用将无法进行身份验证。

### 禁用了您需要的工具

`enable_retain`、`enable_recall` 和 `enable_reflect` 默认值为 `True`。如果您关闭其中一个，代理就会失去该能力 — 例如，禁用 recall 意味着它可以存储但永远无法搜索。

## 常见问题解答

### 我需要 MemoraNexus Cloud 吗？

不需要。自托管的 MemoraNexus 服务器也可以工作 — 只需将 `memoranexus_api_url` 指向您自己的服务器，而不是 Cloud URL。

### 这会改变我使用 Agno 的方式吗？

不会。`MemoraNexusTools` 扩展了 Agno 的原生 `Toolkit`，因此您可以像添加任何其他工具包一样，将其添加到代理的 `tools` 列表中。

### 内存的作用域是如何定义的？

按内存库划分。内存库从 `bank_resolver` 解析，然后是 `bank_id`，最后是 `RunContext.user_id`。

### 我可以控制代理获得哪些工具吗？

可以。使用 `enable_retain`、`enable_recall` 和 `enable_reflect` 仅包含您想要的工具。

## 下一步

- 启动并保护您操作的服务器
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的 recall API](/developer/api/recall)
- 查看 [MemoraNexus 的 retain API](/developer/api/retain)
- 阅读 [Agno 集成文档](/sdks/integrations/agno)
