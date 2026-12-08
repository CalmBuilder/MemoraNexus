---
sidebar_position: 6
---

> **包可用性：** 目前未发布带有 MemoraNexus 品牌标识的包。本页面上的包管理器安装命令仅为历史示例，在配置好可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

# 基于 MemoraNexus Memory 的健身教练


:::tip 运行此笔记本
此食谱可作为交互式 Jupyter 笔记本使用。
**在 GitHub 中打开 →** （发行版源未配置）
:::


一款个性化的健身助手，可跟踪您的锻炼、饮食、恢复情况和长期进展，从而提供上下文相关的建议。

## 功能特性
- 记录包含动作和重量的锻炼会话
- 跟踪膳食和饮食偏好
- 监控恢复和睡眠模式
- 提供个性化的训练建议

## 前提条件
- OpenAI API 密钥
- 通过 Docker 在本地运行的 MemoraNexus（请参阅下方的设置说明）

## 在本地启动 MemoraNexus

在运行此笔记本之前，请在终端中启动 MemoraNexus：

```bash
export OPENAI_API_KEY="your-openai-api-key"

# Requires a locally built memoranexus:local image; no public image is configured.
docker run --rm -it --pull never -p 8888:8888 -p 9999:9999 \
  -e MEMORANEXUS_API_LLM_API_KEY=$OPENAI_API_KEY \
  -e MEMORANEXUS_API_LLM_MODEL=gpt-4o-mini \
  -v $HOME/.memoranexus-docker:/home/memoranexus/.pg0 \
  memoranexus:local
```

## 1. 安装依赖项


```python
!pip install -q memoranexus-sdk openai nest-asyncio
```

## 2. 配置 OpenAI API 密钥

在提示时输入您的 OpenAI API 密钥（MemoraNexus 和演示均会使用）。


```python
import getpass
import os

# Set OpenAI API key (used by both MemoraNexus and the demo)
if not os.getenv("OPENAI_API_KEY"):
    os.environ["OPENAI_API_KEY"] = getpass.getpass("Enter your OpenAI API key: ")

print("API key configured!")
```

## 3. 初始化客户端


```python
import nest_asyncio
nest_asyncio.apply()

from datetime import datetime
from openai import OpenAI
from memoranexus_client import MemoraNexus

# Initialize MemoraNexus client (connects to local Docker instance)
memoranexus = MemoraNexus(
    base_url=os.getenv("MEMORANEXUS_BASE_URL", "http://localhost:8888"),
)

openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

USER_ID = "fitness-user-demo"

print("Clients initialized!")
```

## 4. 定义辅助函数


```python
def log_workout(workout_details: str) -> str:
    """Log a workout session with timestamp."""
    today = datetime.now().strftime("%B %d, %Y")
    memoranexus.retain(
        bank_id=USER_ID,
        content=f"{today} - WORKOUT LOG: {workout_details}",
        metadata={"category": "workout", "date": today},
    )
    return f"Logged workout for {today}: {workout_details}"


def log_meal(meal_details: str) -> str:
    """Log a meal with timestamp."""
    today = datetime.now().strftime("%B %d, %Y")
    memoranexus.retain(
        bank_id=USER_ID,
        content=f"{today} - MEAL LOG: {meal_details}",
        metadata={"category": "nutrition", "date": today},
    )
    return f"Logged meal for {today}: {meal_details}"


def log_recovery(recovery_details: str) -> str:
    """Log recovery information (sleep, soreness, etc.)."""
    today = datetime.now().strftime("%B %d, %Y")
    memoranexus.retain(
        bank_id=USER_ID,
        content=f"{today} - RECOVERY LOG: {recovery_details}",
        metadata={"category": "recovery", "date": today},
    )
    return f"Logged recovery for {today}: {recovery_details}"


def store_user_profile(profile_info: str) -> str:
    """Store user profile information."""
    memoranexus.retain(
        bank_id=USER_ID,
        content=f"USER PROFILE: {profile_info}",
        metadata={"category": "profile"},
    )
    return f"Stored profile info: {profile_info}"


def fitness_coach(user_query: str) -> str:
    """Get personalized fitness advice based on query and user history."""
    memories = memoranexus.recall(
        bank_id=USER_ID,
        query=f"fitness workout diet recovery goals {user_query}",
        budget="high",
    )

    memory_context = ""
    if memories and memories.results:
        memory_context = "\n".join(f"- {m.text}" for m in memories.results[:10])

    system_prompt = f"""You are a knowledgeable and supportive fitness coach.
You have access to the user's workout history, diet logs, recovery notes, and personal profile.

What you know about this user:
{memory_context if memory_context else "No history recorded yet."}

Provide personalized, actionable advice based on their:
- Training history and progress
- Dietary preferences and restrictions
- Recovery patterns
- Personal goals

Be encouraging but realistic. Reference their specific history when relevant."""

    response = openai_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_query},
        ],
        temperature=0.7,
        max_tokens=600,
    )

    advice = response.choices[0].message.content

    memoranexus.retain(
        bank_id=USER_ID,
        content=f"User asked: {user_query}\nCoach advised: {advice[:200]}...",
        metadata={"category": "coaching"},
    )

    return advice


def get_progress_report() -> str:
    """Generate a progress report based on workout history."""
    report = memoranexus.reflect(
        bank_id=USER_ID,
        query="""Analyze this user's fitness journey:
        1. How consistent have they been with workouts?
        2. What progress have they made (weight lifted, exercises)?
        3. How is their recovery and sleep?
        4. What dietary patterns do you notice?
        5. What should they focus on next?""",
        budget="high",
    )
    return report.text if hasattr(report, 'text') else str(report)

print("Helper functions defined!")
```

