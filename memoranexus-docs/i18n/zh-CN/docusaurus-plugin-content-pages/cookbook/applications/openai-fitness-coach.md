---
sidebar_position: 11
---

# OpenAI 智能体 + MemoraNexus 记忆集成 {#openai-agent--memoranexus-memory-integration}


:::warning 历史示例
本仓库不包含健身教练应用源码，下列命令及外部 OpenAI 集成尚未验证，不能直接在本仓库运行。原说明中的 `/think`、`agent` 和 `opinion` 属于过时术语；请以当前 API 和[已验证业务场景](/developer/business-scenarios)为准。调用模型可能产生费用。
:::


一个健身教练示例，演示如何使用 **OpenAI Agents** 与 **MemoraNexus 作为记忆后端**.

## 此示例展示的内容 {#what-this-demonstrates}

本示例展示：

- **OpenAI 助手** 处理对话逻辑
- **MemoraNexus** 提供复杂的记忆存储与检索
- **函数调用** 将它们连接在一起
- **流式响应** 用于实时交互（默认启用）
- **双向记忆** \- 用户数据 和教练观察结果存储
- **后处理**：应用可以选择写入自己的观察结果
- **时间语义记忆** 通过功能工具查询
- **偏好上下文**：应用可以在回答时检索已记录的偏好
- **现实世界集成模式** 为 AI 代理添加记忆的方法

## 架构 {#architecture}

下图保留历史设计，不能作为当前 API 的接口约定。当前版本请通过 Retain 写入内容，并在 Recall 时使用受支持的记忆类型。

```
User: "I ran 5K today, don't like tempo runs"
    |
OpenAI Assistant
    |
Function Call: store_memory(workout + preference)
    |
MemoraNexus API (stores as world/agent)
    |
OpenAI Assistant: "What should I focus on?"
    |
Function Call: retrieve_memories("workouts and preferences")
    |
MemoraNexus API (returns workouts + preferences)
    |
OpenAI Assistant (analyzes, gives advice)
    |
Function Call: store_memory(advice as opinion)
    |
MemoraNexus API (stores coach's observation)
    |
Personalized Answer
```

## 与标准演示的关键区别 {#key-difference-from-standard-demo}

MemoraNexus 提供 Retain、Recall 和 Reflect API。应用可以直接调用，也可以将它们封装为外部智能体的工具。何时调用、访问授权和错误处理需要由应用负责，不能保证模型一定调用工具或遵守偏好。


## 快速入门 {#quick-start}

### 前置条件 {#prerequisites}

1. **OpenAI API 键**
   ```bash
   export OPENAI_API_KEY=your_openai_api_key
   ```

2. **MemoraNexus API 运行中**
   ```bash
   # Follow MemoraNexus setup instructions to start the API
   # Default: http://localhost:8888
   ```

3. **安装依赖项**
   ```bash
   pip install openai requests
   ```

### 运行对话演示 {#run-the-conversational-demo}

```bash
cd openai-fitness-coach
export OPENAI_API_KEY=your_key_here
python demo_conversational.py
```

演示展示：
1. **自然语言训练日志记录** \- 以对话方式告诉教练你做了什么
2. **偏好学习** \- 表达喜好和不喜欢的内容并观察教练的调整
3. **目标追踪** \- 设定目标，跟踪进度，实现里程碑
4. **双向记忆** \- 你的活动 和教练的建议都会被存储
5. **流式响应** \- 实时查看响应出现
6. **7 交互阶段** \- 从目标设定到成就认可

历史演示使用 `fitness-coach-demo` 标识符。名称本身不能实现访问隔离；自行实现时应使用一次性记忆库并在应用侧实施授权。

## 用法 {#usage}

### 与您的教练聊天 {#chat-with-your-coach}

**交互模式：**
```bash
python openai_coach.py
```

**单个问题：**
```bash
python openai_coach.py "What did I do for training this week?"
```

## 工作原理 {#how-it-works}

### 1. 记忆工具 (`memory_tools.py`) {#1-memory-tools-memory_toolspy}

定义 OpenAI 代理可调用函数工具：

```python
retrieve_memories(query, fact_types, top_k)
search_workouts(after_date, before_date, workout_type)
get_nutrition_summary(after_date, before_date)
get_user_goals()
get_coach_opinions(about)
```

每个函数调用 API 以获取 MemoraNexus 的相关记忆。

### 2.OpenAI 代理（`openai_coach.py`） {#2-openai-agent-openai_coachpy}

创建一个具有以下功能的 OpenAI 助手：
- 健身指导说明
- 访问记忆功能工具
- 对话管理

当您提问时：
1. 用户消息发送至 OpenAI 助手
2. 助手决定调用哪些记忆功能
3. 函数从 MemoraNexus 获取数据
4. 助手使用检索到的上下文生成响应

### 3. 函数调用流程 {#3-function-calling-flow}

