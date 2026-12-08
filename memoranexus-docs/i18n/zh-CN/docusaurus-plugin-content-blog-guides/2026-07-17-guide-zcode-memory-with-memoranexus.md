---
title: "指南：使用 MemoraNexus 添加 ZCode 记忆"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, zcode, coding-agents, memory]
description: "使用 MemoraNexus 和 memoranexus-zcode 钩子添加 ZCode 记忆，以便 ZCode 在每个提示之前回忆相关上下文，并自动保留每一轮对话。"
image: /img/guides/guide-zcode-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **包可用性：** MemoraNexus 品牌的包目前尚未发布。本页上的包管理器安装命令是历史示例，在配置受信任的发布版本之前不应运行。请使用此仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。下面描述的任何云注册、定价、托管 API 密钥或目录发布说明均描述了一个未经核实的历史工作流程。请使用您自己运营的服务器和凭据。


![指南：使用 MemoraNexus 添加 ZCode 记忆](/img/guides/guide-zcode-memory-with-memoranexus.svg)

如果您希望获得带有 MemoraNexus 的 **ZCode 记忆**，最简洁的设置是使用 `memoranexus-zcode` 钩子。ZCode — Z.ai 的 GLM 桌面编码代理 — 嵌入了 Claude Code 代理运行时，因此 Python 钩子脚本可以在每个提示之前 recall 相关记忆，并在代理响应后 retain 每一轮对话。这使 ZCode 能够跨会话拥有长期记忆，而不是迫使每次新对话都重新发现相同的项目上下文。

这对 ZCode 非常有效，因为它自带原生进程钩子系统，并从其自身的配置命名空间中读取标准的 Claude Code 钩子模式。钩子利用 ZCode 提供的两个切入点：`UserPromptSubmit` 用于在模型看到该轮次之前注入回忆的记忆，以及 `Stop` 用于在代理完成后存储该轮次。无需在与 ZCode 并列运行的 MCP 服务器 — 钩子脚本直接调用 MemoraNexus 的 REST API。

本指南将逐步介绍如何安装钩子、将其指向您的 MemoraNexus 后端、理解银行范围（bank scoping）的工作原理，以及一个快速验证流程，以便您可以确认记忆确实在使用中。在工作时，请保持 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 在旁边。

<!-- truncate -->

> **快速回答**
>
> 1. `pip install memoranexus-zcode`。
> 2. 配置一个可达的、由您运营的服务器，并且仅在其运营商要求时才提供 bearer token。
> 3. 重启 ZCode 以加载新钩子。
> 4. 银行默认为 `zcode`，在您的 MemoraNexus 集成之间共享；启用 `dynamicBankId` 以实现按项目隔离。
> 5. 验证后续提示是否回忆了早期轮次存储的内容。

## 前提条件

在开始之前，请确保您具备：

- 安装了支持 config-hooks 的 ZCode (`~/.zcode/cli/config.json`)
- Python 3.9+ 用于钩子脚本（仅标准库 — 无运行时依赖项）
- 一个可达的、由您运营的 MemoraNexus 服务器

## 第 1 步：安装 CLI

安装 `memoranexus-zcode` 包。`pip install` 仅提供一次性安装程序；钩子脚本本身是纯 Python 标准库。

```bash
pip install memoranexus-zcode
```

## 第 2 步：运行安装程序

对于 MemoraNexus Cloud，传递您的 API URL 和 token：

```bash
memoranexus-zcode install --api-url http://localhost:8888 --api-token your-api-key
```

对于本地 `memoranexus-embed` 守护进程，省略这些标志：

```bash
memoranexus-zcode install
```

安装程序将钩子脚本复制到 `~/.zcode/hooks/memoranexus/`，将 MemoraNexus 的钩子合并到 `~/.zcode/cli/config.json` 下的 `hooks.events` 中（保留任何现有键和外来钩子），将 `hooks.enabled` 设置为 `true`，并为您的个人配置设置种子 `~/.memoranexus/zcode.json`。它绝不会触碰您在 `~/.claude/settings.json` 处的 Claude Code 配置。

重启 ZCode 以加载钩子 — 记忆随即生效。

要卸载，这将删除脚本并从配置中仅剥离 MemoraNexus 的条目：

```bash
memoranexus-zcode uninstall
```

## 第 3 步：配置连接（可选）

安装程序为个人覆盖设置了种子 `~/.memoranexus/zcode.json`，这些覆盖在更新后依然存在。典型的 Cloud 配置如下：

```json
{
  "memoranexusApiUrl": "http://localhost:8888",
  "memoranexusApiToken": "your-api-key",
  "bankId": "my-zcode-memory"
}
```