## 5. 设置用户档案


```python
print("Setting up user profile...")

profile_data = [
    "Name: Anish, Age: 26, Height: 5'10\", Weight: 72kg",
    "Goal: Building lean muscle, started gym 6 months ago",
    "Routine: Push-pull-legs split, 5x per week",
    "Rest days: Wednesday and Sunday",
    "Dietary restriction: Mild lactose intolerance, uses almond milk",
    "Health note: Occasional knee pain, avoids deep squats",
    "Supplements: Whey protein (lactose-free), magnesium",
    "Sleep: Aims for 7+ hours, performance drops under 6 hours",
]

for info in profile_data:
    store_user_profile(info)
    print(f"  Stored: {info[:50]}...")
```

## 6. 记录锻炼历史


```python
print("Logging workout history...")

workouts = [
    "Push day: Bench press 3x8 @ 60kg, overhead press 4x12, tricep dips 3x10. Felt strong.",
    "Pull day: Deadlift 3x5 @ 80kg, barbell rows 4x10, bicep curls 3x12. Good session.",
    "Leg day: Leg press 4x12, hamstring curls 3x12, glute bridges 3x15. Knee felt okay.",
]

for workout in workouts:
    print(f"  {log_workout(workout)[:60]}...")

print("\nLogging recent meals...")
meals = [
    "Post-workout: Whey shake with almond milk, banana, oats",
    "Dinner: Grilled chicken, brown rice, steamed vegetables",
    "Snack: Greek yogurt (lactose-free) with berries",
]

for meal in meals:
    print(f"  {log_meal(meal)[:60]}...")

print("\nLogging recovery notes...")
recovery = [
    "Slept 7.5 hours, feeling well rested",
    "Some DOMS in legs from yesterday, using turmeric milk",
]

for note in recovery:
    print(f"  {log_recovery(note)[:60]}...")
```

## 7. 与您的健身教练对话


```python
import time

print("=" * 60)
print("  Talking to your fitness coach...")
print("=" * 60)

queries = [
    "How much was I lifting for bench press recently?",
    "I slept poorly last night (only 5 hours). What should I do for today's workout?",
    "Suggest a post-workout meal that works with my dietary restrictions.",
    "My knee has been bothering me more. Any exercise modifications?",
]

for query in queries:
    print(f"\nUser: {query}")
    print("-" * 40)
    response = fitness_coach(query)
    print(f"Coach: {response}")
    time.sleep(1)
```

## 8. 生成进度报告


```python
print("=" * 60)
print("  Progress Report")
print("=" * 60)
print(get_progress_report())
```

## 9. 尝试您自己的查询


```python
your_query = "What exercises should I do today?"  # Change this!

print(f"You: {your_query}")
print("-" * 40)
print(f"Coach: {fitness_coach(your_query)}")
```

## 10. 清理


```python
memoranexus.close()
print("Client connection closed.")
```
