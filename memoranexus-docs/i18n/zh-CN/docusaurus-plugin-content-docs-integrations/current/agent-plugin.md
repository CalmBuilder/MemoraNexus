---
sidebar_position: 2
title: "Agent Plugins 持久化内存与 MemoraNexus | 集成指南"
description: "通过 MemoraNexus 为任何 Agent Plugins 客户端（包括 Codex、Cursor、GitHub Copilot、Kiro、VS Code）提供长期记忆。这个基于标准的可移植插件将 MemoraNexus MCP 服务器和一项用于 recall、retain 以及 reflect 的记忆技能捆绑在一起。"
---

> **软件包可用性：** 目前尚未发布带有 MemoraNexus 品牌标识的软件包。本页面上的包管理器安装命令仅为历史示例，在配置好可信版本之前请勿运行。请使用本仓库中的源代码；在受支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共软件包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布的说明均描述了一个未经核实的历史工作流程。请使用您自行运营的服务器和凭据。



# Agent Plugins

适用于任何 [Agent Plugins](https://agent-plugins.org) 客户端的可移植长期记忆，由 [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) 提供支持。

[Agent Plugins](https://agent-plugins.org) 是一项供应商中立的开放标准（由 Amazon、Cursor、Microsoft、OpenAI 和 Vercel 共同开发），旨在将 **Agent Skills + MCP 服务器**打包成单个可分发的插件。与其为每个工具提供单独的集成，不如让 MemoraNexus 分发 **一个** 插件，所有兼容的客户端都可以在启动时加载它：**ChatGPT / Codex、Cursor、GitHub Copilot、Kiro 和 VS Code**。

:::warning Codex
Codex 的 Agent Plugins 加载器会丢弃此插件的 `Authorization` 标头，因此该插件无法从 Codex 进行身份验证。请改用 [Coding Agents](/sdks/integrations/coding-agents) 集成 — 见下文 [Codex](#codex)。
:::

## 快速开始

托管服务未配置。启动您自己运营的 MemoraNexus 服务器，然后在插件的 `mcp.json` 和您的客户端中配置 MCP 端点。使用 `./app.sh start` 启动的本地服务器使用 `http://localhost:8888`；确切的端点和身份验证必须与您的部署相匹配。

仅当您的服务器需要承载令牌时才设置 `MEMORANEXUS_API_KEY`，并可选择性设置 `MEMORANEXUS_BANK_ID`。使用与您兼容的客户端的说明从此签出安装插件。在依赖自动内存捕获之前，请验证 retain 和 recall。


## 插件内容

该插件是一个轻量级的、仅负责传输的包装器 — 所有内存逻辑都保留在服务端的 MemoraNexus 中。它遵循 Agent Plugins `1.0.0` 布局：

```
agent-plugin/
├── plugin.json                       # manifest ($schema + name + metadata)
├── mcp.json                          # MemoraNexus MCP server (Streamable HTTP)
└── skills/
    └── memoranexus-memory/
        └── SKILL.md                  # teaches the agent when to recall / retain / reflect
```

- **`mcp.json`** 通过 Streamable HTTP 将客户端连接到 MemoraNexus 内置的 [MCP 服务器](/developer/mcp-server)。
- **`skills/memoranexus-memory/SKILL.md`** 被加载到代理的上下文中，使其知道 *何时* 去调用记忆，而不仅仅是知道这些工具存在。

## 记忆工具

通过 MCP 服务器，代理可以获得 MemoraNexus 完整的内存接口。其中最常用的三个是：

| 工具 | 使用时机 | 功能 |
|------|------|--------------|
| `recall` | 在回答之前，当过去的上下文可能有帮助时 | 对知识库进行语义、关键词、图谱和时间检索 |
| `retain` | 在学习到一个持久、可重用的事实后 | 存储该事实以供未来会话使用 |
| `reflect` | 当查找过于浅显且您需要综合推理时 | 对所有已记住的内容进行具有倾向性的推理 |

还暴露了其他工具（页面、心智模型、文档、标签）— 请参阅 [MCP 服务器参考](/developer/mcp-server)。

## 配置

该插件读取两个环境变量，并将其插入到 `mcp.json` 中：

| 设置 | 环境变量 | 默认值 | 描述 |
|---------|---------|---------|-------------|
| API 密钥 | `MEMORANEXUS_API_KEY` | — | 由服务器操作员提供的可选令牌，如果配置了，则作为 `Authorization: Bearer` 发送。 |
| 记忆库 | `MEMORANEXUS_BANK_ID` | 见下文 | 要从中读取和写入的库（作为 `X-Bank-Id` 发送）。为每个用户、项目或团队使用一个库以实现隔离。 |

:::note 不同客户端的环境变量语法有所不同
大多数客户端替换 `${VAR}`；一些（VS Code、Cursor）使用 `${env:VAR}`。如果您的客户端不进行插值，请将字面量的密钥和库 ID 粘贴到 `mcp.json` 中。这在 Codex 中不起作用，因为它无论其值如何都会移除 `Authorization` 标头。
:::

**当 `MEMORANEXUS_BANK_ID` 未设置时的库选择。** 替换变量的客户端发送空的 `X-Bank-Id`，服务器使用 `default` 库。不替换的客户端发送字面文本 `${MEMORANEXUS_BANK_ID}`，MemoraNexus 将其视为库名：读取失败并显示库未找到，第一个 `retain` 会创建一个名为该值的库。设置该变量或将库 ID 字面粘贴进去以避免这种情况。

**自托管：** 将 `mcp.json` (`http://localhost:8888`) 中的主机替换为您部署的 URL。打开 MCP 端点的本地服务器不需要 API 密钥。

## Codex

Codex 的 Agent Plugins 加载器将 `Authorization` 视为只有客户端可以设置的标头，因此它会移除此插件的 `mcp.json` 中的标头。它还逐字复制其他标头，而不扩展 `${VAR}` 占位符。因此，可移植插件无法对需要来自 Codex 的承载令牌的服务器进行身份验证，并且粘贴字面密钥也无济于事，因为无论其值如何，该标头都会被移除。

对于 Codex，请使用 [Coding Agents](/sdks/integrations/coding-agents) 集成。它写入 Codex 的原生 MCP 配置，并添加自动的 recall/retain 钩子：

```bash
npx @memoranexus/coding-agents install codex
```

## 显式工具 vs. 自动捕获

Agent Plugins `1.0.0` 标准化了 **Skills + MCP**，而不是会话生命周期钩子。因此，该插件提供在所有支持的客户端上一致工作的 **显式、工具驱动** 的记忆。

对于完全自动化的体验 — 在每个提示之前注入 recall 并在会话结束时保留转录本 — 请使用基于钩子的 [Coding Agents](/sdks/integrations/coding-agents) 集成，它涵盖 Claude Code、Codex 和许多其他编码代理。它共享相同的 MemoraNexus 库，因此通过钩子集成捕获的记忆可以通过 Agent Plugin 召回，反之亦然。

## 故障排除

**未召回任何记忆：** `recall` 仅在保留了一些内容后才返回结果。请先 Retain 一个事实，或通过 [API](/developer/api/quickstart) 播种库。

**401 Unauthorized：** 检查是否设置了 `MEMORANEXUS_API_KEY`，并且您的客户端将其插入到 `Authorization` 标头中（参见上面的环境变量语法说明）。在 Codex 中这是预期的：标头被移除，因此请改用 [Codex](#codex) 路径。

**出现名为 `${MEMORANEXUS_BANK_ID}` 的库：** 您的客户端发送了占位符而未对其进行替换。设置变量或将库 ID 粘贴到 `mcp.json` 中，然后删除多余的库。

**错误或缺失的记忆：** 确认 `MEMORANEXUS_BANK_ID` 指向您期望的库。不同的工具写入不同的库不会共享记忆。

## 了解更多

- [Agent Plugins 标准](https://agent-plugins.org)
- [MemoraNexus MCP 服务器参考](/developer/mcp-server)
- 未配置托管云和注册。
