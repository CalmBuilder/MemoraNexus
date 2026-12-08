---
sidebar_position: 3
---

> **部署通知：** 未配置 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。以下任何云注册、定价、托管 API 密钥或目录发布说明均描述未经核实的历史工作流程。请使用您自行操作的服务器和凭据。


# 聊天记忆应用（历史示例） {#chat-memory-app-historical-example}


:::info 历史示例
本页面描述了一个历史示例。其应用源代码未在此仓库中提供，因此以下步骤尚未针对 MemoraNexus 进行验证。未配置托管云。
:::


该历史示例描述了一个聊天应用：从自行配置的服务器读取记忆，再使用 OpenAI 或 Groq 生成回答。这些历史步骤及模型可用性尚未验证；调用模型可能产生费用。可参考本仓库的[已验证业务场景](/developer/business-scenarios)。

## 功能 {#features}

- 🧠 **持久化记忆**：每个用户拥有自己的记忆库，用于记住对话内容
- 🗄️ **记忆服务器**：该示例需要您操作的 MemoraNexus 服务器
- 🔀 **可选的 LLM**：在 OpenAI（GPT-4o）或 Groq（Qwen 32B）之间选择
- 🎯 **按用户上下文**：具有自动上下文检索功能的独立记忆库；通过服务端授权强制执行访问控制
- 💬 **实时聊天**：具有记忆增强上下文的即时响应

## 设置 {#setup}

### 1.获取 API 密钥 {#1-get-api-keys}

- **MemoraNexus** — 配置您运营的服务器及其凭据（如需要）
- **OpenAI** — https://platform.openai.com/api-keys
- **Groq**（备选方案）— [Groq 控制台](https://console.groq.com/home)；实际可用性和费用以服务商为准

### 2.配置环境 {#2-configure-environment}

使用您的 API 密钥和首选提供商编辑 `.env.local`：

```bash
# LLM Provider: "openai" or "groq"
LLM_PROVIDER=openai

# OpenAI (required if LLM_PROVIDER=openai)
OPENAI_API_KEY=sk-your-key-here

# Groq (required if LLM_PROVIDER=groq)
GROQ_API_KEY=gsk_your-key-here

# MemoraNexus server you operate
MEMORANEXUS_API_URL=http://localhost:8888
MEMORANEXUS_API_KEY=example-api-key
```

您还可以使用 `LLM_MODEL` 覆盖模型（对于 OpenAI 默认为 `gpt-4o`，对于 Groq 默认为 `qwen/qwen3-32b`）。

### 3.安装依赖项 {#3-install-dependencies}

```bash
npm install
```

### 4.运行应用程序 {#4-run-the-app}

```bash
npm run dev
```

在浏览器中打开 [http://localhost:3000](http://localhost:3000)。

## 工作原理 {#how-it-works}

1. **用户身份**：每个浏览器会话都会获得一个唯一的用户 ID
2. **记忆库创建**：第一条消息会在配置的服务器上创建个人记忆库
3. **上下文检索**：在响应之前，会召回相关记忆
4. **增强记忆的响应**：LLM 生成带有记忆上下文的响应
5. **对话存储**：每次对话都会被保留以供未来使用

## 架构 {#architecture}

```
User Message
     ↓
Next.js API Route (/api/chat)
     ↓
MemoraNexus server recall() → Get relevant memories
     ↓
OpenAI or Groq → Generate response with memory context
     ↓
MemoraNexus server retain() → Store conversation
     ↓
Response to User
```

## 记忆库结构 {#memory-bank-structure}

历史设计为每个用户分配一个独立的记忆库。仅靠记忆库分离无法强制执行授权。示例记忆库包含：
- **名称**: "\[userId\] 的聊天记忆"
- **背景**：对话式 AI 助手上下文
- **配置倾向**：同理心 (4)、怀疑程度 (2)、字面理解程度 (3)

## 试一试 {#try-it-out}

1. **第一次对话**：向助手介绍你自己
   - "你好！我是来自旧金山的软件工程师。我热爱 Python 和机器学习。"

2. **第二次对话**：询问它记住了什么
   - "关于我，你知道些什么？"
   - "我喜欢哪些编程语言？"

3. **上下文构建**: 继续分享偏好
   - "与其他编辑器相比，我更偏好 VS Code"
   - "我正在开发一个 React 项目"

4. **记忆验证**：打开服务器运营商提供的控制台以检查存储的记忆

## 配置 {#configuration}

| 变量 | 默认值 | 描述 |
|----------|---------|-------------|
| `LLM_PROVIDER` | `openai` | LLM 提供程序：`openai` 或 `groq` |
| `LLM_MODEL` | 自动 | 模型覆盖（默认值：`gpt-4o` / `qwen/qwen3-32b`） |
| `OPENAI_API_KEY` | — | 使用 OpenAI 时必需 |
| `GROQ_API_KEY` | — | 使用 Groq 时必需 |
| `MEMORANEXUS_API_URL` | `http://localhost:8888` | MemoraNexus API 端点 |
| `MEMORANEXUS_API_KEY` | — | 您的 MemoraNexus API 密钥 |
