---
title: "指南：使用 MemoraNexus 添加 Cursor 内存"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, cursor, coding-agents, memory]
description: "使用 memoranexus-cursor 插件添加 Cursor 内存和 MemoraNexus，因此每个会话在开始时都会调用相关的项目上下文，并在每个任务后保留对话。"
image: /img/guides/guide-cursor-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **软件包可用性：** MemoraNexus 品牌软件包当前尚未发布。此页面上的程序包管理器安装命令是历史示例，在配置受信任版本之前不应运行。使用此存储库中的源；在支持的 Linux 系统上，使用 `./app.sh start` 从存储库根目录启动服务器。单独的集成需要单独的验证。

> **部署通知：** 未配置MemoraNexus托管云、注册页面、公共包注册表或托管推理端点。下面的任何云注册、定价、托管 API 密钥或目录发布说明都描述了未经验证的历史工作流程。使用您操作的服务器和凭据。


![指南：使用MemoraNexus添加Cursor内存](/img/guides/guide-cursor-memory-with-memoranexus.svg)

如果您想要 **Cursor 内存和 MemoraNexus**，最干净的设置是 `memoranexus-cursor` 插件。 A single `memoranexus-cursor init` command installs plugin hooks that recall relevant project memory at session start and retain the conversation after each task, plus an MCP integration that gives the agent explicit `recall`, `retain`, and `reflect` tools mid-session.这在编码会话中提供了Cursor长期记忆，而不是强迫每个新会话重新发现相同的项目上下文。

这非常适合 Cursor，因为 Cursor 公开了钩子系统和本机 MCP 支持。该插件同时使用：`sessionStart`钩子自动注入调用的内存作为上下文，`stop`钩子在任务完成时保留转录本，MCP工具处理有针对性的按需查找。环境记忆不需要用户干预，而当代理想要明确地获取记忆时，工具仍然可用。

本指南将引导您安装插件，将其指向您的 MemoraNexus 后端，了解会话内存如何到达代理，以及快速验证流程，以便您可以确认内存确实正在使用。工作时，请将[文档主页](/) 和[快速入门指南](/developer/api/quickstart) 放在身边。

<!-- truncate -->

> **快速回答**
>
> 1。 `pip install memoranexus-cursor` 来自项目目录。
> 2。仅当其运营商需要时，才配置您操作的服务器和不记名令牌。 `http://localhost:8888` 是一个本地示例。
> 3。完全退出并重新打开 Cursor — 插件在启动时加载。
> 4。会话recall自动注入项目内存； auto-retain 在每个任务后保存对话。
> 5。验证后面的会话是否记住前面的会话存储的内容。

## 先决条件

在开始之前，请确保您拥有：

- Cursor已安装并工作
- 您操作的可访问的MemoraNexus服务器
- 项目目录，因为`init`将插件文件安装到项目中

## 第一步：安装插件

从您想要内存的项目内部安装插件。

```bash
cd /path/to/your-project
pip install memoranexus-cursor
```

如果您不想永久安装该软件包，可以使用 `uvx memoranexus-cursor init` 而不是 `pip install` 加 `memoranexus-cursor init` 来运行它。

## 第2步：将插件指向MemoraNexus

对于 MemoraNexus Cloud，将您的 API URL 和令牌传递给 `init`：

```bash
memoranexus-cursor init --api-url http://localhost:8888 --api-token YOUR_MEMORANEXUS_API_TOKEN
```

对于自托管 MemoraNexus 服务器：

```bash
memoranexus-cursor init --api-url http://localhost:8888
```

如果您还没有 Cloud 令牌，请在 MemoraNexus Cloud 注册（未配置托管服务）并创建 API 密钥，或使用 Docker 在本地启动 MemoraNexus：

```bash
export OPENAI_API_KEY=your-key
# Requires a locally built memoranexus:local image; no public image is configured.
docker run --rm -it --pull never -p 8888:8888 \
  -e MEMORANEXUS_API_LLM_API_KEY=$OPENAI_API_KEY \
  -e MEMORANEXUS_API_LLM_MODEL=gpt-4o-mini \
  -v $HOME/.memoranexus-docker:/home/memoranexus/.pg0 \
  memoranexus:local
```

`init`同时设置这两种机制。如果您只需要挂钩，请使用 `--no-mcp` 跳过 MCP 配置，并使用 `--force` 覆盖现有安装。

## 第3步：完全退出并重新打开Cursor

插件在启动时加载，因此**完全退出Cursor并在安装后重新打开**。简单的窗口重新加载是不够的。如果您将插件添加到已打开的工作区并跳过此步骤，则该插件将不会激活。

## `init` 的作用

`init`命令：

- 将插件文件复制到`.cursor-plugin/memoranexus-memory/`
- 使用您的连接设置创建 `~/.memoranexus/cursor.json`（如果该文件尚不存在）
- 使用MemoraNexusMCP端点写入`.cursor/mcp.json`，用于按需`recall`、`retain`和`reflect`工具

