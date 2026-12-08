---
title: "指南：LangGraph 短期状态与 MemoraNexus 长期记忆"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, langgraph, memory]
description: "LangGraph 的检查点（checkpointer）将短期状态保留在线程内；MemoraNexus 添加了长期记忆，使知识能够跨越线程、会话和用户传递。"
image: /img/guides/guide-langgraph-state-vs-long-term-memory.svg
hide_table_of_contents: true
---

> **包可用性：** MemoraNexus 品牌的产品目前尚未发布。本页上的包管理器安装命令仅为历史示例，在配置可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布的说明均描述了一个未经核实的历史工作流程。请使用您自己运营的服务器和凭据。


![指南：LangGraph 短期状态与 MemoraNexus 长期记忆](/img/guides/guide-langgraph-state-vs-long-term-memory.svg)

LangGraph 的检查点为您的图提供了**短期状态**：它持久化单个线程的消息和值，以便对话在崩溃、暂停或人工介入中断时得以幸存。但是，该状态仅限于一个线程。开启一个新线程——或者为不同的用户提供服务——图将从头开始。检查点永远不会将在线程 A 中学到的内容带入线程 B。

**长期记忆**是缺失的那一层。MemoraNexus 存储事实、偏好和经验，这些内容比任何单个线程都更持久，因此代理可以在新会话中 recall 用户上周告诉它的信息。这两者是互补的，而非竞争的：检查点拥有当前运行的*工作集*，而 MemoraNexus 拥有应跟随用户的*持久知识*。

本指南解释了检查点记住和遗忘的内容、短期状态和长期记忆如何组合、为什么 `BaseStore` 适配器是它们之间自然的桥梁，以及选择哪一层的决策指南。它建立在现有的 [LangGraph 设置指南](/guides/2026/05/04/guide-langgraph-memory-with-memoranexus) 和 [LangGraph 集成文档](/sdks/integrations/langgraph) 之上——请保持两者在身边。

<!-- truncate -->

> **快速回答**
>
> 1. 检查点持久化**线程状态**——一次对话，一次运行——并在跨线程时遗忘它。
> 2. MemoraNexus 持久化**长期记忆**——跨越线程、会话和用户的事实和偏好。
> 3. 连接两者：保留检查点用于工作状态，添加 MemoraNexus 用于持久知识。
> 4. `BaseStore` 适配器（`MemoraNexusStore`）是最干净的桥梁——它是 LangGraph 的原生跨线程存储，由 MemoraNexus 提供支持。
> 5. 通过询问*新线程*来 recall *旧线程*中存储的内容来进行验证。

## 检查点记住（并遗忘）什么

LangGraph 检查点在每一步后快照图的 state，并通过 `thread_id` 对其进行键控。这就是短期状态有用的原因：

- 对话在进程重启后得以幸存，因此您可以从中断处恢复。
- 人工介入中断有效，因为暂停的状态是持久的。
- *此线程*的完整消息历史对*此线程*可用。

检查点**不**做的是跨线程共享任何内容。每个 `thread_id` 都是一座孤岛。如果用户在其中一个线程中告诉您的代理“我喜欢深色模式”，并在第二天通过新线程回来，新线程的检查点将是空的——它无法访问旧线程的状态。它也不是知识库：它保存原始消息历史，而不是您可以进行语义搜索的提炼事实。

这就是边界。检查点非常擅长于“我在这段对话中的位置在哪里”，而对于“我知道关于这个用户的所有对话中的什么”则无能为力。

## 短期状态与长期记忆

以下是逐层的划分：

| | LangGraph 检查点（短期） | MemoraNexus（长期） |
|---|---|---|
| **范围** | 一个 `thread_id` | 跨线程、会话和用户 |
| **持有** | 原始图状态 / 消息历史 | 提炼的事实、偏好、经验 |
| **键控于** | 线程 | 银行（按用户、租户或线程） |
| **检索** | 加载整个线程状态 | 相关事实的语义 recall |
| **生命周期** | 对话 | 持久，跟随用户 |
| **最擅长** | 恢复运行，中断 | 跨运行的连续性 |

