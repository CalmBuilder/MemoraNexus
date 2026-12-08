---
sidebar_position: 6
---

# CrewAI + MemoraNexus 记忆 {#crewai--memoranexus-memory}


:::warning 历史示例：应用源码未提供
本仓库不包含这个独立应用，也没有配置外部示例仓库。下方命令、输出和效果是历史资料，不能直接从当前源码目录运行，本次也未完成端到端验证。部分命令使用固定记忆库 ID 或可能覆盖本地文件，模型调用可能产生费用；记忆库名称和标签不能代替身份认证或授权。历史 Docker 端口映射可能将服务暴露到网络，应配置认证并限制访问。相关适配器源码可能仍在本仓库。

如需使用当前项目进行 API 实操，请查看[业务场景与使用示例](/developer/business-scenarios)和 [API 快速开始](/developer/api/quickstart)。
:::


为您的 CrewAI 智能体团队提供持久的长期记忆。多次运行一个智能体团队，观察它如何在之前运行所学的基础上进行构建。

## 此演示内容 {#what-this-demonstrates}

- **即插即用记忆后端** 通过 CrewAI `memoranexus-crewai`
- **跨运行持久记忆** \- 团队记住先前的研究
- **Reflect 工具** \- 智能体明确推理过去的记忆
- **记忆库任务** \- 指导 MemoraNexus 如何组织记忆

## 架构 {#architecture}

```
Run 1: "Research Rust benefits"
    │
    ├─ Researcher agent ──► MemoraNexus reflect (no prior memories)
    │                        ──► produces research findings
    ├─ Writer agent ────────► summarizes findings
    │
    └─ CrewAI auto-stores task outputs to MemoraNexus
                    │
Run 2: "Compare Rust with Go"
    │
    ├─ Researcher agent ──► MemoraNexus reflect (recalls Rust research!)
    │                        ──► builds on prior knowledge
    ├─ Writer agent ────────► writes comparative summary
    │
    └─ Memories accumulate across runs
```

## 前提条件 {#prerequisites}

1. **MemoraNexus 运行中**

   ```bash
   export OPENAI_API_KEY=your-key

   # Requires a locally built memoranexus:local image; no public image is configured.
   docker run --rm -it --pull never -p 8888:8888 -p 9999:9999 \
     -e MEMORANEXUS_API_LLM_API_KEY=$OPENAI_API_KEY \
     -e MEMORANEXUS_API_LLM_MODEL=o3-mini \
     -v $HOME/.memoranexus-docker:/home/memoranexus/.pg0 \
     memoranexus:local
   ```

2. **OpenAI API 密钥** （用于 CrewAI 的 LLM）

   ```bash
   export OPENAI_API_KEY=your-key
   ```

3. **安装依赖项**

   ```bash
   cd applications/crewai-memory
   pip install -r requirements.txt
   ```

   > **注意：**本项目尚未配置可信的公开 PyPI 仓库，可查看 [CrewAI 适配器源码](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/crewai)并按当前部署方式验证安装。

## 快速入门 {#quick-start}

> 历史 `--reset` 操作可能删除记忆库；不要对需要保留的数据运行。

```bash
# First run - the crew has no memories yet
python research_crew.py "What are the benefits of Rust?"

# Second run - the crew remembers the Rust research
python research_crew.py "Compare Rust with Go"

# Third run - the crew has context from both prior runs
python research_crew.py "Which language should I pick for a CLI tool?"

# Reset memory and start fresh
python research_crew.py --reset
```

## 工作原理 {#how-it-works}

### 1.配置 MemoraNexus {#1-configure-memoranexus}

```python
from memoranexus_crewai import configure, MemoraNexusStorage

configure(memoranexus_api_url="http://localhost:8888", verbose=True)

storage = MemoraNexusStorage(
    bank_id="research-crew",
    mission="Track technology research findings, comparisons, and recommendations.",
)
```

### 2.添加 Reflect 工具 {#2-add-the-reflect-tool}

`MemoraNexusReflectTool` 允许智能体通过结合记忆库思维倾向的归纳回答显式查询其记忆：

```python
from memoranexus_crewai import MemoraNexusReflectTool

reflect_tool = MemoraNexusReflectTool(bank_id="research-crew", budget="mid")

researcher = Agent(
    role="Researcher",
    goal="Research topics thoroughly",
    backstory="Always use memoranexus_reflect to check what you already know.",
    tools=[reflect_tool],
)
```

### 3.连接 Crew {#3-wire-up-the-crew}

```python
from crewai.memory.external.external_memory import ExternalMemory

crew = Crew(
    agents=[researcher, writer],
    tasks=[research_task, summary_task],
    external_memory=ExternalMemory(storage=storage),
)

crew.kickoff()
```

CrewAI 自动执行以下操作：
- **查询记忆** 在每个任务开始时
- **存储任务输出** 在每个任务完成后

## 核心文件 {#core-files}

| 文件 | 描述 |
|------|-------------|
| `research_crew.py` | 包含 Researcher 和 Writer 智能体的完整工作示例 |
| `requirements.txt` | Python 依赖项 |

## 自定义 {#customization}

### 各智能体记忆库 {#per-agent-memory-banks}

为每个智能体提供隔离的记忆：

```python
storage = MemoraNexusStorage(
    bank_id="my-crew",
    per_agent_banks=True,  # "my-crew-researcher", "my-crew-writer"
)
```

### 自定义记忆库解析器 {#custom-bank-resolver}

完全控制记忆库命名：

```python
storage = MemoraNexusStorage(
    bank_id="my-crew",
    bank_resolver=lambda base, agent: f"{base}-{agent.lower()}" if agent else base,
)
```

### 配置选项 {#configuration-options}

| 参数 | 默认 | 描述 |
|-----------|---------|-------------|
| `bank_id` | （必填） | 记忆库标识符 |
| `mission` | `None` | 指导 MemoraNexus 如何组织记忆 |
| `budget` | `"mid"` | Recall 预算：低/mid/high |
| `max_tokens` | `4096` | 召回结果的目标 token 预算；首项可能超过 |
| `per_agent_banks` | `False` | 按智能体隔离记忆 |
| `tags` | `None` | 存储时应用的标签 |
| `verbose` | `False` | 启用日志记录 |

参见 [memoranexus-crewai 文档](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/crewai) 以获取完整的 API 参考。

## 常见问题 {#common-issues}

**“连接被拒绝”**
- 确保 MemoraNexus 正在运行 `localhost:8888`

**"OPENAI_API_KEY 未设置"**
```bash
export OPENAI_API_KEY=your-key
```

**"没有名为 'memoranexus_crewai' 的模块"**
```bash
pip install -r requirements.txt
```

---

**构建于：**
- [CrewAI](https://crewai.com) \- 多智能体编排
- [memoranexus-crewai](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/crewai) \- MemoraNexus 的 CrewAI 存储后端
- [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) \- AI 智能体的长期记忆
