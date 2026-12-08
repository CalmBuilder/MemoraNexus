---
title: "指南：CrewAI 团队间的共享内存"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, crewai, multi-agent, memory]
description: "决定 CrewAI 团队是共享一个 MemoraNexus 内存库，还是为每个智能体提供独立的隔离库，以及内存如何在智能体之间流动。"
image: /img/guides/guide-crewai-shared-memory-across-a-crew.svg
hide_table_of_contents: true
---

> **包可用性：** MemoraNexus 品牌的软件包目前尚未发布。本页上的包管理器安装命令仅为历史示例，在配置可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云服务、注册页面、公共软件包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布说明的内容均描述了一个未经核实的历史工作流程。请使用您自行操作的服务器和凭据。


![指南：CrewAI 团队间的共享内存](/img/guides/guide-crewai-shared-memory-across-a-crew.svg)

如果你运行一个多智能体 CrewAI 团队，真正的问题不是是否添加内存，而是如何界定其范围。**CrewAI 团队间的共享内存**意味着每个智能体——研究员、分析师、写手——都读写同一个 MemoraNexus 库，因此一个智能体产生的发现对其他智能体可见。另一种选择是每个智能体隔离，即每个角色保留自己的库并专业化，避免交叉污染。

这是一个策略决策，而不是安装步骤。CrewAI 已经通过 `ExternalMemory` 暴露了存储边界，而 MemoraNexus 的 `MemoraNexusStorage` 接入其中：`search()` 映射到任务开始时的 recall，`save()` 映射到任务完成后的 retain。你对 `bank_id` 和 `per_agent_banks` 的选择决定了团队是像一个拥有共享笔记本的团队那样运作，还是一组拥有私人文件的专家。

本指南涵盖何时共享团队库有帮助，何时每个智能体隔离更好，内存如何在启动期间在智能体之间实际流动，以及一种兼顾两者的混合模式。如果你还没有连接集成，请先使用 [CrewAI 设置指南](/guides/2026/05/04/guide-crewai-memory-with-memoranexus) 完成连接，然后回来选择范围策略。

<!-- truncate -->

> **快速回答**
>
> 1. 默认使用一个共享团队库：`MemoraNexusStorage(bank_id="my-crew")`。
> 2. 每个智能体随后读写相同的内存——研究员的发现对写手可见。
> 3. 当角色应专业化而不混合所有保留细节时，切换到 `per_agent_banks=True`。
> 4. 对于混合模式，保持共享库用于协调，并为一个智能体提供私有的 `MemoraNexusStorage` 实例作为草稿空间。
> 5. 通过在第一次运行中让智能体 A 存储一个事实，并在第二次运行中让智能体 B recall 它来验证。

## 为什么团队需要共享内存

团队是一个集体，当知识在交接过程中不会蒸发时，团队的工作效果最好。在一次启动中，CrewAI 按顺序运行任务：研究员收集发现，然后写手总结它们。在该次运行内，CrewAI 将任务输出沿链条传递。但在跨运行之间——当你第二次、第三次甚至第十次启动同一个团队时——如果没有持久化机制，这种连续性就会消失。

共享内存是将团队从一次性管道转变为积累知识的机构的关键。当所有智能体写入同一个库时，团队构建了一个共享的事实、实体和关系库，每个角色都可以利用。研究员不会重新研究上周已经覆盖过的主题；写手会回忆起团队之前确定的语气和结论。这对于重复执行相同工作的研究、规划和运营团队来说是最自然的契合。

MemoraNexus 使共享库不仅仅是一个转录转储。在 retain 上，它从原始任务输出中提取事实、实体和关系；在 recall 上，它运行语义搜索、BM25、图遍历和重排序，以显示与当前任务相关的内容。因此，共享团队库不仅仅是“每个人都能看到一切”，而是“每个人都能看到当下重要的内容”。

## 一个共享团队库 vs 每个智能体库

选择取决于你的智能体是协作完成一个交付物，还是在不同的关注点上专业化。

**当以下情况时使用一个共享团队库：**

