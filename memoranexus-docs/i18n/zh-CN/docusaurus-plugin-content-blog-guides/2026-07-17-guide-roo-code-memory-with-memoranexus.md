---
title: "指南：为 MemoraNexus 添加 Roo Code 内存"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, roo-code, coding-agents, memory]
description: "使用 memoranexus-roo-code 安装程序为 MemoraNexus 添加 Roo Code 内存，使每个 Roo Code 任务在开始前都能回忆相关的项目上下文，并在结束后保留学习成果。"
image: /img/guides/guide-roo-code-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **包可用性：** MemoraNexus 品牌的软件包目前尚未发布。本页面上的包管理器安装命令仅为历史示例，在配置了可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录启动服务器时使用 `./app.sh start`。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布的说明均描述了一个未经核实的历史工作流程。请使用您自己运营的服务器和凭据。


![指南：为 MemoraNexus 添加 Roo Code 内存](/img/guides/guide-roo-code-memory-with-memoranexus.svg)

如果您希望为 **MemoraNexus 启用 Roo Code 内存**，最简洁的设置方式是使用 `memoranexus-roo-code` 安装程序。您只需运行一次，它便会将 MemoraNexus 的 MCP 服务器注册到 Roo Code 中，并注入自定义规则，教导 Roo 在每个任务开始前 recall 相关上下文，并在结束后 retain 学习成果。这使得 Roo Code 能够在编码会话之间实现长期记忆，而不是迫使每个新任务重新发现相同的项目上下文。

这对于 Roo Code 来说非常合适，因为 Roo Code 提供了两种与内存完美配合的可扩展机制：**MCP 服务器**用于工具，以及**自定义规则**用于系统提示注入。安装程序同时使用了这两种机制。它将 MemoraNexus 的 `/mcp` 端点连接为一个 MCP 服务器，然后放置一个规则文件，告诉 Roo 何时调用 `recall` 和 `retain`，从而使内存成为正常任务循环的一部分。

本指南将引导您安装 CLI，针对您的 MemoraNexus 后端运行安装程序，理解规则和 MCP 配置如何协同工作，并提供一个快速验证流程，以便您确认内存确实在被使用。在工作时，请保持 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 在旁边备用。

<!-- truncate -->

> **快速回答**
>
> 1. `pip install memoranexus-roo-code`。
> 2. 准备好一个 MemoraNexus 后端 —— MemoraNexus Cloud（默认）或自托管服务器。
> 3. 从项目目录运行 `memoranexus-roo-code install`。
> 4. 重启 Roo Code 以加载新的 MCP 服务器和规则。
> 5. 验证后续任务是否记住了早期任务存储的内容。

## 前置条件

在开始之前，请确保您拥有：

- 已安装且可正常工作的 Roo Code
- 您可操作的可达 MemoraNexus 服务器
- 可用于安装 CLI 的 Python 和 `pip`

对于自托管，请先本地运行 MemoraNexus：

```bash
pip install memoranexus-all
export MEMORANEXUS_API_LLM_API_KEY=your-openai-key
memoranexus-api  # starts on http://localhost:8888
```

## 步骤 1：安装 CLI

安装安装程序包：

```bash
pip install memoranexus-roo-code
```

这将为您提供 `memoranexus-roo-code` 命令，该命令会将 MemoraNexus 连接到 Roo Code 的配置目录。它不会改变 Roo Code 的工作方式——它只是注册一个 MCP 服务器并添加一个规则文件。

## 步骤 2：运行安装程序

从您的项目目录运行：

```bash
memoranexus-roo-code install
```

默认情况下，这 targeting MemoraNexus Cloud。对于自托管服务器，请传递本地 URL：

```bash
memoranexus-roo-code install --api-url http://localhost:8888
```

安装程序会写入两个文件：

- **`.roo/mcp.json`** — 将 MemoraNexus 的 `/mcp` 端点注册为 MCP 服务器，并自动批准 `recall` 和 `retain`
- **`.roo/rules/memoranexus-memory.md`** — 注入到每个 Roo 系统提示中的指令

然后重启 Roo Code 以加载新的 MCP 服务器和规则。

