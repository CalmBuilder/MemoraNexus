---
title: "指南：使用 MemoraNexus 为 AgentCore Runtime 添加运行时记忆"
authors: [benfrank241]
date: 2026-05-04T15:00:00Z
tags: [how-to, agentcore, bedrock, memory]
description: "使用运行时适配器、稳定的用户银行 ID 以及跨会话更替的召回和保留钩子，通过 MemoraNexus 为 AgentCore Runtime 添加记忆功能。"
image: /img/guides/guide-agentcore-memory-with-memoranexus-brand.svg
hide_table_of_contents: true
---

> **包可用性：** MemoraNexus 品牌的包目前尚未发布。本页上的包管理器安装命令仅为历史示例，在配置可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录启动服务器 `./app.sh start`。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布的说明均描述了一个未经核实的历史工作流程。请使用您自行运营的服务器和凭据。


![指南：使用 MemoraNexus 为 AgentCore Runtime 添加运行时记忆](/img/guides/guide-agentcore-memory-with-memoranexus-brand.svg)

如果您希望**使用 MemoraNexus 为 AgentCore Runtime 添加记忆功能**，最简洁的模式是用 `MemoraNexusRuntimeAdapter` 包装您的 Bedrock AgentCore 处理器，并将记忆绑定到稳定的用户身份标识，而不是临时的运行时会话 ID。这使 AgentCore 能够在会话更替中保持持久记忆，这是团队从演示阶段转向真实用户流量时遇到的主要痛点。

之所以重要，是因为 AgentCore Runtime 会话是有意设计为短生命周期的。如果没有外部记忆层，每当运行时环境发生轮换时，代理都会丢失上下文。

如果您在工作中需要参考底层文档，请随时查阅 [AgentCore Runtime 集成文档](/sdks/integrations/agentcore)、[文档主页](/)、[快速入门指南](/developer/api/quickstart)、[MemoraNexus 的 recall API](/developer/api/recall) 和 [MemoraNexus 的 retain API](/developer/api/retain)。

<!-- truncate -->

> **快速回答**
>
> 1. 安装 AgentCore Runtime 集成或插件。
> 2. 将其指向 MemoraNexus Cloud 或本地 MemoraNexus API。
> 3. 使用稳定的银行 ID 将记忆接入您的 AgentCore Runtime 运行时。
> 4. 存储一个偏好设置或项目事实，然后开始新的运行。
> 5. 确认召回功能会自动带回之前的上下文。

## 为什么这种设置有效

运行时适配器在每个回合周围提供了一个清晰的召回、执行、保留循环。`before_turn()` 获取上下文，`run_turn()` 包装整个交互过程，而 `after_turn()` 存储结果。关键的设计规则很简单：银行 ID 必须跟踪稳定的用户身份，而不是 `runtimeSessionId`。

## 前提条件

- 一个已经接收可信用户标识符的 AgentCore Runtime 处理器
- 已安装 Python 和 `memoranexus-agentcore`
- 一个稳定的银行模式，通常是租户加用户加代理名称

## 第 1 步：安装集成
```bash
pip install memoranexus-agentcore
```
## 步骤 2：将 AgentCore Runtime 连接到 MemoraNexus

> **部署：** 未配置 MemoraNexus 托管服务或注册流程。请使用您自行运营的服务器。
```python
import os
from memoranexus_agentcore import configure

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key=os.environ["MEMORANEXUS_API_KEY"],
)
```
如果您更倾向于在 AWS 上自行托管（使用带有 RDS PostgreSQL + pgvector 的 ECS/EKS），请将 `memoranexus_api_url` 设置为您的 VPC 内 MemoraNexus 端点。

## 第 3 步：将内存集成到您的运行时中
```python
from memoranexus_agentcore import MemoraNexusRuntimeAdapter, TurnContext

adapter = MemoraNexusRuntimeAdapter(agent_name="support-agent")

async def handler(event: dict) -> dict:
    context = TurnContext(
        runtime_session_id=event["sessionId"],
        user_id=event["userId"],
        agent_name="support-agent",
        tenant_id=event.get("tenantId"),
        request_id=event.get("requestId"),
    )

    result = await adapter.run_turn(
        context=context,
        payload={"prompt": event["prompt"]},
        agent_callable=run_my_agent,
    )
    return result
```
默认银行格式遵循 `tenant:{tenant_id}:user:{user_id}:agent:{agent_name}`。这正是您希望在 Runtime 会话更迭中实现持久化内存所需要的。

## 第 4 步：选择合适的银行策略

不要将内存键值关联到 `runtimeSessionId`。该 ID 是临时的，会立即导致内存碎片化。请使用跨会话保持稳定的身份标识，例如“租户 + 用户 + 代理名称”。如果多个代理人格共享同一个账户，请为每个代理人格分配其专属后缀，以确保内存的一致性。

## 第 5 步：验证内存是否正常工作

1. 为测试用户运行一轮对话，并存储偏好设置或账户详情。
2. 为该同一用户触发另一个 Runtime 会话。
3. 询问之前的详情，并确认适配器在代理回答之前已将其召回。
4. 对第二个用户重复此测试，以确认银行之间保持隔离。

如果第二次运行能够引用第一次运行中的详情，则说明您的设置正在正常工作。如果无法引用，请开启调试日志，检查配置的银行 ID，并确认 `retain` 调用确实已完成。

## 常见错误

- 使用不可信的客户提供的标识符，这可能导致不同用户之间的内存混淆
- 将银行键值关联到 `runtimeSessionId`，这会因设计原因破坏连续性
- 在所有情况下都开启 `reflect` 模式，而对于大多数轮次而言，`recall` 模式速度更快且更简单

## 常见问题

### 为什么我应该避免使用 runtimeSessionId 进行内存存储？

因为 AgentCore Runtime 会话是临时的。与该 ID 绑定的内存银行会随着您试图摆脱的会话模式一同消亡。

### 何时应该使用 reflect 模式？

仅在更复杂的推理步骤中选择性使用 reflect 模式。对于正常轮次，请保持在 recall 模式以降低延迟。

### 保留操作可以在后台运行吗？

可以。集成支持异步保留（async retention），因此用户轮次不必等待 `retain` 完成。

## 后续步骤

- 如果您希望使用托管内存后端，请从 MemoraNexus Cloud（未配置的管理服务）开始
- 阅读 [MemoraNexus 完整文档](/)
- 参考 [快速入门指南](/developer/api/quickstart)
- 查阅 [MemoraNexus 的 recall API](/developer/api/recall)
- 查阅 [MemoraNexus 的 retain API](/developer/api/retain)
- 对比 [Agno 持久化内存](/sdks/integrations/agno) 中的相关工作流程
