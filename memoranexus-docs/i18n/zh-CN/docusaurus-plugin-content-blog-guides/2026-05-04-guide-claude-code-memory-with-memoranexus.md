---
title: "指南：使用 MemoraNexus 为 Claude Code 添加持久化记忆"
authors: [benfrank241]
date: 2026-05-04T15:00:00Z
tags: [how-to, claude-code, coding-agents, memory]
description: "通过 memory 插件、自动 recall 钩子以及跨会话的项目感知 bank ID，使用 MemoraNexus 为 Claude Code 添加持久化记忆。"
image: /img/guides/guide-claude-code-memory-with-memoranexus-brand.svg
hide_table_of_contents: true
---

> **包可用性说明：** MemoraNexus 品牌的包目前尚未发布。本页面上的包管理器安装命令仅为历史示例，在配置好可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录启动服务器时使用 `./app.sh start`。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布说明的内容均描述了一个未经核实的历史工作流程。请使用您自己运营的服务器和凭据。


![指南：使用 MemoraNexus 为 Claude Code 添加持久化记忆](/img/guides/guide-claude-code-memory-with-memoranexus-brand.svg)

如果您希望**使用 MemoraNexus 实现 Claude Code 的持久化记忆**，最简洁的设置方式是安装 MemoraNexus memory 插件，将其连接到 MemoraNexus Cloud 或本地守护进程，并让内置钩子自动处理 recall 和 retain。这将为 Claude Code 提供跨会话的连续性，而不是迫使每次新运行都重新发现您的项目约定、偏好或之前的决策。

该插件非常适合编码工作，因为它将记忆直接连接到 Claude Code 的会话生命周期中。Recall 在提示之前运行，retain 在响应之后运行，动态 bank ID 让您决定记忆是跨项目共享还是按仓库隔离。

如果您希望在工作的同时查阅底层参考文档，请保持 [Claude Code 集成文档](/sdks/integrations/coding-agents)、[文档主页](/)、[快速入门指南](/developer/api/quickstart)、[MemoraNexus 的 recall API](/developer/api/recall) 和 [MemoraNexus 的 retain API](/developer/api/retain) 在旁边。

<!-- truncate -->

> **快速回答**
>
> 1. 安装 Claude Code 集成或插件。
> 2. 将其指向 MemoraNexus Cloud 或本地 MemoraNexus API。
> 3. 使用稳定的 bank ID 将记忆接入您的 Claude Code 运行时。
> 4. 存储一个偏好或项目事实，然后开始一个新的运行。
> 5. 确认 recall 是否自动带回了之前的上下文。

## 为什么这种设置有效

Claude Code 插件使用了运行时中已经存在的钩子事件。`UserPromptSubmit` 注入召回的记忆作为额外上下文，`Stop` 保留新的对话内容，而 `SessionStart` 可以提前预热 MemoraNexus 端，以便在您需要时 recall 已准备就绪。您不需要手动教导模型去记忆，因为集成会自动为您处理记忆循环。

## 前提条件

- 已安装 Claude Code 且插件市场可用
- 可访问的 MemoraNexus 后端，可以是 MemoraNexus Cloud（托管服务未配置）或本地守护进程
- 关于记忆范围的一个决定：在所有工作中共享，还是按项目隔离

## 步骤 1：安装集成

```bash
npx @memoranexus/coding-agents install claude-code
```

## 步骤 2：将 Claude Code 连接到 MemoraNexus

```json
{
  "memoranexusApiUrl": "http://localhost:8888",
  "memoranexusApiToken": "your-api-key"
}
```

将其保存为 `~/.memoranexus/claude-code.json`。如果您更喜欢使用本地守护进程，请留空 `memoranexusApiUrl` 并在启动 Claude Code 之前导出 LLM 提供商密钥。例如：

```bash
export OPENAI_API_KEY="sk-your-key"
claude
```

## 步骤 3：将记忆接入您的运行时

```json
{
  "dynamicBankId": true,
  "dynamicBankGranularity": ["agent", "project"],
  "agentName": "claude-code",
  "autoRecall": true,
  "autoRetain": true,
  "recallBudget": "mid"
}
```

使用该配置后，插件会为每个项目派生一个 bank，同时仍使用相同的 Claude Code 代理身份。如果您希望所有工作共用一个共享 bank，请将 `dynamicBankId` 设置为 `false` 并提供一个固定的 `bankId`。

## 步骤 4：选择合适的 bank 策略

当您希望为所有 Claude Code 工作拥有一个长期运行的记忆时，请使用静态 bank，例如一个应该在所有地方记住偏好的个人编码助手。当每个仓库应保持隔离时，请使用动态 bank ID。基于项目的默认模式通常是更安全的选择，因为它可以防止不相关的代码库互相污染。

## 步骤 5：验证记忆是否正常工作

1. 启动一个 Claude Code 会话，告诉它一个应该被记住的事实，例如您首选的测试命令或分支命名规则。
2. 结束会话，然后在同一项目中启动一个新会话。
3. 询问 Claude Code 它对项目设置或您首选的工作流程记得什么。
4. 如果需要，启用调试日志记录，并确认两次运行使用了相同的 bank ID。

如果第二次运行能够回答第一次运行中的细节，则您的设置正在正常工作。如果不能，请打开调试日志记录，检查配置的 bank ID，并确认 retain 调用确实已完成。

## 常见错误

- 安装了插件但从未创建 `~/.memoranexus/claude-code.json`，导致插件无处连接
- 在不相关的仓库之间使用同一个静态 bank，这使得记忆感觉嘈杂而非有用
- 在未配置 LLM 提供商的情况下运行本地守护进程模式，这会阻止 retain 完成

## 常见问题

### 用户会在转录中看到召回的记忆块吗？

不会。插件将召回的记忆作为 Claude Code 的额外上下文注入，而不是作为可见的聊天文本。

### 我应该使用 MemoraNexus Cloud 还是本地守护进程？

云端是快速上手的最快方式。当您想要本地优先的设置或对后端有更紧密的控制时，本地守护进程很有用。

### 我可以按仓库分离记忆吗？

可以。开启 `dynamicBankId` 并在 `dynamicBankGranularity` 中包含 `project`，这样每个仓库都会获得自己的 bank。

## 后续步骤

- 如果您想要托管记忆后端，请从 MemoraNexus Cloud（托管服务未配置）开始
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的 recall API](/developer/api/recall)
- 查看 [MemoraNexus 的 retain API](/developer/api/retain)
- 比较 [Adding Memory to Codex with MemoraNexus](/sdks/integrations/coding-agents) 中的相关工作流程
