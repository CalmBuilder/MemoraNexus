---
sidebar_position: 11
title: "Paperclip 持久内存与 MemoraNexus | 集成指南"
description: "通过 MemoraNexus 为所有 Paperclip 智能体添加长期记忆。作为插件安装一次——每个智能体在运行前自动获取 recall，并在运行后执行 retain。"
---

> **包可用性：** 目前尚未发布带有 MemoraNexus 品牌标识的包。本页面上的包管理器安装命令仅为历史示例，在配置了受信任的版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何由 MemoraNexus 管理的云、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布的说明均描述了一个未经核实的历史工作流程。请使用您自行运营的服务器和凭据。


# Paperclip

为 [Paperclip AI](https://github.com/paperclipai/paperclip) 智能体提供持久化内存，基于 [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus)。

只需安装一次 `@memoranexus/paperclip` 插件。您 Paperclip 实例中的每个智能体都会自动获得跨运行、跨公司和重启后依然存在的长期记忆——无需更改代码。

[查看更新日志 →](/changelog/integrations/paperclip)

## 安装

```bash
pnpm paperclipai plugin install @memoranexus/paperclip
```

然后在 **设置 → 插件 → MemoraNexus 内存** 中进行配置。

## 前置条件

需要 Paperclip **2026.720.0 或更高版本**。正在从旧版插件升级？打开插件设置并重新选择 API 密钥秘密：旧版本保存的是密钥的名称，而 Paperclip 现在仅接受通过密钥选择器选择的引用。

:::info 托管服务
未配置托管服务。请使用您自己部署的端点。
:::

**自托管替代方案** — 本地运行 MemoraNexus：

```bash
pip install memoranexus-all
export MEMORANEXUS_API_LLM_API_KEY=your-openai-key
memoranexus-api
```

## 工作原理

```
agent.run.started
  └─ fetch issue via ctx.issues.get
       └─ recall(issueTitle + description) → cached in plugin state for this run

agent running…
  ├─ memoranexus_recall(query) → cached context if query matches run start, otherwise live recall
  └─ memoranexus_retain(content) → stores immediately

issue.comment.created
  └─ retain(full comment body via ctx.issues.listComments)
       └─ bank attribution: agent comment author when present; otherwise issue assignee

agent.run.finished
  └─ no-op (subscription kept for future use when payload carries output)
```

捆绑的插件清单声明了新 SDK 调用所需的 `issues.read` 和 `issue.comments.read` 功能，因此 Paperclip 可能在首次安装或升级时提示请求这些权限。

内存以 `companyId` + `agentId` 为键——绝不为运行 ID——因此它会累积到每次运行中。

## 配置

| 字段 | 默认值 | 描述 |
|-------|---------|-------------|
| `memoranexusApiUrl` | `http://localhost:8888` | MemoraNexus 服务器 URL；显示的默认值为本地示例 |
| `memoranexusApiKeyRef` | — | 可选的 Paperclip 密钥，用于存储您的部署所需的 Bearer Token，通过密钥选择器选择 |
| `dynamicBankId` | `true` | 当 `true` 时，银行 ID 源自 `bankGranularity`。设置 `false` 并提供 `bankId` 以便在所有智能体间共享一个静态内存库 |
| `bankId` | — | 当 `dynamicBankId` 为 `false` 时使用的静态银行 ID。共享此值的所有智能体读写同一个内存库 |
| `bankGranularity` | `["company", "agent"]` | 当 `dynamicBankId` 为 `true` 时的内存隔离策略：按公司+智能体、按公司或按智能体。添加 `"user"` 可实现按用户隔离（有助于符合 GDPR 合规要求） |
| `recallBudget` | `mid` | `low` = 最快，`mid` = 平衡，`high` = 最彻底 |
| `requestTimeoutMs` | `15000` | 每次向 MemoraNexus 发送请求的超时时间。对于自托管实例，如果 recall 处理长问题描述较慢，请增加此值 |
| `autoRetain` | `true` | 在每个运行结束后自动 retain 运行输出 |

## 银行 ID 格式

```
paperclip::{companyId}::{agentId}                  ← default (company + agent granularity)
paperclip::{companyId}                             ← company granularity (shared across agents)
paperclip::{agentId}                               ← agent granularity (agent memory across companies)
paperclip::{companyId}::{agentId}::user::{userId}  ← user granularity (per-user isolation, GDPR-friendly)
{bankId}                                           ← static shared bank (dynamicBankId = false)
```

## 智能体工具

智能体可以在运行期间直接调用以下工具：

**`memoranexus_recall(query)`** — 搜索内存以查找相关上下文。在运行开始时自动调用；智能体也可以在运行中途调用它进行针对性查询。仅在智能体提出相同查询时才重用运行开始时的结果；任何其他查询都会触发实时的 recall。

**`memoranexus_retain(content)`** — 立即存储事实或决策，无需等待运行结束。

## 适配器兼容性

通过事件系统与所有 Paperclip 适配器类型兼容：

| 适配器 | 支持情况 |
|---------|-----------|
| Claude | ✓ |
| Codex | ✓ |
| Cursor | ✓ |
| HTTP | ✓ |
| Process | ✓ |
