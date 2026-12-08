---
title: "指南：使用 Hermes 和持久记忆开展销售研究"
authors: [benfrank241]
date: 2026-06-02T15:00:00Z
tags: [how-to, hermes, sales, memory]
description: "通过自建 MemoraNexus 和 Hermes MCP 试用销售研究，并在自己的环境中验证记忆操作和访问控制。"
image: /img/guides/guide-hermes-sales-research-memory-with-memoranexus-zh.svg
hide_table_of_contents: true
---

> **部署和验证说明：**目前没有配置 MemoraNexus 托管云服务、注册入口、公共软件包仓库或托管模型服务。MCP 连接及 `hermes mcp test` 已在独立测试配置中连接运行中的服务验证；原生插件安装、自动写入与召回，以及下方销售工作流尚未端到端验证。请使用自己管理的服务和凭据。

![指南：使用 Hermes 和持久记忆开展销售研究](/img/guides/guide-hermes-sales-research-memory-with-memoranexus-zh.svg)

在**销售研究**中，记忆服务可以帮助智能体跨会话查找客户笔记、相关人员、异议和此前的决策。本指南介绍如何试用 Hermes 与自建 MemoraNexus，不能保证智能体每次都能正确保存或检索信息。

建议先明确要求智能体调用 MCP 工具，检查工具结果，再核对实际保存的记忆。记忆库可以用来组织客户资料，但库名或选库操作本身不构成权限控制。

<!-- truncate -->

> **快速开始**
>
> 1. 使用独立的 Hermes 测试配置，连接自建 MemoraNexus 的 MCP 接口。
> 2. 选择并确认一个稳定、已授权且归属明确的测试记忆库。
> 3. 明确要求 Hermes 写入虚构的研究笔记，再检查处理状态。
> 4. 在后续会话中要求召回，并核对工具调用记录和返回的事实。
> 5. 使用真实销售资料前，先验证服务端认证和访问权限。

## 为什么记忆对销售研究有用 {#why-memory-matters-for-sales-research}

客户研究会逐步积累：信息可能来自企业网站、10-K 年报、公开资料、会议记录和团队交接。记忆工作流可以帮助你在以后查找相关内容，例如：

- 客户关注哪些团队
- 客户已经使用哪些工具
- 上次沟通提出了哪些异议
- 哪项计划或截止日期影响决策
- 交易中提到过哪些竞争对手

召回结果只是进一步判断的起点。对外沟通或作出客户相关决策前，应核实信息的来源、时间和相关性。

## 步骤 1：将 Hermes 连接到 MemoraNexus {#step-1-connect-hermes-to-memoranexus}

启动自己管理的服务，按部署情况配置网络访问和认证；确认库 ID 未被占用且你有权创建后，再创建唯一的测试记忆库。默认服务没有账户认证，库 ID 本身不能限制访问。只为智能体开放需要的 MCP 工具，并在服务端落实权限控制。

请先安装 Hermes，再在 MemoraNexus 项目目录执行下面的命令。这里假设两者位于同一台机器，`sales-demo` 是已确认归属的测试库，并且你使用独立的 Hermes 测试配置，以免覆盖已有设置。如果选择其他测试库，请替换 URL 中的 `sales-demo`：

~~~bash
./app.sh start
curl -fsS http://127.0.0.1:8888/health/ready
hermes mcp add memoranexus --url "http://127.0.0.1:8888/mcp/sales-demo/"
hermes mcp test memoranexus
~~~

`./app.sh` 首次生成配置时，默认设置 `MEMORANEXUS_API_LLM_PROVIDER=none`：写入使用文本分块，不会通过大模型提取事实；Reflect 需要实际生效的可用模型。已有部署的配置可能不同，请以实际设置为准。需要启用模型时，可参考[模型配置指南](/developer/configuration)；是否产生费用取决于所选服务。

如果服务没有启用认证，在连接提示中选择否；如果服务需要令牌，请通过提示输入管理员提供的令牌。跨机器连接时，应使用 Hermes 可访问的地址、HTTPS，以及相应的认证和网络限制。健康检查和 `Connected` 只能说明服务及 MCP 可连接，不能证明模型已配置、事实已保存或销售工作流已经成功。连接后启动新会话，或执行 `/reload-mcp`。

MCP 路径和 `hermes mcp test` 已在独立测试配置中连接运行中的服务验证，但这不能保证某个模型每次都能正确选择工具。**添加 MCP 不会自动开启对话保存或自动召回。** 历史原生插件目录安装尚未在本项目验证；评估该独立方式前请阅读 [Hermes 接入指南](/developer/hermes-agent-integration)。

## 步骤 2：选择合适的记忆库策略 {#step-2-pick-the-right-bank-strategy}

每个客户使用一个记忆库，是组织研究资料的一种方式。以下只是示例 ID：

- sales-acme
- sales-globex
- sales-initech

当团队确实需要共享上下文时，也可以评估已授权的客户组合记忆库。请确认库 ID 唯一、稳定，并明确哪些人员和服务可以读取或写入。分别建库有助于限定检索范围，但不会自动完成身份认证或权限隔离；应在隔离环境中实际测试服务端权限，包括尝试访问另一个授权用于验证的测试库。