它们组合得很好，因为它们回答了不同的问题。在单次图运行中，检查点提供工作集——迄今为止的消息——而一个 MemoraNexus recall 注入持久事实，使代理感觉好像已经认识您。运行结束后，一个 MemoraNexus retain 将值得记住的内容提炼到长期记忆中，为下一个线程做好准备。

[LangGraph 集成](/sdks/integrations/langgraph) 提供了三种添加该长期层的方法：

- **工具（Tools）** — `create_memoranexus_tools()` 将 retain、recall 和 reflect 暴露为 LangChain `@tool` 函数。由代理控制：模型决定何时记住或查找某事。也适用于纯 LangChain。
- **节点（Nodes）** — `create_recall_node()` 和 `create_retain_node()` 位于您的 LLM 节点周围。recall 节点在模型运行前注入匹配的记忆；retain 节点在之后存储消息。自动、确定性地放置在图中。
- **BaseStore 适配器** — `MemoraNexusStore` 实现了 LangGraph 的原生跨线程 `BaseStore` 接口，由 MemoraNexus 提供支持。

## BaseStore 适配器作为桥梁

LangGraph 已经在自己的 API 中区分了这两个层。**检查点**是短期的线程状态；**存储**（`BaseStore`）是 LangGraph 的官方 *跨线程* 长期记忆之家。`MemoraNexusStore` 直接插入该插槽，因此 MemoraNexus 成为支持 LangGraph 自身长期抽象的持久内存。

您将两者传递给 `compile()` —— 检查点用于短期，存储用于长期 —— 它们共存：

```python
from memoranexus_client import MemoraNexus
from memoranexus_langgraph import MemoraNexusStore

client = MemoraNexus(base_url="http://localhost:8888")
store = MemoraNexusStore(client=client)

graph = builder.compile(checkpointer=checkpointer, store=store)

# Cross-thread long-term memory, keyed by namespace
await store.aput(("user", "123", "prefs"), "theme", {"value": "dark mode"})
results = await store.asearch(("user", "123", "prefs"), query="theme preference")
```

命名空间元组映射到带有 `.` 作为分隔符的 MemoraNexus 银行 ID（`("user", "123")` 变为银行 `user.123`），并且银行在首次访问时自动创建。这正是存储成为自然桥梁的原因：您的 `("user", user_id)` 命名空间在每个线程中都保持稳定，因此在一个线程中写入的值可以在同一用户的任何后续线程中进行搜索。

在依赖 `MemoraNexusStore` 之前，需要了解的一些属性：

- **仅异步。** 使用 `aput`、`aget`、`asearch`、`abatch`、`adelete`、`alist_namespaces`。同步变体将引发 `NotImplementedError`。
- **`get()` 基于 recall。** 没有直接键查找——键变成 recall 查询，只有精确的 `document_id` 匹配才会返回，因此超出顶部 recall 结果的项目可能看起来丢失。优先使用 `asearch` 进行语义检索。
- **`list_namespaces` 是会话范围的。** 它仅跟踪在当前进程中通过 `aput()` 写入的命名空间；重启后即使数据在 MemoraNexus 中持久存在，它也会返回空。
- **`delete` 是一个空操作。** MemoraNexus 的内存模型是追加导向的——在 retain 期间自动处理替代事实——因此 `adelete()` 记录日志但不删除数据。

如果您想要更紧密的提示控制或代理驱动的内存，节点和工具模式仍然可用；存储只是匹配 LangGraph 自身长期记忆形状的那个选项。

## 连接 LangGraph 到 MemoraNexus

本指南关注的是*状态与记忆*的区别，而不是安装。有关完整的安装和接线演练——`pip install memoranexus-langgraph`、连接客户端、添加 recall/retain 节点以及解析动态银行 ID——请遵循 [LangGraph 设置指南](/guides/2026/05/04/guide-langgraph-memory-with-memoranexus)。一旦到位，本指南的其余部分直接适用。

## 何时使用哪一层

选择与您要回答的问题相匹配的层：

