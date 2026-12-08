---
title: "指南：Bedrock AgentCore 跨会话记忆策略"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, agentcore, bank-strategy, memory]
description: "通过可信身份、明确授权和可验证的写入流程规划跨会话记忆。"
image: /img/guides/guide-agentcore-cross-session-memory-strategy-zh-CN.svg
hide_table_of_contents: true
---

![指南：Bedrock AgentCore 跨会话记忆策略](/img/guides/guide-agentcore-cross-session-memory-strategy-zh-CN.svg)

如果希望记忆能够在 AgentCore Runtime 的不同会话中使用，需要为记忆库选择稳定、可信的身份，并确认写入确实成功。会话标识可能变化；如果直接用它选择记忆库，后续会话可能查到另一个库。会话变化**不会**自动删除原来的记忆库。

本文讨论的是设计策略。本地适配器提供“召回 → 执行 → 写入”的流程，但不会替你认证调用者、授权访问记忆库，也不能保证后续一定召回预期内容。**本项目尚未验证真实 AgentCore 部署、认证信息传递或完整的跨会话流程。**具体接入和当前凭据行为请参阅[AgentCore 集成文档](/sdks/integrations/agentcore)。

<!-- truncate -->

> **先做这几件事**
>
> 1. 如果信息需要跨会话使用，应选择稳定的记忆库身份，不直接用 `runtimeSessionId` 作为库键。
> 2. 租户和用户身份必须来自可信、经过校验的认证层；访问授权需要单独执行。
> 3. 使用不会混淆身份的库 ID 映射，并明确决定不同智能体是共享还是分开使用记忆。
> 4. 为每个独立写入事件分配合适的文档 ID，并核验写入和后续召回结果。
> 5. 使用隔离的虚构测试数据，同时验证正常访问与跨用户访问被拒绝的情况。

## 为什么 AgentCore 智能体可能在会话之间遗忘 {#why-agentcore-agents-forget-between-sessions}

Runtime 会话和本地进程状态可能结束；具体生命周期取决于实际部署。如果应用每次 `runtimeSessionId` 变化都选择不同的记忆库，后续会话就会去另一个地方查找，即使旧库仍保存在服务端。

因此，应为需要跨会话使用的信息选择生命周期足够长的稳定身份。但稳定路由只是其中一环，还必须验证数据已保存、处理完成、能够召回且访问得到授权。

## 会话状态与长期记忆 {#session-memory-vs-long-term-memory}

- **会话状态**可用于当前对话和短时间任务，具体由应用管理其生命周期。
- **长期记忆**可保存应用获授权后主动发送给 MemoraNexus 的信息，例如虚构测试中的用户偏好，或需要日后使用的决策记录。

适配器的 `before_turn()` 尝试检索，应用决定如何使用返回的上下文；`after_turn()` 尝试写入非空输出，默认还可能包含用户提问，并将身份、会话等值放入标签和元数据。发送信息前应确认数据授权和保留策略；召回文本应当作为不可信数据处理，不能直接视为指令。

## 选择稳定的记忆库身份 {#choose-a-stable-bank-identity}

提供 `tenant_id` 时，默认解析器使用如下格式：

```text
tenant:{tenant_id}:user:{user_id}:agent:{agent_name}
```

没有租户时，格式为 `user:{user_id}:agent:{agent_name}`。各字段未经转义就直接拼接：例如，用户 `alice:agent:bot` 配合智能体 `task`，以及用户 `alice` 配合智能体 `bot:agent:task`，都会得到 `user:alice:agent:bot:agent:task`。默认解析器允许租户缺失，多租户应用需要自行检查该字段。