```python
# User asks: "What did I run this week?"

# OpenAI Assistant decides to call:
search_workouts(
    after_date="2024-11-18",
    workout_type="running"
)

# Function retrieves from MemoraNexus:
{
  "results": [
    {"text": "User completed 45-minute cardio workout: running..."},
    {"text": "User completed 60-minute cardio workout: running..."}
  ]
}

# OpenAI Assistant generates response:
"This week you've done two runs: a 45-minute run on Monday
and a longer 60-minute run on Wednesday. Great consistency!"
```

## 示例问题 {#example-questions}

尝试提问：

```bash
python openai_coach.py "What does my training look like this week?"
python openai_coach.py "Based on my workouts, should I rest today?"
python openai_coach.py "How is my nutrition supporting my goals?"
python openai_coach.py "What's my progress toward my goal?"
python openai_coach.py "Compare my training this month to last month"
```

历史设计期望智能体执行以下步骤；实际行为取决于模型和工具配置：
1. 识别它需要哪些记忆
2. 调用适当的功能工具
3. 从 MemoraNexus 检索数据
4. 生成个性化响应

## 已检索的记忆类型 {#memory-types-retrieved}

当前 Recall 支持的类型为 `world`（事实）、`experience`（经历）和 `observation`（观察）。历史示例中的 `agent` 和 `opinion` 不是当前 Recall 的类型筛选值，请以 [Recall 文档](/developer/api/recall)为准。


## 自定义 {#customization}

### 添加新功能工具 {#add-new-function-tools}

编辑 `memory_tools.py` 以添加新功能：

```python
def get_weekly_summary(week_offset: int = 0):
    """Get a summary of a specific week."""
    # Implementation
    pass

# Add to MEMORY_TOOLS list
MEMORY_TOOLS.append({
    "type": "function",
    "function": {
        "name": "get_weekly_summary",
        "description": "Get training summary for a specific week",
        # ... parameters
    }
})

# Add to FUNCTION_MAP
FUNCTION_MAP["get_weekly_summary"] = get_weekly_summary
```

### 修改助手指令 {#modify-assistant-instructions}

编辑 `openai_coach.py` 以更改教练的性格或行为：

```python
assistant = client.beta.assistants.create(
    name="Your Custom Coach",
    instructions="Your custom instructions here...",
    model="gpt-4o-mini",
    tools=MEMORY_TOOLS
)
```

## 用例 {#use-cases}

此模式适用于任何需要记忆的应用程序：

1. **客户支持代理** \- 记住过去的对话和问题
2. **个人助理** \- 记住偏好、日程和过往决策
3. **教育导师** \- 跟踪随时间推移的学习进度
4. **健康教练** \- 监控习惯、进展和目标（如本例所示）
5. **销售助手** \- 记住客户互动和偏好

## 集成模式 {#integration-pattern}

**将 MemoraNexus 记忆添加到您自己的 OpenAI Agent：**

1. 定义调用 MemoraNexus API 的函数工具
2. 将它们注册到您的 OpenAI Assistant
3. 实现执行 MemoraNexus 查询的函数处理程序
4. 让 OpenAI Assistant 决定何时检索记忆

关键优势： **关注点分离**
- OpenAI = 对话逻辑
- MemoraNexus = 记忆存储、检索、时间查询、实体链接

## 何时使用此方案与标准 MemoraNexus {#when-to-use-this-vs-standard-memoranexus}

如果应用需要外部智能体负责对话和工具编排，可以将 MemoraNexus 接入该智能体；如果应用自行编排，也可以直接调用 Retain、Recall 和 Reflect。当前 API 没有历史示例所说的 `/think` 端点。


## 学习要点 {#learning-points}

运行此演示后，您将了解：

1. 如何为任何 OpenAI Agent 添加复杂的记忆功能
2. 函数调用如何连接大语言模型与记忆系统
3. 如何通过函数工具实现时间语义查询
4. LLM + 记忆集成现实世界模式

## 核心文件 {#core-files}

- `demo_conversational.py` \- 展示偏好学习和目标跟踪的对话演示
- `openai_coach.py` \- 具有流式处理和记忆集成的 OpenAI 助手包装器
- `memory_tools.py` \- 桥接至 MemoraNexus API 的功能调用工具
- `.openai_assistant_id` \- 已保存助手 ID（自动生成，gitignored）

## 常见问题 {#common-issues}

**"OPENAI_API_KEY 未设置"**
```bash
export OPENAI_API_KEY=your_api_key_here
```

**"未找到代理"**
- 这是已缺失的历史应用中的错误提示，不代表当前 MemoraNexus API 存在对应的 agent 对象。

**“连接被拒绝”**
- 确保 MemoraNexus API 正在 localhost:8888 上运行

## 后续步骤 {#next-steps}

1. 运行演示以查看其实际效果
2. 尝试与教练聊天： `python openai_coach.py`
3. 记录你自己的锻炼和饮食
4. 尝试不同的问题
5. 为你的用例添加自定义功能工具

---

**构建于：**
- OpenAI 助手 API
- MemoraNexus (时序-语义记忆)
- 用于集成的函数调用
