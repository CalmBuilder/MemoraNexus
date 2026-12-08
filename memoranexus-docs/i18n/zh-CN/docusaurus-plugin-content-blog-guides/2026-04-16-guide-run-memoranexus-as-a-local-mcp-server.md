---
title: "指南：将 MemoraNexus 作为本地 MCP 服务器运行"
authors: [benfrank241]
date: 2026-04-16
tags: [how-to, mcp, local, memory]
description: "在嵌入式 PostgreSQL 的情况下，将 MemoraNexus 作为本地 MCP 服务器运行，使 Claude、Cursor 和其他 MCP 客户端能够获得持久化记忆，而无需额外的基础设施。"
image: /img/blog/guide-run-memoranexus-as-a-local-mcp-server-brand.svg
hide_table_of_contents: true
---

> **包可用性：** MemoraNexus 品牌的产品目前尚未发布。本页上的软件包管理器安装命令仅为历史示例，在配置可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共软件包注册表或托管推理端点。下面描述的任何云注册、定价、托管 API 密钥或目录发布说明均描述了未经核实的历史工作流程。请使用您自行操作的服务器和凭据。


![指南：将 MemoraNexus 作为本地 MCP 服务器运行](/img/blog/guide-run-memoranexus-as-a-local-mcp-server-brand.svg)

如果您希望**将 MemoraNexus 作为本地 MCP 服务器运行**，好消息是设置过程比听起来要简单得多。MemoraNexus 可以在本地运行，并嵌入一个 PostgreSQL 数据库，在您的机器上暴露一个 MCP 端点，并为 Claude Code、Claude Desktop、Cursor 和 Windsurf 等工具提供持久化记忆，而无需单独的外部数据库。

这是个人使用、开发和注重隐私设置的强大模式。与其首先通过公共端点暴露记忆或管理完整的托管堆栈，不如启动一个本地进程并将您的 MCP 客户端连接到 `localhost`。

本指南将逐步介绍本地服务器启动流程，解释单库和多库模式，并展示如何在信任它们用于实际工作之前验证 MCP 工具是否正常工作。在工作时，请保持 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 打开。

<!-- truncate -->

> **快速回答**
>
> 1. 使用您首选的 LLM 提供商启动 `memoranexus-local-mcp`。
> 2. 将您的 MCP 客户端连接到 `http://localhost:8888/mcp/`。
> 3. 选择多库模式或固定单库 URL。
> 4. 重启客户端以显示记忆工具。
> 5. 使用简短的记忆检查来测试 retain、recall 和 reflect。

## 前置条件

在开始之前，请确保您拥有：

- 可以运行本地服务器的机器
- LLM 提供商密钥，除非您使用的是像 Ollama 这样的本地模型
- 与 MCP 兼容的客户端，例如 Claude Code、Claude Desktop、Cursor 或 Windsurf

如果您想完全跳过本地基础设施，MemoraNexus Cloud（托管服务未配置）是更简单的托管替代方案。

## 第 1 步：启动本地 MCP 服务器

最简单的本地启动命令是：

```bash
MEMORANEXUS_API_LLM_API_KEY=sk-... uvx --from memoranexus-api memoranexus-local-mcp
```

如果您想使用 Ollama 而不是云服务提供商：

```bash
MEMORANEXUS_API_LLM_PROVIDER=ollama \
MEMORANEXUS_API_LLM_MODEL=llama3.2 \
uvx --from memoranexus-api memoranexus-local-mcp
```

这将完整地在本地启动 MemoraNexus API，并在以下位置暴露 MCP 端点：

```text
http://localhost:8888/mcp/
```

在后台，MemoraNexus 还启动了一个嵌入式 PostgreSQL 数据库，因此您不需要专门配置单独的数据库服务即可在本地测试或使用记忆功能。

## 本地服务器实际上包含什么

本地 MCP 服务器不仅仅是一个轻量级的演示包装器。它在本地运行完整的记忆 API，包括：

- retain
- recall
- reflect
- 思维模型工具
- 文档工具
- 多库模式下的库管理工具

这就是为什么它既适合开发也适合日常单用户设置的原因。

有关检索详细信息，请参阅 [MemoraNexus 的 recall API](/developer/api/recall)。有关存储详细信息，请参阅 [MemoraNexus 的 retain API](/developer/api/retain)。

