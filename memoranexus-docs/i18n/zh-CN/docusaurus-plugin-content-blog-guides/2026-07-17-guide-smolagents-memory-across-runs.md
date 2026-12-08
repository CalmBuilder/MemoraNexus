---
title: "指南：为 SmolAgents 提供跨运行持久化记忆"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, smolagents, memory]
description: "通过 MemoraNexus 赋予 SmolAgents 跨运行记忆能力，使代码执行代理能够积累成功与失败的经验，而不是每次运行时都从零开始。"
image: /img/guides/guide-smolagents-memory-across-runs.svg
hide_table_of_contents: true
---

> **包可用性：** MemoraNexus 品牌包目前尚未发布。本页上的包管理器安装命令仅为历史示例，在配置可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。下面描述的任何云注册、定价、托管 API 密钥或目录发布说明均描述了一个未经核实的历史工作流程。请使用您自己运营的服务器和凭据。


![指南：为 SmolAgents 提供跨运行持久化记忆](/img/guides/guide-smolagents-memory-across-runs.svg)

SmolAgents 以离散的运行方式执行。每个 `agent.run(...)` 都会启动、推理、执行代码并返回 —— 然后它学到的一切都会烟消云散。本指南解决的独特问题是 **跨运行持久化记忆**：为代码执行代理提供一个持久的存储，使其能够积累特定于任务的事实，记住哪些方法有效，并避免已经遇到过的失败 —— 而不是在每次新运行时重新发现这一切。

MemoraNexus 非常适合这一场景，因为 SmolAgents 集成将记忆作为原生的 Tool 子类暴露出来。代理可以调用 `memoranexus_retain` 来存储它在一次运行中学到的内容，而新的运行可以通过回忆之前运行所发现的一切来开始。将每次运行指向同一个稳定的 bank ID，记忆就会延续下去。这不是重复设置指南的内容 —— 完整的设置指南已经存在，本指南重点介绍在其之上的跨运行积累模式。

本指南涵盖为什么每次运行的代理都从零开始、实际上值得从一次运行中保留什么、如何在新的运行开始时 recall 之前的运行，以及如何连接即插即用的 Tool 子类以使循环闭合。

<!-- truncate -->

> **快速回答**
>
> 1. `pip install memoranexus-smolagents` 并将其连接到 MemoraNexus（请参阅设置指南）。
> 2. 对于每次运行中的相同代理/用户/项目，使用一个 **稳定的 bank ID**。
> 3. 添加 `create_memoranexus_tools(bank_id=...)`，以便代理能够 retain 和 recall。
> 4. 在每次运行时通过注入先前的运行来开始，使用 `memory_instructions()`。
> 5. 验证后续运行是否使用了早期运行存储的事实进行回答。

## 为什么每次运行的代理都从零开始

SmolAgents 代理在 *单次* 运行内拥有记忆 —— 其推理步骤、工具观察结果和中间代码状态都存在于代理循环中。但是，该状态的作用域仅限于此次运行。下一次 `agent.run(...)` 将以一张白纸开始。

对于代码执行代理来说，这是昂贵的。在第一次运行中，它可能会发现库需要特定的版本锁定，API 返回分页结果，或者某种特定方法会抛出异常而另一种方法有效。在第二次运行中，这些都不存在了。代理会重新探索、重新失败并重新推导出相同的事实 —— 在它已经拥有的知识上浪费 token 和实际时间。

跨运行记忆打破了这种循环。运行边界不再擦除代理学到的内容，而是持久的存储将有用的残留物带向前方：事实、有效的方法以及值得避免的死胡同。

## 应该从运行中 retain 什么

并非运行中的所有东西都值得保留。转录内容是嘈杂的；价值在于持久的教训。适合 `memoranexus_retain` 的良好候选项包括：

- **特定于任务的事实** 代理必须发现的内容 —— 模式形状、所需的版本锁定、端点怪癖、凭据位置（永远不要包含秘密本身）。
- **有效的方法** —— “使用 `pandas.read_csv(..., sep=';')` 解析 CSV 成功了，而默认分隔符失败了。”
- **失败的方法** —— “在不分页的情况下调用端点会在 100 行处截断”，这样下一次运行就不会重蹈覆辙。
- **代理或用户在运行期间确定的决策和惯例。**

让代理在这些时刻调用 `memoranexus_retain`，或在运行结束时 retain 一个精简的摘要。关键是存储 *教训*，而不是原始的分步跟踪。MemoraNexus 在摄入时提取并合并事实，因此简短、具体的陈述 retain 效果最好。有关底层行为，请参阅 [MemoraNexus 的 retain API](/developer/api/retain)。

## 在新的运行开始时 Recall 之前的运行

新的运行应该在开始时就了解早期运行所学到的内容。有两种引入上下文的方式，它们相辅相成：

- **使用 `memory_instructions()` 前置加载。** 在运行开始前，预 recall 最相关的记忆并将其注入到系统提示中。代理从一开始就在上下文中拥有先前的教训，因此它会围绕这些教训进行规划：

  ```python
  from memoranexus_smolagents import create_memoranexus_tools, memory_instructions
  from smolagents import CodeAgent, HfApiModel

  BANK = "code-agent-project-x"

  memories = memory_instructions(
      bank_id=BANK,
      query="prior approaches, failures, and task facts for this project",
  )

  agent = CodeAgent(
      tools=create_memoranexus_tools(bank_id=BANK),
      model=HfApiModel(),
      system_prompt=f"You are a coding agent.\n\n{memories}",
  )
  ```