## 步骤 3：选择项目本地或全局

默认情况下，安装程序会将文件写入当前目录下的 `.roo/`，因此内存的作用域限定为该项目的：

```bash
memoranexus-roo-code install --project-dir /path/to/project
```

若要在所有项目中应用此集成，请全局安装到 `~/.roo/`：

```bash
memoranexus-roo-code install --global
```

若要更新安装后的 API URL，请重新运行安装程序或直接编辑 `.roo/mcp.json`。

## 集成如何使用内存

Roo Code 具有两种主要的可扩展机制 —— 用于工具的 MCP 服务器和用于系统提示注入的自定义规则 —— 本集成同时使用了这两者：

- **Recall（之前）：** 规则文件指示 Roo 在新任务开始时调用 `recall`，从而自动将相关记忆注入上下文。
- **Retain（期间和之后）：** 代理可以在任务中途调用 `retain` 来存储重要决策或发现，并且规则文件指示 Roo 在任务结束时调用 `retain` 并附带摘要。

MemoraNexus 通过其 `/mcp` 端点仅暴露了两个工具：

| 工具 | 描述 |
|------|-------------|
| `recall` | 搜索与查询相关的上下文记忆 |
| `retain` | 立即将内容存储到记忆中 |

由于这两个工具都列在 `.roo/mcp.json` 下的 `alwaysAllow` 下，Roo 可以无需每次调用的审批提示即可调用它们。有关更低级别的行为，请参阅 [MemoraNexus 的 recall API](/developer/api/recall) 和 [MemoraNexus 的 retain API](/developer/api/retain)。

## 验证内存是否正常工作

一个好的测试序列是：

1. 启动 MemoraNexus 并运行安装程序
2. 在项目打开 Roo Code
3. 检查 **设置 → MCP 服务器** —— `memoranexus` 应显示为已连接
4. 启动一个任务，并在工具调用日志中观察 `recall`
5. 让一个任务记录决策或约定，然后启动后续任务并询问相关内容

例如：

- 一个任务重构了身份验证模块，并说明了重试逻辑更改的原因
- 后续任务询问当前的身份验证约定是什么

如果后续任务能够浮现出早期的决策，则说明设置正在正常工作。

## 常见错误

### 安装后未重启 Roo Code

安装程序会写入 `.roo/mcp.json` 和 `.roo/rules/memoranexus-memory.md`，但 Roo Code 仅在启动时加载这些文件。请重启它以使 MCP 服务器和规则生效。

### 指向了错误的后端

请传递 `--api-url` 以及从 Roo Code 可达的地址；`http://localhost:8888` 只是一个本地示例。

### 混淆项目本地安装和全局安装

`memoranexus-roo-code install` 会写入当前目录下的 `.roo/`；`--global` 会写入 `~/.roo/`。如果某个项目中没有出现内存，请确认您安装到了哪个作用域。

### 期望在 MCP 服务器连接之前就有内存

如果 **设置 → MCP 服务器** 未显示 `memoranexus` 已连接，recall 将不会运行。在判断内存是否有效之前，请确认连接状态。

## 常见问题

### 我需要 MemoraNexus Cloud 吗？

不需要。自托管的 MemoraNexus 服务器也可以工作 —— 运行 `memoranexus-api` 并使用 `--api-url http://localhost:8888` 进行安装。

### 这会改变我使用 Roo Code 的方式吗？

不会。安装程序仅注册一个 MCP 服务器并添加一个规则文件。您像以前一样使用 Roo Code；recall 和 retain 通过正常的任务循环发生。

### 代理可以在任务中途调用 recall 和 retain 吗？

可以。规则文件驱动任务开始和结束时的自动调用，但代理在工作中也可以显式调用 `recall` 和 `retain`。

### 我稍后如何更改 API URL？

使用新的 `--api-url` 重新运行 `memoranexus-roo-code install`，或直接编辑 `.roo/mcp.json`。

## 下一步

- 启动并保护您运营的服务器
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的 recall API](/developer/api/recall)
- 查看 [MemoraNexus 的 retain API](/developer/api/retain)
- 阅读 [Roo Code 集成文档](/sdks/integrations/roo-code)