## 步骤 3：决定哪些内容应保存为记忆 {#step-3-decide-what-should-become-memory}

先在隔离测试库中使用虚构数据。在获准的业务流程中，带有日期、来源和决策背景的简短笔记，可能比未经整理的完整对话更有用。下面是虚构事实示例：

- “运营副总裁可能是项目支持者。”
- “续约日期在十月。”
- “安全审查是主要障碍。”
- “当前技术栈包括 Salesforce、Snowflake 和 Zendesk。”
- “客户对合规角度的反应比自动化角度更积极。”

向模型或服务发送真实销售资料前，请遵守该部署的访问与数据处理规则。事实提取、嵌入、重排序和反思是否产生费用，取决于实际配置。

## 步骤 4：在关键环节使用 Hermes {#step-4-use-hermes-in-the-highest-leverage-moments}

### 通话前准备客户资料 {#account-prep-before-a-call}

确认写入成功后，要求智能体召回并检查工具调用记录。例如：

~~~text
What do we already know about this account, and what should I ask on today's call?
~~~

也可以用中文提问：“我们已经了解这位客户的哪些情况，今天通话时还应该问什么？”请核对实际查询的记忆库，以及返回的相关人员、历史异议和待解决问题是否准确、是否已经过期。智能体可能没有调用工具，也可能遗漏相关事实。

### 两次通话之间开展研究 {#research-between-calls}

当有权限的用户决定保存新事实时，明确要求 Hermes 对目标库调用 `retain`。MCP Retain 是异步操作：返回 `accepted` 和 `operation_id` 只代表任务已提交，不代表记忆已经可用。请在管理台检查操作状态和实际保存的内容；如果启用了 `get_operation` MCP 工具，也可以用它查询状态。

### 团队成员之间交接 {#handoffs-between-teammates}

获得授权的团队可以评估用共享库交接。请核实每位成员的访问权限，以及召回笔记是否完整、及时；共享库本身不会授予或限制访问权。根据交接内容采取行动前仍需人工核对。

## 步骤 5：验证召回是否有帮助 {#step-5-verify-recall-is-helping-not-hurting}

请在隔离测试库中使用虚构的客户事实：

1. 明确要求智能体为一条简短事实调用 `retain`，并查看返回的操作 ID。
2. 等待操作成功完成，处理可能的错误，再检查实际保存的文档或记忆。
3. 开启新会话，明确要求对同一库调用 `recall`，并检查工具调用记录和返回事实。
4. 将结果与虚构的原始资料对照。测试第二个客户时，使用另一个已授权测试库，并在服务端验证预期的访问策略。

如果召回为空或无关内容较多，请检查目标库、写入是否完成、查询内容和提取模式。更细的分库可以帮助组织检索，但不能保证结果相关或数据安全。标签是筛选条件，不是权限；默认匹配还可能包含没有标签的记忆。

## 这个工作流适合评估哪些场景 {#what-this-workflow-is-good-at}

可以在自己的环境中评估：

- 需要多次回访的客户研究
- 多轮外联与跟进
- 已授权团队成员之间的交接
- 多次通话中的技术销售准备
- 创始人主导的需求发现、跟进和提案

实际价值取决于资料质量和本地验证结果。对于只处理一次、以后不再回访的线索，价值可能较低。

## 常见错误 {#common-mistakes}

- **以为库名就能控制权限**：需要配置并测试服务端认证和授权。
- **以为 MCP 会自动保存每次对话**：应明确请求并核对实际工具调用。
- **保存原始笔记却缺少背景**：保存用户有权共享、带来源的简明事实和决策。
- **没有迁移计划就频繁更改库 ID**：稳定的 ID 有助于找到预期的数据。
- **希望记忆替代 CRM**：它可以辅助研究和准备，但不能替代业务记录系统。

## 常见问题 {#faq}

### 每位销售人员一个库，还是每个客户一个库？ {#should-i-use-one-bank-per-rep-or-per-account}

应根据检索范围和团队能够落实的权限来选择。按客户分库可以减少无关上下文，但不会自动隔离用户。

### 销售工程师和客户经理能共享同一个库吗？ {#can-a-sales-engineer-and-ae-share-the-same-bank}

如果管理员已授权双方并配置必要的访问控制，可以评估共享库。使用客户资料前，应先在独立测试环境确认实际行为。

### 这会取代 Salesforce 或 HubSpot 吗？ {#does-this-replace-salesforce-or-hubspot}

不会。经过验证的记忆工作流可以辅助研究和准备，但不能替代 CRM 作为业务记录系统。

## 后续步骤 {#next-steps}

- 查看 [Hermes 集成文档](/sdks/integrations/hermes)和 [Hermes 接入指南](/developer/hermes-agent-integration)。
- 阅读 [单记忆库与多记忆库对比](/guides/2026/04/16/comparison-single-bank-vs-multi-bank-memoranexus)，并在自己的部署中验证访问控制。
- 如果多台设备或多个团队成员需要访问，请配置自己管理的服务，并明确测试网络和授权规则。
