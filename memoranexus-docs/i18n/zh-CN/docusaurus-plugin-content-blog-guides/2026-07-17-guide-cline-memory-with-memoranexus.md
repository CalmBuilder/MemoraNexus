---
title: "指南：使用 MemoraNexus 添加 Cline 内存"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, cline, coding-agents, memory]
description: "使用生命周期钩子，在每次任务前 recall 上下文并在任务结束后 retain 结果，从而用 MemoraNexus 添加 Cline 内存——无需 MCP。"
image: /img/guides/guide-cline-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **包可用性：** MemoraNexus 品牌的产品目前尚未发布。本页上的包管理器安装命令仅为历史示例，在配置了可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云服务、注册页面、公共包注册表或托管推理端点。下面描述的任意云注册、定价、托管 API 密钥或目录发布说明均描述了一个未经核实的历史工作流程。请使用您自己运营的服务器和凭据。


![指南：使用 MemoraNexus 添加 Cline 内存](/img/guides/guide-cline-memory-with-memoranexus.svg)

如果您希望实现 **Cline 内存与 MemoraNexus**，最简洁的设置方式是使用 `memoranexus-cline` 安装程序，它将 MemoraNexus 接入 Cline 的生命周期钩子中。这些钩子在每次任务前 recall 相关内存，并在任务结束时 retain 发生的情况。这使得 Cline 能够在跨会话中拥有长期记忆，而不是迫使每个新任务重新发现相同的项目上下文。

这非常适合 Cline，因为它不依赖 MCP。Cline 暴露了生命周期钩子——在关键时刻运行的小型脚本，并且该集成在 `TaskStart`、`UserPromptSubmit`、`TaskComplete` 和 `TaskCancel` 上安装了钩子。由于它运行在钩子上，内存是确定性的：它会自动发生，且不依赖于模型决定调用工具。

本指南将逐步介绍如何安装 CLI、针对您的 MemoraNexus 后端运行安装程序、在 Cline 中启用钩子，以及一个快速验证流程，以便您可以确认内存确实在被使用。在工作时，请保持 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 在旁边。

<!-- truncate -->

> **快速回答**
>
> 1. `pip install memoranexus-cline`。
> 2. 从项目目录运行 `memoranexus-cline install --api-url … --api-token …`。
> 3. 在 Cline 中启用钩子：设置 → 功能 → 钩子。
> 4. 召回的内存作为 `<memoranexus_memories>` 上下文块注入；内存默认存入 `cline` 库。
> 5. 验证后续任务是否记住了早期任务存储的内容。

## 前置条件

在开始之前，请确保您具备：

- 在 VS Code 中已安装并正常工作的 Cline
- 您可访问的 MemoraNexus 服务器
- macOS 或 Linux（Cline 钩子在 Windows 上无法运行），且可用 Python 3

## 第 1 步：安装 CLI

安装 `memoranexus-cline` 包。

```bash
pip install memoranexus-cline
```

这将为您提供 `memoranexus-cline` 命令，该命令为您安装和管理 Cline 钩子脚本。

## 第 2 步：针对 MemoraNexus 运行安装程序

从您的项目目录中，使用您的 MemoraNexus URL 和密钥运行安装程序。

对于 MemoraNexus Cloud：

```bash
memoranexus-cline install \
  --api-url http://localhost:8888 --api-token YOUR_KEY
```

使用 `memoranexus-cline install --global` 为所有项目安装，或使用 `memoranexus-cline uninstall` 稍后移除它（如果全局安装，请添加 `--global`）。

安装程序会将四个钩子脚本（`TaskStart`、`UserPromptSubmit`、`TaskComplete`、`TaskCancel`）及其 `lib/` 和 `settings.json` 复制到 `.clinerules/hooks/` 以进行项目级安装（提交到代码库以与团队共享）或 `~/Documents/Cline/Rules/Hooks/` 以进行全局安装。

## 第 3 步：在 Cline 中启用钩子

