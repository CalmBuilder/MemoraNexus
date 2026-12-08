---
title: "指南：使用 MemoraNexus 为 Continue 添加记忆功能"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, continue, coding-agents, memory]
description: "通过 memoranexus-continue 适配器将 MemoraNexus 的记忆功能添加到 Continue，以便在聊天中使用 @memoranexus 召回项目记忆，并可选择在代理模式下自动召回和保留记忆。"
image: /img/guides/guide-continue-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **API 令牌示例：** `YOUR_API_TOKEN` 是占位符，仅当需要身份验证时由服务器操作员提供；默认本地服务器无需账户身份验证。


> **包可用性：** 目前尚未发布带有 MemoraNexus 品牌标识的包。本页面上的包管理器安装命令仅为历史示例，在配置可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布说明的内容均描述了一个未经核实的历史工作流程。请使用您自行操作的服务器和凭据。


![指南：使用 MemoraNexus 为 Continue 添加记忆功能](/img/guides/guide-continue-memory-with-memoranexus.svg)

如果您希望 **在 Continue 中使用 MemoraNexus 的记忆功能**，最简洁的设置方式是使用 `memoranexus-continue` 适配器。它运行一个小型本地服务器，该服务器基于 MemoraNexus 的召回功能实现了 Continue 的 HTTP 上下文提供者契约。在 Continue 聊天中输入 `@memoranexus`，相关的记忆将在查询时被拉取并注入到模型的上下文中。

这非常适合 Continue，因为 Continue 没有在执行消息发送前运行的钩子，但它确实支持两个原生扩展点，该包正是利用了这些扩展点。HTTP 上下文提供者通过 `@memoranexus` 提供精确的按需召回。可选的 MCP 服务器加上规则文件可以在代理模式下实现自动召回和保留，前提是代理遵循该规则。

本指南将引导您完成适配器的安装、将其指向您的 MemoraNexus 后端、在 Continue 的配置中注册它，以及一个简单的验证流程，以便您可以确认记忆功能确实在使用中。在工作期间，请保持 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 在旁边。

<!-- truncate -->

> **快速答案**
>
> 1. `pip install memoranexus-continue`。
> 2. 设置 `MEMORANEXUS_API_KEY`（云端）或 `MEMORANEXUS_API_URL`（自托管），以及 `MEMORANEXUS_CONTINUE_BANK_ID`。
> 3. 运行 `memoranexus-continue` — 它将在 `127.0.0.1:8123` 提供服务。
> 4. 在 Continue 的 `config.yaml` 中将其注册为 `http` 上下文提供者。
> 5. 在聊天中输入 `@memoranexus` 并验证召回的记忆是否出现在上下文中。

## 前提条件

在开始之前，请确保您具备以下条件：

- 已安装 Continue（VS Code 或 JetBrains 扩展）
- Python 3.10+ 用于适配器
- 一个可访问且由您操作的 MemoraNexus 服务器

## 第 1 步：安装适配器

使用 pip 安装适配器。
```bash
pip install memoranexus-continue
```
`memoranexus-continue` 是一个轻量级的本地服务器。它接收 Continue 的上下文提供者请求，从 MemoraNexus 中检索信息，并返回符合 Continue 预期格式的上下文项。

## 步骤 2：将适配器指向 MemoraNexus

设置环境变量，然后运行适配器。

对于 MemoraNexus Cloud：
```bash
export MEMORANEXUS_API_KEY=YOUR_API_TOKEN
export MEMORANEXUS_CONTINUE_BANK_ID=my-project

memoranexus-continue            # serves on 127.0.0.1:8123
```
对于自托管的 MemoraNexus 服务器，使用 `MEMORANEXUS_API_URL` 指向它并省略密钥：
```bash
export MEMORANEXUS_API_URL=http://localhost:8888
export MEMORANEXUS_CONTINUE_BANK_ID=my-project

memoranexus-continue            # serves on 127.0.0.1:8123
```
银行由 `MEMORANEXUS_CONTINUE_BANK_ID` 设置。每个项目使用一个银行，以防止一个代码库的上下文泄漏到另一个代码库中。

## 步骤 3：在 Continue 中注册它

将适配器作为 `http` 上下文提供程序添加到 Continue 的 `config.yaml`（`~/.continue/config.yaml` 或工作区 `.continue` 块）中：
```yaml
context:
  - provider: http
    params:
      url: "http://127.0.0.1:8123/"
      title: memoranexus
      displayTitle: MemoraNexus
      description: Recall long-term memory from MemoraNexus
```
现在在 Continue 聊天中，输入 `@memoranexus` — 可选地后跟您想要回忆的内容 — 匹配的内存将被添加到模型的上下文中。

