---
title: "指南：使用MemoraNexus添加风帆内存"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, windsurf, coding-agents, memory]
description: "使用 memoranexus-windsurf CLI 添加带有 MemoraNexus 的 Windsurf 内存，它将 MemoraNexus MCP 服务器连接到 Windsurf 以及始终在线的 recall/retain 规则，以便 Cascade 跨任务记住。"
image: /img/guides/guide-windsurf-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **软件包可用性：** MemoraNexus 品牌软件包当前尚未发布。此页面上的程序包管理器安装命令是历史示例，在配置受信任版本之前不应运行。使用此存储库中的源；在支持的 Linux 系统上，使用 `./app.sh start` 从存储库根目录启动服务器。单独的集成需要单独的验证。

> **部署通知：** 未配置MemoraNexus托管云、注册页面、公共包注册表或托管推理端点。下面的任何云注册、定价、托管 API 密钥或目录发布说明都描述了未经验证的历史工作流程。使用您操作的服务器和凭据。


![指南：使用MemoraNexus添加风帆内存](/img/guides/guide-windsurf-memory-with-memoranexus.svg)

如果您想要 **Windsurf 内存与 MemoraNexus**，最简洁的设置是 `memoranexus-windsurf` CLI。一个 `init` 命令将 Windsurf 的 Cascade 代理连接到 MemoraNexus MCP 服务器，并添加一条始终开启的规则，告诉代理在执行任务之前使用 recall 相关内存，并在工作时使用 retain 持久事实。这为 Windsurf 提供了跨任务的长期记忆，而不是强迫每个新的对话重新发现相同的项目上下文。

这非常适合 Windsurf，因为 Windsurf 运行 MCP 服务器并将工作区规则应用于每个 Cascade 请求。该集成使用了两者：它注册 MemoraNexus MCP 端点，以便 Cascade 获得 `recall` / `retain` / `reflect` 工具，并编写一个小的 `trigger: always_on` 规则，告诉代理首先访问 recall，然后了解 retain 所学到的内容。 Recall 在查询时针对您的实际消息运行，因此从您的位置来看，它是自动的。

本指南将逐步介绍安装 CLI、将其连接到 Windsurf、了解 MCP 加规则方法的工作原理，以及快速验证流程，以便您可以确认内存确实正在使用。工作时，请将[文档主页](/) 和[快速入门指南](/developer/api/quickstart) 放在身边。

<!-- truncate -->

> **快速回答**
>
> 1。 `pip install memoranexus-windsurf`。
> 2。 `cd` 进入您的项目。
> 3。运行`memoranexus-windsurf init --api-token YOUR_MEMORANEXUS_API_KEY --bank-id my-memory`。
> 4。重新加载 Windsurf（或刷新 Cascade 中的 MCP 服务器），以便加载 `memoranexus` 工具。
> 5。验证后面的任务是否记住前面的任务存储的内容。

## 先决条件

在开始之前，请确保您拥有：

- Windsurf (Codeium) 已安装并可使用 Cascade 代理
- 您操作的可访问的MemoraNexus服务器
- Python 与 `pip`，因此您可以安装 `memoranexus-windsurf` CLI

## 第1步：安装CLI

使用 pip 安装集成 CLI。

```bash
pip install memoranexus-windsurf
```

`memoranexus-windsurf` 不能代替 Windsurf 运行。它是一个一次性设置工具：`init` 将 MemoraNexus MCP 服务器和规则连接到 Windsurf 的配置中，然后 Cascade 自行使用这些工具。

## 第 2 步：将 MemoraNexus 连接到 Windsurf

从您的项目目录中，使用您的 MemoraNexus 密钥和银行 ID 运行 `init`。

```bash
cd your-project
memoranexus-windsurf init --api-token YOUR_MEMORANEXUS_API_KEY --bank-id my-memory
```

`init` 将`memoranexus` MCP 服务器添加到`~/.codeium/windsurf/mcp_config.json`（Windsurf 的单个全局MCP 配置），并将recall/retain 规则写入`./.windsurf/rules/memoranexus.md`。重新加载Windsurf（或在Cascade中刷新MCP服务器），`memoranexus`服务器的工具即可使用。

对于自托管 MemoraNexus 服务器，请使用 `--api-url` 而不是云令牌指向它（开放本地服务器不需要令牌）：

```bash
memoranexus-windsurf init --api-url http://localhost:8888 --bank-id my-memory
```

