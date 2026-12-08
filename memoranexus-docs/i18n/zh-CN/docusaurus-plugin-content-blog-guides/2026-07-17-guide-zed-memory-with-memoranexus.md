---
title: "指南：使用 MemoraNexus 添加 Zed 内存"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, zed, coding-agents, memory]
description: "通过将 Agent Panel 连接到 MemoraNexus MCP 服务器，使用 MemoraNexus 添加 Zed 内存，以便助手在任务开始前回忆相关记忆，并在过程中保留持久事实。"
image: /img/guides/guide-zed-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **包可用性：** MemoraNexus 品牌包目前尚未发布。本页上的包管理器安装命令是历史示例，在配置可信版本之前不应运行。请使用此仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。下面描述的任何云注册、定价、托管 API 密钥或目录发布说明均描述了一个未经核实的历史工作流程。请使用您自己运营的服务器和凭据。


![指南：使用 MemoraNexus 添加 Zed 内存](/img/guides/guide-zed-memory-with-memoranexus.svg)

如果您希望获得 **带有 MemoraNexus 的 Zed 内存**，最简洁的设置是使用 `memoranexus-zed` 包。一条命令将 Zed 的 Agent Panel 连接到 MemoraNexus MCP 服务器，并添加一条规则告诉代理使用它，这样助手就可以在任务开始时回忆相关记忆，并在过程中保留持久事实。这赋予了 Zed AI 助手长期记忆，而不是每次对话都从头开始。

这对于 Zed 来说非常合适，因为 Zed 没有预提示钩子（pre-prompt hook），但它支持 MCP 上下文服务器和全局指令文件。该集成同时使用了这两者：它在 `settings.json` 的 `context_servers` 下注册了 MemoraNexus MCP 服务器，为代理提供 `recall` / `retain` / `reflect` 工具，并在 `~/.config/zed/AGENTS.md` 中添加了一条小规则，告诉代理先 recall 然后 retain 它所学到的内容。Recall 是在查询时针对您的实际消息进行的，因此没有延迟，从您的角度来看它是自动化的。

本指南将逐步介绍如何安装该包、运行 `init` 以连接所有内容、理解 MCP 工具和始终开启的规则如何协同工作，以及一个快速验证流程，以便您可以确认内存实际上正在被使用。在工作时，请保持 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 在旁边。

<!-- truncate -->

> **快速回答**
>
> 1. `pip install memoranexus-zed`。
> 2. 运行 `memoranexus-zed init --api-token YOUR_MEMORANEXUS_API_KEY --bank-id my-memory`。
> 3. 重启 Zed 并打开 Agent Panel — `memoranexus` 服务器应显示绿点。
> 4. 始终开启的规则告诉代理先 recall 然后 retain 它所学到的内容。
> 5. 验证后续对话是否记住了早期对话中存储的内容。

## 前提条件

在开始之前，请确保您拥有：

- 已安装其 AI 助手 / Agent Panel 的 Zed
- 已安装 Node.js，因为 MCP 服务器是通过 `mcp-remote` stdio 桥接连接的（通过 `npx` 运行）
- 您可操作的可达 MemoraNexus 服务器

## 第 1 步：安装包

安装 `memoranexus-zed` 包。

```bash
pip install memoranexus-zed
```

`memoranexus-zed` 是一个小型 CLI，它配置 Zed 以使用 MemoraNexus。它不会改变 Zed 的工作方式——它将 Agent Panel 连接到 MemoraNexus MCP 服务器，并添加一条 recall/retain 规则。

## 第 2 步：将 Zed 连接到 MemoraNexus

使用您的 MemoraNexus API 密钥和您想要使用的银行运行 `init`：

```bash
memoranexus-zed init --api-token YOUR_MEMORANEXUS_API_KEY --bank-id my-memory
```

`init` 将 `memoranexus` MCP 服务器添加到 `~/.config/zed/settings.json`，并将 recall/retain 规则添加到 `~/.config/zed/AGENTS.md`。重启 Zed，打开 Agent Panel，`memoranexus` 服务器应显示绿点。

对于自托管的 MemoraNexus 服务器，请使用 `--api-url` 指向它：

```bash
memoranexus-zed init --api-url http://localhost:8888 --bank-id my-memory
```

开放的本地服务器不需要令牌。

如果您的 `settings.json` 包含注释（JSONC），`init` 不会重写它——它会打印确切的 `context_servers` 条目供您粘贴。您可以在不写入文件的情况下随时查看该片段：

