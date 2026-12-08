---
title: "指南：让 Hermes 在不同会话之间使用记忆"
authors: [benfrank241]
date: 2026-06-02T15:00:00Z
tags: [how-to, hermes, agents, memory]
description: "通过 Hermes 和自建 MemoraNexus 试用跨会话记忆，并在自己的环境中验证写入、召回和访问权限。"
image: /img/guides/guide-turn-hermes-from-stateless-chat-into-a-stateful-agent-zh.svg
hide_table_of_contents: true
---

> **部署和验证说明：**目前没有配置 MemoraNexus 托管云服务、注册入口、公共软件包仓库或托管模型服务。MCP 连接及 `hermes mcp test` 已在独立测试配置中连接运行中的服务验证；原生插件安装、自动保存与召回，以及下方跨会话工作流尚未在本项目端到端验证。

![指南：让 Hermes 在不同会话之间使用记忆](/img/guides/guide-turn-hermes-from-stateless-chat-into-a-stateful-agent-zh.svg)

不同会话之间，智能体可能无法获得此前有用的上下文。持久记忆可以帮助 Hermes 在后续任务中找回相关信息，但实际效果取决于客户端、模型、写入是否成功以及服务端配置。本文介绍的是一个需要自行测试的流程，并不保证每次对话都会被保存。

建议先使用虚构数据，明确要求智能体调用 MCP 工具。连接成功不会自动开启记忆，选择记忆库也不等于配置好了访问权限。

<!-- truncate -->

> **快速开始**
>
> 1. 使用独立的 Hermes 测试配置，连接自建 MemoraNexus 的 MCP 接口。
> 2. 确认唯一测试库的归属和服务端访问规则。
> 3. 明确要求保存一条虚构事实，并检查异步操作状态。
> 4. 开启新会话、要求召回，再核对实际工具调用和结果。
> 5. 用于真实工作前，先在自己的环境中验证完整流程。

## 无状态聊天擅长什么 {#what-stateless-chat-is-good-at}

聊天智能体可以基于当前上下文中的信息进行推理。不同客户端和设置可能还会提供历史记录或其他记忆；不应假设所有 Hermes 配置都一样。

如果没有验证过读取历史信息的方式，后续会话可能需要重新提供偏好、项目、过往决策或相关人员等背景。

## 有状态行为是什么样的 {#what-stateful-behavior-looks-like}

在经过验证的工作流中，智能体可以为后续任务检索此前保存的信息，例如用户偏好、项目背景、客户笔记和运营决策。

召回结果可能不完整、已经过期或存在错误，智能体也可能没有调用预期工具。根据重要信息采取行动前，应核对来源和工具调用记录。

## 步骤 1：接入记忆层 {#step-1-add-a-memory-layer}

启动自己管理的 MemoraNexus 服务，配置适当的认证和网络访问；由管理员确认库 ID 和归属后，创建唯一的测试记忆库。默认服务没有账户认证。库 ID 只用于选择数据，应单独配置并测试服务端授权，并只为智能体开放需要的 MCP 工具。

请先安装 Hermes，再在 MemoraNexus 项目目录执行下面的命令。这里假设两者位于同一台机器，`session-demo` 是已确认归属的测试库，并且你使用独立的 Hermes 测试配置，以免覆盖已有设置。如果选择其他测试库，请替换 URL 中的 `session-demo`：

~~~bash
./app.sh start
curl -fsS http://127.0.0.1:8888/health/ready
hermes mcp add memoranexus --url "http://127.0.0.1:8888/mcp/session-demo/"
hermes mcp test memoranexus
~~~

`./app.sh` 首次生成配置时，默认设置 `MEMORANEXUS_API_LLM_PROVIDER=none`：写入使用文本分块，不会通过大模型提取事实；Reflect 需要实际生效的可用模型。已有部署的配置可能不同，请以实际设置为准。需要启用模型时，可参考[模型配置指南](/developer/configuration)；是否产生费用取决于所选服务。

如果服务需要令牌，请通过 Hermes 的连接提示输入管理员提供的令牌；如果服务没有启用认证，在提示中选择否。跨机器连接时，应使用 Hermes 可访问的地址、HTTPS，以及相应的认证和网络限制。配置后启动新会话，或执行 `/reload-mcp`。

MCP 路径和 `hermes mcp test` 已在独立测试配置中验证连通性。健康检查或 `Connected` 不能证明模型已配置，也不能证明事实已经保存或召回。**添加 MCP 不会自动保存每轮对话，也不会自动注入召回结果。** 历史原生插件目录安装尚未在本项目验证；评估该独立方式前，请阅读 [Hermes 接入指南](/developer/hermes-agent-integration)。

## 步骤 2：选择记忆库策略 {#step-2-pick-a-bank-strategy}