## 第 2 步：选择多库或单库模式

MemoraNexus 在本地支持这两种模式。

### 多库模式

使用根 MCP 路径：

```text
http://localhost:8888/mcp/
```

这将暴露所有工具，包括库管理。当您希望使用多个库或让代理为每个请求指定库时，这是正确的选择。

Claude Code 的示例：

```bash
claude mcp add --transport http memoranexus http://localhost:8888/mcp/
```

### 单库模式

使用固定的库 URL：

```text
http://localhost:8888/mcp/my-bank/
```

这消除了在每个工具调用中传递 `bank_id` 的需要，并使整个客户端固定在一个记忆库上。

示例：

```bash
claude mcp add --transport http memoranexus http://localhost:8888/mcp/my-bank/
```

如果您知道某个客户端应始终使用一个库，则此模式更简单。

## 第 3 步：连接您的 MCP 客户端

任何与 MCP 兼容的客户端都可以指向该本地端点。

对于使用 JSON 配置的客户端，添加一个指向本地 URL 的 HTTP MCP 服务器。

典型示例：

- Claude Desktop 配置文件
- Cursor MCP 设置
- Windsurf MCP 设置
- Claude Code CLI 注册

如果您正在比较客户端模式，[Claude Code 集成](/sdks/integrations/coding-agents) 和 [使用 MemoraNexus 向 Codex 添加记忆](/sdks/integrations/coding-agents) 是有用的相关阅读。

## 第 4 步：验证工具是否已上线

一个简单的检查是询问客户端：

> 您有哪些可用的记忆工具？

您应该至少看到 retain、recall 和 reflect。

然后运行简短的记忆测试：

1. 告诉代理记住一个偏好或事实
2. 打开一个新会话或新线程
3. 再次询问该事实

如果记忆功能正常，recall 应该能够提取存储的上下文，而无需您手动重复。

第二个测试是要求综合而非字面 recall。这检查的是 reflect，而不仅仅是搜索。

## 常见问题

### 首次启动缓慢

第一次运行可能需要时间来初始化数据库和本地模型。后续启动速度会更快。

### 端口 8888 已被占用

更改端口：

```bash
MEMORANEXUS_API_LLM_API_KEY=sk-... MEMORANEXUS_API_PORT=9000 uvx --from memoranexus-api memoranexus-local-mcp
```

然后将您的 MCP 客户端指向 `http://localhost:9000/mcp/`。

### 我存储了一些内容，但无法立即 recall 它

Retain 是异步的。给管道几秒钟时间，然后重试。

### 工具从未出现在客户端中

完全重启客户端。许多 MCP 客户端仅在启动时刷新工具列表。

### 我想要更多日志

开启调试日志记录：

```bash
MEMORANEXUS_API_LLM_API_KEY=sk-... MEMORANEXUS_API_LOG_LEVEL=debug uvx --from memoranexus-api memoranexus-local-mcp
```

## 何时本地 MCP 是合适的选择

当出现以下情况时，本地 MCP 是一个很好的选择：

- 您希望在自己的机器上使用记忆功能
- 您在广泛部署之前测试记忆行为
- 您希望最小化基础设施
- 您希望避免暴露公共端点

如果您最终想要多设备访问或更简单的基于 OAuth 的客户端设置，请移至 MemoraNexus Cloud（托管服务未配置）。

## 常见问题解答 (FAQ)

### 我需要 Docker 来运行本地 MCP 吗？

不需要。本地 MCP 服务器可以直接通过 MemoraNexus 工具运行。

### 本地 MCP 仅适用于 Claude 吗？

不。任何与 MCP 兼容的客户端都可以使用它。

### 我应该使用单库模式还是多库模式？

当一个客户端应始终使用一个库时，请使用单库模式。当您需要灵活性时，请使用多库模式。

### 数据会在重启后保留吗？

是的，嵌入式 PostgreSQL 数据在重启之间会在本地持久保存。

## 下一步

- 如果您想要托管替代方案，请从 MemoraNexus Cloud（托管服务未配置）开始
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的 recall API](/developer/api/recall)
- 查看 [MemoraNexus 的 retain API](/developer/api/retain)
- 比较 AI 编码代理团队共享内存中的编码工作流（历史页面不可用）
