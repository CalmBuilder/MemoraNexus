---
sidebar_position: 5
title: "CrewAI 持久记忆 | MemoraNexus 集成"
description: "通过存储适配器和反思工具，将 CrewAI 智能体连接到 MemoraNexus 记忆。"
---

> **软件包状态：**[GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 包含 Python wheel 和源码包。本项目尚未配置可信的公开 PyPI 或 npm 仓库。使用包管理器安装示例可能需要自行配置可信软件源，或在本地构建产物并准备其依赖。在受支持的 Linux 系统上，可在源码仓库根目录运行 `./app.sh start` 启动服务。各集成的可用性仍需分别验证。

> **部署说明：**本项目尚未配置托管云服务、注册页面、公开软件包仓库或托管模型端点。涉及云服务注册、价格、托管 API 密钥或插件目录发布的内容属于尚未验证的历史流程。请使用自行管理的服务和凭证。

> **API 令牌示例：**只有在部署要求认证时，才需要将 `YOUR_API_TOKEN` 替换为运维人员提供的令牌。默认本地服务没有账号认证。

# CrewAI {#crewai}

通过 [CrewAI](https://github.com/crewAIInc/crewAI) 为智能体团队接入 MemoraNexus 持久记忆，可利用事实提取、实体关联和时间信息。

[查看更新日志 →](/changelog/integrations/crewai)

## 功能 {#features}

- **存储后端：**为 `ExternalMemory` 实现 CrewAI 的 `Storage` 接口。
- **存储接口：**CrewAI 可以调用适配器保存和搜索记忆。
- **按智能体选择库：**可为不同智能体指定独立的记忆库。
- **反思工具：**智能体可显式调用反思工具，根据记忆生成综合回答。
- **统一配置：**配置一次，在不同位置使用。

## 安装 {#installation}

以下是包管理器安装示例；本项目未配置可信的公开 PyPI 仓库，运行前需要准备可用的软件源或本地构建产物及依赖。

```bash
pip install memoranexus-crewai
```

## 快速入门 {#quick-start}

:::note 部署前提
本项目没有配置托管服务或注册页面。请使用自行运行的服务及其实际配置的凭证。
:::

```python
from memoranexus_crewai import configure, MemoraNexusStorage
from crewai.memory.external.external_memory import ExternalMemory
from crewai import Agent, Crew, Task

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",  # or set MEMORANEXUS_API_KEY env var
)

crew = Crew(
    agents=[Agent(role="Researcher", goal="Find information", backstory="...")],
    tasks=[Task(description="Research AI trends", expected_output="Report")],
    external_memory=ExternalMemory(
        storage=MemoraNexusStorage(bank_id="my-crew")
    ),
)

crew.kickoff()
```

当所安装的 CrewAI 版本调用存储适配器时，`search()` 用于查询记忆，`save()` 用于保存内容。请在自己的应用中验证实际调用流程；数据的持久化取决于 MemoraNexus 的部署。下方固定 ID 仅作示例，试用时请在隔离测试服务上使用唯一记忆库，并另外验证访问权限。

### 自托管（本地开发） {#self-hosting-local-development}

在源码目录使用 `./app.sh start` 启动本地服务后，配置当前进程可访问的 API 地址：

```python
configure(memoranexus_api_url="http://localhost:8888")
```

自托管步骤参见[安装指南](/developer/installation)。

## 工作方式 {#how-it-works}

集成将 CrewAI 的三个 `Storage` 方法映射为 MemoraNexus API：

| CrewAI | MemoraNexus | 作用 |
|--------|-------------|------|
| `save(value, metadata, agent)` | `retain(bank_id, content, ...)` | 保存任务输出；按服务配置从文本中提取事实、实体和关系。 |
| `search(query, limit)` | `recall(bank_id, query, ...)` | 根据查询召回记忆，可使用语义、关键词、图检索及重排序等能力。 |
| `reset()` | `delete_bank(bank_id)` | 删除基础记忆库；若设置了任务说明，会尝试按该说明重建。 |

`search()` 和 `save()` 的调用时机由所安装的 CrewAI 版本决定，应在应用中验证。**`reset()` 会删除基础库及其中的事实等数据**，不会自动删除为各智能体派生的库；失败时仅记录日志而不抛出，因此不能仅凭调用返回就认定清理成功。

## 配置选项 {#configuration-options}

```python
from memoranexus_crewai import configure

configure(
    memoranexus_api_url="http://localhost:8888",  # local example; use an address reachable by this process
    api_key="your-api-key",                     # Or set MEMORANEXUS_API_KEY env var
    budget="mid",                               # Recall budget: "low", "mid", "high"
    max_tokens=4096,                            # Max tokens for recall results
    tags=["env:prod"],                          # Tags for stored memories
    recall_tags=["scope:global"],               # Tags to filter recall
    recall_tags_match="any",                    # Tag match: any/all/any_strict/all_strict
    verbose=True,                               # Enable logging
)
```

### 单个存储实例的覆盖设置 {#per-storage-overrides}

构造函数参数会覆盖全局配置：

```python
storage = MemoraNexusStorage(
    bank_id="my-crew",
    budget="high",
    max_tokens=8192,
    tags=["team:alpha"],
)
```

## 记忆库任务说明 {#bank-missions}

可以设置任务说明，引导 MemoraNexus 如何处理和组织记忆：

```python
storage = MemoraNexusStorage(
    bank_id="my-crew",
    mission="Track software architecture decisions, technical debt, and team preferences.",
)
```

## 按智能体使用记忆库 {#per-agent-memory-banks}

可以让不同智能体使用不同的记忆库；库名本身不是授权机制：

```python
storage = MemoraNexusStorage(
    bank_id="my-crew",
    per_agent_banks=True,
    # Researcher -> "my-crew-researcher"
    # Writer     -> "my-crew-writer"
)
```

也可以提供自定义库 ID 解析函数：

```python
storage = MemoraNexusStorage(
    bank_id="my-crew",
    bank_resolver=lambda base, agent: f"{base}-{agent.lower()}" if agent else base,
)
```

:::info
启用 `per_agent_banks=True` 时，任务开始阶段的自动 `search()` 查询基础库（共享上下文），因为 CrewAI 的 `search()` 方法不接收智能体参数。如果需要按智能体分别搜索，请为每个智能体创建独立的 `MemoraNexusStorage` 实例，并配置相应访问权限。
:::

## 反思工具 {#reflect-tool}

CrewAI 的存储接口只提供保存、搜索和重置。若希望智能体使用 MemoraNexus 的 `reflect` 综合记忆，可添加反思工具：

```python
from memoranexus_crewai import MemoraNexusReflectTool

reflect_tool = MemoraNexusReflectTool(
    bank_id="my-crew",
    budget="mid",
    reflect_context="You are helping a software team track decisions.",
)

agent = Agent(
    role="Analyst",
    goal="Analyze project history",
    backstory="...",
    tools=[reflect_tool],
)
```

调用该工具时，返回的是根据相关记忆综合生成的上下文回答，而不是原始事实片段列表。

## 完整示例 {#full-example}

下面的研究团队示例展示如何在多次运行之间使用记忆。执行前请将固定库 ID 换成隔离测试环境中的唯一 ID，并配置模型和认证：

```python
from memoranexus_crewai import configure, MemoraNexusStorage, MemoraNexusReflectTool
from crewai.memory.external.external_memory import ExternalMemory
from crewai import Agent, Crew, Task

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",
)

storage = MemoraNexusStorage(
    bank_id="research-crew",
    mission="Track technology research findings and comparisons.",
)

reflect_tool = MemoraNexusReflectTool(bank_id="research-crew", budget="mid")

researcher = Agent(
    role="Researcher",
    goal="Research topics, building on prior knowledge.",
    backstory="Before starting, use memoranexus_reflect to check what you already know.",
    tools=[reflect_tool],
)

writer = Agent(
    role="Writer",
    goal="Write summaries incorporating prior findings.",
    backstory="Use memoranexus_reflect to recall prior research.",
    tools=[reflect_tool],
)

crew = Crew(
    agents=[researcher, writer],
    tasks=[
        Task(description="Research the benefits of Rust", expected_output="Analysis", agent=researcher),
        Task(description="Write an executive summary", expected_output="Summary", agent=writer),
    ],
    external_memory=ExternalMemory(storage=storage),
)

# Run 1: researches Rust, stores findings
crew.kickoff()

# Run 2: recalls Rust research when comparing with Go
crew.tasks[0].description = "Compare Rust with Go"
crew.kickoff()
```

## API 参考 {#api-reference}

### 配置 {#configuration}

| 函数 | 作用 |
|------|------|
| `configure(...)` | 设置全局连接和默认配置 |
| `get_config()` | 获取当前配置 |
| `reset_config()` | 将配置重置为 `None` |

### 存储适配器 {#storage}

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `bank_id` | 必填 | MemoraNexus 记忆库 ID |
| `memoranexus_api_url` | 使用全局配置 | 覆盖 API 地址 |
| `api_key` | 使用全局配置 | 覆盖 API 密钥 |
| `budget` | `"mid"` | 召回预算（low/mid/high） |
| `max_tokens` | `4096` | 召回结果的最大 token 数 |
| `tags` | `None` | 保存时附加的标签 |
| `recall_tags` | `None` | 用于过滤召回结果的标签 |
| `recall_tags_match` | `"any"` | 标签匹配方式 |
| `per_agent_banks` | `False` | 是否按智能体使用不同的库 |
| `bank_resolver` | `None` | 自定义 `(bank_id, agent) -> bank_id` 解析函数 |
| `mission` | `None` | 用于记忆组织的任务说明 |
| `verbose` | `False` | 是否启用详细日志 |

### 反思工具 {#reflect-tool-1}

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `bank_id` | 必填 | MemoraNexus 记忆库 ID |
| `budget` | `"mid"` | 反思预算（low/mid/high） |
| `reflect_context` | `None` | 推理时使用的附加上下文 |
| `memoranexus_api_url` | 使用全局配置 | 覆盖 API 地址 |
| `api_key` | 使用全局配置 | 覆盖 API 密钥 |

## 环境要求 {#requirements}

- Python >= 3.10
- crewai >= 0.86.0, < 1.10
- 运行中的 MemoraNexus API 服务