- 智能体朝着相同的输出工作，并且需要彼此的上下文（例如向写手提供信息的研究员）。
- 你想要机构或团队记忆——决策、惯例和发现，这些超越了任何单一角色。
- 协调比专业化更重要。

```python
storage = MemoraNexusStorage(bank_id="research-crew")
crew = Crew(agents=[researcher, writer], tasks=[...],
            external_memory=ExternalMemory(storage=storage))
```

**当以下情况时使用每个智能体库：**

- 每个角色应该 retain 自己更窄范围的内存，而不吸收来自其他角色的每一个细节。
- 混合内存会增加噪音——例如，一个事实核查代理，其库应保持干净，不受写手草稿的影响。
- 专业化比协调更重要。

```python
storage = MemoraNexusStorage(bank_id="research-crew", per_agent_banks=True)
# Researcher -> "research-crew-researcher"
# Writer     -> "research-crew-writer"
```

使用 `per_agent_banks=True` 时，每个智能体的 `save()` 落入基于其角色派生的库中。如果需要不同的命名方案，请传递一个 `bank_resolver` ——一个 `(bank_id, agent) -> bank_id` 函数——以获得完全控制。

共享内存有利于协调；隔离内存有利于专业化。大多数团队从一个共享库开始，只有当特定角色明显需要一个干净、狭窄的存储时才进行拆分。

## 内存如何在智能体之间流动

理解流动很重要，因为 CrewAI 的自动内存调用行为与你可能假设的不同。

在启动期间，CrewAI 在每个任务开始时调用 `search()`，并在每个任务完成后调用 `save()`。对于单个共享库，这很简单：每个 `save()` 写入 `my-crew`，每个 `search()` 从 `my-crew` 读取。研究员保留的发现会在写手任务开始时被召回，因此内存自动在团队中向前流动。

关于 `per_agent_banks=True` 有一个重要的细微差别。CrewAI 的 `search()` 方法不接收智能体参数，因此自动任务开始 recall 查询的是**基础库**，而不是每个智能体库——尽管 `save()` 仍然写入每个智能体库。换句话说，每个智能体模式隔离了写入，但没有隔离自动读取。如果你真正需要每个智能体的搜索隔离，请为每个智能体创建一个单独的 `MemoraNexusStorage` 实例，而不是依赖 `per_agent_banks`。

对于显式的、由智能体控制的内存流动，请将 `MemoraNexusReflectTool` 添加到需要的智能体中。与其使用原始的 recall 片段，调用此工具的智能体会获得一个综合的、具有处置意识的回答，涵盖所有相关内存——当研究员应该在开始前检查“我们已经知道什么？”或者写手应该在起草前 recall 之前的结论时，这非常有用。reflect 工具接受自己的 `bank_id`，因此你可以将一个智能体指向共享库，而在同一个团队中将另一个智能体指向私有库。

## 连接 CrewAI 到 MemoraNexus

如果你还没有安装和连接集成，请遵循专门的设置指南——它涵盖了 `pip install memoranexus-crewai`、Cloud 或自托管的 `configure(...)`，以及将 `MemoraNexusStorage` 连接到 `ExternalMemory`：

- [指南：使用 MemoraNexus 添加 CrewAI 持久化内存](/guides/2026/05/04/guide-crewai-memory-with-memoranexus)

一旦团队能够运行内存，本指南的其余部分就是关于如何选择其范围。

## 混合模式：共享上下文加上私有草稿

你不必选择一个极端。一种常见的模式是用于协调的共享团队库，加上为一个需要草稿空间的智能体提供的私有库。

共享库保存团队的机构记忆：每个角色都应该看到的发现、决策和惯例。然后，对于一个生成大量中间推理且你不希望污染共享存储的智能体——比如正在处理草稿的分析师——为该智能体提供第二个私有的 `MemoraNexusStorage`（或私有库 reflect 工具），它可以在其上独立写入。

