---
title: "指南：使用 MemoraNexus 为 Cursor CLI 添加记忆功能"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, cursor-cli, coding-agents, memory]
description: "通过 memoranexus-cursor-cli 钩子脚本，利用 MemoraNexus 为 Cursor CLI 添加记忆功能，使每次提示都能回忆相关上下文，并且每轮对话自动保留。"
image: /img/guides/guide-cursor-cli-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **API 令牌示例：** `YOUR_API_TOKEN` 是占位符，仅当需要身份验证时由您的服务器操作员提供；默认本地服务器没有账户身份验证。


> **包可用性：** 目前未发布带有 MemoraNexus 品牌标识的包。本页面上的包管理器安装命令仅为历史示例，在配置了可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。下面描述的任何云注册、定价、托管 API 密钥或目录发布说明均描述了一个未经核实的历史工作流程。请使用您自己运营的服务器和凭据。


![指南：使用 MemoraNexus 为 Cursor CLI 添加记忆功能](/img/guides/guide-cursor-cli-memory-with-memoranexus.svg)

如果您希望**使用 MemoraNexus 为 Cursor CLI 添加记忆功能**，最简洁的设置方式是使用 `memoranexus-cursor-cli` 包。它安装了 Python 钩子脚本，以便在每次提示之前回忆相关的记忆，并在每轮对话之后保留对话内容。这使得 Cursor CLI 能够跨会话拥有长期记忆，而不是迫使每次新对话都重新发现您的技术栈、偏好和过往决策。

这非常适合 Cursor CLI，因为 Cursor CLI 暴露的是钩子事件而非 MCP 客户端。该包连接到了其中四个事件 — `sessionStart`、`beforeSubmitPrompt`、`stop` 和 `sessionEnd` — 使得回忆和保留功能自动发生，无需更改您的 Cursor 工作流程。钩子脚本仅使用 Python 标准库，因此 `pip install` 仅提供一次性安装程序。

本指南将逐步介绍如何安装钩子、将其指向您的 MemoraNexus 后端、理解按项目划分的银行策略，以及一个快速验证流程，以便您可以确认记忆功能确实在使用中。在工作期间，请保持 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 在旁边备用。

<!-- truncate -->

> **快速回答**
>
> 1. `pip install memoranexus-cursor-cli`。
> 2. 运行 `memoranexus-cursor-cli install --api-url http://localhost:8888 --api-token your-api-key`（或者省略标志以使用本地守护进程）。
> 3. 重启 Cursor CLI — 记忆功能已启用。
> 4. 银行默认设置为 `cursor-cli`；启用 `dynamicBankId` 以实现按项目隔离。
> 5. 验证后续会话是否记住了先前会话存储的内容。

## 前提条件

在开始之前，请确保您具备以下条件：

- 已安装并正常工作的支持钩子功能的 Cursor CLI v0.45+
- 可用的 Python 3.9+（钩子脚本仅依赖标准库）
- 可访问的 MemoraNexus 后端、MemoraNexus Cloud（托管服务未配置）或自托管的 `memoranexus-embed` 守护进程

## 第 1 步：安装包

使用 pip 安装一次性安装程序。
```bash
pip install memoranexus-cursor-cli
```
`pip install` 仅提供安装程序——钩子脚本本身是纯 Python 标准库，零运行时依赖。

## 步骤 2：安装钩子

运行一次安装程序，将钩子接入 Cursor CLI。

对于 MemoraNexus Cloud：
```bash
memoranexus-cursor-cli install --api-url http://localhost:8888 --api-token your-api-key
```
对于自托管的本地守护进程，省略这些标志——安装程序默认使用本地 `memoranexus-embed` 连接：
```bash
memoranexus-cursor-cli install
```
安装程序会将钩子脚本复制到 `~/.cursor/hooks/cursor-cli/`，写入 `~/.cursor/hooks.json`（与任何现有条目合并），并创建 `~/.memoranexus/cursor-cli.json` 用于你的个人配置。重启 Cursor CLI 以加载钩子。

要卸载，即移除钩子脚本并从 `~/.cursor/hooks.json` 中清除 MemoraNexus 的条目，同时保留你的个人配置：
```bash
memoranexus-cursor-cli uninstall
```
## 步骤 3：将钩子指向 MemoraNexus

如果在安装时未传递 `--api-url` 和 `--api-token`，请在 `~/.memoranexus/cursor-cli.json` 中设置你的连接。这是更新后仍能保留的用户配置：
```json
{
  "memoranexusApiUrl": "http://localhost:8888",
  "memoranexusApiToken": "YOUR_API_TOKEN"
}
```
要连接到本地守护进程，请保持 `memoranexusApiUrl` 为空并单独启动 `memoranexus-embed` —— `session_start.py` 钩子会在 `apiPort`（默认值为 `9077`）上检测到它：
```bash
uvx memoranexus-embed
```
配置按顺序加载，后面的条目优先级更高：内置默认值、`settings.json` 在 `~/.cursor/hooks/cursor-cli/settings.json` 处的插件、你在 `~/.memoranexus/cursor-cli.json` 处的用户配置，然后是环境变量。大多数设置也可以通过环境变量进行覆盖——例如 `MEMORANEXUS_API_URL`、`MEMORANEXUS_API_TOKEN` 和 `MEMORANEXUS_BANK_ID`。

