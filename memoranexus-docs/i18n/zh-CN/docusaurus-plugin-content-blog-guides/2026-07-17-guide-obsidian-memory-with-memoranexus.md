---
title: "指南：使用 MemoraNexus 添加 Obsidian 记忆"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, obsidian, knowledge, memory]
description: "通过 MemoraNexus 将您的库同步到向量数据库中，并与基于您笔记的代理进行对话，每个回答都会引用其来源的笔记，从而为 Obsidian 添加记忆功能。"
image: /img/guides/guide-obsidian-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **包可用性：** 目前未发布带有 MemoraNexus 品牌标识的软件包。本页面上的软件包管理器安装命令仅为历史示例，在配置可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何由 MemoraNexus 管理的云环境、注册页面、公共软件包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布的说明均描述了一个未经验证的历史工作流程。请使用您自行操作的服务器和凭据。


![指南：使用 MemoraNexus 添加 Obsidian 记忆](/img/guides/guide-obsidian-memory-with-memoranexus.svg)

如果您希望在使用 MemoraNexus 时获得 **Obsidian 记忆**，设置非常简单，只需安装 Obsidian 的 MemoraNexus 插件即可。它将您的库同步到 MemoraNexus 向量数据库中，并添加一个聊天面板，其回答基于您的笔记——并附带引用。这为您提供了一个真正了解您库内容的代理，而不是那种无法跨笔记推理或在库增长时保持综合摘要的纯文本搜索工具。

这对于 Obsidian 来说非常合适，因为您的知识已经存在于那里。同步是单向的（Obsidian → MemoraNexus），因此您的库保持为权威源。每个回答都会引用其来源的笔记，以便您在源头修复问题，并且默认情况下不存储聊天对话。编辑笔记后，MemoraNexus 会在下次同步时重新收敛——MemoraNexus 永远不会成为第二个权威源。

本指南将引导您完成插件的安装、将其指向您的 MemoraNexus 后端、理解库同步和范围界定（scoping）的工作原理，以及快速验证流程，以便您可以确认聊天是基于您的笔记进行的。在工作时，请保留 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 在旁边。

<!-- truncate -->

