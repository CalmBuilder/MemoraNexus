---
sidebar_position: 38
title: "使用 MemoraNexus 的 Eve Agent 记忆 | 集成"
description: "通过 MemoraNexus 的记忆提供程序为 Vercel Eve 代理添加长期记忆。在每次交互前进行范围限定召回，交互后自动捕获——无需模型调用工具。"
---

> **包可用性：** 目前尚未发布带有 MemoraNexus 品牌标识的包。本页面上的包管理器安装命令仅为历史示例，在配置可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录启动服务器 `./app.sh start`。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布说明的内容均描述了一个未经核实的历史工作流程。请使用您自行运营的服务器和凭据。


# Eve

为 [Vercel Eve](https://eve.dev) 代理提供基于 [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) 的长期记忆。`@memoranexus/eve` 包是 Eve [记忆槽](https://eve.dev/docs/memory) 的一个提供程序：在每次交互前的用户实时消息中召回相关记忆并将其置于上下文中，每次交换后都会捕获记录，并且每个作用域（用户、租户、频道）都拥有其独立的 MemoraNexus 存储库——**且模型从未选择调用工具。**

[查看更新日志 →](/changelog/integrations/eve)

## 工作原理

Eve 为每次交互解析并锁定一个作用域，然后在固定时间点调用提供程序：

| 阶段            | MemoraNexus 的操作                                                                                |
| ---------------- | -------------------------------------------------------------------------------------------------- |
| `turn.started`   | 召回与用户消息相关的记忆，并将其归因于该槽位放入上下文             |
| `turn.completed` | 保留用户消息和助手的最终回复（根据 Eve 操作 ID 幂等执行）         |
| tools            | 暴露 `<slot>__reflect`，以便模型在需要时向长期记忆提问       |

每次读取和写入都按锁定的作用域键进行分区：每个作用域一个 MemoraNexus 存储库，首次使用时自动创建。两个租户永远无法看到彼此的记忆。

## 安装
```bash
eve add memory/memoranexus
```
这将安装 `@memoranexus/eve` 并写入下面显示的内存槽。若要自行连接：
```bash
npm install @memoranexus/eve
```
`eve`（>= 0.45.1）是你已在 Eve 项目中拥有的对等依赖项。

## 快速开始

一个文件，即 `eve add` 所写入的内容：
```ts
// agent/memory/memoranexus.ts
import { memoranexusMemory } from "@memoranexus/eve";
import { defineMemory } from "eve/memory";
import { byPrincipal } from "eve/memory/scope";

export default defineMemory({
  description: "Long-term memory about the current user.",
  provider: memoranexusMemory(),
  scope: byPrincipal,
});
```
提供者从环境变量中读取其连接信息：

| 环境变量             | 用途                                                                  |
| ------------------- | ------------------------------------------------------------------------ |
| `MEMORANEXUS_API_KEY` | 作为 `Authorization: Bearer <key>` 发送的 Bearer 令牌                       |
| `MEMORANEXUS_API_URL` | MemoraNexus REST 基础地址（配置您自己的服务器）                        |
| `MEMORANEXUS_BANK_ID` | _可选。_ 将每个作用域固定到一个共享银行（仅限单用户代理） |

### 已配置的服务器

将 `MEMORANEXUS_API_URL` 配置为您的服务器，并且仅在其运营商需要密钥时才设置 `MEMORANEXUS_API_KEY`。未配置任何托管云服务。

### 自托管
```ts
// A local server with no auth:
provider: memoranexusMemory({ apiUrl: "http://localhost:8000", apiKey: null }),
```
## 范围 → 银行

`scope` 是 Eve 的默认行为——`byPrincipal` 会为每个经过身份验证的调用者提供独立的内存空间；自定义解析器可以根据租户、频道或可信会话元数据中的任何其他内容来限定范围（参见 [Eve 的内存文档](https://eve.dev/docs/memory)）。MemoraNexus 将每个锁定的范围映射到一个银行：

- **默认：** 银行即为范围键（`memscope1_…`），这是 Eve 根据命名空间和范围派生的不透明摘要。隔离是自动实现的。
- **自定义：** 传递一个解析器以自行命名银行，例如 ``bankId: (scope) => `eve-${scope.value}` ``，以便在 MemoraNexus 仪表板中使用人类可读的银行名称。
- **共享：** 字符串 `bankId`（或 `MEMORANEXUS_BANK_ID`）会将所有范围固定到单个银行。仅对单用户代理执行此操作——这会禁用按范围的隔离。

## 选项
```ts
memoranexusMemory({
  apiUrl, // REST base; configure MEMORANEXUS_API_URL or pass the server URL
  apiKey, // bearer token; null = no auth (local dev)
  bankId, // string | (scope) => string — see "Scope → bank"
  budget, // "low" | "mid" | "high" — recall result budget (default "mid")
  maxTokens, // recall token budget (default 1024)
  recallQuery, // query when the turn has no user text (default: a broad profile query)
  context, // `context` tag written on retained items (default "eve")
  includeAssistantReply, // also retain the assistant's reply (default true)
  capture, // retain each turn (default true; false = recall-only)
  tools, // expose the `reflect` tool (default true)
  timeoutMs, // HTTP timeout (default 15000)
  onError, // (err, phase) => void — failures degrade silently (default console.warn)
});
```
## 注意事项

- 回忆（Recall）永远不会导致回合失败：如果发生 MemoraNexus 错误，会通过 `onError` 报告，且该回合将在无记忆的情况下运行。捕获操作异步执行，绝不会阻塞回复。
- 每个回合的回忆都是一条具有稳定 ID 的消息，因此它会**覆盖**上一回合的块，而不是堆积在会话历史中——即使在压缩后也是如此。
- 捕获以 Eve 的 `operationId` 为键；重放的捕获会替换较早的文档，而不是存储两次。

## 已知问题：eve 0.51.0 – 0.68.x 上的捕获

eve 0.51.0 停止将回合历史记录传递给 `turn.completed`（这是 [vercel/eve#2690](https://github.com/vercel/eve/pull/2690) 引入的回退），因此在这些版本上 **没有任何提供者的 `capture["turn.completed"]` 运行** —— 虽然会回忆记忆，但不会存储任何新内容。此问题已在 [vercel/eve#3223](https://github.com/vercel/eve/issues/3223) 中跟踪，并通过 [vercel/eve#3985](https://github.com/vercel/eve/pull/3985) 修复，该修复包含在 eve 0.69.0 中——请升级至该版本。回忆、`reflect` 工具以及压缩捕获不受影响。对于旧版 eve，您可以固定使用 `eve@0.50.0`，或者在 `agent/hooks/memoranexus.ts` 中与提供者一起保留已弃用的 `memoranexusRetainHook()` —— eve 的钩子事件仍然会触发，使两者共享相同的字符串 `bankId`，从而共用一个存储库。

## 验证

运行您的智能体。在一个会话中告诉它一个持久的偏好（“每当为你写代码时，使用带有完整类型提示且不包含注释的 Python”）。作为同一用户启动一个**全新**的会话并请求某些内容——智能体会应用记住的偏好，因为记忆是在模型运行之前被回忆起来的，没有进行工具调用。

## 从 0.2 迁移

0.2 版本通过两个手动编写的文件连接记忆（`agent/instructions/memoranexus.ts` 配合 `memoranexusMemory()`，以及 `agent/hooks/memoranexus.ts` 配合 `memoranexusRetainHook()`），这是在 Eve 拥有记忆提供程序契约之前实现的。用上述单个 `agent/memory/memoranexus.ts` 替换这两个文件。旧的入口点仍作为 `memoranexusAutoRecall()` 和 `memoranexusRetainHook()` 发布（已弃用，将在下一个版本中移除）；`memoranexusMemory()` 现在返回该提供程序。

变化如下：回忆使用实时的用户消息而不是固定的宽泛查询；记忆按作用域隔离，而不是所有人共用一个存储库；回忆到的上下文作为带有槽属性的消息到达，而不是系统指令。

注册表项也随之移动：`eve add extension/memoranexus` 现在是 `eve add memory/memoranexus` ([vercel/eve#4963](https://github.com/vercel/eve/pull/4963))。旧路径仍然可以解析，但如果之前是使用旧路径安装的，请先删除 `agent/instructions/memoranexus.ts` 和 `agent/hooks/memoranexus.ts` —— 残留的 0.2 格式说明文件会导致 `eve build` 出现 `Unknown key "recall"` 错误。

## 链接

- [MemoraNexus 仓库](https://github.com/CalmBuilder/MemoraNexus)
- [Eve 记忆](https://eve.dev/docs/memory) · [构建记忆提供程序](https://github.com/vercel/eve/blob/main/docs/memory/custom-provider.md)