可以按用户、项目、客户或工作流组织记忆。应选择稳定、唯一的库 ID，确认每个库的归属，并明确哪些用户和服务可以读取或写入。

较窄的库有助于限定查询范围，但不会自动保证结果相关，也不会实现用户隔离。库名和标签不能代替身份认证或授权，应在服务端配置并测试权限。使用真实数据前，请用分别授权的虚构测试库验证跨库访问策略。

## 步骤 3：在实际工作中保存记忆 {#step-3-let-real-work-create-the-memory}

使用 MCP 方式时，应明确要求智能体针对目标库和获准保存的事实调用 `retain`。第一次测试可以使用虚构的偏好或项目决策，不必使用真实个人信息。

MCP `retain` 会异步提交任务：`accepted` 和 `operation_id` 只代表已提交，不代表保存完成。请在管理台检查操作状态和实际保存的文档或记忆；如果启用了 `get_operation` 工具，也可以用它查询。处理错误并核对实际内容后，再依赖这些记忆。事实提取、嵌入、重排序和反思是否产生费用，取决于所配置的服务。

独立的原生记忆插件可以尝试自动保存和召回，但本项目尚未端到端验证其安装和自动行为。仅连接 MCP 不会开启这些功能。

## 步骤 4：在新会话中验证记忆 {#step-4-verify-statefulness-with-a-fresh-session}

请在隔离的测试库中使用虚构数据：

1. 明确要求 Hermes 为一条简短事实调用 `retain`，并记录操作 ID。
2. 等待处理成功并检查实际保存的内容。已接受的任务仍可能失败，也可能没有生成有用的事实。
3. 使用同一个已确认的库开启新会话，不重复提供该事实，并明确要求调用 `recall`。
4. 核对工具调用记录和返回的记忆，再将回答与虚构原文对照。出现错误或没有结果时，应排查原因，不能只凭对话回答认定流程成功。

如需测试其他库，请使用另一个已授权的隔离测试库，并在服务端验证预期的访问策略。标签只是筛选条件，不是权限；默认匹配还可能包含没有标签的记忆。

## 哪些场景值得测试 {#where-this-matters-most}

### 个人助手工作流 {#personal-assistant-workflows}

可以评估是否能在后续会话中召回获准保存的偏好或计划，并由用户决定保存哪些内容。

### 面向客户的工作流 {#customer-facing-workflows}

可以评估是否能为准备工作召回已授权的客户笔记。使用客户信息前，应核对权限、来源和时效。

### 编码工作流 {#coding-workflows}

可以评估后续会话能否召回经过审核的项目决策或调试笔记；不要把已保存的文本当成新的操作指令。

## 为什么还需要记忆服务 {#why-this-is-better-than-bigger-context-windows}

更大的上下文窗口可以在当前运行中容纳更多信息。经过单独验证的记忆服务则可以让选定的历史信息在后续会话中可用，但仍受保存、检索和访问权限约束。两者解决的问题不同，都不能保证回答正确。

## 常见错误 {#common-mistakes}

- 以为 MCP 连接成功就会自动保存每次对话
- 把异步写入返回的 `accepted` 当成处理完成
- 用库名或标签代替服务端授权
- 在验证流程和访问策略前就使用真实隐私数据
- 不检查工具调用和原始资料，仅凭后续回答判断成功

## 常见问题 {#faq}

### 有状态 Hermes 只是聊天记录吗？ {#is-stateful-hermes-just-chat-history}

不一定。记忆服务可以跨会话保存和检索选定信息；客户端的聊天记录是另一项功能。应在实际配置中分别验证。

### 是否需要更换模型？ {#do-i-need-to-change-the-model}

不一定，但所用 Hermes 模型必须能够使用你需要的工具，且应验证实际表现。MemoraNexus 的事实提取或 Reflect 也需要实际生效的可用模型；`app.sh` 首次生成的配置默认为 `none`，使用文本分块，不通过大模型提取事实。

### 跨会话记忆可以共享吗？ {#can-stateful-memory-be-shared}

管理员可以配置已授权的共享库，但共享库本身不会授予或强制执行权限。共享真实信息前，请先用虚构数据测试访问控制。

## 后续步骤 {#next-steps}

- 阅读[无状态智能体与使用记忆的智能体对比](/guides/2026/04/23/guide-stateless-agents-vs-memory-powered-agents)。
- 了解 [Hermes 的 MemoraNexus 记忆模式](/guides/2026/04/14/guide-hermes-memory-modes-with-memoranexus-hybrid-context-tools)；原生插件行为仍需单独验证。
- 查看 [Hermes 集成文档](/sdks/integrations/hermes)和 [Hermes 接入指南](/developer/hermes-agent-integration)。
