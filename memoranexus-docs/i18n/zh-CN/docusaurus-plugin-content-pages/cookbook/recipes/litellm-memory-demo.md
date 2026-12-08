---
sidebar_position: 4
---

> **包可用性：** 目前未发布带有 MemoraNexus 品牌标识的包。本页面上的软件包管理器安装命令仅为历史示例，在配置了受信任的版本之前，请勿运行这些命令。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

# 使用 LiteLLM 实现记忆功能


:::tip 运行此笔记本
本配方可作为交互式 Jupyter 笔记本使用。
**在 GitHub 中打开 →**（发行版源未配置）
:::

本笔记本演示了如何使用 `memoranexus-litellm` 包为任何 LLM 应用添加持久化记忆。通过 LiteLLM 回调，记忆存储和注入会自动发生——无需手动管理记忆！

**演示的关键特性：**
1. `configure()` + `enable()` - 设置自动记忆集成
2. 自动存储 - 每次 LLM 调用后都会存储对话
3. 自动注入 - 相关的记忆会被注入到提示词中

`memoranexus-litellm` 包钩入了 LiteLLM 的回调系统，以：
- 在 LLM 响应成功后存储每次对话
- 在 LLM 调用前将相关记忆注入到系统提示词中

## 前置条件

确保你正在运行 MemoraNexus：

```bash
export OPENAI_API_KEY=your-key

# Requires a locally built memoranexus:local image; no public image is configured.
docker run --rm -it --pull never -p 8888:8888 -p 9999:9999 \
  -e MEMORANEXUS_API_LLM_API_KEY=$OPENAI_API_KEY \
  -e MEMORANEXUS_API_LLM_MODEL=o3-mini \
  -v $HOME/.memoranexus-docker:/home/memoranexus/.pg0 \
  memoranexus:local
```

- API：http://localhost:8888
- UI：http://localhost:9999

## 安装


```python
!pip install memoranexus-litellm litellm nest_asyncio python-dotenv -U -q
```

## 设置


```python
import os
import uuid
import time
import logging
import nest_asyncio
from dotenv import load_dotenv

# Apply nest_asyncio for Jupyter compatibility
nest_asyncio.apply()

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logging.getLogger("LiteLLM").setLevel(logging.WARNING)
logging.getLogger("LiteLLM Router").setLevel(logging.WARNING)
logging.getLogger("LiteLLM Proxy").setLevel(logging.WARNING)

# Import memoranexus_litellm
import memoranexus_litellm

# Configuration
MEMORANEXUS_API_URL = os.getenv("MEMORANEXUS_API_URL", "http://localhost:8888")

# Check for API key
if not os.getenv("OPENAI_API_KEY"):
    print("Warning: OPENAI_API_KEY not set")
```

## 配置并启用自动记忆

这就是你需要做的全部！在此之后，所有 LiteLLM 调用都将自动：
- 将相关记忆注入到提示词中
- 在响应后将对话存储到 MemoraNexus


```python
# Generate a unique bank_id for this demo session
bank_id = f"demo-{uuid.uuid4().hex[:8]}"
print(f"Using bank_id: {bank_id}")

# Configure and enable memoranexus
memoranexus_litellm.configure(
    memoranexus_api_url=MEMORANEXUS_API_URL,
    bank_id=bank_id,
    store_conversations=True,  # Automatically store conversations
    inject_memories=True,       # Automatically inject relevant memories
    verbose=True,               # Enable logging to debug memory operations
)
memoranexus_litellm.enable()

print("MemoraNexus memory integration enabled!")
```

## 对话 1：用户自我介绍

在这次对话中，用户分享了一些关于自己的信息。这些信息将自动存储到 MemoraNexus 记忆中。


```python
user_message_1 = "Hi! I'm Alex and I work at Google as a software engineer. I love Python and machine learning."
print(f"User: {user_message_1}\n")

# Use memoranexus_litellm.completion() directly
response_1 = memoranexus_litellm.completion(
    model="gpt-4o-mini",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": user_message_1}
    ],
)

assistant_response_1 = response_1.choices[0].message.content
print(f"Assistant: {assistant_response_1}")
print("\n(Conversation automatically stored to MemoraNexus)")
```

## 等待记忆处理

MemoraNexus 需要几秒钟来处理并从对话中提取事实。


```python
print("Waiting 12 seconds for memory processing...")
time.sleep(12)
print("Done!")
```

## 对话 2：测试增强记忆的响应

现在我们要开始一段新的对话，并询问助手还记得什么。来自上一次对话的记忆将自动注入到提示词中！


```python
user_message_2 = "What do you know about me? What programming language should I use for my next project?"
print(f"User: {user_message_2}\n")

# Memories are automatically injected before this call!
response_2 = memoranexus_litellm.completion(
    model="gpt-4o-mini",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": user_message_2}
    ],
)

print(f"Assistant: {response_2.choices[0].message.content}")
```

## 总结

助手应该记住了 Alex：
- 在 Google 担任软件工程师
- 热爱 Python 和机器学习

并且它应该基于这些知识推荐了 Python！


```python
print(f"Memories stored in bank: {bank_id}")
print(f"View in UI: http://localhost:9999/banks/{bank_id}")
```

## 清理


```python
memoranexus_litellm.cleanup()

# Optional: delete the bank
import requests
response = requests.delete(f"{MEMORANEXUS_API_URL}/v1/default/banks/{bank_id}")
print(f"Deleted bank: {response.json()}")
```
