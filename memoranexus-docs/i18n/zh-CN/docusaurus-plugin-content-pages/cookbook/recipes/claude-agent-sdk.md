---
sidebar_position: 12
---

> **包可用性：** MemoraNexus 品牌的产品包目前尚未发布。本页面上的软件包管理器安装命令仅为历史示例，在配置好可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云服务、注册页面、公共软件包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布说明的内容均描述了一个未经核实的历史工作流程。请使用您自行运营的服务器和凭据。


# Claude Agent SDK 与持久化记忆


:::tip 运行此笔记本
此配方可作为交互式 Jupyter 笔记本使用。
**在 GitHub 中打开 →** （发行版源未配置）
:::


构建一个使用 MemoraNexus 记忆工具和自动钩子实现跨会话记忆的 Claude agent。

## 功能
- 包含 MCP 服务器的进程内环境，配备 retain、recall 和 reflect 工具
- 自动记忆钩子，在每个提示前注入上下文
- 自动 retain agent 结果以供未来会话使用
- 知识在重复运行中不断积累

## 前提条件
- 已安装并认证 **Claude Code CLI**（`npm install -g @anthropic-ai/claude-code && claude auth login`，或设置 `ANTHROPIC_API_KEY`）
- 用于 MemoraNexus 的 LLM API 密钥（OpenAI、Gemini 等）
- 通过 Docker 本地运行的 MemoraNexus（见下方设置）
- 您自行运营的 MemoraNexus 服务器；未配置托管云服务。

:::note
Claude Agent SDK 将 Claude Code CLI 作为子进程运行。您需要安装 **CLI** 并完成认证 —— 可以通过 `claude auth login` 完成，或在您的环境中设置 `ANTHROPIC_API_KEY`。
:::

## 本地启动 MemoraNexus

在运行此笔记本之前，请在终端中启动 MemoraNexus：

```bash
export LLM_API_KEY="your-llm-api-key"

# Requires a locally built memoranexus:local image; no public image is configured.
docker run --rm -it --pull never -p 8888:8888 -p 9999:9999 \
  -e MEMORANEXUS_API_LLM_API_KEY=$LLM_API_KEY \
  -e MEMORANEXUS_API_LLM_MODEL=gpt-4o-mini \
  -v $HOME/.memoranexus-docker:/home/memoranexus/.pg0 \
  memoranexus:local
```

## 1. 安装依赖项


```python
!pip install -q memoranexus-claude-agent-sdk nest-asyncio
```

## 2. 配置环境变量


```python
import nest_asyncio
nest_asyncio.apply()

import os
import getpass

# Anthropic API key (used by Claude Agent SDK)
if not os.getenv("ANTHROPIC_API_KEY"):
    os.environ["ANTHROPIC_API_KEY"] = getpass.getpass("Enter your Anthropic API key: ")

# MemoraNexus connection (defaults to local self-hosted instance)
# For MemoraNexus Cloud, set MEMORANEXUS_API_URL and MEMORANEXUS_API_KEY env vars
MEMORANEXUS_API_URL = os.getenv("MEMORANEXUS_API_URL", "http://localhost:8888")
MEMORANEXUS_API_KEY = os.getenv("MEMORANEXUS_API_KEY", None)  # optional, for MemoraNexus Cloud
BANK_ID = "claude-agent-demo"

print(f"MemoraNexus API: {MEMORANEXUS_API_URL}")
print(f"Using API key: {'yes' if MEMORANEXUS_API_KEY else 'no (self-hosted)'}")
print(f"Bank ID: {BANK_ID}")
```

## 3. 创建记忆库


```python
from memoranexus_client import MemoraNexus

memoranexus = MemoraNexus(base_url=MEMORANEXUS_API_URL, api_key=MEMORANEXUS_API_KEY)

# Create a dedicated bank for this demo (safe to re-run)
try:
    memoranexus.create_bank(
        bank_id=BANK_ID,
        name="Claude Agent Demo",
        mission="Remember user preferences, decisions, and project context for a software development assistant.",
    )
    print(f"Bank '{BANK_ID}' created.")
except Exception:
    print(f"Bank '{BANK_ID}' already exists, continuing.")
```

## 4. 设置记忆工具

创建一个包含 MCP 服务器的进程内环境，配备 retain、recall 和 reflect 工具：


```python
from memoranexus_claude_agent_sdk import create_memoranexus_server

server = create_memoranexus_server(
    bank_id=BANK_ID,
    memoranexus_api_url=MEMORANEXUS_API_URL,
    api_key=MEMORANEXUS_API_KEY,
    tags=["source:claude-agent-sdk-demo"],
)

print("MemoraNexus MCP server created with tools: memoranexus_retain, memoranexus_recall, memoranexus_reflect")
```

## 5. 使用显式记忆工具运行 Agent

Agent 决定何时存储和检索记忆：


