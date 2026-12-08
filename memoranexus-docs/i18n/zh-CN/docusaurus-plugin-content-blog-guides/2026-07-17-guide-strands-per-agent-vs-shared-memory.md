---
title: "指南：Strands 代理中的独立代理与共享记忆库"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, strands, multi-agent, memory]
description: "当多个 Strands 代理协作时，如何在独立代理记忆库（隔离）和共享记忆库（机构记忆）之间做出选择，使用 MemoraNexus 的原生 @tool retain、recall 和 reflect。"
image: /img/guides/guide-strands-per-agent-vs-shared-memory.svg
hide_table_of_contents: true
---

> **包可用性：** MemoraNexus 品牌的软件包目前尚未发布。本页上的包管理器安装命令仅为历史示例，在配置可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。下面描述的任何云注册、定价、托管 API 密钥或目录发布说明均描述了一个未经核实的历史工作流程。请使用您自己运营的服务器和凭据。


![指南：Strands 代理中的独立代理与共享记忆库](/img/guides/guide-strands-per-agent-vs-shared-memory.svg)

当您使用 Strands Agents SDK 构建多代理系统时，最大的记忆决策是**独立代理与共享记忆**库：是每个代理保留一个私有库，还是多个代理写入一个共享库？ MemoraNexus 将每个记忆操作的范围限定为一个 `bank_id`，因此这个选择只是为每个代理传递给 `create_memoranexus_tools(bank_id=...)` 的值——但它决定了您的代理是保持隔离还是共同建立机构记忆。

单个 Strands 代理很简单：一个用户，一个库。有趣的问题出现在规划者将任务移交给研究员，研究员移交给写作者时，您需要决定他们每个人被允许记住关于其他人的哪些内容。独立代理库为您提供清晰的隔离和没有交叉污染。共享库让整个团队拥有一个记忆，因此一个代理学到的事实在下一次运行时对所有代理都可用。

本指南是一个**库策略**指南，而不是另一个安装教程——[设置指南](/guides/2026/05/04/guide-strands-memory-with-memoranexus)已经涵盖了工具的连接。这里我们专注于何时隔离、何时共享，以及如何运行混合模式，其中代理读取共享库但写入自己的库。

<!-- truncate -->

> **快速回答**
>
> 1. 为每个 Strands 代理提供带有 `create_memoranexus_tools(bank_id=...)` 的 MemoraNexus 工具。
> 2. 当代理不得互相污染上下文时，使用**独立代理库**。
> 3. 当团队应建立一个机构记忆时，使用**共享库**。
> 4. 对于混合模式，将 `memory_instructions()` 指向共享库（读取），并将 retain 工具分配给私有库（写入）。
> 5. 通过用一个代理存储事实并检查谁能 recall 它来验证隔离性。

## 库策略决策

每个 MemoraNexus 工具每次调用仅作用于一个库，且库隔离是严格的——不存在跨库泄漏。在 Strands 术语中，您传递给 `bank_id`（以及 `create_memoranexus_tools()`）的 `memory_instructions()` 就是整个策略。两个共享一个 `bank_id` 的代理共享一个记忆；两个具有不同 `bank_id` 值的代理对彼此不可见。

因此，决策简化为您对每对协作代理提出的一个问题：**一个代理学到的东西是否应该对另一个可见？**

- 如果是，他们共享一个库。
- 如果不是，他们各自拥有自己的库。
- 如果“有时”——读取共享，写入私有——则使用下面的混合模式。

由于工具是传递给 `Agent(tools=[...])` 的普通函数，您可以在一个系统中自由混合策略。一个规划者可以拥有私有库，而三个工作者共享一个公共库。SDK 没有任何内容强制要求单一的全局选择。

## 何时每个代理应拥有自己的库

当代理扮演真正不同的角色，并且混合它们的记忆弊大于利时，为每个代理提供其自己的 `bank_id`。

适合使用独立代理库的情况：

- **不同的人格或倾向。** 怀疑论审查者代理和乐观头脑风暴代理不应模糊它们学到的上下文。
- **不同代理后面的不同用户。** 如果每个代理代表不同的最终用户，按用户的库为您提供平台保证的硬分离。
- **嘈杂或一次性工作者。** 生成大量低价值观察结果的草稿代理不应污染谨慎代理所依赖的库。
- **安全或多租户边界。** 当一个代理绝不能看到另一个代理的数据时，单独的库是边界。

连接方式为每个代理一个库：

```python
from strands import Agent
from memoranexus_strands import create_memoranexus_tools

planner = Agent(tools=create_memoranexus_tools(bank_id="planner"))
researcher = Agent(tools=create_memoranexus_tools(bank_id="researcher"))
writer = Agent(tools=create_memoranexus_tools(bank_id="writer"))
```

每个代理获得自己的 `memoranexus_retain`、`memoranexus_recall` 和 `memoranexus_reflect` 工具，所有这些都限定在其库的范围内。研究员保留的内容永远不会被写作者召回。

## 何时代理应共享一个库

当团队实际上是一个朝着一个结果努力的团队，并且应该积累共享的机构记忆时，在几个代理之间使用一个 `bank_id`。

适合使用共享库的情况：

- **关于一个主题的流水线。** 规划者、研究员和写作者都在处理同一份报告，当研究员发现的事实被写作者召回时，他们会受益。
- **项目或会话记忆。** 团队关于一个项目学到的所有内容都属于一个地方，按项目而不是按代理进行键控。
- **必须携带上下文的移交。** 当代理 A 将任务移交给代理 B 时，共享库意味着 B 从 A 已经确立的内容开始，而无需您手动序列化它。

连接方式为每个代理使用相同的库：

