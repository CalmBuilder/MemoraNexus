---
sidebar_position: 2
---

> **包可用性：** MemoraNexus 品牌的软件包目前尚未发布。本页面中的包管理器安装命令仅为历史示例，在配置了受信任的发行版之前，请勿运行这些命令。请使用此仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

# 按用户隔离的内存


:::tip 运行此笔记本
本配方可作为交互式 Jupyter 笔记本使用。
**在 GitHub 中打开 →** （发行源未配置）
:::


最简单的模式：为每个用户提供持久的记忆能力。代理能够记住跨会话的历史对话、用户偏好和上下文信息。

## 问题所在

如果没有记忆功能，每次对话都将从头开始：

```
Session 1: "I prefer dark mode and use Python"
Session 2: "What's my preferred language?" → Agent doesn't know
```

## 解决方案：每位用户一个记忆库

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   User A Bank   │     │   User B Bank   │     │   User C Bank   │
│                 │     │                 │     │                 │
│  - Conversations│     │  - Conversations│     │  - Conversations│
│  - Preferences  │     │  - Preferences  │     │  - Preferences  │
│  - Context      │     │  - Context      │     │  - Context      │
└─────────────────┘     └─────────────────┘     └─────────────────┘
        │                       │                       │
   100% isolated          100% isolated           100% isolated
```

每位用户拥有独立的记忆库。实现完全隔离，心智模型简单清晰。


```python
!pip install memoranexus-sdk nest_asyncio openai python-dotenv -U
```

## 1. 用户注册时创建记忆库


```python
# Jupyter notebooks already run an asyncio event loop. The memoranexus client 
# uses loop.run_until_complete() internally, but Python doesn't allow nested 
# event loops by default. nest_asyncio patches this to allow nesting.
import nest_asyncio
nest_asyncio.apply()

import os
from dotenv import load_dotenv
from openai import OpenAI as OpenAIClient

# Load environment variables from .env file
# Copy .env.example to .env and fill in your values
load_dotenv()

# Configuration (override with env vars if set)
MEMORANEXUS_API_URL = os.getenv("MEMORANEXUS_API_URL", "http://localhost:8888")
MEMORANEXUS_UI_URL = os.getenv("MEMORANEXUS_UI_URL", "http://localhost:9999")

from memoranexus_client import MemoraNexus

client = MemoraNexus(base_url=MEMORANEXUS_API_URL)
llm = OpenAIClient()  # Uses OPENAI_API_KEY from .env

def on_user_signup(user_id: str):
    client.create_bank(
        bank_id=f"user-{user_id}",
        name=f"Memory for {user_id}"
    )
    print(f"View bank: {MEMORANEXUS_UI_URL}/banks/user-{user_id}?view=documents")
```

## 2. 管理对话会话

使用 `document_id` 将属于同一对话的消息进行分组。当你使用相同的 `document_id` 执行 retain 操作时，MemoraNexus 会替换之前的版本（即 upsert 行为），随着对话的演进保持记忆内容的最新状态。


```python
import uuid
import json

class ConversationSession:
    def __init__(self, user_id: str):
        self.user_id = user_id
        self.session_id = str(uuid.uuid4())  # Unique ID for this conversation
        self.messages = []

    def add_message(self, role: str, content: str):
        self.messages.append({"role": role, "content": content})

    def save(self, client: MemoraNexus):
        """Save the entire conversation. Replaces previous version if session_id exists."""
        # Convert messages to string format for retain
        content = "\n".join([f"{m['role']}: {m['content']}" for m in self.messages])
        client.retain(
            bank_id=f"user-{self.user_id}",
            content=content,
            document_id=self.session_id  # Same ID = upsert (replace old version)
        )
```

## 3. 在响应前 Recall 上下文信息


```python
def get_context(user_id: str, query: str):
    result = client.recall(
        bank_id=f"user-{user_id}",
        query=query
    )
    return result.results
```

## 4. 完整的代理循环


```python
def format_results(results):
    """Format recall results for the prompt."""
    if not results:
        return "No relevant memories found."
    return "\n".join([f"- {r.text}" for r in results])

def format_messages(messages):
    """Format conversation messages for the prompt."""
    return "\n".join([f"{m['role']}: {m['content']}" for m in messages])

def handle_message(session: ConversationSession, user_message: str):
    # 1. Add user message to session
    session.add_message("user", user_message)

    # 2. Recall relevant context from past conversations
    context = client.recall(
        bank_id=f"user-{session.user_id}",
        query=user_message
    )

    # 3. Build system prompt with memory
    system_prompt = f"""You are a helpful assistant with memory of past conversations.

## What you remember about this user
{format_results(context.results)}

Respond helpfully and reference relevant memories when appropriate."""

    # 4. Generate response using OpenAI
    response = llm.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            *[{"role": m["role"], "content": m["content"]} for m in session.messages]
        ]
    )
    assistant_response = response.choices[0].message.content

    # 5. Add assistant response to session
    session.add_message("assistant", assistant_response)

    # 6. Save the updated conversation (upserts based on session_id)
    session.save(client)

    print(f"User: {user_message}")
    print(f"Assistant: {assistant_response}\n")
    
    return assistant_response
```

## 5. 开始新的对话


```python
# Create the user's bank
on_user_signup("alice")

# Each new conversation gets a new session with a unique ID
session = ConversationSession(user_id="alice")

# Multiple exchanges in the same conversation
handle_message(session, "Hi! I'm working on a Python project")
handle_message(session, "Can you help me with async/await?")

# View the stored conversation in the UI.
# Each message updates the same document (via document_id), so you'll see
# the full conversation history in a single document rather than separate entries.
print(f"\nView documents: {MEMORANEXUS_UI_URL}/banks/user-alice?view=documents")
```

## 文档 ID 的工作原理

`document_id` 参数是管理动态演进对话的关键：

| 场景 | 行为 |
|----------|----------|
| 首次使用 `document_id="session_123"` 执行 retain | 创建新文档 |
| 再次使用相同的 `document_id="session_123"` 执行 Retain | **替换**先前版本（upsert 操作） |
| 使用不同的 `document_id="session_456"` 执行 Retain | 创建独立文档 |
| 不带 `document_id` 执行 Retain | 每次都创建新文档 |

这种 upsert 行为意味着：
- 你始终 retain **完整对话**的状态
- 事实是从完整对话中重新提取的
- 不会出现来自旧版本的重复或过时的事实
- 随着对话的演进，记忆保持一致性

## 记忆内容

MemoraNexus 自动提取并连接以下信息：

- **事实**：“用户偏好 Python”，“用户正在构建一个 CLI 工具”
- **实体**：提到的人物、项目和技术
- **关系**：实体之间的关联方式
- **时间上下文**：事情发生的时间

你无需手动提取或结构化这些信息——只需 retain 对话即可。

## 何时使用此模式

**适用场景：**
- 聊天机器人和助手
- 个人 AI 伴侣
- 任何 1:1 的用户与代理交互

**如果满足以下条件，建议添加共享知识库：**
- 你有产品文档或常见问题解答可供参考
- 多个用户需要访问相同的信息
- 请参阅《支持代理与共享知识》笔记本

## 清理

删除在此笔记本期间创建的记忆库：


```python
import requests

# Delete the user-alice bank
response = requests.delete(f"{MEMORANEXUS_API_URL}/v1/default/banks/user-alice")
print(f"Deleted user-alice: {response.json()}")
```
