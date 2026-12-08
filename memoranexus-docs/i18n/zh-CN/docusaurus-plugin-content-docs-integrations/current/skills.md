---
sidebar_position: 3
title: "MemoraNexus 代理记忆技能 | AI 编程助手集成"
description: "通过 MemoraNexus 的 Agent Skill，赋予 Claude Code 和 Codex 等 AI 编程助手跨会话的持久记忆能力——这是一种用于长期上下文保留的可复用提示词模板。"
---

> **包可用性说明：** MemoraNexus 品牌的软件包目前尚未发布。本页面上的包管理器安装命令仅为历史示例，在配置了可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云服务、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布的说明均描述了一个未经核实的历史工作流程。请使用您自行运营的服务器和凭据。


# 技能 (Skills)

MemoraNexus 提供了一个 Agent Skill（代理技能），可为 AI 编程助手提供跨会话的持久记忆能力。技能是可复用的提示词模板，代理可以在需要时加载这些模板以获得 specialized capabilities（专门能力）。

## 支持的平台

| 平台 | 技能目录 |
|----------|-----------------|
| [Claude Code](https://docs.anthropic.com/en/docs/claude-code) | `~/.claude/skills/` |
| [OpenCode](https://github.com/opencode-ai/opencode) | `~/.opencode/skills/` |
| [Codex CLI](https://github.com/openai/codex) | `~/.codex/skills/` |

## 部署模式

该技能支持两种部署模式：

| 模式 | 适用场景 | 数据存储位置 |
|------|----------|---------------|
| **本地** | 个人开发者 | 您的机器（`~/.pg0/`） |
| **远程服务器**（历史上称为云端） | 拥有已配置服务器的团队 | 由您或您的组织运营的服务器 |

## 快速安装

### 历史交互式安装程序（未配置）

```bash
# Hosted installer is not configured; see the integration source in the repository.
```

上游安装程序历史上执行以下步骤：
1. 提示您选择 AI 编程助手
2. 选择部署模式（本地或云端）
3. 配置相应的设置
4. 将技能安装到适当的目录

### 为特定平台安装

```bash
# Claude Code (interactive mode selection)
# Hosted installer is not configured; see the integration source in the repository.

# OpenCode
# Hosted installer is not configured; see the integration source in the repository.

# Codex CLI
# Hosted installer is not configured; see the integration source in the repository.
```

### 使用云端模式安装

```bash
# Direct cloud setup (skips interactive prompts for mode)
# Hosted installer is not configured; see the integration source in the repository.
```

### 选项 2：使用 add-skill

如果您使用 [add-skill](https://add-skill.org/) 来管理您的代理技能：

```bash
# For local mode (individual developers)
npx add-skill CalmBuilder/MemoraNexus --skill memoranexus-local

# For a remote server you operate (historically called cloud mode)
npx add-skill CalmBuilder/MemoraNexus --skill memoranexus-cloud

# For self-hosted MemoraNexus servers
npx add-skill CalmBuilder/MemoraNexus --skill memoranexus-self-hosted
```

首次使用时，AI 将指导您完成剩余的设置步骤：
- **本地**：运行 `uvx memoranexus-embed configure` 以设置您的 LLM 提供商
- **远程服务器**：提供您的服务器 URL，如有必要请提供凭据以及银行 ID (Bank ID)
- **自托管**：提供您的服务器 URL、API 密钥以及银行 ID

## 技能提供的功能

安装后，您的 AI 助手将获得以下能力：

- **Retain** - 存储用户偏好、学习成果和过程结果
- **Recall** - 在开始任务前搜索相关上下文
- **Reflect** - 将记忆综合为具有上下文的回答

该技能使用 `memoranexus-embed` CLI，它运行一个带有嵌入式数据库的轻量级本地守护进程。

## 技能工作原理

技能是**模型调用**的，这意味着 AI 助手会根据对话上下文自动决定何时使用它们。您不需要显式触发技能。

助手将：
- **存储**当您分享偏好、任务成功/失败或出现新见解时
- **Recall** 在开始非琐碎任务之前以获取相关上下文

### 存储内容

该技能针对以下内容进行了优化存储：

| 类别 | 示例 |
|----------|----------|
| **用户偏好** | 编码风格、工具偏好、语言选择 |
| **过程结果** | 有效的命令、解决配置问题的方案 |
| **学习成果** | Bug 解决方案、变通方法、架构决策 |

## 架构

### 本地模式

```
AI Coding Assistant
    │
    ▼
MemoraNexus Skill (SKILL.md)
    │
    ▼
memoranexus-embed CLI
    │
    ▼
Local Daemon (auto-started)
    │
    ▼
Embedded PostgreSQL (~/.pg0/memoranexus-embed/)
```

守护进程在本地存储记忆，并在不活动后关闭。配置的外部模型提供商可能会接收数据进行处理。

### 云端模式

```
AI Coding Assistant
    │
    ▼
MemoraNexus Skill (SKILL.md)
    │
    ▼
memoranexus-cli
    │
    ▼
MemoraNexus API server (configure its URL)
    │
    ▼
Shared Memory Bank (team-accessible)
```

数据存储在配置的服务器上。银行 ID (Bank IDs) 用于组织记忆；服务器端的身份验证和授权必须强制执行访问控制。

---

## 本地模式设置

该技能使用存储在 `~/.memoranexus/config.env` 中的配置。您可以随时重新配置：

```bash
uvx memoranexus-embed configure
```

---

## 云端模式设置

历史上的云端模式可以指向您运营的远程服务器。未配置托管云服务。共享银行 ID 本身并不强制执行授权；请通过您的服务器配置限制访问。

### 前提条件

1. 您运营的 MemoraNexus 服务器及其端点
2. 来自团队管理员的 API 密钥
3. 项目的银行 ID（例如 `team-acme-frontend`）

### 安装

以云端模式运行安装程序：

```bash
# Hosted installer is not configured; see the integration source in the repository.
```

系统将提示您输入：

| 设置项 | 描述 | 示例 |
|---------|-------------|---------|
| **API URL** | 由您或您的组织运营的端点 | `http://localhost:8888` |
| **API 密钥** | 您的身份验证密钥 | `hs_xxx...` |
| **银行 ID** | 团队的共享记忆库 | `team-acme-frontend` |

### 配置文件

云端模式会创建两个文件：

**`~/.memoranexus/config`** — API 连接设置（TOML 格式）：
```toml
api_url = "http://localhost:8888"
api_key = "hs_xxx..."
```

**`~/.claude/skills/memoranexus/SKILL.md`** — 包含您银行 ID 的技能定义文件。

### 团队设置

要为您的团队设置云端模式：

1. **团队管理员**在其服务器上创建一个银行（例如 `team-acme-frontend`）并配置授权
2. **团队管理员**如果启用了身份验证，则提供凭据
3. **每位开发人员**使用他们的 API 密钥和共享银行 ID 运行安装程序
4. 所有团队成员现在共享同一个记忆库

### 团队银行中应存储的内容

云端模式使用**共享团队银行**。请慎重考虑存入的内容：

| 类型 | 示例 | 如何存储 |
|------|----------|--------------|
| **项目规范** | 代码检查规则、测试要求、Node 版本 | `"Project uses ESLint with Airbnb config"` |
| **团队知识** | 架构决策、常见陷阱、领域逻辑 | `"Auth module requires Redis 7+"` |
| **个人偏好** | 个人编码风格、沟通偏好 | `"Alice prefers verbose commit messages"` |

**关键区别**：项目规范适用于所有人。个人偏好应包含人员姓名，以便 AI 知道何时应用它们。

### 示例工作流

```
Day 1: Alice discovers a requirement
─────────────────────────────────────
Alice's AI assistant stores:
  "The auth module requires Redis 7+ due to HEXPIRE command usage"
  "Alice prefers explicit error handling over silent failures"

Day 2: Bob starts working on auth
─────────────────────────────────
Bob's AI assistant recalls:
  "The auth module requires Redis 7+ due to HEXPIRE command usage"

Bob avoids the same issue Alice hit!
(Alice's personal preference is stored but won't be applied to Bob)
```

### 测试云端连接

安装后，验证连接：

```bash
# Store a test memory
memoranexus memory retain team-acme-frontend "Alice works at Google as a software engineer"

# Recall it
memoranexus memory recall team-acme-frontend "Alice"
```

### 在不同银行之间切换

如果您参与多个项目，可以为每个 AI 助手安装不同的技能，或者手动切换银行：

```bash
# Environment variable override (temporary)
MEMORANEXUS_API_URL=http://localhost:8888 \
MEMORANEXUS_API_KEY=hs_xxx \
memoranexus memory recall different-bank "query"
```

对于永久性的多银行设置，请使用不同的银行 ID 重新安装技能。

## 故障排除

### 技能未激活

技能的激活基于其描述与您的请求相匹配。尝试更明确地表达：
- “记住……”会触发存储
- “你知道关于……的什么？”会触发 recall

### 本地模式问题

**守护进程未启动：**
```bash
uvx memoranexus-embed daemon status
uvx memoranexus-embed daemon logs
```

**重新配置 LLM 提供商：**
```bash
uvx memoranexus-embed configure
```

### 云端模式问题

**身份验证错误：**
```bash
# Verify your config
cat ~/.memoranexus/config

# Test connection manually
memoranexus bank list
```

**错误的银行 ID：**

检查您的 SKILL.md 文件以查看配置的银行 ID：
```bash
cat ~/.claude/skills/memoranexus/SKILL.md | grep "memory retain"
```

要更改银行 ID，请重新安装技能：
```bash
# Hosted installer is not configured; see the integration source in the repository.
```

**网络/防火墙问题：**
```bash
# Test connectivity to your configured server (adjust URL if needed)
curl -I http://localhost:8888/health
```

## 要求

### 本地模式
- Python 3.10+（用于 `uvx`）
- LLM API 密钥（OpenAI、Anthropic、Groq 等）

### 云端模式
- Python 3.10+（用于 `uvx`）
- 已配置的 MemoraNexus 服务器及必要的凭据
- 对配置好的服务器端点的网络访问权限