```python
# Shared crew memory: everyone coordinates through this bank
shared = MemoraNexusStorage(bank_id="research-crew",
                          mission="Track research findings and crew decisions.")

# Private scratch for the analyst, kept out of the shared bank
analyst_scratch = MemoraNexusReflectTool(bank_id="research-crew-analyst-scratch")
analyst = Agent(role="Analyst", goal="...", backstory="...",
                tools=[analyst_scratch])

crew = Crew(agents=[researcher, analyst, writer], tasks=[...],
            external_memory=ExternalMemory(storage=shared))
```

团队通过 `ExternalMemory` 在共享库中进行协调，而分析师则通过 reflect 工具在其自己的私有库上进行推理。在共享库上设置 `mission` 有助于 MemoraNexus 围绕团队的实际目的组织其保留的内容。

## 验证共享内存是否正常工作

共享内存的意义在于，一个智能体的输出在后续运行中出现在另一个智能体的上下文中。测试正是这一点：

1. 运行团队一次，让早期智能体（研究员）产生一个包含难忘事实或决定的输出。
2. 让运行结束，以便 CrewAI 的 `save()` 将该输出保留到共享库。
3. 再次启动团队，针对不同的智能体（写手）进行相关任务。
4. 确认写手在没有手动提醒的情况下回忆起了 earlier 的事实。

例如：第一次运行让研究员分析 Rust 的好处并存储发现。第二次运行将任务更改为“比较 Rust 和 Go”——如果团队自动带回早期的 Rust 分析，则共享内存正在工作。

如果第二次运行无法 recall 第一次运行，请开启 `verbose=True`，确认两次运行使用了相同的 `bank_id`，并检查 retain 调用是否确实完成。

## 常见错误

### 假设每个智能体库也隔离 recall

`per_agent_banks=True` 隔离了 `save()` 写入，但 CrewAI 的自动 `search()` 仍然查询基础库，因为它没有传递智能体。为了实现真正的每个智能体搜索隔离，请为每个智能体使用单独的 `MemoraNexusStorage` 实例。

### 过早拆分为每个智能体库

大多数团队首先受益于共享内存。只有当某个角色的库明显需要保持干净和狭窄时，才隔离该角色——而不是默认这样做。

### 在运行之间更改库 ID

Recall 仅在两次运行使用相同的 `bank_id` 时才会带回早期的上下文。使用不同的库 ID 测试第二次运行看起来像是损坏的 recall，但实际上是范围不匹配。

### 使命过于模糊

如果你设置了库 `mission`，使其足够具体以指导提取。模糊的使命给 MemoraNexus 提供了很少的组织内存的依据。

## 常见问题

### 我需要 MemoraNexus Cloud 吗？

不需要。自托管的 MemoraNexus 服务器也可以工作——将 `configure(memoranexus_api_url=...)` 指向你的本地 API（例如 `http://localhost:8888`）并丢弃 API 密钥。

### 整个团队默认应该共享一个库吗？

通常是。从用于协调的一个共享库开始，只有当特定角色需要隔离、更窄范围的内存时，才拆分为每个智能体库。

### 一个智能体的内存如何到达另一个智能体？

通过共享库。使用单个 `bank_id` 时，每个智能体的 `save()` 写入其中，每个任务开始的 `search()` 从中读取，因此发现自动向前流动。添加 `MemoraNexusReflectTool` 以实现显式的、由智能体控制的 recall。

### 我可以在一个团队中混合共享和隔离内存吗？

可以。通过 `ExternalMemory` 使用共享库进行协调，并为特定智能体提供私有的 `MemoraNexusStorage` 实例或私有库 reflect 工具作为草稿。

## 下一步

- 首先使用 [CrewAI 设置指南](/guides/2026/05/04/guide-crewai-memory-with-memoranexus) 设置集成
- 如果你想使用托管内存后端，请从 MemoraNexus Cloud 开始（托管服务未配置）
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的 recall API](/developer/api/recall)
- 查看 [MemoraNexus 的 retain API](/developer/api/retain)
- 阅读 [CrewAI 集成文档](/sdks/integrations/crewai)
