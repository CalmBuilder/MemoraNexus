---
sidebar_position: 2
---

# 聊天记忆应用 {#chat-memory-app}


:::warning 历史示例：应用源码未提供
本仓库不包含这个独立应用，也没有配置外部示例仓库。下方命令、输出和效果是历史资料，不能直接从当前源码目录运行，本次也未完成端到端验证。部分命令使用固定记忆库 ID 或可能覆盖本地文件，模型调用可能产生费用；记忆库名称和标签不能代替身份认证或授权。历史 Docker 端口映射可能将服务暴露到网络，应配置认证并限制访问。相关适配器源码可能仍在本仓库。

如需使用当前项目进行 API 实操，请查看[业务场景与使用示例](/developer/business-scenarios)和 [API 快速开始](/developer/api/quickstart)。
:::


一个演示聊天应用程序，使用 Groq 的 `qwen/qwen3-32b` 模型和 MemoraNexus 实现持久的用户级记忆。

## 特性 {#features}

- 🧠 **持久记忆**：每个用户都拥有自己的记忆库，能够记住对话内容
- 🚀 **快速 AI**: 由 Groq 的高速推理驱动
- 🎯 **每用户上下文**: 每个用户的隔离记忆，带有自动上下文检索
- 💬 **实时聊天**: 带有记忆增强上下文的即时响应

## 设置 {#setup}

### 1.启动 MemoraNexus API {#1-start-memoranexus-api}

首先，使用 Docker 启动 MemoraNexus API 服务器：

```bash
export GROQ_API_KEY=your_groq_api_key_here

# Start MemoraNexus with Groq as the LLM provider
# Requires a locally built memoranexus:local image; no public image is configured.
docker run --rm -it --pull never -p 8888:8888 -p 9999:9999 \
  -e MEMORANEXUS_API_LLM_PROVIDER=groq \
  -e MEMORANEXUS_API_LLM_API_KEY=$GROQ_API_KEY \
  -e MEMORANEXUS_API_LLM_MODEL="openai/gpt-oss-20b" \
  -v $HOME/.memoranexus-docker:/home/memoranexus/.pg0 \
  memoranexus:local
```

- **API**: http://localhost:8888
- **控制平面 UI**: http://localhost:9999

### 2. 配置环境 {#2-configure-environment}

> 下方历史命令会覆盖 `.env.local`，请勿对已有文件直接运行。

将你的 Groq API 密钥复制到环境变量文件中：

```bash
# Update .env.local with your Groq API key
echo "GROQ_API_KEY=your_groq_api_key_here" > .env.local
echo "MEMORANEXUS_API_URL=http://localhost:8888" >> .env.local
```

如需使用 Groq，请先查看其当前配置方式和价格： https://console.groq.com/home

### 3.安装依赖项 {#3-install-dependencies}

```bash
npm install
```

### 4.运行应用程序 {#4-run-the-app}

```bash
npm run dev
```

打开 http://localhost:3000 在您的浏览器中。

## 工作原理 {#how-it-works}

1. **用户身份**：每个浏览器会话获得一个唯一的用户 ID
2. **记忆库创建**：第一条消息在 MemoraNexus 中创建个人记忆库
3. **上下文检索**：在响应之前，会检索相关记忆
4. **增强记忆的响应**：Groq 使用记忆上下文生成响应
5. **对话存储**：每次对话都会被存储以供未来上下文使用

## 架构 {#architecture}

```
User Message
     ↓
Next.js API Route (/api/chat)
     ↓
MemoraNexus.recall() → Get relevant memories
     ↓
Groq API → Generate response with memory context
     ↓
MemoraNexus.retain() → Store conversation
     ↓
Response to User
```

## 记忆库结构 {#memory-bank-structure}

每个用户拥有独立的隔离记忆库，包含：
- **名称**：`[userId]` 的聊天记忆
- **背景**：对话式 AI 助手上下文
- **态度倾向**：富有同理心 (4)，低怀疑度 (2)，平衡的字面主义 (3)

## 试一试 {#try-it-out}

1. **第一次对话**：向助手介绍你自己
   - "你好！我是一名来自旧金山的软件工程师。我热爱 Python 和机器学习。"

2. **第二次对话**：询问它记住了什么
   - "你知道我什么？"
   - "我喜欢哪些编程语言？"

3. **上下文构建**: 继续分享偏好
   - "我更喜欢 VS Code 编辑器，而非其他编辑器"
   - "我正在开发一个 React 项目"

4. **记忆验证**: 访问 MemoraNexus Control Plane 于 http://localhost:9999 以查看存储的记忆

## 开发 {#development}

- **Groq 模型**：使用 `qwen/qwen3-32b` 实现快速、高质量的响应
- **记忆存储**：具有上下文分类的自动对话保留
- **记忆检索**：用于相关上下文的 2048 token 预算语义搜索
