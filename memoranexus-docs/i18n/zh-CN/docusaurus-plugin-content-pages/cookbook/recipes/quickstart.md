---
sidebar_position: 1
---

> **包可用性：** 目前未发布带有 MemoraNexus 品牌标识的包。本页面上的包管理器安装命令仅为历史示例，在配置好可信版本之前请勿运行。请使用本仓库中的源代码；在受支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

# MemoraNexus 快速入门


:::tip 运行此笔记本
本食谱可作为交互式 Jupyter 笔记本使用。
**在 GitHub 中打开 →** （发行版源未配置）
:::


本笔记本涵盖使用 MemoraNexus 的基础知识：
- **Retain**：将信息存储在内存中
- **Recall**：检索与查询匹配的内存
- **Reflect**：从内存中生成洞察

## 前提条件

确保您正在运行 MemoraNexus。最简单的方法是通过 Docker：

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

安装 MemoraNexus Python 客户端：


```python
!pip install memoranexus-sdk nest_asyncio python-dotenv -U
```

## 连接到 MemoraNexus


```python
# Jupyter notebooks already run an asyncio event loop. The memoranexus client 
# uses loop.run_until_complete() internally, but Python doesn't allow nested 
# event loops by default. nest_asyncio patches this to allow nesting.
import nest_asyncio
nest_asyncio.apply()

import os
from dotenv import load_dotenv

# Load environment variables from .env file
# Copy .env.example to .env and fill in your values
load_dotenv()

# Configuration (override with env vars if set)
MEMORANEXUS_API_URL = os.getenv("MEMORANEXUS_API_URL", "http://localhost:8888")
MEMORANEXUS_UI_URL = os.getenv("MEMORANEXUS_UI_URL", "http://localhost:9999")

from memoranexus_client import MemoraNexus

client = MemoraNexus(base_url=MEMORANEXUS_API_URL)
```

## Retain：存储信息

`retain` 操作用于将新内存推送到 MemoraNexus。它指示 MemoraNexus _保留_ 您传入的信息。

在后台，retain 操作使用 LLM 提取关键事实、时间数据、实体和关系。


```python
# Simple retain
client.retain(
    bank_id="my-bank",
    content="Alice works at Google as a software engineer"
)

# View the stored document in the UI:
print(f"View documents: {MEMORANEXUS_UI_URL}/banks/my-bank?view=documents")
```


```python
# Retain with context and timestamp
client.retain(
    bank_id="my-bank",
    content="Alice got promoted to senior engineer",
    context="career update",
    timestamp="2025-06-15T10:00:00Z"
)
```

## Recall：检索内存

`recall` 操作用于检索与查询匹配的内存。它并行执行四种检索策略：
- **语义**：向量相似度
- **关键词**：BM25 精确匹配
- **图**：实体/时间/因果链接
- **时间**：时间范围过滤


```python
# Simple recall
results = client.recall(bank_id="my-bank", query="What does Alice do?")

print("Memories:")
for r in results.results:
    print(f"  - {r.text}")
```


```python
# Temporal recall
results = client.recall(bank_id="my-bank", query="What happened in June?")

print("Memories:")
for r in results.results:
    print(f"  - {r.text}")
```

## Reflect：生成洞察

`reflect` 操作用于对现有内存进行更彻底的分析。这允许代理在内存之间形成新的连接，然后将其作为观察结果持久化。

示例用例：
- AI 项目经理反思需要缓解哪些风险
- 销售代理反思为什么某些外联消息获得了回复
- 支持代理反思客户存在未回答问题机会


```python
response = client.reflect(bank_id="my-bank", query="What should I know about Alice?")
print(response)
```

## 内存类型

MemoraNexus 将内存组织为三个网络以模仿人类记忆：

- **世界**：关于世界的事实（“炉子会变热”）
- **经验**：代理自身的经历（“我摸了摸炉子，真的很疼”）
- **观察**：通过对事实和经验的反思而得出的复杂心智模型

## 清理

删除在此笔记本期间创建的银行：


```python
import requests

response = requests.delete(f"{MEMORANEXUS_API_URL}/v1/default/banks/my-bank")
print(f"Deleted my-bank: {response.json()}")
```
