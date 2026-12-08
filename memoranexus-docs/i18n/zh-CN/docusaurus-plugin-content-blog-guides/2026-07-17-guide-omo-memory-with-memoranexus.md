---
title: "指南：使用 MemoraNexus 为 OMO (oh-my-openagent) 添加记忆功能"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, omo, agents, memory]
description: "使用 MemoraNexus 为 OMO (oh-my-openagent) 添加记忆功能，该功能通过五个生命周期钩子，在每个提示之前 recall 上下文，并在每个回合之后 retain 对话记录。"
image: /img/guides/guide-omo-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **API 令牌示例：** `YOUR_API_TOKEN` 是服务器操作员仅在需要身份验证时提供的令牌的占位符；默认本地服务器没有账户身份验证。


> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布说明的内容均描述了一个未经核实的历史工作流程。请使用您自己运营的服务器和凭据。


![指南：使用 MemoraNexus 为 OMO (oh-my-openagent) 添加记忆功能](/img/guides/guide-omo-memory-with-memoranexus.svg)

如果您希望**使用 MemoraNexus 的 OMO (oh-my-openagent) 记忆功能**，最简洁的设置是使用五钩插件。它安装到 OMO 的钩子系统中，在每个提示之前召回相关记忆，并在每个回合之后保留对话转录本。这使得 OMO 能够跨会话拥有长期记忆，而不是每次新会话都从零开始。

这非常适合 OMO，因为 OMO 暴露了生命周期钩子事件 — `SessionStart`、`UserPromptSubmit`、`Stop`、`SubagentStop` 和 `SessionEnd`。该插件使用了所有五个钩子：它在每个用户提示时查询 MemoraNexus 并将结果作为 `additionalContext` 注入，然后在停止时读取会话转录本并将其 POST 到 MemoraNexus。由于 OMO 委托给子代理，`SubagentStop` 钩子还会捕获这些委托的子代理所学到的内容。

本指南将逐步介绍如何安装钩子、将 OMO 指向您的 MemoraNexus 后端、理解按项目隔离的银行（bank），以及一个快速验证流程，以便您可以确认记忆功能确实在使用中。在工作时，请保持 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 在附近。

<!-- truncate -->

> **快速答案**
>
> 1. 从 `memoranexus-integrations/omo/` 复制 `hooks/hooks.json`、`scripts/` 目录和 `settings.json` 到 `~/.omo/`，并将 `rules/memoranexus-memory.md` 复制到项目的 `.omo/rules/` 中。
> 2. 设置 `MEMORANEXUS_API_TOKEN`（云端）或 `MEMORANEXUS_API_URL`（自托管）。
> 3. 将 `MEMORANEXUS_API_URL`、`MEMORANEXUS_API_TOKEN` 和 `MEMORANEXUS_BANK_ID` 添加到 `mcp_env_allowlist` 中的 `~/.config/opencode/oh-my-openagent.jsonc`。
> 4. 银行默认为 `omo`；启用 `dynamicBankId` 以实现按项目隔离。
> 5. 验证后续会话是否记住了早期会话存储的内容。

## 前提条件

在开始之前，请确保您具备以下条件：

