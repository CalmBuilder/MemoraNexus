---
sidebar_position: 12
---

# Pydantic AI + MemoraNexus Memory


:::warning Historical example: application source unavailable
This repository does not contain this standalone application, and no external cookbook source is configured. The commands, output and claimed behavior below are historical reference, not a runnable application from this checkout; they have not been verified end to end. Some commands use fixed bank IDs or can overwrite files, and model calls may incur charges. Bank names and tags are not authentication or authorization. Historical Docker port mappings can expose services to the network; configure authentication and restrict access. Related adapter source may still be present in this repository.

For an API exercise using the current project, see [Business scenarios](/developer/business-scenarios) and the [API quickstart](/developer/api/quickstart).
:::


Give your Pydantic AI agents persistent long-term memory. Chat with an assistant multiple times and watch it remember what you told it in previous sessions.

## What This Demonstrates

- **Memory tools** — retain, recall, and reflect via `create_memoranexus_tools()`
- **Auto-injected context** — relevant memories in every run via `memory_instructions()`
- **Persistent memory across sessions** — the agent remembers between script runs
- **Interactive chat loop** with message history reuse

## Architecture

```
Session 1:
    You: "I'm a Python developer working on a FastAPI project"
    │
    ├─ memory_instructions() ──► recalls prior context (empty on first run)
    ├─ Agent decides to call memoranexus_retain ──► stores the fact
    └─ Agent responds with acknowledgement

Session 2:
    You: "What do you know about me?"
    │
    ├─ memory_instructions() ──► injects "User is a Python developer..."
    ├─ Agent calls memoranexus_recall ──► finds stored facts
    └─ Agent responds with everything it remembers
```

## Prerequisites

1. **MemoraNexus running**

   ```bash
   export OPENAI_API_KEY=your-key

   # Requires a locally built memoranexus:local image; no public image is configured.
   docker run --rm -it --pull never -p 8888:8888 -p 9999:9999 \
     -e MEMORANEXUS_API_LLM_API_KEY=$OPENAI_API_KEY \
     -e MEMORANEXUS_API_LLM_MODEL=o3-mini \
     -v $HOME/.memoranexus-docker:/home/memoranexus/.pg0 \
     memoranexus:local
   ```

2. **OpenAI API key** (for Pydantic AI's LLM)

   ```bash
   export OPENAI_API_KEY=your-key
   ```

3. **Install dependencies**

   ```bash
   cd applications/pydantic-ai-memory
   pip install -r requirements.txt
   ```

## Quick Start

### Interactive Chat

```bash
python personal_assistant.py
```

Example session:

```
Personal assistant ready (bank: personal-assistant)
Type 'quit' or 'exit' to stop.

You: I'm a Python developer and I love hiking on weekends
Assistant: I've noted that! You're a Python developer who enjoys weekend hiking.

You: What do you know about me?
Assistant: From my memory, I know that you're a Python developer and you
love hiking on weekends.

You: quit
```

Run it again — the agent still remembers:

```
You: What are my hobbies?
Assistant: Based on my memories, you enjoy hiking on weekends!
```

### Single Query

```bash
python personal_assistant.py "What do you remember about my preferences?"
```

### Reset Memory

> The historical reset command may delete data. Its implementation is unavailable; do not run it against a bank you need.

```bash
python personal_assistant.py --reset
```

## How It Works

### 1. Create a MemoraNexus Client

```python
from memoranexus_client import MemoraNexus

client = MemoraNexus(base_url="http://localhost:8888")
```

### 2. Create Memory Tools

`create_memoranexus_tools()` returns Pydantic AI `Tool` instances the agent can call:

```python
from memoranexus_pydantic_ai import create_memoranexus_tools

tools = create_memoranexus_tools(client=client, bank_id="personal-assistant")
# Returns: [memoranexus_retain, memoranexus_recall, memoranexus_reflect]
```

### 3. Add Memory Instructions

`memory_instructions()` returns an async callable that auto-recalls relevant memories and injects them into the system prompt on every run:

```python
from memoranexus_pydantic_ai import memory_instructions

instructions_fn = memory_instructions(
    client=client,
    bank_id="personal-assistant",
    query="important context about the user",
    max_results=5,
)
```

### 4. Wire Up the Agent

```python
from pydantic_ai import Agent

agent = Agent(
    "openai:gpt-4o-mini",
    system_prompt="You are a helpful assistant with long-term memory...",
    tools=tools,
    instructions=[instructions_fn],
)

result = await agent.run("What do you know about me?")
```

## Core Files

| File | Description |
|------|-------------|
| `personal_assistant.py` | Complete working example with interactive chat and single-query modes |
| `requirements.txt` | Python dependencies |

## Customization

### Use Only Tools (No Auto-Injection)

Let the agent decide when to search memory, rather than always injecting context:

```python
agent = Agent(
    "openai:gpt-4o-mini",
    tools=create_memoranexus_tools(client=client, bank_id="my-bank"),
)
```

### Use Only Instructions (No Tools)

Auto-inject memories without giving the agent explicit retain/recall/reflect tools:

```python
agent = Agent(
    "openai:gpt-4o-mini",
    instructions=[memory_instructions(client=client, bank_id="my-bank")],
)
```

### Select Specific Tools

```python
tools = create_memoranexus_tools(
    client=client,
    bank_id="my-bank",
    include_retain=True,
    include_recall=True,
    include_reflect=False,  # Omit reflect
)
```

### Use a Different Model

Any [Pydantic AI model](https://ai.pydantic.dev/models/) works:

```python
agent = Agent(
    "anthropic:claude-sonnet-4-20250514",
    tools=create_memoranexus_tools(client=client, bank_id="my-bank"),
)
```

## Common Issues

**"Connection refused"**
- Make sure MemoraNexus is running on `localhost:8888`

**"OPENAI_API_KEY not set"**
```bash
export OPENAI_API_KEY=your-key
```

**"No module named 'memoranexus_pydantic_ai'"**
```bash
pip install -r requirements.txt
```

---

**Built with:**
- [Pydantic AI](https://ai.pydantic.dev) - Type-safe AI agent framework
- [memoranexus-pydantic-ai](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/pydantic-ai) - MemoraNexus memory tools for Pydantic AI
- [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) - Long-term memory for AI agents
