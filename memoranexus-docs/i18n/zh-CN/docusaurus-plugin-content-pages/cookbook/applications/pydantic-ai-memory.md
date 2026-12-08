---
sidebar_position: 12
---

# Pydantic AI + MemoraNexus 记忆 {#pydantic-ai--memoranexus-memory}


:::warning 历史示例：应用源码未提供
本仓库不包含这个独立应用，也没有配置外部示例仓库。下方命令、输出和效果是历史资料，不能直接从当前源码目录运行，本次也未完成端到端验证。部分命令使用固定记忆库 ID 或可能覆盖本地文件，模型调用可能产生费用；记忆库名称和标签不能代替身份认证或授权。历史 Docker 端口映射可能将服务暴露到网络，应配置认证并限制访问。相关适配器源码可能仍在本仓库。

如需使用当前项目进行 API 实操，请查看[业务场景与使用示例](/developer/business-scenarios)和 [API 快速开始](/developer/api/quickstart)。
:::


为您的 Pydantic AI 智能体提供持久化的长期记忆。与助手进行多次对话，观察它如何记住您在之前会话中告诉它的内容。

## 此演示内容 {#what-this-demonstrates}

- **记忆工具** ——通过 `create_memoranexus_tools()`
- **自动注入的上下文** — 每次运行中的相关记忆通过 `memory_instructions()`
- **跨会话的持久记忆** — 智能体在脚本运行之间保持记忆
- **交互式聊天循环** 复用消息历史

## 架构 {#architecture}

```
Session 1:
    You: "I'm a Python developer working on a FastAPI project"
    │
    ├─ memory_instructions() ──► recalls prior context (empty on first run)
    ├─ Agent decides to call memoranexus_retain ──► stores the fact
    └─ Agent responds with acknowledgement

Session 2:
    You: "What do you know about me?"
    │
    ├─ memory_instructions() ──► injects "User is a Python developer..."
    ├─ Agent calls memoranexus_recall ──► finds stored facts
    └─ Agent responds with everything it remembers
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

2. **OpenAI API 键** （用于 Pydantic AI 的 LLM）

   ```bash
   export OPENAI_API_KEY=your-key
   ```

3. **安装依赖项**

   ```bash
   cd applications/pydantic-ai-memory
   pip install -r requirements.txt
   ```

## 快速入门 {#quick-start}

### 交互式聊天 {#interactive-chat}

```bash
python personal_assistant.py
```

示例会话：

```
Personal assistant ready (bank: personal-assistant)
Type 'quit' or 'exit' to stop.

You: I'm a Python developer and I love hiking on weekends
Assistant: I've noted that! You're a Python developer who enjoys weekend hiking.

You: What do you know about me?
Assistant: From my memory, I know that you're a Python developer and you
love hiking on weekends.

You: quit
```

再次运行 — 智能体仍然记得：

```
You: What are my hobbies?
Assistant: Based on my memories, you enjoy hiking on weekends!
```

### 单次查询 {#single-query}

```bash
python personal_assistant.py "What do you remember about my preferences?"
```

### 重置记忆 {#reset-memory}

> 历史重置命令可能删除数据，其实现未随本项目提供；不要对需要保留的记忆库运行。

```bash
python personal_assistant.py --reset
```

## 工作原理 {#how-it-works}

### 1.创建 MemoraNexus 客户端 {#1-create-a-memoranexus-client}

```python
from memoranexus_client import MemoraNexus

client = MemoraNexus(base_url="http://localhost:8888")
```

### 2.创建记忆工具 {#2-create-memory-tools}

`create_memoranexus_tools()`返回 Pydantic AI `Tool` 实例，供智能体调用：

```python
from memoranexus_pydantic_ai import create_memoranexus_tools

tools = create_memoranexus_tools(client=client, bank_id="personal-assistant")
# Returns: [memoranexus_retain, memoranexus_recall, memoranexus_reflect]
```

### 3. 添加记忆指令 {#3-add-memory-instructions}

`memory_instructions()` 返回一个异步可调用对象，该对象在每次运行时自动召回相关记忆并将其注入系统提示中：

```python
from memoranexus_pydantic_ai import memory_instructions

instructions_fn = memory_instructions(
    client=client,
    bank_id="personal-assistant",
    query="important context about the user",
    max_results=5,
)
```

### 4. 连接智能体 {#4-wire-up-the-agent}

```python
from pydantic_ai import Agent

agent = Agent(
    "openai:gpt-4o-mini",
    system_prompt="You are a helpful assistant with long-term memory...",
    tools=tools,
    instructions=[instructions_fn],
)

result = await agent.run("What do you know about me?")
```

## 核心文件 {#core-files}

| 文件 | 描述 |
|------|-------------|
| `personal_assistant.py` | 包含交互式聊天和单查询模式的完整工作示例 |
| `requirements.txt` | Python 依赖项 |

## 自定义 {#customization}

### 仅使用工具（无自动注入） {#use-only-tools-no-auto-injection}

让智能体自行决定何时搜索记忆，而非始终注入上下文：

```python
agent = Agent(
    "openai:gpt-4o-mini",
    tools=create_memoranexus_tools(client=client, bank_id="my-bank"),
)
```

### 仅使用指令（无工具） {#use-only-instructions-no-tools}

在不提供显式 retain/recall/reflect 工具的情况下自动注入记忆

```python
agent = Agent(
    "openai:gpt-4o-mini",
    instructions=[memory_instructions(client=client, bank_id="my-bank")],
)
```

### 选择特定工具 {#select-specific-tools}

```python
tools = create_memoranexus_tools(
    client=client,
    bank_id="my-bank",
    include_retain=True,
    include_recall=True,
    include_reflect=False,  # Omit reflect
)
```

### 使用不同的模型 {#use-a-different-model}

可根据实际供应商支持情况选择 [Pydantic AI 模型](https://ai.pydantic.dev/models/)。

```python
agent = Agent(
    "anthropic:claude-sonnet-4-20250514",
    tools=create_memoranexus_tools(client=client, bank_id="my-bank"),
)
```

## 常见问题 {#common-issues}

**“连接被拒绝”**
- 确保 MemoraNexus 正在运行 `localhost:8888`

**"OPENAI_API_KEY 未设置"**
```bash
export OPENAI_API_KEY=your-key
```

**"未找到模块 'memoranexus_pydantic_ai'"**
```bash
pip install -r requirements.txt
```

---

**构建于：**
- [Pydantic AI](https://ai.pydantic.dev) \- 类型安全的 AI 智能体框架
- [memoranexus-pydantic-ai](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/pydantic-ai) \- MemoraNexus 用于 Pydantic 的记忆工具 AI
- [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) \- AI 智能体的长期记忆
