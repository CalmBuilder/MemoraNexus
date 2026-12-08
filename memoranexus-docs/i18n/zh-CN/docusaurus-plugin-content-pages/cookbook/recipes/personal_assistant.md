---
sidebar_position: 9
---

> **包可用性：** MemoraNexus 品牌的产品包目前尚未发布。本页面中的软件包管理器安装命令仅为历史示例，在配置了可信版本之前请勿运行。请使用本仓库中的源代码；在受支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

# 带有 MemoraNexus 记忆的个人 AI 助手


:::tip 运行此笔记本
此食谱可作为交互式 Jupyter 笔记本使用。
**在 GitHub 中打开 →**（发行版源未配置）
:::


一个通用的个人助手，能够记住您的偏好、日程安排、家庭信息、工作背景以及过往对话。

## 功能特性
- 记住家庭、工作和个人详细信息
- 跟踪偏好和习惯
- 协助进行日程安排和提醒
- 在跨对话中保持上下文连贯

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

在提示时输入您的 OpenAI API 密钥（MemoraNexus 和演示程序均会使用）。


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

USER_ID = "assistant-user-demo"

print("Clients initialized!")
```

## 4. 定义辅助函数


```python
def remember(info: str, category: str = "general") -> str:
    """Store information to remember."""
    today = datetime.now().strftime("%B %d, %Y")

    memoranexus.retain(
        bank_id=USER_ID,
        content=f"{today}: {info}",
        metadata={"category": category, "date": today},
    )

    return f"I'll remember: {info}"


def recall_context(query: str) -> str:
    """Recall relevant memories for context."""
    memories = memoranexus.recall(
        bank_id=USER_ID,
        query=query,
        budget="high",
    )

    if memories and memories.results:
        return "\n".join(f"- {m.text}" for m in memories.results[:8])
    return ""


def chat(user_message: str) -> str:
    """Chat with the personal assistant."""
    context = recall_context(user_message)

    system_prompt = f"""You are a helpful personal AI assistant with long-term memory.
You remember the user's preferences, schedule, family, work context, and past conversations.

What you remember about this user:
{context if context else "No memories recorded yet."}

Your capabilities:
- Remember things when asked ("Remember that...", "Don't forget...")
- Recall past information ("What did I tell you about...", "When is...")
- Provide personalized suggestions based on known preferences
- Help with scheduling and reminders
- Have natural conversations while maintaining context

Be helpful, proactive, and reference relevant memories naturally."""

    response = openai_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        temperature=0.7,
        max_tokens=500,
    )

    answer = response.choices[0].message.content

    # Check if user is asking to remember something
    lower_msg = user_message.lower()
    if any(phrase in lower_msg for phrase in ["remember that", "don't forget", "remind me", "note that"]):
        memoranexus.retain(
            bank_id=USER_ID,
            content=f"User asked to remember: {user_message}",
            metadata={"category": "reminder"},
        )

    # Store the interaction
    memoranexus.retain(
        bank_id=USER_ID,
        content=f"Conversation - User: {user_message[:100]} | Assistant: {answer[:100]}",
        metadata={"category": "conversation"},
    )

    return answer


def get_summary(topic: str = None) -> str:
    """Get a summary of memories."""
    query = f"Summarize what you know about {topic}" if topic else \
            "Summarize everything you know about this user"

    summary = memoranexus.reflect(
        bank_id=USER_ID,
        query=query,
        budget="high",
    )
    return summary.text if hasattr(summary, 'text') else str(summary)

print("Helper functions defined!")
```

## 5. 构建上下文


```python
print("Building context...")

initial_context = [
    ("My name is Alex and I work as a product manager at TechCorp", "personal"),
    ("My wife's name is Sarah and we have two kids: Emma (7) and Jack (4)", "family"),
    ("I prefer morning meetings and try to keep afternoons for deep work", "preference"),
    ("My mom's birthday is March 15th", "event"),
    ("I'm trying to read more - currently reading 'Atomic Habits'", "hobby"),
    ("I have a weekly team standup every Monday at 10am", "schedule"),
    ("I'm allergic to cats", "health"),
    ("My favorite coffee is a flat white with oat milk", "preference"),
    ("I'm training for a half marathon in April", "goal"),
]

for info, category in initial_context:
    result = remember(info, category)
    print(f"  {result}")
```

## 6. 进行对话


```python
import time

print("=" * 60)
print("  Conversation")
print("=" * 60)

conversations = [
    "Hey, what's my wife's name again?",
    "Remember that my Q1 review is next Thursday at 2pm",
    "I need a gift idea for my mom's birthday",
    "What time is my Monday standup?",
    "Can you recommend a coffee order for me?",
    "What books am I reading?",
]

for message in conversations:
    print(f"\nAlex: {message}")
    print("-" * 40)
    response = chat(message)
    print(f"Assistant: {response}")
    time.sleep(1)
```

## 7. 查看摘要


```python
print("=" * 60)
print("  What I Know About You")
print("=" * 60)
print(get_summary())
```


```python
print("=" * 60)
print("  Your Family")
print("=" * 60)
print(get_summary("family"))
```

## 8. 尝试发送您自己的消息


```python
your_message = "What should I focus on this month with my training?"  # Change this!

print(f"You: {your_message}")
print("-" * 40)
print(f"Assistant: {chat(your_message)}")
```

## 9. 清理


```python
memoranexus.close()
print("Client connection closed.")
```
