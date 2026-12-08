---
title: "指南：使用 MemoraNexus 为 GitHub Copilot 添加记忆功能"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, github-copilot, coding-agents, memory]
description: "使用 memoranexus-copilot CLI，通过 MemoraNexus MCP 服务器接入 VS Code，并添加回忆/保留规则，使 Copilot 的代理模式能够在任务之间保持记忆。"
image: /img/guides/guide-github-copilot-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **API 令牌示例：** `YOUR_API_TOKEN` 是服务器操作员仅在需要身份验证时提供的令牌的占位符；默认本地服务器无需账户身份验证。


> **包可用性：** 目前尚未发布带有 MemoraNexus 品牌标识的软件包。本页面上的软件包管理器安装命令仅为历史示例，在配置可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录启动服务器，执行 `./app.sh start`。各个集成需要单独验证。

> **部署通知：** 未配置任何由 MemoraNexus 管理的云服务、注册页面、公共软件包注册表或托管推理端点。以下任何关于云服务注册、定价、托管 API 密钥或目录发布的说明均描述了一个未经核实的历史工作流程。请使用您自行运营的服务器和凭据。


![指南：使用 MemoraNexus 为 GitHub Copilot 添加记忆功能](/img/guides/guide-github-copilot-memory-with-memoranexus.svg)

如果您希望**在使用 MemoraNexus 时为 GitHub Copilot 添加记忆功能**，最简洁的设置方式是使用 `memoranexus-copilot` CLI。一条命令即可将 MemoraNexus MCP 服务器接入 VS Code 的 `.vscode/mcp.json`，并向 `.github/copilot-instructions.md` 添加回忆/保留规则。这使得 Copilot 的代理模式能够在跨任务时拥有长期记忆，而不是迫使每次新聊天都重新发现相同的项目上下文。

这对于 VS Code Copilot 非常适用，因为它支持集成所使用的两项功能：`.vscode/mcp.json` 中的 MCP 服务器（包括带有标头的 HTTP 服务器，因此 MemoraNexus MCP 端点可以直接连接），以及 `.github/copilot-instructions.md`，Copilot 会将其应用于工作区中的每次聊天。MCP 服务器为代理模式提供 `recall`、`retain` 和 `reflect` 工具；指令文件则保存了规则，指示 Copilot 在任务开始时回忆相关记忆，并在其工作过程中保留持久事实。

本指南将引导您完成安装 CLI、运行 `init` 以连接所有组件、理解记忆库的作用域范围，以及一个快速验证流程，以便您可以确认记忆功能确实在使用中。在工作期间，请随时查阅 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart)。

<!-- truncate -->

> **快速解答**
>
> 1. `pip install memoranexus-copilot`。
> 2. 从您的项目中，运行 `memoranexus-copilot init --api-token YOUR_MEMORANEXUS_API_KEY --bank-id my-project`。
> 3. `init` 将 MCP 服务器写入 `.vscode/mcp.json`，并将规则写入 `.github/copilot-instructions.md`。
> 4. 重新加载 VS Code，在代理模式下打开 Copilot Chat，并从聊天的工具菜单中启动 `memoranexus` MCP 服务器。
> 5. 验证后续任务是否回忆起了先前任务存储的内容。

## 前提条件

在开始之前，请确保您具备以下条件：

- 安装了 GitHub Copilot 且 Copilot Chat 处于 **代理模式** 的 VS Code
- 您可访问并操作的 MemoraNexus 服务器
- 已作为 VS Code 工作区打开的项目文件夹，因为 `init` 会将内容写入 `.vscode/` 和 `.github/`

## 步骤 1：安装 CLI

使用 pip 安装 CLI。
```bash
pip install memoranexus-copilot
```
`memoranexus-copilot` 是仅配置型的。它不会在聊天时运行——它会将 MemoraNexus MCP 服务器和 recall/retain 规则接入你的工作区，而内存操作将在运行时通过 MCP 服务器执行。

## 步骤 2：连接你的项目

在你希望添加记忆功能的项目内部，运行 `init`：
```bash
pip install memoranexus-copilot
cd your-project
memoranexus-copilot init --api-token YOUR_MEMORANEXUS_API_KEY --bank-id my-project
```
`init` 将 `servers` 条目合并到 `./.vscode/mcp.json` 中，并将规则写入 `./.github/copilot-instructions.md`。MCP 服务器条目的外观如下：
```json
{
  "servers": {
    "memoranexus": {
      "type": "http",
      "url": "http://localhost:8888/mcp/my-project/",
      "headers": { "Authorization": "Bearer YOUR_API_TOKEN" }
    }
  }
}
```
重新加载 VS Code，在 **代理模式** 下打开 Copilot Chat，并从聊天工具菜单启动 `memoranexus` MCP 服务器。