最后一步是在 Cline 内部打开钩子：**设置 → 功能 → 钩子**。在启用钩子之前，脚本虽然已安装，但 Cline 不会运行它们。

## 钩子如何使用内存

Cline 暴露了生命周期钩子，该集成在以下四个钩子处工作：

| Cline 钩子         | MemoraNexus 执行的操作                                                   |
| ------------------ | --------------------------------------------------------------------- |
| `TaskStart`        | Recall 新任务的上下文并将其注入。                        |
| `UserPromptSubmit` | Recall 消息的内存；记录提示以供后续 retain 使用。 |
| `TaskComplete`     | Retain 任务的转录和摘要。                             |
| `TaskCancel`       | Retain 已取消任务的部分转录。                    |

召回的内存作为 `<memoranexus_memories>` 上下文块注入。Cline 不向钩子提供转录内容，因此集成会在本地累积每个任务的提示，并在任务结束时保留它们。内存存入单个库（默认为 `cline`）。

如需了解更低级别的行为，请参阅 [MemoraNexus 的 recall API](/developer/api/recall) 和 [MemoraNexus 的 retain API](/developer/api/retain)。

## 配置

默认值位于已安装的 `settings.json` 中。将个人覆盖配置放在 `~/.memoranexus/cline.json` 中（在重新安装期间保持稳定），或使用 `MEMORANEXUS_*` 环境变量。

常见键包括 `memoranexusApiUrl`、`memoranexusApiToken`、`bankId`、`autoRecall`、`autoRetain`、`recallBudget`、`dynamicBankId` 和 `debug`。例如，设置 `dynamicBankId` 为 `true` 可为每个项目或会话创建单独的库，或者如果您只想要 recall，可以关闭 `autoRetain`。

有关完整的配置选项，请参阅 [包 README](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/cline)。

## 验证内存是否正常工作

一个好的测试序列是：

1. 使用您的 URL 和密钥运行 `memoranexus-cline install`，并在 Cline 中启用钩子
2. 启动一个任务，让 Cline 记录一个决策或约定
3. 完成任务，以便保留转录内容
4. 在同一项目中启动一个新任务
5. 询问关于早期决策的问题

如果召回的 `<memoranexus_memories>` 块显示了早期的决策，则设置正在正常工作。您还可以通过 API 或仪表板检查 `cline` 库，以确认出现了内存。

## 常见错误

### 忘记在 Cline 中启用钩子

仅安装脚本是不够的。请在“设置 → 功能 → 钩子”下打开钩子，否则钩子永远不会运行。

### 在 Windows 上运行

Cline 钩子仅在 macOS 和 Linux 上运行，并且需要 Python 3。在 Windows 上，钩子将无法执行。

### 过早测试 retain

只有在任务完成或取消时才会保留转录内容。如果在任务结束前检查，会话可能尚未存储。

### 假设默认情况下按项目划分库

内存默认存入单个 `cline` 库。如果您希望为每个项目或会话创建单独的库，请设置 `dynamicBankId`。

## 常见问题

### 我需要 MemoraNexus Cloud 吗？

不需要。自托管的 MemoraNexus 服务器也可以工作——安装 `memoranexus-all`，运行 `memoranexus-api`，并使用 `--api-url http://localhost:8888` 指向安装程序。

### 这使用 MCP 吗？

不使用。该集成完全运行在 Cline 的生命周期钩子上，因此内存是确定性的，且不依赖于模型决定调用工具。

### 内存的作用域是如何定义的？

所有内容默认都存入单个 `cline` 库。设置 `dynamicBankId` 为 `true` 可为每个项目或会话创建单独的库。

### 支持哪些平台？

仅限 macOS 和 Linux。Cline 钩子在 Windows 上无法运行，并且需要 Python 3。

## 下一步

- 启动并保护您运营的服务器
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的 recall API](/developer/api/recall)
- 查看 [MemoraNexus 的 retain API](/developer/api/retain)
- 阅读 [Cline 集成文档](/sdks/integrations/cline)
