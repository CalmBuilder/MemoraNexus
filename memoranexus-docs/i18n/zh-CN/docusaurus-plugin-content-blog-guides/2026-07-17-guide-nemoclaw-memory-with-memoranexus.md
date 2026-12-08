---
title: "指南：使用 MemoraNexus 为 NemoClaw 添加记忆功能"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, nemoclaw, agents, memory]
description: "通过 memoranexus-nemoclaw setup 命令，使用 MemoraNexus 为 NemoClaw 添加记忆功能，使沙箱化的 OpenClaw 代理能够回忆过去的会话，并在无需更改代码的情况下保留新的对话。"
image: /img/guides/guide-nemoclaw-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **包可用性：** 目前尚未发布带有 MemoraNexus 品牌标识的包。本页面上的包管理器安装命令仅为历史示例，在配置了可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录启动服务器 `./app.sh start`。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云服务、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布的说明均描述了一个未经验证的历史工作流程。请使用您自行运营的服务器和凭据。


![指南：使用 MemoraNexus 为 NemoClaw 添加记忆功能](/img/guides/guide-nemoclaw-memory-with-memoranexus.svg)

如果您希望**使用 MemoraNexus 为 NemoClaw 添加记忆功能**，最简洁的设置方式是使用 `memoranexus-nemoclaw` 命令。NemoClaw 在具有严格网络出口策略的 OpenShell 沙箱中运行 OpenClaw，而此包通过一条命令自动化了完整的设置过程：它安装 `memoranexus-openclaw` 插件、配置外部 API 模式、将 MemoraNexus 出口规则合并到您的沙箱策略中，并重启网关。无需进行任何代码更改。

这非常适合 NemoClaw，因为沙箱强制执行严格的网络出口策略——每个出站端点都必须显式允许。`memoranexus-openclaw` 插件支持外部 API 模式，在该模式下它会跳过本地守护进程，直接向 MemoraNexus Cloud 发起 HTTPS 调用。这使得插件变成一个轻量级的 HTTP 客户端，因此所需的唯一沙箱更改就是为 MemoraNexus API 添加一条出口规则。

本指南将引导您运行设置命令，了解插件如何挂钩到 OpenClaw 网关的生命周期，选择一种银行（bank）策略，以及一个快速验证流程，以便您可以确认记忆功能确实在使用中。在工作时，请随时查阅 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart)。

<!-- truncate -->

> **快速回答**
>
> 1. 注册 MemoraNexus Cloud（托管服务未配置）并获取 API 密钥。
> 2. 运行 `npx @memoranexus/nemoclaw setup --sandbox <name> --api-token <key> --bank-prefix <prefix>`。
> 3. 该命令将安装 `memoranexus-openclaw` 插件，应用出口策略，并重启网关。
> 4. 记忆数据将存入名为 `<prefix>-openclaw` 的银行中。
> 5. 验证后续会话是否能回忆起先前会话中存储的内容。

## 前提条件

在开始之前，请确保您具备以下条件：

- 一个已安装并正常运行 `openshell` 和 `openclaw` 的 NemoClaw 沙箱
- 一个 MemoraNexus API 令牌，来自 MemoraNexus Cloud（托管服务未配置）或自托管服务器
- 能够更新沙箱网络策略（或者如果您手动管理策略，则使用 `--skip-policy`）

## 第 1 步：运行设置命令

这条命令式的设置将安装并配置所有内容：
```bash
npx @memoranexus/nemoclaw setup \
  --sandbox my-assistant \
  --api-token <your-api-key> \
  --bank-prefix my-sandbox
```
你将看到类似如下的输出：
```
[0] Preflight checks...
  ✓ openshell found
  ✓ openclaw found

[1] Installing @memoranexus/openclaw plugin...
  ✓ Plugin installed

[2] Configuring plugin in ~/.openclaw/openclaw.json...
  ✓ Plugin config written (bank: my-sandbox-openclaw)

[3] Applying MemoraNexus network policy to sandbox "my-assistant"...
  ✓ Policy version 2 submitted
  ✓ Policy version 2 loaded (active version: 2)

[4] Restarting OpenClaw gateway...
  ✓ Gateway restarted

✓ Setup complete!
```
如果希望在应用任何更改之前预览所有变更，请先使用 `--dry-run`。

## 步骤 2：了解设置步骤

设置命令执行以下五个步骤：

1. **预检（Preflight）** — 验证 `openshell` 和 `openclaw` 已安装
2. **安装插件** — 运行 `openclaw plugins install @memoranexus/openclaw`
3. **配置插件** — 将外部 API 模式配置写入 `~/.openclaw/openclaw.json`
4. **应用策略** — 读取当前沙箱策略，合并 MemoraNexus 出口块，并通过 `openshell policy set` 重新应用
5. **重启网关** — 运行 `openclaw gateway restart`

由于 `openshell policy set` 会替换整个策略文档，因此设置过程会先导出当前策略并合并 MemoraNexus 块，以确保现有规则不会丢失。