稳定身份应由可信身份系统提供，并经过校验。可以限制身份字段的字符范围，或使用[集成文档](/sdks/integrations/agentcore#custom-bank-resolution)中的 HMAC 示例避免上述拼接歧义。该示例按固定格式序列化原始字符串，不会自行归一化 Unicode 或空白；应遵守身份系统的规则，不要擅自合并不同标识。从默认解析器切换到 HMAC 或更换密钥会改变库 ID，旧记忆不会自动迁移；迁移前应另行规划并备份。

## 将 AgentCore 连接到 MemoraNexus {#connect-agentcore-to-memoranexus}

请参考[当前 AgentCore 集成文档](/sdks/integrations/agentcore)，从本地源码安装、配置服务，并查看明确标注为应用侧辅助函数的示例。本项目尚未为该适配器配置托管的 MemoraNexus 云服务或可信公共软件包仓库。请使用自己管理的服务、Runtime 能访问的地址，以及该部署要求的凭据；远程 Runtime 中的 `localhost` 指向远程运行环境本身。

当前源码仅在配置目标与密钥值仍匹配其绑定关系时自动继承 API 密钥；显式传入空 `api_key` 表示客户端不发送 API key，并不会关闭服务端认证。切换到不同地址时，可在创建适配器前重新调用 `configure()` 并提供该地址的密钥，或先设置匹配的环境地址与密钥后重新调用 `configure()`；也可向适配器显式传入目标密钥。已经创建的适配器会保留原设置和缓存客户端，重新配置后需要重新创建。v1.0.0 源码切换目标时可能沿用旧密钥，也会把空密钥当作未提供。更换目标前请查看集成文档中的配置说明，不要在示例或日志中放入真实凭据。

## 多智能体和按用户隔离 {#multi-agent-and-per-user-isolation}

不同的、没有碰撞的库 ID 可以帮助组织用户或智能体的记忆，但它**不是访问控制机制**。适配器不会验证 JWT、请求头、租户成员身份或记忆库权限。如果一个共享凭据可以访问所有库，那么除非应用和服务端另行实施限制，它也可能读到其他用户的库。

请在调用适配器前完成身份认证和授权。默认租户扩展不会认证请求；内置的共享密钥扩展使用同一个配置的数据库 schema，本身也不提供按用户的记忆库授权。需要在应用、服务端或认证网关中实施并测试适合调用者和目标记忆库的身份及访问控制。需要分开记忆的智能体角色应使用不同且稳定的标识；只有明确获授权需要共享时才共享库。适配器会为写入内容添加标签，但不会自动用这些标签过滤召回，也不会用标签实施授权。

默认解析器会拒绝缺失或空白的 `user_id`、`agent_name`；但 `run_turn()` 调用的记忆步骤会捕获 `BankResolutionError` 并跳过记忆，业务智能体仍可能继续执行。身份不完整或请求未授权时，应由应用入口先行拒绝。自定义解析器也必须校验输入；其他类型异常可能向调用方传播。

## 验证记忆能否跨会话使用 {#verify-that-memory-persists-across-sessions}

使用自己有权操作的服务和隔离测试范围。以下是测试方案，**不表示本项目已经完成真实 AgentCore 联调**：

1. 创建唯一的虚构测试身份，记录预期库 ID。确认映射不会碰撞，并确认服务端已启用适合该部署的认证和授权策略。
2. 先配置，再创建适配器。初步检查时可设置 `retain_async=False` 以等待 SDK 调用，但异常仍会被记录并吞掉。每个独立事件应使用不同 `request_id`；未提供时，适配器会使用 `runtime_session_id:user_id` 作为 `document_id`。服务端默认 `replace` 模式可能替换同 ID 的旧数据。如果重试需要去重，应为每个逻辑事件持久保存 ID，并定义重试规则。
3. 为用户 A 发送一条虚构偏好。通过有授权的文档查询和召回结果独立确认写入完成；仅凭智能体返回不代表保存成功。不要把真实凭据或私有身份写入日志。
4. 使用同一已验证身份启动真正的新会话。先检查是否选中了同一库，再检查召回结果是否包含预期信息，最后单独验证智能体是否实际使用了该上下文。结果为空或无关可能由写入失败、配置、查询或权限等多种原因造成。
5. 使用映射不同的用户 B，并以 B 的认证上下文尝试访问 A 的测试库，确认部署按预期明确拒绝访问。只有召回结果为空，不能证明授权隔离有效。

只操作本次创建且已确认精确 ID 的测试资源；确有清理需要时，也应先确认目标和权限。模型或嵌入服务可能产生费用。`app.sh` 首次生成的配置默认 `MEMORANEXUS_API_LLM_PROVIDER=none`；需要自动事实提取或 Reflect 时，应配置可用模型。

## 常见错误 {#common-mistakes}

### 将记忆库绑定到 runtimeSessionId {#keying-the-bank-to-runtimesessionid}

会话变化后，应用可能选择另一个库，造成召回分散。旧库不会自动消失，仍需明确管理其数据和生命周期。

### 信任客户端提供的用户 ID {#trusting-a-client-supplied-user-id}

不要信任任意请求体字段或未经验证的请求头。应在应用入口校验身份与租户成员关系，并在服务端验证访问权限。

### 混淆会话状态与长期记忆 {#confusing-session-state-with-long-term-memory}

应主动决定哪些信息只用于临时会话，哪些信息获准保存。适配器默认可能同时写入用户提问和智能体输出，不会自动判断用户是否授权保存。

### 无意中让多个智能体共用一个库 {#blurring-multiple-agents-into-one-bank-by-accident}

先决定角色之间是否应共享记忆，再落实对应权限。只有整体映射没有歧义时，不同名称才能帮助区分路由；名称本身不能保证隔离。

## 常见问题 {#faq}

### 必须使用 MemoraNexus Cloud 吗？ {#do-i-need-memoranexus-cloud}

不需要。本项目没有配置托管的 MemoraNexus 云服务。请使用自己管理的服务，并按实际环境验证网络、认证和授权；本项目尚未验证 AWS 部署。

### 为什么不直接把 runtimeSessionId 当作记忆库 ID？ {#why-not-just-use-runtimesessionid-as-the-bank-id}

如果目标是在不同会话中访问同一库，会话专属标识可能让应用选到另一个库；这不会自动删除原先的库。

### 是否每个智能体都需要自己的记忆库？ {#should-every-agent-get-its-own-bank}

取决于预期的共享策略。可以为需要分开的角色使用不同、稳定的身份；也可以在明确获授权时共享一个库。两种情况都需要单独实施访问控制。

### 如何保证按用户隔离？ {#how-is-per-user-isolation-guaranteed}

仅凭库名不能保证隔离。需要验证身份、避免映射碰撞、实施应用和服务端授权，并在真实部署中测试跨用户访问被拒绝的情况。

## 后续步骤 {#next-steps}

- 阅读 [AgentCore 集成文档](/sdks/integrations/agentcore)，了解安装、安全身份映射和配置。
- 查看[快速入门](/developer/api/quickstart)、[Recall API](/developer/api/recall) 和 [Retain API](/developer/api/retain)。
- 浏览[文档主页](/)和[业务场景](/developer/business-scenarios)。
