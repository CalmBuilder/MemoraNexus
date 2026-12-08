---
title: "指南：使用 MemoraNexus 添加 OpenHands 内存"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, openhands, coding-agents, memory]
description: "使用 memoranexus-openhands 包将 OpenHands 内存与 MemoraNexus 添加，该包将 MemoraNexus MCP 服务器连接到 OpenHands 并添加 recall/retain 规则，以便代理在开始时调用内存任务并在工作时保留持久的事实。"
image: /img/guides/guide-openhands-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **API 令牌示例：** `YOUR_API_TOKEN` 是服务器运营商仅在需要身份验证时提供的令牌的占位符；默认本地服务器没有账号认证。


> **软件包可用性：** MemoraNexus 品牌软件包当前尚未发布。此页面上的程序包管理器安装命令是历史示例，在配置受信任版本之前不应运行。使用此存储库中的源；在支持的 Linux 系统上，使用 `./app.sh start` 从存储库根目录启动服务器。单独的集成需要单独的验证。

> **部署通知：** 未配置MemoraNexus托管云、注册页面、公共包注册表或托管推理端点。下面的任何云注册、定价、托管 API 密钥或目录发布说明都描述了未经验证的历史工作流程。使用您操作的服务器和凭据。


![指南：使用MemoraNexus添加OpenHands内存](/img/guides/guide-openhands-memory-with-memoranexus.svg)

如果您想要 **OpenHands 内存和 MemoraNexus**，最简洁的设置是 `memoranexus-openhands` 封装。一个 `init` 命令将 MemoraNexus MCP 服务器连接到 OpenHands' `config.toml`，并将 recall/retain 规则添加到项目的 `AGENTS.md`。这为 OpenHands 提供了跨任务的长期记忆，而不是强迫每个新任务重新发现相同的决策和约定。

这非常适合 OpenHands，因为 OpenHands 具有本机 Streamable-HTTP MCP 支持，因此 MemoraNexus MCP 端点无需桥接即可直接连接。 OpenHands 还会在每个任务上将 `AGENTS.md` 加载到代理的上下文中，这正是 recall/retain 规则所属的位置。两者都到位后，代理就拥有 `recall`、`retain` 和 `reflect` 工具，并在规则的指导下，在任务开始时回忆相关记忆，并在工作时保留持久的事实。

本指南将引导您安装该软件包，将其指向您的 MemoraNexus 后端，了解 MCP 服务器和规则如何组合在一起，以及快速验证流程，以便您可以确认内存确实正在使用。工作时，请将[文档主页](/) 和[快速入门指南](/developer/api/quickstart) 放在身边。

<!-- truncate -->

> **快速回答**
>
> 1。 `pip install memoranexus-openhands`。
> 2。 `cd your-project`。
> 3。运行`memoranexus-openhands init --api-token YOUR_MEMORANEXUS_API_KEY --bank-id my-project`。
> 4。在该项目中启动 OpenHands — `recall`/`retain`/`reflect` 工具可用并自动使用。
> 5。验证后面的任务是否记住前面的任务存储的内容。

## 先决条件

在开始之前，请确保您拥有：

- OpenHands已安装并工作
- 您操作的可访问的MemoraNexus服务器
- 您想要内存范围的项目目录

## 第1步：安装包

使用 pip 安装软件包。

```bash
pip install memoranexus-openhands
```

`memoranexus-openhands` 是一个小设置CLI。它不作为后台进程运行 - 它只是写入 OpenHands 读取的配置。

## 第 2 步：连接MCP 服务器和规则

从您想要内存的项目内部运行 `init`：

```bash
cd your-project
memoranexus-openhands init --api-token YOUR_MEMORANEXUS_API_KEY --bank-id my-project
```

`init` 将`[mcp]` 条目合并到`./config.toml` 并将recall/retain 规则写入`./AGENTS.md`。使用 MemoraNexus Cloud （未配置托管服务）密钥，或使用 `--api-url http://localhost:8888` 指向自托管服务器（开放本地服务器不需要令牌）。

如果无法安全地解析 `config.toml`，`init` 会打印要粘贴的确切 `[mcp]` 片段，而不是触摸文件。您还可以随时运行`memoranexus-openhands init --print-only`来查看代码片段和规则，而无需编写任何内容。

完成后，在项目中启动OpenHands。 MemoraNexus MCP 工具可用并自动使用。

