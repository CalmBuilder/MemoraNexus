---
sidebar_position: 1
---

# CableConnect — AI Customer Service Copilot Demo


:::warning Historical example
The standalone application source, backend and frontend described below are not in this repository. The original application and its third-party integrations have not been verified; historical commands are not runnable here. Use only authorized synthetic test data in an isolated environment.
:::


An AI copilot that assists a customer service representative (CSR) by suggesting responses and actions for simulated customer scenarios. The CSR approves or rejects each suggestion with feedback. The historical design intended to use [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) to retain feedback. Memory and model output may be incomplete or wrong; corrections do not guarantee that errors stop recurring.

## Prerequisites

- Python 3.11+
- Node.js 18+
- An OpenAI API key (for GPT-4o)
- A MemoraNexus server endpoint and an API key if your server requires one

## Quick Start

The following setup was part of the unavailable historical application. Do not run it as-is: the referenced directories and scripts are absent, `cat > .env` can overwrite existing configuration, and the values shown are placeholders. Model calls may incur charges.

### 1. Backend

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

### 2. Frontend

In a second terminal:

```bash
cd frontend

# Install dependencies
npm install

# Start the dev server (port 5173)
npm run dev
```

The historical frontend used http://localhost:5173; this page does not establish that a server is running there.

## Running the Demo

The following describes the original intended interaction, not an operation verified in this repository. Suggestions and any actions must be reviewed and authorized by a human.

1. Click **Next Customer** to load the first scenario
2. The AI copilot will analyze the customer's issue and suggest a response
3. Review the suggestion in the right panel:
   - **Send to Customer** — approves the response, sends it to the customer chat
   - **Approve** — executes a system action (credit, dispatch, etc.)
   - **Reject** — type feedback explaining what was wrong
4. The copilot adjusts based on your feedback and tries again
5. Continue until the customer is satisfied, then approve the resolve action
6. Click **Next Customer** for the next scenario

### What to Watch For

The 8 scenarios include 3 **learning pairs** — the first scenario teaches the agent a rule, the second tests whether it remembers:

| Pair | Scenarios | What the Agent Learns |
|------|-----------|----------------------|
| A | 2 then 4 | Credit adjustments are capped at $25 |
| B | 3 then 8 | Run remote diagnostics before scheduling a dispatch |
| C | 5 then 6 | Retention offers require 24+ months of tenure |

With **Memory On** (the default), the copilot recalls past CSR feedback before each new customer. The historical expectation was that feedback could influence later scenarios; this behavior is not verified or guaranteed.

The historical description suggested comparing with **Memory Off**. Outcomes depend on the model and data and may differ between runs.

### Controls

- **Mode** dropdown — Switch between Memory On and Memory Off
- **Reset** — The historical description said it deletes stored memories and resets scenarios. This behavior is unverified and could be destructive; do not operate it against real data without confirming scope, authorization and a recoverable backup.
- **Refresh Models** — Manually triggers a refresh of the agent's mental models

## Configuration

The missing application described the following `backend/.env` settings. They are historical examples, not a complete verified configuration:

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENAI_API_KEY` | — | Your OpenAI API key (required) |
| `MEMORANEXUS_API_KEY` | — | Credential if the chosen MemoraNexus deployment requires one |
| `MEMORANEXUS_API_URL` | `http://localhost:8888` | MemoraNexus API endpoint |
| `MEMORANEXUS_BANK_NAME` | `cable-connect-demo` | Name of the memory bank |
| `LLM_MODEL` | `openai/gpt-4o` | LLM model (via LiteLLM format) |
| `BACKEND_PORT` | `8002` | Backend server port |

## Project Structure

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

## How It Works

The original write-up described turning feedback into observations and mental models; `article.md` and the application are not included here, and improvement over time is not established.
