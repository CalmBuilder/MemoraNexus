---
sidebar_position: 34
title: "使用 MemoraNexus 构建 Obsidian 长期记忆 | 集成"
description: "将您的 Obsidian 库同步到 MemoraNexus，并与基于您笔记的代理进行对话。您的库保持为唯一事实来源——每个回答都会引用其来源的笔记。"
---

> **软件包可用性：** 目前未发布带有 MemoraNexus 品牌标识的软件包。本页面上的软件包管理器安装命令仅为历史示例，在配置了可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何由 MemoraNexus 管理的云、注册页面、公共软件包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布的说明均描述了一个未经核实的历史工作流程。请使用您自己运营的服务器和凭据。


> **API 令牌示例：** 仅在需要身份验证时，才用来自您的部署操作员的令牌替换 `YOUR_API_TOKEN`。默认本地服务器没有账户身份验证。

# Obsidian

为您的 [Obsidian](https://obsidian.md) 库配备一个真正了解您笔记的代理，由 [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) 提供支持。该插件将您的库同步到 MemoraNexus 银行，并添加一个聊天面板，其回答基于您的笔记——并附带引用。

[查看更新日志 →](/changelog/integrations/obsidian)

## 为什么这很重要

Obsidian 是您知识所在的地方。向量搜索插件可以找到相关笔记，但它们无法跨笔记进行推理、记住您问过什么，或在您的库增长时保持持续的合成。MemoraNexus 添加了这一层：

- **Recall** 比文本搜索更快、更准确。
- **Reflect** 对您的整个库进行推理以回答问题，并显示它使用的笔记。
- **心智模型**（在路线图中）保持您库的生活摘要，随着您的写作而刷新。

## 事实来源仍保留在 Obsidian 中

此集成的铁律是：**MemoraNexus 永远不会成为第二个事实来源。** 同步是单向的（Obsidian → MemoraNexus），每个回答都会引用其来源的笔记，以便您可以**在源头修复问题**，并且聊天对话默认**不**存储。编辑笔记后，MemoraNexus 将在下次同步时重新收敛。

## 它做什么

- **增量库同步** — 笔记作为 MemoraNexus 文档保留。编辑执行更新插入（upsert），删除则移除。内容哈希意味着未更改的笔记会被跳过。
- **隐式作用域** — 每篇笔记在摄入时都会自动标记其**库**、**文件夹**（及子文件夹）以及**创建/更新日期**。在您 recall 之前，您无需考虑作用域——然后通过 MemoraNexus 的 `tag_groups` 按任意组合进行过滤。多个库共享一个银行，并通过其 `vault:` 标签保持可分离。
- **UI 和 API 的数据相同** — Obsidian 聊天面板和您的自动化（n8n、Hermes 等）使用相同的标签访问同一个银行，因此它们看到的作用域视图相同。
- **基于引用的聊天** — 一个侧边面板，通过 Reflect 回答关于您笔记的问题，具有可折叠的**引用**（点击打开源笔记）和**推理**披露。
- **手动或自动** — 每次编辑时同步，或按需运行_立即同步库_。

### 作用域

Recall/reflect（来自 UI 或 API 调用）可以按以下任意组合进行过滤：

| 维度             | 标签(s)                               |
| -------------------- | ------------------------------------ |
| 库                | `vault:<name>`                       |
| 文件夹 (+ 祖先) | `folder:Work`, `folder:Work/Clients` |
| 日期                 | `created:2026-03`, `updated:2026-06` |

您的自定义 frontmatter `tags`/`aliases` 也会一并传递。

## 安装

尚未配置官方插件分发仓库或软件包。源代码位于 `memoranexus-integrations/obsidian/`；请从该目录构建它，并按照 Obsidian 的手动插件程序将生成的插件文件安装到您的库中。请在您自己的环境中验证构建和安装。

从仓库根目录使用 `./app.sh start` 运行 MemoraNexus 服务器，并将插件 API URL 设置为该服务器的地址。默认本地端点是 `http://localhost:8888`。Reflect 需要配置语言模型。


## 配置

打开 **设置 → MemoraNexus**：

| 设置                   | 默认值                              | 描述                                                                     |
| ------------------------- | ------------------------------------ | ------------------------------------------------------------------------------- |
| API URL                   | `http://localhost:8888` | MemoraNexus 服务器（自托管时使用 `http://localhost:8888`）                  |
| API key                   | —                                    | 如果服务器需要，则为 Bearer token                                                         |
| 银行名称                 | `obsidian`                           | 所有库共享的银行；`vault:` 标签用于过滤数据，不强制执行授权 |
| 包含 / 排除文件夹 | —                                    | 限制哪些笔记同步                                                          |
| 排除标签 | — | frontmatter `tags` 包含这些标签之一的笔记（例如 `private`）永不同步；已同步的将被移除 |
| Retain 策略 | 银行默认 | 每篇笔记在银行上的命名 retain 策略；笔记的 frontmatter `memoranexus_retain_strategy` 会覆盖它 |
| 编辑时同步              | 开启                                   | 编辑时自动重新摄入笔记                                       |
| 按...标记日期事实 | 创建时间                        | 最后编辑时间根据 frontmatter `updated`/`modified` 标记日期事实，否则使用文件 mtime |
| 默认聊天深度        | 低                                  | 聊天回答的 Reflect 预算                                                 |
| 记住对话            | **关闭**                              | 开启时，聊天轮次存储在 MemoraNexus 中（在您的库之外创建记忆） |

## 命令

- **立即同步库** — 完全协调（摄入更改的笔记，修剪已删除的笔记）。
- **摄入当前笔记** — 强制同步活动笔记。
- **打开聊天** — 打开基于引用的聊天面板。

## 无头 / CLI 摄入（无需桌面应用）

在始终在线的服务器上运行您的库（由 Obsidian Sync 在磁盘上保持最新）？通过 `memoranexus-obsidian-sync` CLI，可以在没有 Obsidian 应用的情况下运行相同的摄入过程，它包含在同一个软件包中。它驱动与插件**相同的同步引擎**，因此产生相同的文档 ID、作用域标签和修剪所有权——库可以从服务器同步，稍后在其他地方交互式打开，而两个摄入器不会冲突或重复文档。

```bash
npm install -g @memoranexus/obsidian

# one-shot reconcile (cron-friendly)
memoranexus-obsidian-sync reconcile \
  --vault ~/Vaults/Brain --bank my-vault \
  --api-url http://localhost:8888 --api-token YOUR_API_TOKEN

# or keep it running and sync changes live
memoranexus-obsidian-sync reconcile --vault ~/Vaults/Brain --bank my-vault --watch
```

`--api-url` / `--api-token` 回退到 `MEMORANEXUS_API_URL` / `MEMORANEXUS_API_TOKEN`。其他标志：`--include` / `--exclude`（可重复），`--exclude-tag <tag>`（可重复；将此 frontmatter 标签的笔记保留在银行之外，如果已同步则移除它们），`--retain-strategy <name>`（默认 retain 策略；笔记的 `memoranexus_retain_strategy` frontmatter 会覆盖它），`--vault-name`，`--prefix-doc-id`，`--timestamp-from <created|updated>`（按笔记的创建时间标记日期事实，这是默认值，或其上次编辑——对于您持续编辑的笔记使用 `updated`），以及 `--index`。

同步索引（CLI 相当于插件的 `data.json`）默认为 `~/.memoranexus/obsidian/<vault>.json` ——故意位于**库之外**，这样 Obsidian Sync 就不会传播它。如果您针对同一个银行和库同时运行 CLI 和插件，请保持它们的作用域设置相同（包含/排除文件夹和标签、库名称、`prefix-doc-id`）：每个都维护自己的索引，协调只会修剪其自身索引跟踪的内容，因此作用域不匹配可能导致一方删除另一方拥有的文档。
