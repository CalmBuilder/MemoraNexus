---
title: "指南：使用 MemoraNexus 添加 LangGraph 持久化内存"
authors: [benfrank241]
date: 2026-05-04T15:00:00Z
tags: [how-to, langgraph, langchain, memory]
description: "使用工具、recall 和 retain 节点或 BaseStore 适配器，通过 MemoraNexus 添加 LangGraph 持久化内存，使代理能够在多次运行中记住用户。"
image: /img/guides/guide-langgraph-memory-with-memoranexus-brand.svg
hide_table_of_contents: true
---

> **包可用性：** MemoraNexus 品牌的软件包目前尚未发布。本页上的包管理器安装命令仅为历史示例，在配置可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录启动服务器，使用 `./app.sh start`。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布的说明均描述了一个未经核实的历史工作流程。请使用您自己运营的服务器和凭据。


![指南：使用 MemoraNexus 添加 LangGraph 持久化内存](/img/guides/guide-langgraph-memory-with-memoranexus-brand.svg)

如果您希望**使用 MemoraNexus 实现 LangGraph 持久化内存**，最简洁的设置方式是在您的图中添加 MemoraNexus 工具或内存节点，并为每个用户或线程解析一个稳定的存储库 ID（bank ID）。这将为 LangGraph 代理提供跨运行的连续性，而不是将每次图的执行都视为全新的开始。

MemoraNexus 非常适合此场景，因为该集成支持三种模式。您可以将 retain、recall 和 reflect 暴露为工具，在 LLM 节点周围添加预构建的 recall 和 retain 节点，或者当您想要 LangGraph 原生存储语义时使用 BaseStore 适配器。

如果您在工作中希望随时查阅底层参考文档，请保留 [LangGraph 集成文档](/sdks/integrations/langgraph)、[文档主页](/)、[快速入门指南](/developer/api/quickstart)、[MemoraNexus 的 recall API](/developer/api/recall) 和 [MemoraNexus 的 retain API](/developer/api/retain) 在旁边。

<!-- truncate -->

> **快速回答**
>
> 1. 安装 LangGraph 集成或插件。
> 2. 将其指向 MemoraNexus Cloud 或本地 MemoraNexus API。
> 3. 使用稳定的存储库 ID 将内存连接到您的 LangGraph 运行时。
> 4. 存储一个偏好设置或项目事实，然后开始一次新的运行。
> 5. 确认 recall 会自动带回之前的上下文。

## 为什么这种设置有效

LangGraph 已经拥有清晰的执行图，因此内存放置是显式的。recall 节点可以在您的代理节点之前运行，retain 节点可以在其之后运行，而来自 `RunnableConfig` 的动态存储库 ID 使得按用户进行内存管理变得可行，而无需在图中硬编码标识符。

## 前提条件

- 一个可用的 LangGraph 或 LangChain 应用
- 已安装 Python 和 `memoranexus-langgraph`
- 一个稳定的用户或线程标识符，您可以将其映射到 MemoraNexus 存储库

## 第 1 步：安装集成

```bash
pip install memoranexus-langgraph
```

## 第 2 步：将 LangGraph 连接到 MemoraNexus

```python
from memoranexus_client import MemoraNexus

client = MemoraNexus(base_url="http://localhost:8888")
```

将基础 URL 设置为为您运营的服务器；`http://localhost:8888` 仅作为本地示例。如果您的服务器需要令牌，请通过客户端配置传递令牌。

## 第 3 步：将内存连接到您的运行时

```python
from memoranexus_client import MemoraNexus
from memoranexus_langgraph import create_recall_node, create_retain_node
from langgraph.graph import StateGraph, MessagesState, START, END

client = MemoraNexus(base_url="http://localhost:8888")
recall = create_recall_node(client=client, bank_id_from_config="user_id")
retain = create_retain_node(client=client, bank_id_from_config="user_id")

builder = StateGraph(MessagesState)
builder.add_node("recall", recall)
builder.add_node("agent", agent_node)
builder.add_node("retain", retain)
builder.add_edge(START, "recall")
builder.add_edge("recall", "agent")
builder.add_edge("agent", "retain")
builder.add_edge("retain", END)

graph = builder.compile()
```

如果您更喜欢工具调用，`create_memoranexus_tools()` 是最快的选择。如果您想要原生的 LangGraph 存储模式，`MemoraNexusStore` 是更好的选择。

## 第 4 步：选择合适的存储库策略

每当您拥有稳定的用户或租户键时，请从 `RunnableConfig` 解析存储库 ID。这将确保内存跨图运行正确附加到对应的人员。如果您是为一个团队构建内部助手，共享存储库可能是合理的，但大多数生产图中的内存应按用户、租户或线程进行范围限定。

## 第 5 步：验证内存是否正常工作

1. 运行图一次，为测试用户存储一个偏好设置或项目事实。
2. 使用相同的 `user_id` 在 `configurable` 中再次调用图。
3. 询问一个依赖于之前事实的问题，并确认 recall 会显示它。
4. 使用不同的 `user_id` 重复相同的测试，以确认隔离性。

如果第二次运行能够使用第一次运行中的细节来回答问题，则您的设置正在正常工作。如果不能，请开启调试日志，检查配置的存储库 ID，并确认 retain 调用确实已完成。

## 常见错误

- 在纯 LangChain 中绑定工具，但忘记运行工具执行循环
- 在第二次运行时使用不同的运行时键，这会静默地创建一个新的存储库
- 当应用程序真正需要按用户范围限定的内存时，为所有用户选择一个共享存储库

## 常见问题

### 我应该使用工具、节点还是 BaseStore？

当您希望由代理控制内存调用时使用工具，当您希望在图周围自动处理 recall 和 retain 时使用节点，当您想要 LangGraph 原生存储模式时使用 BaseStore。

### 这能与纯 LangChain 一起工作吗？

可以。工具模式也可以在 LangChain 中使用，但您需要自行处理工具执行。

### 我应该如何限定存储库的范围？

按用户划分是最安全的默认值。当您的应用程序需要更强的隔离性时，添加租户或线程上下文。

## 后续步骤

- 如果您想要托管内存后端，请从 MemoraNexus Cloud 开始（托管服务未配置）
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的 recall API](/developer/api/recall)
- 查看 [MemoraNexus 的 retain API](/developer/api/retain)
- 在 [Agno 持久化内存](/sdks/integrations/agno) 中比较相关的工作流程