```python
from strands import Agent
from memoranexus_strands import create_memoranexus_tools

BANK = "project-atlas"

planner = Agent(tools=create_memoranexus_tools(bank_id=BANK))
researcher = Agent(tools=create_memoranexus_tools(bank_id=BANK))
writer = Agent(tools=create_memoranexus_tools(bank_id=BANK))
```

现在，来自任何代理的 `memoranexus_retain` 都写入 `project-atlas`，来自任何代理的 `memoranexus_recall` 都读取整个团队的记忆。 `memoranexus_reflect` 综合了团队存储的所有内容，这正是当几个代理各自贡献了画面的一部分时您所想要的。

## 将 Strands 连接到 MemoraNexus

本指南假设工具已经连接好。如果您尚未安装和连接 `memoranexus-strands`，请遵循 [Strands 设置指南](/guides/2026/05/04/guide-strands-memory-with-memoranexus)——它涵盖了 `pip install memoranexus-strands`，将工具指向 MemoraNexus Cloud 或使用 `configure()` 的本地服务器，以及原生 `@tool` 模式，该模式为每个代理提供 `memoranexus_retain`、`memoranexus_recall` 和 `memoranexus_reflect`。然后回来选择库。

## 混合模式：共享读取，私有写入

通常您想要两者的最佳结合：每个代理都应该**读取**团队的共享记忆，但**写入**仅到其自己的库，这样私有的工作笔记就不会泄露到共享记录中，直到您提升它们。

MemoraNexus 使这变得自然，因为读取和写入是具有各自库范围的不同工具。通过 `memory_instructions()` 注入共享库（读取），并将 retain 工具分配给私有库（写入）：

```python
from strands import Agent
from memoranexus_strands import create_memoranexus_tools, memory_instructions

SHARED = "project-atlas"          # read: team institutional memory
PRIVATE = "researcher"            # write: this agent's own notes

# Recall the shared bank into the system prompt (read side)
shared_context = memory_instructions(bank_id=SHARED)

# Retain/recall tools scoped to the private bank (write side)
tools = create_memoranexus_tools(bank_id=PRIVATE)

researcher = Agent(
    tools=tools,
    system_prompt=f"You are a research agent.\n\n{shared_context}",
)
```

代理在每个运行时开始时通过 `memory_instructions()` 注入团队的共享上下文，但它决定通过 `memoranexus_retain` 存储的任何内容都会落入其私有库。要将发现提升到共享记忆，retain 它显式地到 `SHARED` ——例如，通过使用限定于共享库的单独工具集，或者通过给予一个“发布者”代理对共享库的写入权限，而其他代理对其保持只读。

您还可以使用 recall 标签缩小每个代理返回的共享库内容，因此几个代理共享一个库，但每个代理拉取自己的切片；请参阅 [Strands 集成文档](/sdks/integrations/strands) 中的 `recall_tags`。

## 验证库策略

确认隔离和共享行为符合您的预期：

1. 使用代理 A，存储一个独特的信息（例如，“API 截止日期是 3 月 3 日”）。
2. 使用代理 B，询问该信息。
3. 如果 A 和 B **共享**一个库，B 应该 recall 它。如果它们是**隔离**的，B 则不应该。
4. 对于混合模式，确认来自 A 的私有写入 *不* 对 B 可见，直到您将其提升到共享库，但共享上下文 *会* 注入到两者中。

如果结果符合您的预期策略，则库连接正确。如果不是，请检查每个代理的 `bank_id`（以及传递给 `memory_instructions()` 的库）是否正是您所期望的。

## 常见错误

### 在需要隔离时共享一个库

如果两个代理意外共享一个 `bank_id`，一个代理的嘈杂或角色特定的记忆会渗入另一个代理。当代理具有不同的人格或服务于不同的用户时，为它们提供单独的库。

### 隔离需要协作的代理

相反的错误：一个流水线，其中每个代理拥有私有库，因此移交丢失上下文，写作者无法 recall 研究员发现的内容。如果团队致力于一个结果，请共享库。

### 混合模式中读取和写入库不匹配

在共享读取/私有写入设置中，`memory_instructions()` 和 retain 工具故意指向不同的库。如果您不小心将它们指向同一个库，您将失去私有写入边界。保持两个 `bank_id` 值不同且经过深思熟虑。

### 从不稳定的内容构建 `bank_id`

如果库值在运行之间发生变化（随机 ID、时间戳），代理无法 recall 它们自己之前的记忆。从稳定的内容派生 `bank_id` ——代理角色、项目或用户。

## 常见问题

### 我需要 MemoraNexus Cloud 吗？

未配置托管云。将工具指向您运营的服务器；`http://localhost:8888` 仅是本地示例。从库选择中单独配置授权。

### 代理可以共享部分记忆但不能全部共享吗？

是的——这就是混合模式。通过 `memory_instructions()` 读取共享库，同时通过 retain 工具写入私有库。您也可以共享一个库并使用 `recall_tags`，以便每个代理拉取自己的切片。

### reflect 能在共享库上工作吗？

可以。 `memoranexus_reflect` 综合其在哪个库中被限定的所有内容的答案，因此指向共享库时，它会推理整个团队的贡献。

### 多少个库太多了？

没有硬性限制——库很便宜，隔离是严格的。让协作结构决定：每个隔离边界一个库，每个团队或项目共享库。

## 下一步

- 如果您尚未连接工具，请从 [Strands 设置指南](/guides/2026/05/04/guide-strands-memory-with-memoranexus) 开始
- 尝试 MemoraNexus Cloud（未配置托管服务）以获得托管后端
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的 recall API](/developer/api/recall)
- 查看 [MemoraNexus 的 retain API](/developer/api/retain)
- 阅读 [Strands 集成文档](/sdks/integrations/strands)