```python
import asyncio
from claude_agent_sdk import query, ClaudeAgentOptions

async def run_agent(prompt: str, system: str = None):
    """Run a Claude agent with MemoraNexus memory tools."""
    options = ClaudeAgentOptions(
        mcp_servers={"memoranexus": server},
        allowed_tools=["mcp__memoranexus__*"],
        model="claude-sonnet-4-6",
        permission_mode="bypassPermissions",
    )
    if system:
        options.system_prompt = system

    result_text = None
    async for msg in query(prompt=prompt, options=options):
        if hasattr(msg, "result"):
            result_text = msg.result
    return result_text


# Store some preferences
result = asyncio.get_event_loop().run_until_complete(
    run_agent(
        "Store the following into memory using the retain tool:\n"
        "- I prefer Python with type hints and async/await patterns\n"
        "- My team uses pytest for testing with pytest-asyncio\n"
        "- We follow conventional commits (feat:, fix:, chore:)\n"
        "- Our API framework is FastAPI with Pydantic v2 models"
    )
)
print("Agent result:", result)
```

## 6. 在新会话中 Recall 记忆

模拟一个新会话 —— agent 没有对话历史，但可以从记忆中 recall：


```python
# New session — no prior context
result = asyncio.get_event_loop().run_until_complete(
    run_agent(
        "What testing framework does my team use? "
        "Search your memory first before answering.",
        system="You are a helpful coding assistant. Always check memory before answering questions about the user.",
    )
)
print("Agent result:", result)
```

## 7. Reflect 以实现更深入的综合分析

当您需要对所有存储的记忆进行推理分析时，请使用 reflect：


```python
result = asyncio.get_event_loop().run_until_complete(
    run_agent(
        "Use the reflect tool to synthesize everything you know about my development stack and preferences.",
    )
)
print("Agent result:", result)
```

## 8. 添加自动记忆钩子

钩子会自动注入记忆 —— 无需显式调用工具：


```python
from memoranexus_claude_agent_sdk import create_memory_hooks, MemoryHookConfig

hooks = create_memory_hooks(
    bank_id=BANK_ID,
    memoranexus_api_url=MEMORANEXUS_API_URL,
    api_key=MEMORANEXUS_API_KEY,
    hook_config=MemoryHookConfig(
        auto_recall=True,       # inject relevant memories before each prompt
        auto_retain=True,       # save agent results after each session
        recall_max_results=5,   # limit injected memories
    ),
)

print("Memory hooks created: auto-recall on UserPromptSubmit, auto-retain on Stop")
```

## 9. 使用钩子运行 Agent

现在，agent 会在开始工作之前自动将相关记忆注入为系统上下文：


```python
async def run_with_hooks(prompt: str):
    """Run a Claude agent with both tools and hooks."""
    result_text = None
    async for msg in query(
        prompt=prompt,
        options=ClaudeAgentOptions(
            mcp_servers={"memoranexus": server},
            allowed_tools=["mcp__memoranexus__*"],
            hooks=hooks,
            model="claude-sonnet-4-6",
            permission_mode="bypassPermissions",
            system_prompt="You are a helpful coding assistant.",
        ),
    ):
        if hasattr(msg, "result"):
            result_text = msg.result
    return result_text


# The agent receives past memories automatically — no tool call needed
result = asyncio.get_event_loop().run_until_complete(
    run_with_hooks("Write a sample pytest test for a FastAPI endpoint, using my team's preferred patterns.")
)
print("Agent result:", result)
```

agent 在其开始工作之前已通过自动 recall 接收了您团队的测试偏好。并且其结果已自动保留以供未来会话使用。

## 10. 再次运行以查看知识积累

每次会话都会向知识库添加内容。使用相关提示再次运行 agent：


```python
result = asyncio.get_event_loop().run_until_complete(
    run_with_hooks("What commit message format should I use for this test file I just created?")
)
print("Agent result:", result)
```

agent 回忆起了之前存储的 conventional commits 偏好 —— 尽管它是在完全不同的会话中存储的。

## 11. 自动 Retain 工具输出（可选）

您还可以自动 retain 来自特定工具（如 Bash）的输出：


```python
hooks_with_bash = create_memory_hooks(
    bank_id=BANK_ID,
    memoranexus_api_url=MEMORANEXUS_API_URL,
    api_key=MEMORANEXUS_API_KEY,
    hook_config=MemoryHookConfig(
        auto_recall=True,
        auto_retain=True,
        retain_on_tools=["Bash"],  # remember Bash command outputs
        retain_tags=["source:cli"],
    ),
)

print("Hooks created with Bash output retention enabled")
```

## 清理

删除在此笔记本期间创建的库：


```python
memoranexus.delete_bank(bank_id=BANK_ID)
print(f"Deleted bank '{BANK_ID}'.")
```
