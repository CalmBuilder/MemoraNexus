---
sidebar_position: 1
title: "LiteLLM 持久化内存与 MemoraNexus | 集成指南"
description: "通过 LiteLLM 和 MemoraNexus 为任何 LLM 应用添加持久化内存。通用集成——只需几行代码即可适配任意模型或提供商。"
---

> **包可用性：** 目前尚未发布带有 MemoraNexus 品牌标识的包。本页面上的包管理器安装命令仅为历史示例，在配置好可信版本之前请勿运行。请使用本仓库中的源代码；在受支持的 Linux 系统上，从仓库根目录启动服务器 `./app.sh start`。各个集成需要单独验证。

# LiteLLM

通过 [LiteLLM](https://github.com/BerriAI/litellm) 实现通用 LLM 内存集成。只需几行代码，即可为任何 LLM 应用添加持久化内存。

[查看更新日志 →](/changelog/integrations/litellm)

## 功能特性

- **通用 LLM 支持** - 通过 LiteLLM 支持 100+ 个 LLM 提供商（OpenAI、Anthropic、Groq、Azure、AWS Bedrock、Google Vertex AI 等）
- **简单集成** - 只需配置、设置默认值、启用并使用 `memoranexus_litellm.completion()`
- **自动内存注入** - 在调用 LLM 之前，将相关记忆注入到提示词中
- **自动对话存储** - 对话被存储到 MemoraNexus 以供未来检索（默认为异步以提高性能）
- **两种内存模式** - 选择使用 `reflect`（合成上下文）或 `recall`（原始记忆检索）
- **直接内存 API** - 手动查询、合成和存储记忆
- **原生客户端包装器** - OpenAI 和 Anthropic SDK 的替代包装器
- **调试模式** - 检查具体注入了哪些记忆

## 安装
```bash
pip install memoranexus-litellm
```
## 快速入门
```python
import memoranexus_litellm

# Step 1: Configure static settings
memoranexus_litellm.configure(
    memoranexus_api_url="http://localhost:8888",
    verbose=True,
)

# Step 2: Set defaults (bank_id is required)
memoranexus_litellm.set_defaults(
    bank_id="my-agent",
    use_reflect=True,  # Use reflect for synthesized context
)

# Step 3: Enable memory integration
memoranexus_litellm.enable()

# Step 4: Use completion with memory
response = memoranexus_litellm.completion(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "What did we discuss about AI?"}],
    memoranexus_query="What do I know about AI discussions?",
)
```
**重要提示：** 当 `inject_memories=True`（默认值）时，您可以提供 `memoranexus_query` 来指定在内存中搜索的内容。如果省略，则使用最后一条用户消息作为查询。

## 工作原理

当您调用 `completion()` 时，会自动发生以下操作：

1. **内存检索** - 根据对话内容向 MemoraNexus 查询相关记忆
2. **提示注入** - 将记忆注入到系统消息中
3. **LLM 调用** - 将增强后的提示发送给 LLM
4. **对话存储** - 将对话存储到 MemoraNexus 以供将来回忆
5. **返回响应** - 您正常接收响应

## 配置选项

API 分为两个函数以提高清晰度：

### 1. `configure()` - 静态设置

通常在会话期间不会更改的设置：
```python
memoranexus_litellm.configure(
    # Required
    memoranexus_api_url="http://localhost:8888",  # MemoraNexus API server URL

    # Optional - Authentication
    api_key="your-api-key",        # API key for MemoraNexus authentication

    # Optional - Memory behavior
    store_conversations=True,      # Store conversations after LLM calls
    inject_memories=True,          # Inject relevant memories into prompts
    sync_storage=False,            # False = async storage (default, better performance)
                                   # True = sync storage (blocks, raises errors immediately)

    # Optional - Advanced
    injection_mode="system_message",  # How to inject: "system_message" or "prepend_user"
    excluded_models=["gpt-3.5*"],     # Exclude certain models from interception
    verbose=True,                     # Enable verbose logging and debug info
)
```
### 2. `set_defaults()` - 每次调用默认值

每次调用设置的默认值。这些可以通过在单独调用时使用 `memoranexus_*` 关键字参数进行覆盖：
```python
memoranexus_litellm.set_defaults(
    # Required
    bank_id="my-agent",            # Memory bank ID

    # Optional - Memory retrieval
    budget="mid",                  # Budget level: "low", "mid", "high"
    fact_types=["world", "observation"],  # Filter fact types to retrieve
    max_memories=10,               # Maximum memories to inject (None = unlimited)
    max_memory_tokens=4096,        # Maximum tokens for memory context
    include_entities=True,         # Include entity observations in recall

    # Optional - Reflect mode
    use_reflect=True,              # Use reflect API (synthesized) vs recall (raw memories)
    reflect_include_facts=False,   # Include source facts in debug info
    reflect_context="I am a delivery agent finding recipients.",  # Context for reflect reasoning
    reflect_response_schema={...}, # JSON Schema for structured reflect output

    # Optional - Debugging
    trace=False,                   # Enable trace info for debugging
    document_id="conversation-1",  # Document ID for grouping conversations
)
```
### 3. 逐调用覆盖

使用 `memoranexus_*` 关键字参数，在单个调用中覆盖任何默认值：
```python
response = memoranexus_litellm.completion(
    model="gpt-4o-mini",
    messages=[...],
    memoranexus_query="Where is Alice located?",      # Custom query for memory lookup
    memoranexus_reflect_context="Currently on floor 3",  # Per-call reflect context override
    # memoranexus_bank_id="other-bank",               # Override bank_id for this call
)
```
### 银行配置：mission

使用 `set_bank_mission()` 来配置内存银行应学习和记住的内容（用于心智模型）：
```python
memoranexus_litellm.set_bank_mission(
    mission="""This agent routes customer support requests to the appropriate team.
    Remember which types of issues should go to which teams (billing, technical, sales).
    Track customer preferences for communication channels and past issue resolutions.""",
    name="Customer Support Router",  # Optional display name
)
```
### 记忆模式：Reflect 与 Recall

- **Recall 模式**（`use_reflect=False`，默认）：检索原始记忆事实并将其作为编号列表注入。适用于需要精确、独立记忆的场景。
- **Reflect 模式**（`use_reflect=True`）：将记忆综合为连贯的上下文段落。适用于自然、对话式的记忆上下文场景。
```python
# Recall mode - raw memories
memoranexus_litellm.set_defaults(bank_id="my-agent", use_reflect=False)
# Injects: "1. [WORLD] User prefers Python\n2. [OBSERVATION] User dislikes Java..."

# Reflect mode - synthesized context
memoranexus_litellm.set_defaults(bank_id="my-agent", use_reflect=True)
# Injects: "Based on previous conversations, the user is a Python developer who..."

# Reflect with context - shapes LLM reasoning (not retrieval)
memoranexus_litellm.set_defaults(
    bank_id="my-agent",
    use_reflect=True,
    reflect_context="I am a delivery agent looking for package recipients.",
)
```
## 多提供商支持

支持与任何 LiteLLM 支持的提供商配合使用：
```python
import memoranexus_litellm

memoranexus_litellm.configure(memoranexus_api_url="http://localhost:8888")
memoranexus_litellm.set_defaults(bank_id="my-agent")
memoranexus_litellm.enable()

messages = [{"role": "user", "content": "Hello!"}]

# OpenAI
memoranexus_litellm.completion(model="gpt-4o", messages=messages, memoranexus_query="greeting")

# Anthropic
memoranexus_litellm.completion(model="claude-sonnet-4-20250514", messages=messages, memoranexus_query="greeting")

# Groq
memoranexus_litellm.completion(model="groq/llama-3.1-70b-versatile", messages=messages, memoranexus_query="greeting")

# Azure OpenAI
memoranexus_litellm.completion(model="azure/gpt-4", messages=messages, memoranexus_query="greeting")

# AWS Bedrock
memoranexus_litellm.completion(model="bedrock/anthropic.claude-3", messages=messages, memoranexus_query="greeting")

# Google Vertex AI
memoranexus_litellm.completion(model="vertex_ai/gemini-pro", messages=messages, memoranexus_query="greeting")
```
## 直接内存 API

### Recall - 查询原始记忆
```python
from memoranexus_litellm import configure, set_defaults, recall

configure(memoranexus_api_url="http://localhost:8888")
set_defaults(bank_id="my-agent")

memories = recall("what projects am I working on?", budget="mid")
for m in memories:
    print(f"- [{m.fact_type}] {m.text}")
```
### Reflect - 获取合成上下文
```python
from memoranexus_litellm import configure, set_defaults, reflect

configure(memoranexus_api_url="http://localhost:8888")
set_defaults(bank_id="my-agent")

result = reflect("what do you know about the user's preferences?")
print(result.text)

# With context to shape the response (doesn't affect retrieval)
result = reflect(
    query="what do I know about Alice?",
    context="I am a delivery agent looking for package recipients.",
)
```
### Retain - 存储记忆
```python
from memoranexus_litellm import configure, set_defaults, retain, get_pending_retain_errors

configure(memoranexus_api_url="http://localhost:8888")
set_defaults(bank_id="my-agent")

# Async retain (default) - fast, non-blocking
result = retain(
    content="User mentioned they're working on a machine learning project",
    context="Discussion about current projects",
)

# Sync retain - blocks until complete, raises errors immediately
result = retain(
    content="Critical information that must be stored",
    context="Important data",
    sync=True,
)

# Check for async retain errors (call periodically)
errors = get_pending_retain_errors()
if errors:
    for e in errors:
        print(f"Background retain failed: {e}")
```
### 异步 API
```python
from memoranexus_litellm import arecall, areflect, aretain

# Async versions of all memory APIs
memories = await arecall("what do you know about me?")
context = await areflect("summarize user preferences")
result = await aretain(content="New information to remember")
```
## 原生客户端包装器

用于直接 SDK 集成的 LiteLLM 回调替代方案。

### OpenAI 包装器
```python
from openai import OpenAI
from memoranexus_litellm import wrap_openai

client = OpenAI()
wrapped = wrap_openai(
    client,
    bank_id="my-agent",
    memoranexus_api_url="http://localhost:8888",
)

response = wrapped.chat.completions.create(
    model="gpt-4",
    messages=[{"role": "user", "content": "What do you know about me?"}]
)
```
### Anthropic 封装
```python
from anthropic import Anthropic
from memoranexus_litellm import wrap_anthropic

client = Anthropic()
wrapped = wrap_anthropic(
    client,
    bank_id="my-agent",
    memoranexus_api_url="http://localhost:8888",
)

response = wrapped.messages.create(
    model="claude-sonnet-4-20250514",
    max_tokens=1024,
    messages=[{"role": "user", "content": "Hello!"}]
)
```
## 调试模式

当启用 `verbose=True` 时，您可以检查具体注入了哪些记忆：
```python
from memoranexus_litellm import configure, set_defaults, enable, completion, get_last_injection_debug

configure(memoranexus_api_url="http://localhost:8888", verbose=True)
set_defaults(bank_id="my-agent", use_reflect=True)
enable()

response = completion(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "What's my favorite color?"}],
    memoranexus_query="What is the user's favorite color?",
)

# Inspect what was injected
debug = get_last_injection_debug()
if debug:
    print(f"Mode: {debug.mode}")           # "reflect" or "recall"
    print(f"Injected: {debug.injected}")   # True/False
    print(f"Results: {debug.results_count}")
    print(f"Memory context:\n{debug.memory_context}")
    if debug.error:
        print(f"Error: {debug.error}")
```
## 上下文管理器
```python
from memoranexus_litellm import memoranexus_memory
import litellm

with memoranexus_memory(bank_id="user-123"):
    response = litellm.completion(
        model="gpt-4",
        messages=[{"role": "user", "content": "Hello!"}],
        memoranexus_query="greeting context",
    )
# Memory integration automatically disabled after context
```
## 禁用与清理
```python
from memoranexus_litellm import disable, cleanup

# Temporarily disable memory integration
disable()

# Clean up all resources (call when shutting down)
cleanup()
```
## API 参考

### 主要函数

| 函数 | 描述 |
|----------|-------------|
| `configure(...)` | 配置静态 MemoraNexus 设置（API URL、认证、存储选项） |
| `set_defaults(...)` | 设置每次调用的默认设置（bank_id、budget、reflect 选项） |
| `enable()` | 启用与 LiteLLM 的内存集成 |
| `disable()` | 禁用内存集成 |
| `is_enabled()` | 检查是否启用了内存集成 |
| `cleanup()` | 清理所有资源 |

### 配置函数

| 函数 | 描述 |
|----------|-------------|
| `get_config()` | 获取当前静态配置 |
| `get_defaults()` | 获取当前每次调用的默认值 |
| `is_configured()` | 检查 MemoraNexus 是否已使用 bank_id 进行配置 |
| `reset_config()` | 将所有配置重置为默认值 |
| `set_document_id(id)` | 更新 document_id 的便捷函数 |
| `set_bank_mission(...)` | 为记忆库设置任务/指令（用于心智模型） |

### 记忆函数

| 函数 | 描述 |
|----------|-------------|
| `recall(query, ...)` | 查询原始记忆（同步） |
| `arecall(query, ...)` | 查询原始记忆（异步） |
| `reflect(query, ...)` | 获取综合记忆上下文（同步） |
| `areflect(query, ...)` | 获取综合记忆上下文（异步） |
| `retain(content, sync=False, ...)` | 存储记忆（默认为异步，使用 `sync=True` 进行阻塞等待） |
| `aretain(content, ...)` | 存储记忆（异步） |

### 错误跟踪函数

| 函数 | 描述 |
|----------|-------------|
| `get_pending_retain_errors()` | 获取并清除后台保留操作中的错误 |
| `get_pending_storage_errors()` | 获取并清除后台对话存储中的错误 |

### 调试函数

| 函数 | 描述 |
|----------|-------------|
| `get_last_injection_debug()` | 获取上次记忆注入的调试信息 |
| `clear_injection_debug()` | 清除存储的调试信息 |

### 客户端包装器

| 函数 | 描述 |
|----------|-------------|
| `wrap_openai(client, ...)` | 使用内存包装 OpenAI 客户端 |
| `wrap_anthropic(client, ...)` | 使用内存包装 Anthropic 客户端 |

## 流式传输

完全支持流式响应（`stream=True`）。当检测到流式传输时，响应会自动被包装以在消费过程中收集数据块。一旦流被完全消费（或上下文管理器退出），完整的对话将被存储到 MemoraNexus。

这适用于所有集成模式：
- **猴子补丁包装器**（`enable()` / `completion()` / `acompletion()`）—— 透明地包装流式响应
- **原生客户端包装器**（`wrap_openai()`, `wrap_anthropic()`）—— 相同的块收集行为
- **回调处理器** —— 由于回调不控制返回值，因此跳过流式响应的回调；对于带有存储的流式传输，请使用猴子补丁或原生包装器模式