- 已安装并正常运行的 OMO ([oh-my-openagent](https://github.com/code-yeongyu/oh-my-openagent))
- 您可操作的可达 MemoraNexus 服务器
- Python 3 可用（钩子是纯 Python 标准库，不需要 `pip install`）

## 步骤 1：安装钩子

从 `memoranexus-integrations/omo/` 目录全局安装钩子、脚本和设置：

```bash
# Hooks (global)
mkdir -p ~/.omo/hooks
cp hooks/hooks.json ~/.omo/hooks/memoranexus-hooks.json

# Scripts + settings (global)
mkdir -p ~/.omo/plugins/memoranexus/scripts
cp -r scripts/ ~/.omo/plugins/memoranexus/scripts/
cp settings.json ~/.omo/plugins/memoranexus/settings.json
```

然后从项目根目录按项目安装记忆规则：

```bash
# Rules (per-project — run from your project root)
mkdir -p .omo/rules
cp rules/memoranexus-memory.md .omo/rules/memoranexus-memory.md
```

该插件零依赖 — 它是纯 Python 标准库，因此无需安装包。

## 步骤 2：将插件指向 MemoraNexus

对于 MemoraNexus Cloud，设置您的 API 密钥：

```bash
export MEMORANEXUS_API_TOKEN=YOUR_API_TOKEN
```

对于自托管的 MemoraNexus 服务器，覆盖 API URL：

```bash
export MEMORANEXUS_API_URL=http://localhost:8888
```

本地实例不需要 API 令牌。您也可以将这些设置在 `~/.memoranexus/omo.json` 中持久化：

```json
{
  "memoranexusApiUrl": "http://localhost:8888",
  "memoranexusApiToken": null
}
```

## 步骤 3：在 OMO 配置中允许环境变量

OMO 会限制哪些环境变量可以到达其钩子。将 MemoraNexus 变量添加到 `~/.config/opencode/oh-my-openagent.jsonc` 中的白名单：

```jsonc
{
  "mcp_env_allowlist": [
    "MEMORANEXUS_API_URL",
    "MEMORANEXUS_API_TOKEN",
    "MEMORANEXUS_BANK_ID"
  ]
}
```

启动一个新的 OMO 会话 — 记忆功能已激活。

## 插件如何使用记忆

该插件连接到五个 OMO 钩子事件：

| 钩子 | 事件 | 目的 |
|------|-------|---------|
| `session_start.py` | `SessionStart` | 预热 — 验证 MemoraNexus 是否可达 |
| `recall.py` | `UserPromptSubmit` | 自动 recall — 查询记忆，作为 `additionalContext` 注入 |
| `retain.py` | `Stop` | 自动 retain — 提取转录本，异步 POST 到 MemoraNexus |
| `retain.py` | `SubagentStop` | 子代理 retain — 捕获委托的子代理的学习内容 |
| `session_end.py` | `SessionEnd` | 强制短会话的最终 retain |

在 `UserPromptSubmit` 上，钩子读取提示，查询 MemoraNexus 以获取最相关的记忆，并输出一个 `hookSpecificOutput.additionalContext` 块，OMO 会在将其发送给模型之前将其前置到对话中。注入的块对转录本是不可见的，但对 OMO 是可见的。

在 `Stop` 和 `SubagentStop` 上，钩子读取会话转录本，剥离先前注入的记忆标签（以防止反馈循环），并异步将对话 POST 到 MemoraNexus。它使用会话 ID 作为文档 ID，因此重新运行相同的会话会更新存储的内容而不是重复它。

所有钩子都能优雅降级：如果 MemoraNexus 不可达，OMO 将继续正常工作而没有记忆功能。

如需了解更低级别的行为，请阅读 [MemoraNexus 的 recall API](/developer/api/recall) 和 [MemoraNexus 的 retain API](/developer/api/retain)。

## 按项目记忆银行

默认情况下，所有会话共享 `omo` 银行。要为每个项目提供独立的内存，请在 `~/.memoranexus/omo.json` 中启用动态银行 ID：

```json
{
  "dynamicBankId": true,
  "dynamicBankGranularity": ["agent", "project"]
}
```

使用此配置，在 `~/projects/api` 和 `~/projects/frontend` 中运行 OMO 将分别存储和召回记忆。银行 ID 派生自工作目录路径（例如 `omo::api`、`omo::frontend`）。

您还可以使用 `recallAdditionalBanks` 查询主银行之外的其他银行，例如共享的团队知识库。

## 验证记忆功能是否正常工作

一个好的测试序列是：

1. 启动一个 OMO 会话
2. 告诉 OMO 一个值得记住的决定或惯例
3. 让会话结束，以便保留转录本
4. 在相同的上下文中启动一个新的 OMO 会话
5. 询问之前的决定

如果召回的上下文显示了之前的决定，则设置正在正常工作。

由于 `retainEveryNTurns` 默认为 `10`，retain 每 10 个回合才触发一次。在测试期间，将 `"retainEveryNTurns": 1` 添加到 `~/.memoranexus/omo.json` 中，以便 retain 在每个回合都触发。添加 `"debug": true` 以查看 MemoraNexus 在每个回合在做什么 — 所有日志行都以 `[MemoraNexus]` 为前缀。

## 常见错误

### 忘记环境变量白名单

如果 `MEMORANEXUS_API_URL`、`MEMORANEXUS_API_TOKEN` 和 `MEMORANEXUS_BANK_ID` 不在 `mcp_env_allowlist` 中，OMO 永远不会将它们传递给钩子，记忆功能将静默失效。

### 云端模式但未设置令牌

如果 `memoranexusApiUrl` 指向 MemoraNexus Cloud 但未设置 `memoranexusApiToken`，钩子将静默跳过。设置 `MEMORANEXUS_API_TOKEN` 或将其添加到 `~/.memoranexus/omo.json`。

### 在 retain 触发之前进行测试

`retainEveryNTurns` 默认为 `10`，因此短会话可能不会存储任何内容。在测试期间设置 `"retainEveryNTurns": 1`。

### 期望在第一个会话中出现记忆

Recall 只有在有内容被保留后才会返回结果。首先完成一个 OMO 会话，然后启动一个新会话以查看记忆。

## 常见问题

### 我需要 MemoraNexus Cloud 吗？

不需要。自托管的 MemoraNexus 服务器也可以工作 — 设置 `MEMORANEXUS_API_URL` 并为本地实例留空令牌。

### 这会改变我使用 OMO 的方式吗？

不会。钩子会在您正常的 OMO 工作流程周围自动运行。如果 MemoraNexus 不可达，OMO 将继续在没有记忆的情况下正常工作。

### 记忆是如何作用域的？

默认情况下，所有会话共享 `omo` 银行。启用 `dynamicBankId` 并使用 `dynamicBankGranularity: ["agent", "project"]` 实现按项目隔离，生成如 `omo::myproject` 这样的银行。

### 它会捕获子代理的工作吗？

是的。OMO 委托给子代理（Claude Code、Codex、OpenCode），并且 `SubagentStop` 钩子会捕获这些委托的子代理的学习内容。

## 下一步

- 启动并保护您自己的服务器
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 回顾 [MemoraNexus 的 recall API](/developer/api/recall)
- 回顾 [MemoraNexus 的 retain API](/developer/api/retain)
- 阅读 [OMO 集成文档](/sdks/integrations/omo)