如果您的 `mcp_config.json` 不是纯 JSON，`init` 不会重写它 - 它会打印条目以供您自己粘贴。您还可以随时运行 `memoranexus-windsurf init --print-only` 来获取 MCP 片段和规则文本，而无需编写任何内容。

## 集成如何使用内存

Windsurf 支持此集成使用的两种功能，并将两者连接起来：

- **MCP 服务器：** `init` 在`~/.codeium/windsurf/mcp_config.json` 中的`mcpServers` 下注册MemoraNexus MCP 端点。 Windsurf 通过带有可选标头的 `serverUrl` 字段连接到远程服务器，因此 MemoraNexus 端点可以直接连接（无需桥接），从而提供 Cascade `recall` / `retain` / `reflect` 工具。
- **始终开启规则：** `init` 将带有 `trigger: always_on` frontmatter 的规则写入`./.windsurf/rules/memoranexus.md`。 Windsurf 在工作区中的每个 Cascade 请求中都包含该规则，因此代理被告知首先使用 recall 相关内存，并在运行过程中使用 retain 持久事实。

Recall 在查询时针对您的实际消息运行，因此它是精确的，没有延迟。权衡是它依赖于遵循“recallfirst”指令的代理，而不是强制执行它的编辑器。

对于较低级别的行为，请阅读 [MemoraNexus's recall API](/developer/api/recall) 和 [MemoraNexus's retain API](/developer/api/retain)。

## 检查并删除设置

CLI 具有三个命令，因此您可以检查或反转接线：

| 命令 | 说明 |
| --- | --- |
| `memoranexus-windsurf init` | 添加 MCP 服务器 + recall/retain 规则 |
| `memoranexus-windsurf status` | 显示服务器+规则是否配置 |
| `memoranexus-windsurf uninstall` | 删除服务器 + 规则 |

在`init`之后运行`memoranexus-windsurf status`以确认MCP服务器和规则均已安装。

## 验证内存是否正常工作

一个好的测试顺序是：

在项目中运行1. 运行`memoranexus-windsurf init`并重新加载Windsurf
2. 在Cascade中，做一个任务并让代理记录一个决定或约定
3. 开始新任务或对话
4. 询问之前的决定

例如：

- 一个任务重构了 auth 模块并记录了重试逻辑改变的原因
- 稍后的任务询问当前的身份验证约定是什么

如果 Cascade 回忆起之前的决定，则该设置正在运行。

## 常见错误

### 忘记重新加载 Windsurf

仅当您重新加载 Windsurf 或刷新 Cascade 中的 MCP 服务器后，`memoranexus` 工具才会出现。如果工具丢失，请先重新加载。

### 手动编辑非 JSON mcp_config.json

如果您的 `mcp_config.json` 不是纯 JSON，`init` 不会重写它 - 它会打印要粘贴的条目。您自己添加该条目，而不是期望文件发生更改。

### 期待小编给力recall

Recall 和 retain 通过代理调用的 MCP 工具运行，并遵循始终在线规则。编辑器不会强制执行它，因此如果代理跳过recall，请先提示它到recall相关内存。

### 忘记云上的API令牌

MemoraNexus Cloud需要钥匙。通过`--api-token`（或设置`MEMORANEXUS_API_TOKEN`）。自托管开放本地服务器不需要令牌。

## 常见问题解答

### 我需要MemoraNexus Cloud吗？

不会。自托管 MemoraNexus 服务器也可以工作 — 使用 `--api-url` 将 `init` 指向它（开放本地服务器不需要令牌）。

### 这会改变我使用 Windsurf 的方式吗？

不，`init` 是一次性设置命令。之后，您正常使用 Cascade，它会在始终在线规则的指导下自行调用 MemoraNexus 工具。

### 内存范围如何？

根据您通过 `--bank-id` 传递给 `init` 的银行 ID（银行默认为 `windsurf`）。跨工具使用相同的库来共享项目的内存。

### 这与其他编码代理集成类似吗？

是的，精神上。 Windsurf 使用 MCP 服务器加上始终开启的规则，而不是包装器命令，但 recall-before / retain-after 模式是相同的。请参阅集成文档中的完整配置选项（历史页面不可用）。

## 后续步骤

- 启动并保护您操作的服务器
- 阅读[完整的MemoraNexus文档](/)
- 按照[快速入门指南](/developer/api/quickstart)
- 回顾[MemoraNexus的recallAPI](/developer/api/recall)
- 回顾[MemoraNexus的retainAPI](/developer/api/retain)
- 阅读 Windsurf 集成文档（历史页面不可用）