## 适配器如何使用内存

Continue 没有预提示钩子（pre-prompt hook），因此适配器在 Continue 暴露的扩展点处工作：

- **回忆（HTTP 上下文提供者）：** 输入 `@memoranexus <query>`（或裸的 `@memoranexus`），适配器接收 Continue 的请求（`{query, fullInput, options, workspacePath}`），从 MemoraNexus 中回忆，并返回形状为 `{name, description, content}` 的上下文项。回忆发生在查询时，按需进行。
- **回忆并保留（可选，MCP + 规则）：** 将 Continue 的智能体模式指向 MemoraNexus MCP 服务器以使用 `retain`/`recall`/`reflect` 工具，并添加一个规则文件，指示智能体在每个任务开始时回忆并保留持久事实。

对于更低级别的行为，请阅读 [MemoraNexus 的回忆 API](/developer/api/recall) 和 [MemoraNexus 的保留 API](/developer/api/retain)。

## 智能体模式下的自动回忆

`@memoranexus` 提供程序是精确的、按需的回忆。为了实现免提式的回忆和保留，请将 MemoraNexus MCP 服务器接入 Continue 的智能体模式，并添加一条“先回忆”的规则。示例资产位于 [`examples/.continue/`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/continue/examples/.continue) 目录中：

- 一个注册 MemoraNexus 工具的 MCP 服务器块
- 一个告诉智能体自动回忆的规则文件

自动回忆取决于智能体是否遵循该规则，因此它不如 `@memoranexus` 提供程序那样具有确定性。

## 按项目划分的记忆库

内存是按 **bank** 作用域化的。您设置的 `MEMORANEXUS_CONTINUE_BANK_ID` 是适配器默认回忆的目标 bank。

单个请求可以通过在提供程序配置中发送 `options.bankId` 来针对不同的 bank，从而允许您按提供程序块覆盖默认值。每个项目使用一个 bank 可以保持每个代码库的内存隔离，并让在同一项目上工作的其他 MemoraNexus 编辑器集成共享相同的内存。

## 验证内存是否正常工作

一个好的测试序列是：

1. 运行 `memoranexus-continue` 并在 Continue 中注册它
2. 在项目 bank 中存储一项决策或约定
3. 打开 Continue 聊天并输入 `@memoranexus` 以及相关的查询
4. 确认回忆出的内存出现在模型的上下文中

例如：

- 存储项目的当前身份验证约定
- 使用 `@memoranexus auth conventions` 询问关于身份验证约定的问题

如果回忆出的上下文显示了之前的决策，则说明设置正在正常工作。

## 常见错误

### 忘记设置 bank

回忆是针对 `MEMORANEXUS_CONTINUE_BANK_ID` 运行的。如果未设置，适配器就没有默认的 bank 可供回忆 —— 请按项目设置一个。

### 期望每条消息都被动回忆

Continue 没有预提示钩子，因此 `@memoranexus` 提供程序仅在您调用它时才回忆。当您需要上下文中的内存时，请输入 `@memoranexus`，或者在智能体模式下使用 MCP + 规则设置。

### 适配器与配置之间的 URL 不匹配

适配器默认在 `127.0.0.1:8123` 上提供服务。如果您更改了主机或端口，请更新 Continue 的 `config.yaml` 中的 `url` 以匹配。

### 假设内存是全局的

内存是按 bank 作用域化的。这通常是您想要的，但不要期望一个项目的 bank 能回忆另一个项目的上下文。

## 常见问题

### 我需要 MemoraNexus Cloud 吗？

不需要。自托管的 MemoraNexus 服务器也可以工作 —— 设置 `MEMORANEXUS_API_URL` 并省略密钥。

### @memoranexus 会自动回忆吗？

不会。`@memoranexus` 提供程序在您调用它时按需回忆。如需自动回忆，请在智能体模式下使用可选的 MCP 服务器加上规则文件。

### 内存是如何作用域化的？

按 bank 作用域化，由 `MEMORANEXUS_CONTINUE_BANK_ID` 设置。每个项目使用一个 bank，如果需要，可以使用 `options.bankId` 按请求覆盖。

### 我可以更改适配器的主机或端口吗？

可以。设置 `MEMORANEXUS_CONTINUE_HOST` 和 `MEMORANEXUS_CONTINUE_PORT`，然后更新 Continue 配置中的 `url` 以匹配。

## 后续步骤

- 启动并保护您操作的服务器
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的回忆 API](/developer/api/recall)
- 查看 [MemoraNexus 的保留 API](/developer/api/retain)
- 阅读 [Continue 集成文档](/sdks/integrations/continue)