该插件还提供了用于手动查找的按需 `memoranexus-recall` 技能和始终开启的规则 (`memoranexus-memory.mdc`)，指示代理使用召回的记忆和 MCP 工具。

## 插件如何使用内存

该插件通过两种互补机制工作，均由 `init` 配置：

- **插件挂钩（自动）：** `sessionStart` 挂钩在新会话开始时触发。它执行广泛的项目级别recall，并将这些记忆作为上下文呈现给代理。当任务完成时，`stop` 钩子会触发，提取对话记录，并将其保留到 MemoraNexus 以供将来使用 recall。
- **MCP 工具（按需）：** `.cursor/mcp.json` 将 Cursor 的本机 MCP 连接到 MemoraNexus 的 MCP 端点，为代理提供显式 `recall`， `retain` 和 `reflect` 工具，用于有针对性的会话中使用。

会话recall是静默的——它将内存注入代理的上下文中，而不是显示可见的工具调用。如果您在代理窗口中看到明确的“Ran Recall in memoranexus”消息，则这是 MCP 路径，而不是插件挂钩。两者可以一起工作。

对于较低级别的行为，请阅读 [MemoraNexus's recall API](/developer/api/recall) 和 [MemoraNexus's retain API](/developer/api/retain)。

## 存储库

默认情况下，银行是`cursor`，通过`~/.memoranexus/cursor.json`中的`bankId`设置进行设置。银行是一个孤立的内存存储 - 就像一个单独的“大脑” - 因此来自一个银行的记忆永远不会泄漏到另一个银行。

如果您需要每个代理、每个项目或每个会话隔离，请将 `dynamicBankId` 设置为 `true`。然后从`dynamicBankGranularity`中列出的字段派生银行ID，默认为`["agent", "project"]`。 `~/.memoranexus/cursor.json` 中的每个设置也可以用环境变量覆盖，加载顺序中较晚的条目获胜。请参阅 [Cursor 集成文档](/sdks/integrations/cursor) 了解完整的配置参考。

## 验证内存是否正常工作

该插件会在每次钩子调用时写入一个状态文件——即使没有找到内存或跳过了retain。检查它们以确认钩子正在触发：

```bash
cat ~/.memoranexus/cursor-state/state/last_recall.json
cat ~/.memoranexus/cursor-state/state/last_retain.json
```

每个文件记录一个`saved_at`时间戳、`success`、`empty`、`skipped`或`error`的`status`、使用的`bank_id`以及`result_count`（recall）或`message_count`（retain）。如果当您使用 Cursor 时 `saved_at` 更新，则会触发钩子；检查`status`以了解发生了什么。

一个好的端到端测试序列是：

1. 在项目中使用Cursor并让代理记录决策或约定
2. 完成任务，保留记录
3. 在同一项目中启动新会话
4. 询问之前的决定

如果新的会话显示了先前的决定，则该设置正在起作用。

## 常见错误

### 未完全重启Cursor

插件在启动时加载。重新加载窗口是不够的 - 安装后完全退出并重新打开Cursor。

### 令人困惑的MCPrecall与插件recall

基于插件的recall是沉默的。可见的“Ran Recall in memoranexus”消息意味着 MCP 正在执行工作，而不是钩子。两者可以一起运行。

### 测试retain为时过早

任务完成时自动运行retain。如果您在任务停止之前进行检查，则对话可能尚未存储。

### 期待空银行的回忆

Recall只能表面保留的内容。一家全新的银行在 recall 返回任何内容之前至少需要一个 retain 周期。

## 常见问题解答

### 我需要MemoraNexus Cloud吗？

不会。自托管的 MemoraNexus 服务器也可以工作 — 使用 `--api-url http://localhost:8888` 传递其 URL，或者使用 Docker 在本地运行 MemoraNexus。

### 我必须使用MCP吗？

不需要。MCP 工具是可选的。如果您只需要自动插件挂钩，请将 `--no-mcp` 传递给 `init`。

### 内存范围如何？

默认情况下，所有会话共享`cursor`库。将 `dynamicBankId` 设置为 `true` 以实现每个代理、每个项目或每个会话隔离。

### 这与其他编码代理集成类似吗？

是的，精神上。 Cursor 使用插件挂钩加上 MCP 而不是包装器命令，但 recall-before / retain-after 模式与其他 MemoraNexus 编辑器集成相同。

## 后续步骤

- 启动并保护您操作的服务器
- 阅读[完整的MemoraNexus文档](/)
- 按照[快速入门指南](/developer/api/quickstart)
- 回顾[MemoraNexus的recallAPI](/developer/api/recall)
- 回顾[MemoraNexus的retainAPI](/developer/api/retain)
- 阅读[Cursor集成文档](/sdks/integrations/cursor)
