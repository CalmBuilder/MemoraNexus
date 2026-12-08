---
sidebar_position: 1
---

# CableConnect：AI 客服协同助手示例 {#cableconnect--ai-customer-service-copilot-demo}

:::warning 历史示例
本仓库不包含下文所述的独立应用、后端和前端源码；原应用与第三方集成均未验证，历史命令不能在本仓库直接运行。测试时只应在隔离环境使用已获授权的合成数据。
:::

历史设想是让 AI 协助客服代表（CSR）分析模拟客户问题并提出回复或操作，由客服审核。它尝试通过 [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) 保存反馈；记忆和模型结果可能不完整或错误，纠正一次不保证以后不再犯错。

## 前提条件 {#prerequisites}

历史应用提及 Python 3.11+、Node.js 18+、用于 GPT-4o 的 OpenAI 密钥，以及可访问的 MemoraNexus 服务；服务要求认证时还需相应凭据。这些不是对缺失应用的实测运行要求。

## 快速开始 {#quick-start}

下方是缺失应用的历史配置，不要直接执行：相关目录和脚本不在本仓库，`cat > .env` 还可能覆盖已有配置，密钥均为占位值。模型调用可能产生费用。

### 1. 后端 {#1-backend}

```bash
cd backend

# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create a .env file with your credentials
cat > .env << 'EOF'
OPENAI_API_KEY=sk-your-openai-key
MEMORANEXUS_API_KEY=example-api-key
MEMORANEXUS_API_URL=http://localhost:8888
MEMORANEXUS_BANK_NAME=cable-connect-demo
EOF

# Start the backend (port 8002)
./run.sh
```

### 2. 前端 {#2-frontend}

历史步骤要求在另一个终端执行：

```bash
cd frontend

# Install dependencies
npm install

# Start the dev server (port 5173)
npm run dev
```

原前端示例使用 `http://localhost:5173`；本页不表示该地址当前有服务。

## 运行演示 {#running-the-demo}

以下是原应用预期的操作过程，并非本仓库已验证的功能。建议和实际动作都应由有权限的人审核：

1. 选择 **Next Customer**，加载模拟场景。
2. 助手分析问题并提出建议。
3. 在面板中选择发送回复、批准动作或拒绝并填写反馈。
4. 历史设计希望助手参考反馈再次尝试。
5. 场景结束后选择解决操作，再加载下一位客户。

### 可观察的内容 {#what-to-watch-for}

历史资料列出八个场景和三组用于测试反馈的配对：

| 配对 | 场景 | 期望学习的规则 |
|------|------|----------------|
| A | 2、4 | 账单调整额度不超过 25 美元 |
| B | 3、8 | 安排上门前先进行远程诊断 |
| C | 5、6 | 挽留优惠要求客户使用服务至少 24 个月 |

原设想在 **Memory On** 时召回客服反馈，并与 **Memory Off** 对比；这些行为及效果没有验证，结果可能随模型和数据改变。

### 控件 {#controls}

- **Mode**：历史界面中的记忆开关。
- **Reset**：历史资料称会删除保存的记忆并重置场景，具体范围未验证，可能造成数据丢失；未经授权、备份和范围确认，不要对真实数据操作。
- **Refresh Models**：历史界面中的心智模型刷新按钮，实际效果未验证。

## 配置 {#configuration}

缺失的应用曾在 `backend/.env` 中使用以下变量；它们只是历史示例，并非完整且已验证的配置：

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `OPENAI_API_KEY` | — | 应用所用 OpenAI 凭据 |
| `MEMORANEXUS_API_KEY` | — | 当所选 MemoraNexus 部署要求认证时使用的凭据 |
| `MEMORANEXUS_API_URL` | `http://localhost:8888` | MemoraNexus 服务地址示例 |
| `MEMORANEXUS_BANK_NAME` | `cable-connect-demo` | 历史示例库名 |
| `LLM_MODEL` | `openai/gpt-4o` | 历史示例的 LiteLLM 模型标识 |
| `BACKEND_PORT` | `8002` | 历史示例的后端端口 |

## 项目结构 {#project-structure}

下列目录树为历史资料，不代表本仓库已有这些文件：

```
cable-co/
├── backend/
│   ├── run.sh                  # Start script (loads .env, runs uvicorn)
│   ├── requirements.txt
│   ├── telecom_data.py         # Accounts, plans, billing, outages, scenarios
│   ├── agent_tools.py          # 19 tools + business rule hints
│   └── app/
│       ├── main.py             # FastAPI + WebSocket
│       ├── config.py
│       └── services/
│           ├── agent_service.py    # Copilot loop with CSR approval gate
│           └── memory_service.py   # MemoraNexus retain/recall/mental models
├── frontend/
│   ├── package.json
│   ├── vite.config.ts
│   └── src/
│       ├── App.tsx
│       ├── stores/sessionStore.ts
│       ├── hooks/useWebSocket.ts
│       └── components/
│           ├── ControlBar.tsx
│           ├── CustomerChat.tsx
│           ├── CopilotChat.tsx
│           ├── KnowledgePanel.tsx
│           └── MentalModelsPanel.tsx
└── article.md                  # Detailed writeup of how agent learning works
```

## 工作原理 {#how-it-works}

原资料描述通过观察结果和心智模型利用客服反馈；`article.md` 与该应用未包含在本仓库，不能据此断定助手会持续改善。