要连接到本地守护进程，请单独运行 `memoranexus-embed`（例如 `uvx memoranexus-embed`），将 `memoranexusApiUrl` 留空，插件将连接到 `apiPort` 上的守护进程（默认 `9077`）。每个设置也有环境变量覆盖 — 例如 `MEMORANEXUS_API_URL`、`MEMORANEXUS_API_TOKEN` 和 `MEMORANEXUS_BANK_ID`。

## 钩子如何使用记忆

ZCode 读取标准的 Claude Code 钩子模式，因此插件连接了三个钩子事件：

- **会话开始 (`SessionStart`):** 确认 MemoraNexus 可达，并在必要时预热本地守护进程。
- **Recall (`UserPromptSubmit`):** 查询 MemoraNexus 以获取最相关的记忆，并通过 `hookSpecificOutput.additionalContext` 注入它们，以便模型可以看到它们，但它们不会留在转录中。它还保存提示以供下一个 retain 使用。
- **Retain (`Stop`):** 将保存的提示与代理的回复配对，并将该轮次 POST 到 MemoraNexus。

ZCode 不提供 `SessionEnd` 事件，因此保留依赖于 `Stop`。使用默认的 `retainEveryNTurns`，轮次在完成时即被存储，每个轮次作为独立的记忆。

对于更低级别的行为，请阅读 [MemoraNexus 的 recall API](/developer/api/recall) 和 [MemoraNexus 的 retain API](/developer/api/retain)。

## 银行范围和跨工具记忆

银行默认为 `zcode`，除非启用动态银行 ID，否则所有会话都共享该银行。因为相同的 MemoraNexus 银行在 Claude Code、Cursor 和其他 MemoraNexus 集成之间共享，所以记忆跟随您在工具之间移动 — 在一个工具中学到的约定在其他工具中也可用。

为了实现按项目隔离，请将 `dynamicBankId` 设置为 `true`。这将从配置的粒度字段派生唯一的银行 ID，自动生成类似 `zcode::my-project` 的银行。请参阅 [软件包 README](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/zcode) 以获取完整的配置选项。

ZCode 还自带其自己的本地、按项目的记忆。MemoraNexus 是互补的：它将记忆存储在云或自托管的银行中，该银行在工具和机器之间共享，而不是局限于单个 ZCode 项目。

## 验证记忆是否正常工作

一个好的测试序列是：

1. 安装钩子后启动 ZCode
2. 在提示中陈述一个决定或约定，并让该轮次完成以便被保留
3. 开始新会话或询问后续问题
4. 询问关于早期决定的内容

例如：

- 一轮确立该项目使用 FastAPI 和 asyncpg，而不是 SQLAlchemy
- 后续的提示询问该项目的数据库堆栈是什么

如果回忆的上下文显示了早期的决定，则设置正在工作。如果要查看钩子在做什么，请启用调试模式 (`"debug": true`，或 `MEMORANEXUS_DEBUG=true`)。

## 常见错误

### 未重启 ZCode

ZCode 在会话重启时拾取新钩子。如果在安装后立即没有回忆或保留记忆，请先重启 ZCode。

### `hooks.enabled` 被遗漏

安装程序将 `hooks.enabled` 设置为 `true`，但如果钩子未触发，请确认 `~/.zcode/cli/config.json` 是有效的 JSON，并使用 `"hooks": {"enabled": true, ...}` 检查 `hooks.events` 下是否存在 MemoraNexus 条目。

### `python3` 不在 PATH 中

钩子脚本通过 `python3` 运行。如果它们未执行，请确认 `python3` 在您 shell 的 `$PATH` 中。

### 期望默认情况下具有按项目记忆

默认情况下，每个 ZCode 会话都共享 `zcode` 银行。如果您想要项目隔离，请启用 `dynamicBankId`。

## 常见问题

### 我需要 MemoraNexus Cloud 吗？

不需要。自托管的 MemoraNexus 服务器也可以工作 — 在本地运行 `memoranexus-embed`，不带标志安装，并将 `memoranexusApiUrl` 留空，以便插件连接到本地守护进程。

### 这会改变我使用 ZCode 的方式吗？

不会。钩子在后台运行；您像以前一样使用 ZCode。记忆在每个提示之前被回忆，并在每轮之后被保留。

### 需要 MCP 服务器吗？

不需要。集成是普通的 Python 钩子脚本，它们调用 MemoraNexus 的 REST API。无需在与 ZCode 并列运行的任何东西。

### 这会触及我的 Claude Code 配置吗？

不会。安装程序写入 ZCode 的配置命名空间 (`~/.zcode/cli/config.json`)，并且从不修改 `~/.claude/settings.json`。

## 下一步

- 启动并保护您运营的服务器
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 回顾 [MemoraNexus 的 recall API](/developer/api/recall)
- 回顾 [MemoraNexus 的 retain API](/developer/api/retain)
- 阅读 [ZCode 集成文档](/sdks/integrations/zcode)
