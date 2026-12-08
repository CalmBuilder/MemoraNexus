---
title: "把选定的 Hermes 本地记忆迁移到自建 MemoraNexus"
authors: [benfrank241]
date: 2026-04-20
tags: [how-to, hermes, memory, migration]
description: "保留本地备份，连接获授权的自建服务，并逐项验证迁移后的记忆。"
image: /img/guides/guide-hermes-local-memory-self-hosted-zh-CN.svg
hide_table_of_contents: true
---

![把选定的 Hermes 本地记忆迁移到自建服务](/img/guides/guide-hermes-local-memory-self-hosted-zh-CN.svg)

连接新的记忆服务，不会自动搬走 Hermes 的本地文件。本指南介绍**人工、选择性迁移**：先保留受保护的备份，用虚构数据测试独立记忆库，再明确写入经授权的内容。这里不承诺逐字节复制、自动导入，也不保证两边的检索结果完全相同。页面地址保留历史名称以兼容旧链接，并不表示存在云服务。

:::warning 验证与访问范围
本项目没有配置托管云服务。自建 MCP 连接和工具列表曾在本机验证，但完整迁移和原生插件的自动记忆尚未完成端到端验证。原生插件的安装修复尚未发布，请以[接入 Hermes Agent](/developer/hermes-agent-integration)中的当前状态为准。默认服务没有账户级认证；记忆库 ID 和标签不能代替访问控制。
:::

<!-- truncate -->

> **先看要点**
>
> 1. 确认实际使用的 Hermes profile、本地文件和服务，并保留受保护的备份。
> 2. 启动并保护自建服务，为测试连接单独、获授权的记忆库。
> 3. 使用虚构内容测试写入，确认处理完成，再从新会话召回。
> 4. 审阅旧内容，仅将有权迁移的信息明确写入目标库。
> 5. 在自己的验收和数据保留要求满足之前，保留备份和原配置。

## 接入前准备 {#prerequisites}

需要一个可运行的 Hermes，能访问它实际使用的 profile 和笔记，并有自己维护或获授权使用的 MemoraNexus API 与 PostgreSQL。Linux、Windows、WSL2 和自定义 `HERMES_HOME` 的 profile 路径可能不同；请核对所用 Hermes 版本，不要假定 `~/.hermes` 一定是当前目录。Hermes 必须能访问 API；部署方还需配置认证、授权、网络限制和传输安全。

在支持的 Linux 环境中，项目提供 `./app.sh start`。首次生成的配置将 LLM 提供方设为 `none`：Retain 按文本分块保存，不自动抽取结构化事实；使用 Reflect 或模型抽取事实需要实际生效的模型配置，可能产生费用。远程向量服务也可能计费。发送数据前请核对实际部署配置。

## 操作步骤 {#step-by-step}

### 1. 备份 Hermes 本地记忆文件 {#1-back-up-the-local-hermes-memory-files}

先确认当前 Hermes profile 实际使用哪些文件和设置，再按组织规则选择备份位置，并根据需要限制访问和加密。配置可能包含令牌等秘密；不要把完整配置贴到聊天、日志或公开 issue。此过程不应覆盖或删除原文件。

### 2. 确定要保留的内容 {#2-decide-what-should-be-preserved}

与数据所有者一起审阅偏好、项目背景和决策，排除密码、令牌及无关的个人或客户信息。只将有权迁移的内容发送到获授权的服务和模型提供方。更换连接不会自动导入本地文件、完整对话或原有提供方的元数据。

原生插件另有 `mirror_builtin_memory` 开关；在启用该功能且 Hermes 版本支持时，它设计上会将之后发生的内置 `MEMORY.md`／`USER.md` 新增和替换事件加入写入队列；它不会自动导入所有已有内容，也不会镜像删除，写入仍可能失败。该插件的安装与自动行为在本项目尚未完成端到端验证，不能把它当成迁移或备份。

### 3. 将 Hermes 连接到自建服务 {#3-configure-hermes-for-memoranexus-cloud}

先确认 API 地址、传输方式、身份、授权和目标数据库。Hermes 在其他环境时，`127.0.0.1` 指向发起连接的环境；应使用它实际可达的地址，不要把 `0.0.0.0` 当作客户端地址。请在隔离环境为**新的、唯一且获授权的测试库**预留 ID，并检查它没有被其他用户使用。对已有 ID 执行建库可能更新该库名称，不要把同名创建当作无害操作。

参考[接入 Hermes Agent](/developer/hermes-agent-integration)，添加单库 MCP 端点并测试工具。仅连接 MCP 不会自动保存或注入每轮对话，模型需要实际调用相应工具。原生记忆插件是另一条路径，其尚未发布的修复及验证限制见接入指南。不要用示例覆盖已有配置文件，也不要在日志中公开凭据。

