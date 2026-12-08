---
sidebar_position: 41
title: "Omnigent 持久化内存与 MemoraNexus | 集成"
description: "为 Omnigent 中运行的每个工具赋予持久化内存。一次 MemoraNexus 配置即可在 Claude Code、Codex、Cursor、Hermes、Pi 以及任何自定义代理上实现 memoranexus_recall、memoranexus_retain 和 memoranexus_reflect。"
---

> **部署说明：** 未配置任何由 MemoraNexus 管理的云服务、注册页面、公共包注册表或托管推理端点。以下任何关于云服务注册、定价、托管 API 密钥或目录发布说明的内容，均描述了一个未经验证的历史工作流程。请使用您自行操作的服务器和凭据。


> **API 令牌示例：** 仅在需要身份验证时，将 `YOUR_API_TOKEN` 替换为您的部署操作者提供的令牌。默认本地服务器无需账户身份验证。

# Omnigent

为 [Omnigent](https://github.com/omnigent-ai/omnigent) 中的每个工具提供持久化的长期记忆 —— 这是一个包装并协调多个 AI 代理（Claude Code、Codex、Cursor、OpenCode、Hermes、Pi 等）的元工具。

Omnigent 内置了三个内存工具 —— `memoranexus_recall`、`memoranexus_retain` 和 `memoranexus_reflect` —— Omnigent 使用 `memoranexus-sdk` 在本地拦截并执行这些工具。由于这些工具位于 Omnigent 运行器中而非各个工具内部，因此无论被包装的代理是否原生支持 MemoraNexus，它都能获得内存功能。

## 安装

```bash
pip install "omnigent[memory]"
export MEMORANEXUS_API_KEY=YOUR_API_TOKEN
```

将 `MEMORANEXUS_API_URL` 设置为您操作的服务器，如果启用了身份验证，请从其操作者处获取凭据。

## 设置

将这三个工具添加到代理 YAML 规范中的 `tools.builtins` 下：

```yaml
name: my-agent

tools:
  builtins:
    - name: memoranexus_recall
      api_key: ${MEMORANEXUS_API_KEY}
      bank_id: my-agent-memory      # optional; defaults to agent_id
      budget: mid                   # low / mid / high
      max_tokens: 4096

    - name: memoranexus_retain
      api_key: ${MEMORANEXUS_API_KEY}
      bank_id: my-agent-memory

    - name: memoranexus_reflect
      api_key: ${MEMORANEXUS_API_KEY}
      bank_id: my-agent-memory
```

重启您的代理 —— 这三个工具将出现在其工具列表中。

## 工作原理

Omnigent 在运行器级别拦截 `memoranexus_*` 调用，使其在到达被包装的工具之前执行，通过 `memoranexus-sdk` 在本地执行它们并返回结果。这意味着：

- **被包装的工具**（Claude Code、Codex、Cursor、Pi…）无需处理调用；由运行器完成。
- **原生工具**（以原生模式运行代理时）也会接收到转发的工具。
- **一套配置适用于所有工具。** 许多这些工具有自己的原生 MemoraNexus 集成，但通过 Omnigent，您只需配置一次内存，它便适用于您编排的所有工具，包括没有原生选项的自定义工具。

代理会**显式**调用这些工具；没有自动的生命周期钩子。请在代理的系统提示词中包含指令：

```
- At the start of each task, call memoranexus_recall with the user's request
  to load relevant decisions, preferences, and project context.
- When the user gives you a durable fact (a convention, a decision, a
  preference), call memoranexus_retain to store it.
- Call memoranexus_reflect to synthesize what you know about a topic across sessions.
```

## 银行作用域

Omnigent 按以下顺序解析内存银行：

1. YAML 配置中的显式 `bank_id` —— 最可预测，推荐。
2. 代理的 `agent_id` —— 每个代理一个银行，跨会话共享。
3. `conversation_id` —— 每个会话一个银行；会话结束时丢失。

要在两个代理之间共享内存，请将它们指向同一个 `bank_id`。

## 配置参考

| 字段 | 描述 | 默认值 |
|---|---|---|
| `api_key` | MemoraNexus API 密钥 | _(云环境必需)_ |
| `api_url` | MemoraNexus API 基础 URL | `http://localhost:8888` |
| `bank_id` | 内存银行名称 | `agent_id` 或 `conversation_id` |
| `budget` | Recall 令牌预算 (`low` / `mid` / `high`) | `mid` |
| `max_tokens` | recall 返回的最大令牌数 | `4096` |
| `tags` | 应用于保留内存的 CSV 标签 | _(无)_ |
| `recall_tags` | 用于过滤召回内存的 CSV 标签 | _(无)_ |
| `recall_tags_match` | 标签匹配模式 (`any` / `all` / `any_strict` / `all_strict`) | `any` |

## 自托管

使用 `api_url` 指向您自己的服务器；对于开放服务器，不需要令牌：

```yaml
- name: memoranexus_recall
  api_url: http://localhost:8888
  bank_id: local-memory
```

## 工作示例

Omnigent 提供了一个完整的示例 [`examples/remy/config.yaml`](https://github.com/omnigent-ai/omnigent/blob/main/examples/remy/config.yaml) —— 一个对话助手，已连接所有三个工具，并包含何时调用每个工具的说明：

```bash
MEMORANEXUS_API_KEY=YOUR_API_TOKEN omnigent run examples/remy
```

经过几次对话后，询问它在之前会话中学到的内容。

## 哪些工具受益

| 工具 | 原生 MemoraNexus 集成 | 通过 Omnigent |
|---|---|---|
| Claude Code | 是 (官方) | 是 |
| Cursor | 是 (官方) | 是 |
| Codex | 是 (官方) | 是 |
| OpenCode | 是 (官方) | 是 |
| Pi | 是 (社区, 通过 epimetheus) | 是 |
| 自定义工具 | 通常无 | 是 |

大多数这些工具已经拥有原生的 MemoraNexus 集成，当您单独运行该工具时非常理想。Omnigent 的价值在于一个中央内存设置，同时涵盖您编排的所有工具，并为没有原生选项的自定义工具提供支持。

## 进一步阅读

- [One memory for every AI tool](/developer/business-scenarios): 将多个工具指向同一个银行。
- [Inside retain()](/developer/retain): 当代理调用 `memoranexus_retain` 时会发生什么。
- [Omnigent on GitHub](https://github.com/omnigent-ai/omnigent): 元工具源代码和示例。