## MCP服务器和规则如何协同工作

OpenHands 具有本机 Streamable-HTTP MCP 支持，因此 MemoraNexus MCP 端点直接连接（无桥接）：

```toml
[mcp]
shttp_servers = [
    {url = "http://localhost:8888/mcp/my-project/", api_key = "YOUR_API_TOKEN"}
]
```

这为代理提供了 `recall`、`retain` 和 `reflect` 工具。 OpenHands 还会在每个任务上将 `AGENTS.md`（和存储库微代理）加载到代理的上下文中 — 这就是 recall/retain 规则所在的位置，告诉代理首先执行 recall，然后在运行时通知 retain 持久的事实。

- **Recall（任务开始）：**规则告诉代理在执行操作之前根据用户的请求调用`recall`来加载相关决策、首选项和项目上下文。
- **Retain（如其工作原理）：**当代理了解持久事实（架构决策、用户偏好、约定）时，规则会告诉它调用 `retain` 来跨会话存储它。

对于较低级别的行为，请阅读 [MemoraNexus's recall API](/developer/api/recall) 和 [MemoraNexus's retain API](/developer/api/retain)。

## 存储库

MCP 服务器连接到银行 ID — 您传递给 `init` 的 `--bank-id`（默认值：`openhands`）。 Bank 是一个独立的内存存储，因此将项目指向自己的 Bank 可以使其内存与不相关的工作分开，而将多个工具指向同一个 Bank 可以让它们共享项目内存。

这意味着如果您还针对同一个库将MemoraNexus与另一个编辑器或编码代理一起使用，它们会从相同的项目内存中提取。在一种工具中学到的约定在其他工具中也可用。

银行也可以来自`MEMORANEXUS_OPENHANDS_BANK_ID`环境变量。有关完整的配置选项集，请参阅[包自​​述文件](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/openhands)。

## 验证内存是否正常工作

您可以先检查接线，然后再检查往返。

检查服务器和规则是否已配置：

```bash
memoranexus-openhands status
```

那么一个好的测试顺序是：

在项目中启动1. 启动OpenHands，让它记录任务过程中的决定或约定
2. 在同一个项目中开始一个新任务
3. 询问之前的决定

例如：

- 一个任务重构了 auth 模块并记录了重试逻辑改变的原因
- 稍后的任务询问当前的身份验证约定是什么

如果代理回忆起之前的决定，则该设置正在发挥作用。

## 常见错误

### 在项目外运行init

`init` 将 `./config.toml` 和 `./AGENTS.md` 写入当前目录，因此在运行之前将 `cd` 写入您想要内存的项目。

### 忘记云令牌

MemoraNexus Cloud 需要代币。通过`--api-token`（或设置`MEMORANEXUS_API_TOKEN`）。自托管开放本地服务器不需要令牌。

### 当 init 无法解析 config.toml 时手动编辑它

如果 `init` 报告它无法安全地编辑 `config.toml`，它会打印确切的 `[mcp]` 片段 - 将其粘贴进去而不是猜测。

### 假设内存跨银行是全局的

内存范围为 MCP 服务器指向的存储体。不要期望一家银行的项目能够recall另一家银行的环境。

## 常见问题解答

### 我需要MemoraNexus Cloud吗？

不会。自托管 MemoraNexus 服务器也可以工作 — 使用 `--api-url` 将 `init` 指向它（例如 `--api-url http://localhost:8888`），并且开放本地服务器不需要令牌。

### 这会运行后台进程吗？

不，`memoranexus-openhands`只写配置。 `recall`/`retain`/`reflect` 工具通过 OpenHands 的本机 MCP 支持运行。

### 内存范围如何？

通过银行 ID — `--bank-id` 传递到 `init`（默认为 `openhands`），也可以来自 `MEMORANEXUS_OPENHANDS_BANK_ID`。

### 如何删除它？

运行`memoranexus-openhands uninstall`删除MCP服务器条目和recall/retain规则。

## 后续步骤

- 启动并保护您操作的服务器
- 阅读[完整的MemoraNexus文档](/)
- 按照[快速入门指南](/developer/api/quickstart)
- 回顾[MemoraNexus的recallAPI](/developer/api/recall)
- 回顾[MemoraNexus的retainAPI](/developer/api/retain)
- 阅读[OpenHands集成文档](/sdks/integrations/openhands)
