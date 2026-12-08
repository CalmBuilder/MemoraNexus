---
title: "指南：使用 MemoraNexus 为 OpenCode 添加记忆功能"
authors: [benfrank241]
date: 2026-04-16
tags: [how-to, opencode, coding-agents, memory]
description: "通过原生插件为 OpenCode 添加 MemoraNexus 记忆功能，实现自动召回、自动保留以及直接的保留、召回和反思工具。"
image: /img/blog/guide-opencode-memory-with-memoranexus-brand.svg
hide_table_of_contents: true
---

> **包可用性：** MemoraNexus 品牌的包目前尚未发布。本页面上的包管理器安装命令仅为历史示例，在配置受信任的发布版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录启动服务器 `./app.sh start`。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布的说明均描述了一个未经核实的历史工作流程。请使用您自行运营的服务器和凭据。


![指南：使用 MemoraNexus 为 OpenCode 添加记忆功能](/img/blog/guide-opencode-memory-with-memoranexus-brand.svg)

如果您希望 **OpenCode 具备 MemoraNexus 记忆功能**，最简洁的设置方式是将 MemoraNexus 插件添加到 OpenCode 中，将其指向您的 MemoraNexus 后端，并让它为您处理会话召回、自动保留以及直接记忆工具。这将使 OpenCode 能够在编码会话之间拥有长期记忆，而不是迫使每个新会话重新发现相同的上下文。

这非常适合编码工作流，因为 OpenCode 已经拥有一个 MemoraNexus 可以接入的插件模型。配置完成后，该插件可以在会话开始时召回上下文，在会话空闲时保留记忆，并在代理工作流中暴露保留、召回和反思作为显式工具。

本指南将介绍插件设置、关键配置选项、静态与动态银行 ID（bank IDs）之间的区别，以及一个快速验证流程，以便您确认记忆功能确实在使用中。在工作期间，请保持 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 在旁边备用。

<!-- truncate -->

> **快速回答**
>
> 1. 运行 `npx @memoranexus/coding-agents install opencode`。
> 2. 将插件指向您的 MemoraNexus 后端。
> 3. 启用自动召回和自动保留。
> 4. 选择一种银行 ID 策略：静态或动态。
> 5. 验证后续会话是否记住了早期会话存储的内容。

## 前提条件

在开始之前，请确保您具备以下条件：

- 已安装并正常运行的 OpenCode
- 可访问的 MemoraNexus 后端，本地或 MemoraNexus Cloud（托管服务未配置）
- 关于记忆是应按项目划分还是在不同上下文间共享的决定

## 步骤 1：添加插件

将 MemoraNexus 插件添加到您的 OpenCode 配置中。
```json
{
  "$schema": "https://opencode.ai/config.json",
  "plugin": ["@memoranexus/opencode-memoranexus"]
}
```
OpenCode 在启动时会自动从数组中安装插件，因此无需为插件本身执行单独的 `npm install` 步骤。

## 第 2 步：将插件指向 MemoraNexus

对于本地 MemoraNexus 服务器：
```bash
export MEMORANEXUS_API_URL="http://localhost:8888"
opencode
```
对于 MemoraNexus Cloud：
```bash
export MEMORANEXUS_API_URL="http://localhost:8888"
export MEMORANEXUS_API_TOKEN="your-api-key"
opencode
```
你也可以在 `opencode.json` 中以内联方式配置插件选项。
```json
{
  "$schema": "https://opencode.ai/config.json",
  "plugin": [
    ["@memoranexus/opencode-memoranexus", {
      "memoranexusApiUrl": "http://localhost:8888",
      "memoranexusApiToken": "your-api-key"
    }]
  ]
}
```
## 插件为你提供什么

该插件提供了三个直接可用的工具：

- `memoranexus_retain`
- `memoranexus_recall`
- `memoranexus_reflect`

它还支持以下功能：

- **自动召回**：在会话启动时触发
- **自动保留**：当会话进入空闲状态时触发
- **压缩保留**：确保内存数据在上下文窗口修剪后依然存活

这意味着集成工作在两个层面进行：代理可以显式调用记忆工具，而插件也可以在后台自动保留记忆。

如需了解更低层级的行为，请参阅 [MemoraNexus 的召回 API](/developer/api/recall) 和 [MemoraNexus 的保留 API](/developer/api/retain)。

## 静态与动态银行 ID

### 静态银行 ID

静态银行是最简单的路径。它适用于一个 OpenCode 配置始终使用同一个共享记忆库的场景。
```bash
export MEMORANEXUS_BANK_ID="my-project"
```
### 动态银行 ID

当一个 OpenCode 环境在不同项目或用户之间迁移时，使用动态银行 ID 更为合适。
```bash
export MEMORANEXUS_DYNAMIC_BANK_ID=true
```
该插件可以从 agent、project、channel 或 user 等字段中派生出 bank。当您希望实现项目隔离，而不必每次手动重写配置时，这将非常有用。

## 推荐的初始配置

一个实用的起始配置如下所示：
```json
{
  "plugin": [
    ["@memoranexus/opencode-memoranexus", {
      "memoranexusApiUrl": "http://localhost:8888",
      "bankId": "my-project",
      "autoRecall": true,
      "autoRetain": true,
      "recallBudget": "mid",
      "retainEveryNTurns": 3,
      "debug": false
    }]
  ]
}
```
这使您能够在不使配置过于激进的情况下获得自动内存行为。

## 验证内存是否正常工作

一个良好的测试序列如下：

1. 启动 OpenCode 会话
2. 存储事实或项目偏好
3. 关闭或闲置会话
4. 启动新会话
5. 询问已保存的事实

例如：

- 第一个会话存储该仓库偏好使用 pnpm 和严格的 TypeScript
- 第二个会话询问该仓库的约定是什么

如果回忆功能显示了存储的偏好，则说明设置正在正常工作。

您还可以通过要求 OpenCode 直接使用 retain、recall 或 reflect 来测试显式工具访问。

## 常见错误

### 为不相关的项目使用同一个静态银行

如果您希望共享内存，这样做没问题；但如果您期望项目隔离，则存在风险。

### 在不了解命名输入的情况下启用动态银行

如果派生的 ID 不可预测，回忆功能可能会表现出不一致。

### 忘记空闲时会自动保留（auto-retain）

如果测试过早，对话可能尚未被存储。

### 假设压缩意味着内存丢失

插件会在压缩之前明确保留数据，并将相关的记忆重新注入到上下文中。

## 常见问题解答

### 我需要 MemoraNexus Cloud 吗？

不需要。本地 MemoraNexus 服务器也可以工作。

### 仅靠插件足够吗？

它处理集成部分，但仍需要一个 MemoraNexus 后端。

### 我应该使用静态还是动态银行 ID？

对于单一清晰的项目银行，请使用静态 ID。当环境跨越多个项目或用户时，请使用动态 ID。

### 这与 Claude Code 或 Codex 的内存类似吗？

从广义上讲是相似的，但 OpenCode 使用其自己的插件和事件模型。对于相关工作流，请参阅 [使用 MemoraNexus 为 Codex 添加内存](/sdks/integrations/coding-agents) 和 [Claude Code 集成](/sdks/integrations/coding-agents)。

## 后续步骤

- 启动并保护您操作的服务器
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的 recall API](/developer/api/recall)
- 查看 [MemoraNexus 的 retain API](/developer/api/retain)
- 比较 [使用 MemoraNexus 为 Codex 添加内存](/sdks/integrations/coding-agents) 中的编码工作流
