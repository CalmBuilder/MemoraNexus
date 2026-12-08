---
title: "指南：使用 MemoraNexus 为 Codex CLI 添加持久化记忆"
authors: [benfrank241]
date: 2026-05-04T15:00:00Z
tags: [how-to, codex, coding-agents, memory]
description: "使用基于钩子的回忆、自动保留以及跨会话持久的项目范围银行 ID，通过 MemoraNexus 为 Codex CLI 添加持久化记忆。"
image: /img/guides/guide-codex-memory-with-memoranexus-brand.svg
hide_table_of_contents: true
---

> **部署通知：** 未配置由 MemoraNexus 管理的云服务、注册页面、公共包注册表或托管推理端点。以下任何关于云服务注册、定价、托管 API 密钥或目录发布说明的内容均描述了一个未经核实的历史工作流程。请使用您自行操作的服务器和凭据。


![指南：使用 MemoraNexus 为 Codex CLI 添加持久化记忆](/img/guides/guide-codex-memory-with-memoranexus-brand.svg)

如果您希望**通过 MemoraNexus 实现 Codex CLI 的持久化记忆**，最快的路径是安装 MemoraNexus 钩子捆绑包，将 Codex 指向 MemoraNexus Cloud 或本地守护进程，并让会话钩子自动处理回忆和保留。这样可以让 Codex 在编码会话之间保持连续性，而无需每次重新解释相同的仓库习惯和项目上下文。

这种模式特别适用于基于项目的开发。Codex 已经暴露了会话钩子，因此 MemoraNexus 可以在每个提示之前回忆相关上下文，并在每个响应之后保留完成的回合。

如果您在工作中需要参考底层文档，请随时查看[文档主页](/)、[快速入门指南](/developer/api/quickstart)、[MemoraNexus 的回忆 API](/developer/api/recall) 和 [MemoraNexus 的保留 API](/developer/api/retain)。

<!-- truncate -->

> **快速回答**
>
> 1. 安装 Codex CLI 集成或插件。
> 2. 将其指向 MemoraNexus Cloud 或本地 MemoraNexus API。
> 3. 使用稳定的银行 ID 将记忆连接到您的 Codex CLI 运行时。
> 4. 存储一个偏好设置或项目事实，然后开始新的运行。
> 5. 确认回忆功能会自动带回之前的上下文。

## 为什么此设置有效

Codex CLI 精确地暴露了记忆系统所需的生命周期节点。`SessionStart` 可以预热服务器，`UserPromptSubmit` 可以注入回忆的上下文，而 `Stop` 可以保留对话。这意味着您可以获得自动记忆功能，而无需在每个工作流中添加手动保留调用。

## 先决条件

- OpenAI Codex CLI 版本 0.116.0 或更高版本
- Python 3.9 或更高版本（用于钩子脚本）
- 可访问的 MemoraNexus 后端，以及关于记忆是否应共享还是项目范围的决策

## 步骤 1：安装集成

历史托管安装程序已退役，且没有配置的发行渠道。当前的集成源可在 `memoranexus-integrations/coding-agents/` 中找到；该分支的包发布和安装尚未验证。

## 步骤 2：将 Codex CLI 连接到 MemoraNexus

> **部署：** 未配置 MemoraNexus 托管服务或注册流程。请使用您自行操作的服务器。
```json
{
  "memoranexusApiUrl": "http://localhost:8888",
  "memoranexusApiToken": "your-api-key",
  "bankId": "my-codex-memory"
}
```
将其保存为 `~/.memoranexus/codex.json`。如果您更倾向于使用本地守护进程（`memoranexus-embed`）进行自托管，请将 `memoranexusApiUrl` 留空，并在启动 Codex 之前导出一个提供程序密钥：
```bash
export OPENAI_API_KEY=sk-your-key
codex
```
## 步骤 3：将内存接入你的运行时
```json
{
  "dynamicBankId": true,
  "dynamicBankGranularity": ["agent", "project"],
  "autoRecall": true,
  "autoRetain": true,
  "retainEveryNTurns": 10,
  "recallBudget": "mid"
}
```
该配置使每个项目的内存保持独立。如果您希望所有项目共享一个统一的存储库，请将 `dynamicBankId` 设置为 `false`，并保留单个 `bankId`。

## 第 4 步：选择合适的存储库策略

对于 Codex，按项目范围划分的存储库通常是正确的默认选择。它们可以防止不相关的仓库相互泄露，同时仍能为同一代码库提供连续性。仅当相同的约定应伴随您 everywhere（例如全局 shell 偏好或个人编码习惯）时，共享存储库才有意义。

## 第 5 步：验证内存是否正常工作

1. 在一个仓库中使用 Codex 并存储一个事实，例如首选的 lint 命令或发布流程。
2. 结束会话，并在同一仓库中启动一个新的 Codex 会话。
3. 要求 Codex 回忆您之前存储的仓库偏好。
4. 如果回忆失败，请确认已启用 hooks，并且两次运行都使用了相同的派生存储库 ID。

如果第二次运行能够回答第一次运行中的详细信息，则说明您的设置正在正常工作。如果无法回答，请开启调试日志，检查配置的存储库 ID，并确认 `retain` 调用确实已完成。

## 常见错误

- 在支持 hooks 的旧版本 Codex 上安装 hook 包
- 忘记在 `~/.codex/config.toml` 中开启 `codex_hooks = true`
- 当您期望按项目隔离内存时，却将 `dynamicBankId` 保持为关闭状态

## 常见问题

### 这适用于 MemoraNexus Cloud 吗？

是的。将 `memoranexusApiUrl` 设置为 `http://localhost:8888`，并在 `~/.memoranexus/codex.json` 中提供您的令牌。

### 我可以使用本地服务器吗？

可以。将 `memoranexusApiUrl` 留空，让 hooks 连接到本地的 MemoraNexus 守护进程。

### 如何调试缺失的记忆？

开启 `debug`，检查 stderr 输出，并确认 Codex 在执行 retain 和 recall 时使用相同的存储库 ID。

## 后续步骤

- 如果您想要托管式内存后端，请从 MemoraNexus Cloud（未配置的管理服务）开始
- 阅读 [MemoraNexus 完整文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的 recall API](/developer/api/recall)
- 查看 [MemoraNexus 的 retain API](/developer/api/retain)
- 比较 [Adding Memory to Codex with MemoraNexus](/sdks/integrations/coding-agents) 中的相关工作流程