> **快速回答**
>
> 1. 通过 [BRAT](https://github.com/TfTHacker/obsidian42-brat) 从仓库 `DISTRIBUTION_SOURCE_NOT_CONFIGURED` 安装插件，然后在 **设置 → 社区插件** 下启用它。
> 2. 打开 **设置 → MemoraNexus**，设置 **API URL** 和 **API 密钥**（Cloud），或将 API URL 指向您的自托管服务器。
> 3. 运行 **立即同步库** 以将您的笔记作为 MemoraNexus 文档摄入。
> 4. 打开聊天面板并提出一个问题——回答会基于笔记返回，并附带引用。
> 5. 验证回答是否引用了事实实际所在的笔记。

## 前提条件

在开始之前，请确保您拥有：

- 已安装 Obsidian 且存在现有库
- 可用于安装测试版插件的 [BRAT](https://github.com/TfTHacker/obsidian42-brat)
- 您可访问的 MemoraNexus 服务器

## 第 1 步：安装插件

由于插件仍处于测试阶段，请通过 [BRAT](https://github.com/TfTHacker/obsidian42-brat) 进行安装。添加仓库 `DISTRIBUTION_SOURCE_NOT_CONFIGURED`（分发源未配置）——这是 BRAT 安装专用插件的仓库——然后在 **设置 → 社区插件** 下启用它。

如果您更喜欢自托管 MemoraNexus 而不是使用 Cloud，请运行本地服务器：

```bash
pip install memoranexus-all
export MEMORANEXUS_API_LLM_API_KEY=your-openai-key
memoranexus-api
```

## 第 2 步：将插件指向 MemoraNexus

打开 **设置 → MemoraNexus** 并配置连接：

| 设置                   | 默认值                              | 描述                                                                     |
| ------------------------- | ------------------------------------ | ------------------------------------------------------------------------------- |
| API URL                   | `http://localhost:8888` | MemoraNexus 服务器（自托管请使用 `http://localhost:8888`）                  |
| API 密钥                   | —                                    | MemoraNexus Cloud API 密钥                                                         |
| 向量数据库名称                 | `obsidian`                           | 所有库共享的向量数据库（由 `vault:` 标签分隔）                         |
| 包含/排除文件夹 | —                                    | 限制哪些笔记进行同步                                                          |
| 编辑时同步              | 开启                                   | 编辑时自动重新摄入笔记                                       |
| 默认聊天深度        | 低                                  | 聊天回答的 Reflect 预算                                                 |
| 记住对话            | **关闭**                              | 开启时，聊天轮次存储在 MemoraNexus 中（在库外创建记忆） |

对于 MemoraNexus Cloud，将 API URL 保持为默认值，并粘贴您的 API 密钥。对于自托管服务器，将 API URL 设置为 `http://localhost:8888`（或您的服务器运行的位置）。

## 第 3 步：同步您的库

运行 **立即同步库** 命令以执行完全协调——它会摄入更改的笔记并删除已删除的笔记。还有两个其他命令可用：

- **立即同步库** — 完全协调（摄入更改的笔记，删除已删除的笔记）。
- **摄入当前笔记** — 强制同步活动笔记。
- **打开聊天** — 打开基于引用的聊天面板。

如果 **编辑时同步** 保持开启状态，笔记会在您编辑时自动重新摄入，因此您很少需要手动同步。

## 插件如何使用记忆

该插件在 Obsidian 暴露的两个点上工作：您的笔记和聊天面板。

- **同步（库 → MemoraNexus）：** 每个笔记都变成一个 MemoraNexus 文档。编辑会更新插入（upsert），删除会移除，内容哈希意味着未更改的笔记会被跳过。本地索引记录了笔记路径到内容哈希的映射，因此只有更改的笔记会被重新摄入。
- **基于引用的聊天（在向量数据库之上）：** 侧边栏通过 Reflect 根据您的笔记回答问题，提供可折叠的引用，您可以点击它们以打开源笔记，并提供推理披露，显示每一步查询的内容。

由于同步是单向的，您的库保持为权威源。每个回答都会引用其源笔记，以便您在源头修复问题，并且默认情况下不存储聊天对话——编辑笔记后，MemoraNexus 会在下次同步时重新收敛。

对于更低级别的行为，请阅读 [MemoraNexus's recall API](/developer/api/recall) 和 [MemoraNexus's retain API](/developer/api/retain)。

## 隐式范围界定

每个笔记在摄入时都会自动标记其 **库**、**文件夹**（及子文件夹）以及 **创建/更新日期**。在您 recall 之前，您无需考虑范围——然后通过 MemoraNexus 的 `tag_groups` 按任意组合进行过滤。多个库共享一个向量数据库，并通过它们的 `vault:` 标签保持可分离。

Recall 和 reflect，来自 UI 或 API 调用，可以按任意组合进行过滤：

| 维度            | 标签                               |
| -------------------- | ------------------------------------ |
| 库                | `vault:<name>`                       |
| 文件夹（+祖先） | `folder:Work`, `folder:Work/Clients` |
| 日期                 | `created:2026-03`, `updated:2026-06` |

您自己的 frontmatter `tags` 和 `aliases` 也会随之传递。由于聊天面板和您的外部自动化使用相同的标签访问同一个向量数据库，它们看到的是相同的范围视图。

## 验证记忆是否正常工作

一个好的测试序列是：

1. 运行 **立即同步库** 以摄入您的笔记
2. 打开聊天面板
3. 提出一个答案存在于特定笔记中的问题
4. 检查回答是否基于笔记返回并列出所使用的笔记
5. 点击引用以确认它打开了正确的源笔记

例如：

- 询问记录在您某个笔记中的决策或惯例
- 确认被引用的笔记确实是包含该信息的笔记

如果回答浮现出事实并引用了正确的笔记，则设置正在正常工作。

## 常见错误

### 期望双向同步

同步是单向的，Obsidian → MemoraNexus。您的库是权威的，因此请通过编辑笔记来修复问题，而不是在 MemoraNexus 中修复。

### 聊天前不同步

聊天面板基于已摄入的内容回答问题。运行 **立即同步库**（或保持 **编辑时同步** 开启），以便向量数据库反映您当前的笔记。

### 期望默认存储对话

**记住对话** 默认是关闭的。仅当您希望在 MemoraNexus 中存储聊天轮次时才开启它——这会在库外创建记忆。

### 假设库是隔离的向量数据库

默认情况下，多个库共享一个向量数据库，并通过它们的 `vault:` 标签保持可分离。当您需要单个库的视图时，请按 `vault:<name>` 进行过滤。

## 常见问题

### 我需要 MemoraNexus Cloud 吗？

不需要。自托管的 MemoraNexus 服务器也可以工作——使用 `pip install memoranexus-all` 安装，运行 `memoranexus-api`，并将插件的 API URL 指向它（例如 `http://localhost:8888`）。

### MemoraNexus 会成为我笔记的第二个副本吗？

不会。同步是单向的，您的库保持为权威源。每个回答都会引用其笔记，以便您在源头修复问题，并且 MemoraNexus 会在下次同步时重新收敛。

### 我的库是如何范围界定的？

每个笔记都会自动标记其库、文件夹（及祖先）以及创建/更新日期，因此您可以按任意组合过滤 recall 和 reflect。

### 我的聊天对话会被存储吗？

默认情况下不会。除非您开启，否则 **记住对话** 是关闭的。

## 下一步

- 启动并保护您操作的服务器
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus's recall API](/developer/api/recall)
- 查看 [MemoraNexus's retain API](/developer/api/retain)
- 阅读 [Obsidian 集成文档](/sdks/integrations/obsidian)