- **单独使用检查点** 当工作流是单会话且自包含的——一次性任务、表单填写流程、下次不需要记住任何内容的运行。短期状态就足够了。
- **添加 MemoraNexus recall/retain 节点** 当您希望在每次运行周围获得自动、确定的长期记忆时：在代理思考之前 recall 用户的持久事实，在它响应之后 retain 值得保留的内容。
- **添加 MemoraNexus 工具** 当代理应该决定何时记住或查找某事时，或者当您在使用没有图的纯 LangChain 时。
- **使用 `MemoraNexusStore`** 当您特别想要 LangGraph 的原生跨线程存储语义——命名空间、可语义搜索的长期记忆——与检查点并存时。

在实践中，大多数生产图同时使用*检查点*和 MemoraNexus 层：短期状态用于当前对话，长期记忆用于让下一次对话不再陌生。

## 跨线程验证长期记忆

其核心在于跨线程连续性，因此直接测试这一点：

1. 在 **线程 A** 上为测试用户运行图，并通过 retain 节点、工具调用或 `store.aput` 存储一个持久事实——例如“我喜欢深色模式”。
2. 为*同一用户*（相同的银行 ID/命名空间，新的 `thread_id`）启动**新线程 B**。
3. 在线程 B 中提出一个依赖于线程 A 事实的问题。
4. 确认 recall 将其展示出来——线程 B 的检查点是空的，所以如果答案正确，它来自长期记忆。
5. 用*不同*的用户重复此操作，并确认事实**没有**泄露——银行隔离是严格的。

如果线程 B 从线程 A 的事实中作答，且不同用户保持隔离，则短期状态和长期记忆正在正确组合。

## 常见错误

### 期望检查点跨线程携带知识

检查点按设计是按 `thread_id` 的。如果您需要在跨线程或用户之间实现连续性，那是 MemoraNexus 的工作，而不是检查点的工作。

### 为每个用户重用同一个银行 ID

如果每个请求都映射到同一个银行，一个用户的事实会出现在另一个用户面前。按用户解析银行 ID（例如 `bank_id_from_config="user_id"`，或一个 `("user", user_id)` 命名空间），以便记忆保持作用域限制。

### 在第二次运行时更改线程键但期望连续性

一个新的 `thread_id` 是一个新的检查点——这是预期的。连续性来自于*银行/命名空间*保持稳定，而不是线程。对于同一用户，请在多次运行中保持银行键恒定。

### 期望 `MemoraNexusStore.adelete()` 删除数据

`delete` 是一个空操作。MemoraNexus 在 retain 期间自动替代事实；不要构建依赖于通过存储进行硬删除的逻辑。

## 常见问题

### 我需要 MemoraNexus Cloud 吗？

未配置托管云。将客户端指向您运营的服务器；`http://localhost:8888` 只是一个本地示例。

### MemoraNexus 会替换检查点吗？

不会。它们做不同的工作。保留检查点用于短期线程状态，并添加 MemoraNexus 用于长期记忆；一起运行两者。

### 我应该使用节点、工具还是存储？

对于围绕图的自动 recall/retain 使用节点，对于代理控制的内存（或纯 LangChain）使用工具，当您想要 LangGraph 的原生跨线程存储语义时使用 `MemoraNexusStore`。请参阅[上面的决策指南](/)。

### 为什么 recall 为我存储的键返回了空值？

`MemoraNexusStore.get()` 基于 recall，不是直接键查找——只有精确的 `document_id` 匹配才会返回，超出顶部 recall 结果的项目可能看起来丢失。改为使用带有语义查询的 `asearch`。

## 下一步

- 遵循 [LangGraph 设置指南](/guides/2026/05/04/guide-langgraph-memory-with-memoranexus) 以安装和连接集成
- 如果您想要托管内存后端，请从 MemoraNexus Cloud 开始（未配置托管服务）
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的 recall API](/developer/api/recall)
- 查看 [MemoraNexus 的 retain API](/developer/api/retain)
- 阅读 [LangGraph 集成文档](/sdks/integrations/langgraph)