- **按需使用 `memoranexus_recall`。** 由于 recall 也是一种工具，当代理在前置加载的上下文未覆盖的问题上遇到困难时，它可以在运行中途搜索记忆。这保持了早期上下文的紧凑性，同时仍允许代理访问整个存储。

在每次运行中使用 **相同的 `bank_id`** 是使其起作用的关键 —— bank 是将运行联系在一起的线索。有关底层行为，请参阅 [MemoraNexus 的 recall API](/developer/api/recall)。

## 将 SmolAgents 连接到 MemoraNexus

安装并连接一次 —— 这在设置指南中有完整介绍，因此本指南不会重复：

```bash
pip install memoranexus-smolagents
```

将其指向 MemoraNexus Cloud 或本地服务器，然后继续。请参阅 **[指南：使用 MemoraNexus 添加 SmolAgents 持久化记忆](/guides/2026/05/04/guide-smolagents-memory-with-memoranexus)** 以获取完整的安装和连接演练，包括 `configure()` 和自托管。

## 代理可以调用的即插即用记忆工具

该集成提供了三个原生的 `Tool` 子类，因此代理使用记忆的方式与使用任何其他工具相同。使用工厂创建它们：

```python
from memoranexus_smolagents import create_memoranexus_tools

tools = create_memoranexus_tools(bank_id="code-agent-project-x")
```

这赋予了代理以下功能：

- **`memoranexus_retain`** —— 将事实、教训或决策存储到长期记忆中。
- **`memoranexus_recall`** —— 在长期记忆中搜索相关的前置事实。
- **`memoranexus_reflect`** —— 从存储的记忆中合成合理的回答。

您可以只包含需要的工具。对于跨运行积累循环，retain 和 recall 是 essentials；当您想要合成的回答而不是原始事实时，reflect 很有用：

```python
tools = create_memoranexus_tools(
    bank_id="code-agent-project-x",
    enable_retain=True,
    enable_recall=True,
    enable_reflect=False,
)
```

如果您更愿意单独实例化工具，`MemoraNexusRetainTool` 和 `MemoraNexusRecallTool` 接受相同的 `bank_id`。[集成文档](/sdks/integrations/smolagents) 列出了所有参数，包括用于作用域的标签和 recall 预算。

## 验证记忆跨运行持久化

测试很简单：证明第二次运行知道只有第一次运行才能学到的东西。

1. 在第一次运行中，让代理解决一个任务并调用 `memoranexus_retain` 附带一个具体的教训 —— 例如，“导出端点在 100 行处分页，因此始终传递 `page`。”
2. 让运行结束。retain 被存储到 bank 中。
3. 使用 **相同的 `bank_id`** 开始第二次运行，并通过 `memory_instructions()` 前置加载，或提出一个应该触发 `memoranexus_recall` 的问题。
4. 询问代理关于该分页行为，或观察它是否在没有重新发现的情况下围绕它进行规划。

如果第二次运行使用第一次运行中的事实进行回答，则跨运行记忆正在工作。如果它从零开始，请检查两次运行是否使用了相同的 bank ID，并且 retain 调用是否确实完成了。

## 常见错误

### 每次运行使用不同的 bank ID

bank 是将运行联系在一起的纽带。如果每次运行都生成一个新的 bank ID，则没有任何东西会持久化。为代理、用户或项目固定一个稳定的 ID。

### 保留原始转录内容

存储完整的分步跟踪会将教训淹没在噪音中。相反，Retain 简短、具体的事实和决策 —— 这正是 recall 稍后能很好地呈现的内容。

### 添加工具但从不注入上下文

给代理 `memoranexus_recall` 可以让它按需搜索，但除非您也注入 `memory_instructions()`，否则它不会自动在每次运行时以前置上下文开始。同时使用两者以实现可靠的冷启动。

### 在 retain 完成之前测试 recall

如果在第一次运行的 retain 完成之前检查第二次运行，记忆可能尚未存储。让第一次运行完成，然后再断言第二次运行记住了它。

## 常见问题

### 我需要 MemoraNexus Cloud 吗？

不需要。自托管的 MemoraNexus 服务器也可以工作 —— 将工具指向您的本地 API URL。请参阅设置指南以获取连接详细信息。

### 代理如何决定何时 retain？

代理像任何工具一样调用 `memoranexus_retain`，因此您可以提示它在自然时刻存储教训，或者在运行结束时自行 retain 一个精简的摘要。存储教训，而不是原始跟踪。

### 这会降低每次运行的速度吗？

使用 `memory_instructions()` 前置加载会在运行前增加一个 recall，并通过 `max_results` 和 `max_tokens` 保持注入上下文的界限。按需 `memoranexus_recall` 仅在代理选择调用它时才运行。

### 这仅限于 CodeAgent 吗？

不。工具遵循 SmolAgents 工具模型，因此任何接受工具的代理都可以使用相同的跨运行记忆模式。

## 下一步

- 从完整的 [SmolAgents 设置指南](/guides/2026/05/04/guide-smolagents-memory-with-memoranexus) 开始
- 尝试 MemoraNexus Cloud（未配置托管服务）以获得托管记忆后端
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的 recall API](/developer/api/recall)
- 查看 [MemoraNexus 的 retain API](/developer/api/retain)
- 阅读 [SmolAgents 集成文档](/sdks/integrations/smolagents)