对于自托管的 MemoraNexus 服务器，请传递 `--api-url http://localhost:8888`（开放本地服务器无需令牌）：
```bash
memoranexus-copilot init --api-url http://localhost:8888 --bank-id my-project
```
如果你的 `mcp.json` 包含注释，`init` 不会对其进行重写——它会打印出可供粘贴的代码片段。你也可以随时打印配置而无需修改任何文件：
```bash
memoranexus-copilot init --print-only
```
## 集成如何使用记忆

VS Code Copilot 在此处没有每个提示的包装器——相反，该集成依赖于 Copilot 提供的两个功能面：

- **MCP 服务器（工具）：** `memoranexus` HTTP MCP 服务器直接向 Copilot 的代理模式提供 `recall`、`retain` 和 `reflect` 工具。该服务器的作用域限定为单个记忆库——即 MCP 端点 URL 的最后一段路径。
- **指令规则（行为）：** 写入 `.github/copilot-instructions.md` 中的回忆/保留规则适用于工作区中的每次聊天。在规则的指导下，Copilot 会在任务开始时回忆相关记忆，并在工作中保留持久事实。

这种组合意味着你无需手动调用工具——规则会告诉 Copilot 何时使用它们。

如需了解更低层的行为，请参阅 [MemoraNexus 的回忆 API](/developer/api/recall) 和 [MemoraNexus 的保留 API](/developer/api/retain)。

## 记忆库

MCP 服务器的作用域限定为单个**库**，它是 MCP 端点 URL 的最后一段路径。你可以通过设置 `--bank-id` 来配置它（默认值：`copilot`），从而确保项目的记忆与不相关的工作保持隔离。

如果你还使用 MemoraNexus 并将另一个编辑器或编码代理指向同一个库，它们将共享相同的项目记忆——在一个工具中学习的约定将在其他工具中可用。

你还可以通过 `MEMORANEXUS_COPILOT_BANK_ID` 环境变量设置库，或通过 `MEMORANEXUS_API_URL` 和 `MEMORANEXUS_API_TOKEN` 设置 API URL 和令牌。有关完整的配置选项，请参阅 [包 README](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/github-copilot)。

## 验证记忆是否正常工作

一个良好的测试序列如下：

1. 运行 `memoranexus-copilot status` 以确认 MCP 服务器和规则已配置
2. 在 Copilot 代理模式下执行任务，让 Copilot 记录一项决策或约定
3. 在同一工作区中开始一个新的聊天
4. 询问之前的决策
5. 确认回忆出的记忆展示了该内容

例如：

- 第一个任务重构了身份验证模块，并说明了重试逻辑更改的原因
- 后续的聊天询问当前的身份验证约定是什么

如果 Copilot 能回忆起之前的决策，则说明设置正常工作。

## 常见错误

### 未在聊天中启动 MCP 服务器

完成 `init` 后，你仍需重新加载 VS Code，在**代理模式**下打开 Copilot Chat，并从聊天的工具菜单中启动 `memoranexus` MCP 服务器。如果服务器未运行，则工具不可用。

### 编辑包含注释的 mcp.json

如果 `.vscode/mcp.json` 包含注释，`init` 将不会重写它。请自行粘贴打印出的 `servers` 代码片段，或运行 `memoranexus-copilot init --print-only` 查看它。

### 假设无需令牌即可使用 Cloud

MemoraNexus Cloud 需要 API 令牌。请传递 `--api-token`（或设置 `MEMORANEXUS_API_TOKEN`）。自托管的开放本地服务器不需要令牌。

### 假设库默认是共享的

每个库都是隔离的。如果你希望两个项目或工具共享记忆，请将它们指向同一个 `--bank-id`；否则它们将无法看到彼此的上下文。

## 常见问题

### 我是否需要 MemoraNexus Cloud？

不需要。自托管的 MemoraNexus 服务器也可以工作——传递 `--api-url http://localhost:8888`（开放本地服务器不需要令牌）。

### 这会改变我使用 Copilot 的方式吗？

不会。它为你的工作区添加了 `memoranexus` MCP 服务器以及回忆/保留规则。你照常使用 Copilot Chat 的代理模式——规则会告诉 Copilot 何时进行回忆和保留。

### 记忆的作用域是如何定义的？

按库划分，通过 `--bank-id` 设置（默认值为 `copilot`）。库是 MCP 端点 URL 的最后一段路径。

### 如何移除它？

运行 `memoranexus-copilot uninstall`，这将移除 `memoranexus` MCP 服务器条目和回忆/保留规则。使用 `memoranexus-copilot status` 检查当前状态。

## 后续步骤

- 启动并保护你自己运营的服务器
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查阅 [MemoraNexus 的回忆 API](/developer/api/recall)
- 查阅 [MemoraNexus 的保留 API](/developer/api/retain)
- 阅读 [GitHub Copilot 集成文档](/sdks/integrations/github-copilot)
