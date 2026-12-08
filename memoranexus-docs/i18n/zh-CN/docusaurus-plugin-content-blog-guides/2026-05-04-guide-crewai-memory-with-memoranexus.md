---
title: "指南：使用 MemoraNexus 添加 CrewAI 持久内存"
authors: [benfrank241]
date: 2026-05-04T15:00:00Z
tags: [how-to, crewai, multi-agent, memory]
description: "使用ExternalMemory、MemoraNexusStorage 和可选的每个代理库将CrewAI 持久内存添加到MemoraNexus，以便在早期工作的基础上重复运行。"
image: /img/guides/guide-crewai-memory-with-memoranexus-brand.svg
hide_table_of_contents: true
---

> **API 令牌示例：** `YOUR_API_TOKEN` 是服务器运营商仅在需要身份验证时提供的令牌的占位符；默认本地服务器没有账号认证。


> **软件包可用性：** MemoraNexus 品牌软件包当前尚未发布。此页面上的程序包管理器安装命令是历史示例，在配置受信任版本之前不应运行。使用此存储库中的源；在支持的 Linux 系统上，使用 `./app.sh start` 从存储库根目录启动服务器。单独的集成需要单独的验证。

> **部署通知：** 未配置MemoraNexus托管云、注册页面、公共包注册表或托管推理端点。下面的任何云注册、定价、托管 API 密钥或目录发布说明都描述了未经验证的历史工作流程。使用您操作的服务器和凭据。


![指南：使用 MemoraNexus 添加 CrewAI 持久内存](/img/guides/guide-crewai-memory-with-memoranexus-brand.svg)

如果您想要**CrewAI与MemoraNexus**一起使用持久内存，最简洁的方法是将`MemoraNexusStorage`插入CrewAI的`ExternalMemory`接口，并让CrewAI在任务之前搜索内存，而MemoraNexus在任务完成后存储任务输出。这给了经常性工作人员真正的连续性，而不是把每次开球都当作一张白纸。

这对于随着时间的推移重复相同工作的研究、规划和操作人员特别有用。 MemoraNexus 保留了早期运行中的事实、实体和关系，因此以后的运行可以基于工作人员已经学到的知识。

如果您希望在工作时打开底层参考，请保留[CrewAI集成文档](/sdks/integrations/crewai)、[文档主页](/)、[快速入门指南](/developer/api/quickstart)、[MemoraNexus的recall API](/developer/api/recall)，以及附近的[MemoraNexus的retainAPI](/developer/api/retain)。

<!-- truncate -->

> **快速回答**
>
> 1。安装CrewAI集成或插件。
> 2。将其指向MemoraNexus Cloud或本地MemoraNexusAPI。
> 3。使用稳定的 Bank ID 将内存连接到您的 CrewAI 运行时。
> 4。存储一个偏好或项目事实，然后开始新的运行。
> 5。确认 recall 自动恢复之前的上下文。

## 为什么这个设置有效

CrewAI已经通过`ExternalMemory`公开了存储边界，因此集成简单且可预测。 `search()` 映射到 MemoraNexus recall，`save()` 映射到 retain，可选的每个代理银行可让您决定应在工作人员之间共享多少内存。

## 先决条件

已安装- CrewAI，并且有一支可以端到端运行的人员
已安装- Python和`memoranexus-crewai`
- 清晰的内存计划，一个共享的机组人员库或每个代理库独立

## 第 1 步：安装集成

```bash
pip install memoranexus-crewai
```

## 第 2 步：将 CrewAI 连接到 MemoraNexus

> **部署：** 未配置 MemoraNexus 托管服务或注册。使用您运营的服务器。

```python
from memoranexus_crewai import configure

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",  # or set MEMORANEXUS_API_KEY env var
    budget="mid",
    max_tokens=4096,
)
```

如果您在本地自行托管 MemoraNexus，请将 API URL 替换为 `http://localhost:8888` 并删除 `api_key`。

## 第 3 步：将内存连接到运行时

```python
from crewai.memory.external.external_memory import ExternalMemory
from crewai import Agent, Crew, Task
from memoranexus_crewai import MemoraNexusStorage

crew = Crew(
    agents=[Agent(role="Researcher", goal="Find information", backstory="...")],
    tasks=[Task(description="Research AI trends", expected_output="Report")],
    external_memory=ExternalMemory(
        storage=MemoraNexusStorage(bank_id="my-crew")
    ),
)

crew.kickoff()
```

如果您想要对内存进行显式推理，请将 `MemoraNexusReflectTool` 添加到需要它的代理中。当工作人员在计划新步骤之前需要合成记忆时，这非常有用。

## 第四步：选择正确的银行策略

如果代理就同一交付成果进行协作，请从一个共享的机组人员库开始。当每个角色应该 retain 拥有自己较窄的记忆时，例如当研究人员和作家不应该混合所有保留的细节时，请打开`per_agent_banks=True`。共享内存更有利于协调，隔离内存更有利于专业化。

## 第 5 步：验证内存是否正常工作

1. 运行一个团队一次，并让它产生包含令人难忘的事实或决定的输出。
2. 再次让同一批人员执行相关任务。
3. 检查工作人员是否在没有手动提醒的情况下回忆起之前的输出或偏好。
4. 如果您启用了每个代理银行，请仔细检查行为，因为自动任务启动搜索默认情况下仍会查询基础银行。

如果第二次运行可以回答第一次运行的详细信息，则您的设置正在运行。如果不能，请打开调试日志记录，检查配置的 Bank ID，并确认 retain 调用实际完成。

## 常见错误

当 CrewAI 不将代理传递到 `search()` 时，- 期望每个代理搜索隔离，而不创建单独的存储实例
- 使用过于模糊的银行任务无法很好地指导内存提取
- 使用不同的银行 ID 测试第二次运行并假设 recall 已损坏

## 常见问题解答

### 每个CrewAI代理可以有自己的银行吗？

是的。如果您想要更精细的控制，请设置 `per_agent_banks=True` 或提供自定义 `bank_resolver`。

### CrewAI自动存储什么？

CrewAI 在任务完成后调用 `save()`，MemoraNexus 集成会保留该输出以供将来的 recall 使用。

### 什么时候应该添加reflect工具？

当代理需要内存的合成视图而不是原始 recall 结果时使用它。

## 后续步骤

如果您想要托管内存后端，请从- 开始MemoraNexus Cloud（未配置托管服务）
- 阅读[完整的MemoraNexus文档](/)
- 按照[快速入门指南](/developer/api/quickstart)
- 回顾[MemoraNexus的recallAPI](/developer/api/recall)
- 回顾[MemoraNexus的retainAPI](/developer/api/retain)
- 比较AI编码代理团队共享内存中的相关工作流程（历史页面不可用）