```bash
memoranexus-zed init --print-only
```

## 第 3 步：确认连接

使用 `status` 命令检查服务器和规则是否已配置：

```bash
memoranexus-zed status
```

可用的命令如下：

| 命令 | 描述 |
| --- | --- |
| `memoranexus-zed init` | 添加 MCP 服务器 + recall/retain 规则 |
| `memoranexus-zed status` | 显示服务器和规则是否已配置 |
| `memoranexus-zed uninstall` | 移除服务器和规则 |
| `memoranexus-zed init --print-only` | 打印用于手动添加的配置 |

## 集成如何使用内存

Zed 没有预提示钩子，因此集成工作在 Zed 暴露的两个点上：

- **MCP 上下文服务器：** Zed 运行在 `settings.json` 的 `context_servers` 下配置的 MCP 服务器，并在 Agent Panel 中展示它们的工具。`memoranexus-zed` 在此处注册了 MemoraNexus MCP 服务器，为代理提供 `recall` / `retain` / `reflect` 工具。由于 Zed 尚不支持原生的 HTTP-MCP 传输，服务器是通过 [`mcp-remote`](https://www.npmjs.com/package/mcp-remote) stdio 桥接连接的，通过 `npx` 运行——这就是为什么需要 Node.js 的原因。
- **全局指令文件**（`~/.config/zed/AGENTS.md`），Zed 会在每次对话中包含它。集成在其中添加了一条小规则，位于 fenced `<!-- MEMORANEXUS -->` 块内，其余文件保持不变，告诉代理先 recall 然后 retain 持久事实。

Recall 和 retain 通过代理调用的 MCP 工具运行，由始终开启的规则指导。这使得 recall 在查询时精确——它针对您的实际消息运行，没有延迟——代价是它依赖于代理遵循“recall 优先”的指令，而不是编辑器强制执行它。

对于更低级别的行为，请阅读 [MemoraNexus 的 recall API](/developer/api/recall) 和 [MemoraNexus 的 retain API](/developer/api/retain)。

## 验证内存是否正常工作

一个好的测试序列是：

1. 运行 `memoranexus-zed status` 以确认服务器和规则已配置
2. 在 Zed 中打开 Agent Panel 并检查 `memoranexus` 服务器显示绿点
3. 在一次对话中，告诉代理一个持久的事实或约定，并让它 retain
4. 开始一次新对话
5. 询问关于早期事实的问题

例如：

- 第一次对话建立了一个身份验证约定，并要求代理记住它
- 第二次对话询问当前的身份验证约定是什么

如果代理回忆起了早期的事实，则设置正在正常工作。

## 常见错误

### 未安装 Node.js

MCP 服务器通过 `npx` 经由 `mcp-remote` stdio 桥接运行，因此必须安装 Node.js，否则 `memoranexus` 服务器将无法连接。

### 编辑 JSONC 设置文件

如果您的 `settings.json` 有注释，`init` 不会重写它——它会打印要粘贴的条目。粘贴该片段，或运行 `memoranexus-zed init --print-only` 再次查看它。

### 未重启 Zed

`memoranexus` 服务器和规则在重启时被拾取。如果没有显示绿点，请重启 Zed 并重新打开 Agent Panel。

### 期望编辑器强制执行 recall

Recall 依赖于代理遵循始终开启的“recall 优先”规则，而不是编辑器强制执行它。如果某个任务没有 recall，请提醒代理去 recall。

## 常见问题

### 我需要 MemoraNexus Cloud 吗？

不需要。自托管的 MemoraNexus 服务器也可以工作——使用 `--api-url http://localhost:8888` 指向它（开放本地服务器不需要令牌）。

### 这会改变我使用 Zed 的方式吗？

不会。该集成将 Agent Panel 连接到 MemoraNexus MCP 服务器并添加了一条规则。您继续使用 Zed 的 AI 助手的方式保持不变。

### 内存的作用域是如何定义的？

按银行划分。在 `init` 时传递 `--bank-id`（默认银行 ID 是 `zed`）。

### 这与其他编码代理集成类似吗？

精神上是的。Zed 使用 MCP 上下文服务器和全局指令文件，而不是包装器或钩子，但 recall-前 / retain-后的模式是相同的。

## 下一步

- 启动并保护您运营的服务器
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 回顾 [MemoraNexus 的 recall API](/developer/api/recall)
- 回顾 [MemoraNexus 的 retain API](/developer/api/retain)
- 阅读 [Zed 集成文档](/sdks/integrations/zed)