## Hooks 如何使用内存

Cursor CLI 没有 MCP 客户端，因此该包通过四个 hook 事件工作：

- **Recall（之前）：** 在 `beforeSubmitPrompt` 上，`recall.py` 读取提示词，从 MemoraNexus 查询最相关的记忆，并将它们作为额外上下文注入。Cursor 会在发送给模型之前将此块附加到对话前面——它对模型可见，而不是对转录本可见。
- **Retain（之后）：** 在 `stop` 上，`retain.py` 读取会话转录本，剥离先前注入的记忆标签以防止反馈循环，并异步将对话 POST 到 MemoraNexus。在 `sessionEnd` 上，`session_end.py` 强制执行最终的 retain，以免丢失最后的几轮对话。

Retain 使用会话 ID 作为文档 ID，因此重新运行相同的会话会更新存储的内容，而不是重复它。默认情况下 `retainMode` 为 `"full-session"`，每个会话发送完整的转录本；`"chunked"` 则每 N 轮发送滑动窗口。

如需了解更低级别的行为，请阅读 [MemoraNexus 的 recall API](/developer/api/recall) 和 [MemoraNexus 的 retain API](/developer/api/retain)。

## 每个项目的记忆库

默认情况下，所有会话共享一个名为 `cursor-cli` 的银行。要为每个项目提供独立的隔离记忆，请在你的配置中启用动态银行 ID：
```json
{
  "dynamicBankId": true,
  "dynamicBankGranularity": ["agent", "project"]
}
```
使用此配置，在 `~/projects/api` 和 `~/projects/frontend` 中运行 Cursor 会分别存储和检索记忆。银行 ID（Bank IDs）源自工作目录。若要共享同一仓库所有工作树（worktrees）的记忆，请在 `dynamicBankGranularity` 中使用 `gitProject` 代替 `project`。

有关完整的配置选项列表，请参阅 [包 README](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/cursor-cli)。

## 验证记忆功能是否正常工作

一个良好的测试序列如下：

1. 启动一个 Cursor CLI 会话
2. 告知它一个值得记住的决策或惯例
3. 结束会话以保留对话记录
4. 启动一个新的 Cursor CLI 会话
5. 询问之前的决策

由于 `retainEveryNTurns` 默认值为 `10`，`stop` 钩子仅每 10 轮触发一次保留（retain）。在测试期间，请将 `"retainEveryNTurns": 1` 添加到 `~/.memoranexus/cursor-cli.json` 中，以便每次交互都触发保留。此外，`sessionEnd` 钩子会在你关闭会话时强制执行最后一次保留。

如果新会话中检索到的上下文显示了之前的决策，则说明设置已生效。

## 常见错误

### 过早测试保留功能

只有在有内容被保留后，检索（recall）才会返回结果。请先完成一个 Cursor 会话，然后再开始一个新的会话。

### 测试时将 retainEveryNTurns 保持为默认值

`retainEveryNTurns` 默认值为 `10`，因此短测试会话可能不会触发中途保留。在验证期间将其设置为 `1`，并依赖 `sessionEnd` 刷新来处理短会话。

### 安装后钩子未触发

确认 `~/.cursor/hooks.json` 存在，且 `python3` 位于你的 shell 的 `$PATH` 中。Cursor CLI 需要重启会话才能加载新钩子 —— 如有必要，请重新运行 `memoranexus-cursor-cli install` 以重写条目。

### 误以为记忆默认按项目隔离

默认情况下，所有会话共享同一个 `cursor-cli` 银行。如果你希望每个项目拥有独立的记忆，请启用 `dynamicBankId`。

## 常见问题

### 我需要 MemoraNexus Cloud 吗？

不需要。自托管的本地 `memoranexus-embed` 守护进程也可以工作 —— 省略安装标志并单独运行 `uvx memoranexus-embed`。

### 这会改变我使用 Cursor CLI 的方式吗？

不会。钩子会在 Cursor 的事件发生时自动运行，因此无需更改工作流程。

### 记忆的适用范围是怎样的？

默认情况下，所有会话共享一个银行（`cursor-cli`）。启用 `dynamicBankId` 可根据工作目录为每个项目派生一个单独的银行。

### 为什么我的记忆在短会话中没有被存储？

`stop` 钩子仅每 `retainEveryNTurns` 轮保留一次（默认为 `10`）。在测试期间设置 `"retainEveryNTurns": 1`，或者依赖 `sessionEnd` 钩子，该钩子会在你关闭会话时强制执行最后一次保留。

## 后续步骤

- 启动并保护你自己运营的服务器
- 阅读 [MemoraNexus 完整文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的 recall API](/developer/api/recall)
- 查看 [MemoraNexus 的 retain API](/developer/api/retain)
- 阅读 [Cursor CLI 集成文档](/sdks/integrations/cursor-cli)