### 4. 将选定内容写入新库 {#4-seed-the-new-bank-if-you-need-continuity-on-day-one}

先在测试库中使用**虚构内容**。对于已启用并获授权使用 `retain`、`get_operation` 和 `recall` 的单库 MCP 端点，下面是 `retain` 工具的参数示例：

```json
{"content":"Synthetic Starbridge project owner is Lin Lan.","context":"migration verification"}
```

`retain` 可能返回 `status: accepted` 和 `operation_id`；接收请求不等于处理完成。如果返回了 ID，请通过 `get_operation` 或管理界面检查直到完成，并排查失败。以上参数本身不选择库，操作前请确认实际单库端点和身份。智能体可能没有选择工具，或工具执行失败，因此要检查真实工具调用和服务端结果。

虚构测试通过并取得数据所有者授权后，再把选定的真实内容明确写入预期库。如果先进行摘要或使用远程模型，要核对输出，并确认目标服务及提供方有权处理这些数据。Retain 可能根据配置转换内容或切分文本，不能当作逐字节迁移。

### 5. 在新会话中验证召回 {#5-verify-recall-in-a-fresh-session}

以相同的预期服务、获授权身份和测试库开启新的 Hermes 会话，请它调用 `recall` 查询虚构事实，并检查实际请求和返回记忆。`recall` 参数示例：

```json
{"query":"Who owns the synthetic Starbridge project?"}
```

请核对返回内容及可用的来源信息；需要时可在管理界面检查保存的文档。不要只看智能体未经核实的回答。正式迁移后也应逐项检查；检索和模型行为会变化，一次成功不能证明所有内容都已迁移。原生插件默认自动召回范围可能只有观察结果，新写入的文本块或事实可能需要按接入指南调整 `recall_types`。

## 如何确认已生效 {#verifying-it-works}

### 安全检查当前配置 {#print-the-active-config}

核对实际使用的 Hermes profile、服务地址、目标库、启用的工具和权限，但不要打印完整配置或密钥。`hermes mcp test` 可检查 MCP 连接和可见工具；连接成功不能证明写入或召回成功。插件状态同样不能证明自动保存已经发生。

### 用新会话做召回测试 {#run-a-clean-session-recall-test}

确认返回的任务已完成，并由新会话从预期服务和库中找回虚构内容，核对操作结果以及可用的来源或已保存文档。如果业务要求重启后仍可使用，还要在重启后复测。在验收与数据保留规则允许后续变更之前，保留原文件和受保护的备份。

## 常见问题排查 {#troubleshooting--common-errors}

### 切换后无法召回 {#recall-stopped-working-after-the-switch}

检查端点、认证、库名、允许的工具、标签、任务状态和处理时间。即使数据已写入，`recall` 也可能没有匹配结果；应检查保存的文档及相关设置。服务健康检查不能证明整个流程可用。

### 助手好像忘记了所有内容 {#the-assistant-feels-like-it-forgot-everything}

修改连接设置不会导入本地文件。确认旧内容已经审阅并明确写入目标库，再检查工具调用与返回结果，不要假定助手一定访问了预期库。

### 测试和生产内容混在一起 {#i-am-seeing-staging-and-production-mix-together}

分别核对实际服务、数据库、凭据和获授权的库。不同库 ID 有助于路由数据，本身不执行访问控制；需要时应隔离环境并配置服务端授权。

## 常见问答 {#faq}

### 需要原样迁移每一个本地文件吗？ {#do-i-need-to-migrate-every-local-memory-file-exactly}

不需要，应根据用途选择获授权的信息。如果需要归档级还原能力，请另外保存并验证适当的备份；Retain 不是文件原样复制工具。

### 换服务后继续使用同一个库 ID 就能保留数据吗？ {#should-i-keep-the-same-bank_id-forever-after-moving-to-cloud}

不能。另一套服务或数据库中的相同 ID 不会自动带来原来的数据；请核对目标、权限和实际明确迁移的内容。

### 自建服务对所有场景都优于本地文件吗？ {#is-memoranexus-cloud-better-than-local-files-for-every-hermes-use-case}

不一定。本地文件与服务在维护、访问和恢复方面有不同要求，应根据数据、工作流和运维能力选择；本项目没有配置托管云。

## 下一步 {#next-steps}

- 阅读[接入 Hermes Agent](/developer/hermes-agent-integration)，了解 MCP 和原生插件前提。
- 参考 [Retain API](/developer/api/retain) 和 [Recall API](/developer/api/recall)，了解明确写入和查询。
- 查看[跨设备共享记忆](/guides/2026/06/02/guide-hermes-cross-device-memory-with-memoranexus-cloud)，了解访问和持久化检查。