## 步骤 3：选择银行策略

插件配置控制内存银行（memory banks）的命名和隔离方式：

| 选项 | 类型 | 默认值 | 描述 |
|---|---|---|---|
| `memoranexusApiUrl` | string | — | MemoraNexus API 基础 URL |
| `memoranexusApiToken` | string | — | 用于身份验证的 API 令牌 |
| `llmProvider` | string | 自动检测 | 用于记忆提取的 LLM 提供商 |
| `dynamicBankId` | boolean | `false` | 按用户隔离记忆（`true`）或在会话间共享（`false`） |
| `bankIdPrefix` | string | `"nemoclaw"` | 内存银行名称的前缀 |

当 `dynamicBankId: false` 时，所有会话都写入一个名为 `{bankIdPrefix}-openclaw` 的单一银行。当 `dynamicBankId: true` 时，每个用户获得一个独立的银行——这适用于多租户部署。

设置 `llmProvider: "claude-code"` 会使用沙箱中已存在的 Claude Code 进程，因此无需为记忆提取提供额外的 API 密钥。

## 插件如何使用记忆

设置完成后，`memoranexus-openclaw` 插件会在 OpenClaw 网关生命周期的两个阶段进行挂钩：

- **召回（Recall, `before_agent_start`）：** 从过去的会话中召回相关记忆并将其注入上下文。
- **保留（Retain, `agent_end`）：** 当代理完成工作时，将对话保留到 MemoraNexus 内存银行。

沙箱不会干扰这两个步骤——它将 MemoraNexus 调用视为对允许端点的正常 HTTPS 出口。如需了解更低层级的行为，请参阅 [MemoraNexus 的召回 API](/developer/api/recall) 和 [MemoraNexus 的保留 API](/developer/api/retain)。

## 验证记忆是否正常工作

设置完成后，请检查网关日志：
```bash
tail -f /tmp/openclaw/openclaw-*.log | grep MemoraNexus
```
启动时，你应该看到：
```
[MemoraNexus] Plugin loaded successfully
[MemoraNexus] ✓ Using external API: http://localhost:8888
[MemoraNexus] External API health: {"status":"healthy","database":"connected"}
[MemoraNexus] Default bank: my-sandbox-openclaw
[MemoraNexus] ✓ Ready (external API mode)
```
对话之后：
```
[MemoraNexus] before_agent_start - bank: my-sandbox-openclaw, channel: undefined/webchat
[MemoraNexus Hook] agent_end triggered - bank: my-sandbox-openclaw
[MemoraNexus] Retained 6 messages to bank my-sandbox-openclaw for session agent:main:...
```
如果保留行出现在会话之后，且后续会话能召回该上下文，则说明配置正在正常工作。

## 常见错误

### 手动应用时期望策略合并

`openshell policy set` 会替换整个策略文档。setup 命令会自动处理此问题，但如果您自行应用策略，请先导出当前策略，以免丢失现有规则。

### macOS 上的符号链接插件安装

在 macOS 上，OpenClaw 网关作为 LaunchAgent 在受限的安全上下文中运行。`openclaw plugins install --link` 创建的符号链接是 LaunchAgent 无法跟随的。如果在网关日志中看到 `EPERM: operation not permitted, scandir`，请改为安装副本——这正是 setup 命令所做的操作。

### 过早测试 retain

事实提取和实体解析在 retain 之后在后台进行。如果您在关闭一个会话后立即打开新会话，最新的记忆可能尚未编入索引——通常需要几秒钟。

### 假设出站流量在二进制升级后仍然有效

网络策略中的 `binaries` 字段将出站规则限制为特定的可执行文件路径。如果 OpenClaw 更新且二进制文件路径发生变化，该规则将无声地停止工作。请在升级后检查您的二进制文件路径。

## 常见问题解答

### 我需要 MemoraNexus Cloud 吗？

不需要。您可以将插件指向自托管的 MemoraNexus 服务器，使用 `--api-url`（或在配置中使用 `memoranexusApiUrl`）。MemoraNexus Cloud 是沙箱的自然选择，因为它只需要单个 HTTPS 出站规则。

### 这需要对沙箱进行代码更改吗？

不需要。setup 命令安装插件、写入配置、应用出站策略并重启网关——无需进行代码更改。

### 内存是如何作用域的？

按银行划分。使用 `dynamicBankId: false` 时，所有会话共享单个 `{bankIdPrefix}-openclaw` 银行；使用 `dynamicBankId: true` 时，每个用户获得一个隔离的银行。

### 如果我手动管理沙箱策略怎么办？

传递 `--skip-policy` 以跳过网络策略更新，然后自行将 MemoraNexus 出站块添加到您的策略中。

## 下一步

- 启动并保护您操作的服务器
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的 recall API](/developer/api/recall)
- 查看 [MemoraNexus 的 retain API](/developer/api/retain)
- 阅读 [NemoClaw 集成文档](/sdks/integrations/nemoclaw)
