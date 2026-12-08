---
sidebar_position: 6
---

# CrewAI + MemoraNexus Memory


:::warning Historical example: application source unavailable
This repository does not contain this standalone application, and no external cookbook source is configured. The commands, output and claimed behavior below are historical reference, not a runnable application from this checkout; they have not been verified end to end. Some commands use fixed bank IDs or can overwrite files, and model calls may incur charges. Bank names and tags are not authentication or authorization. Historical Docker port mappings can expose services to the network; configure authentication and restrict access. Related adapter source may still be present in this repository.

For an API exercise using the current project, see [Business scenarios](/developer/business-scenarios) and the [API quickstart](/developer/api/quickstart).
:::


Give your CrewAI crews persistent long-term memory. Run a crew multiple times and watch it build on what it learned in previous runs.

## What This Demonstrates

- **Drop-in memory backend** for CrewAI via `memoranexus-crewai`
- **Persistent memory across runs** - crews remember previous research
- **Reflect tool** - agents explicitly reason over past memories
- **Bank missions** - guide how MemoraNexus organizes memories

## Architecture

```
Run 1: "Research Rust benefits"
    │
    ├─ Researcher agent ──► MemoraNexus reflect (no prior memories)
    │                        ──► produces research findings
    ├─ Writer agent ────────► summarizes findings
    │
    └─ CrewAI auto-stores task outputs to MemoraNexus
                    │
Run 2: "Compare Rust with Go"
    │
    ├─ Researcher agent ──► MemoraNexus reflect (recalls Rust research!)
    │                        ──► builds on prior knowledge
    ├─ Writer agent ────────► writes comparative summary
    │
    └─ Memories accumulate across runs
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

2. **OpenAI API key** (for CrewAI's LLM)

   ```bash
   export OPENAI_API_KEY=your-key
   ```

3. **Install dependencies**

   ```bash
   cd applications/crewai-memory
   pip install -r requirements.txt
   ```

   > **Note:** `memoranexus-crewai` is not on PyPI — it is installed directly from the
   > [MemoraNexus repo](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/crewai) via git.

## Quick Start

> The historical `--reset` action can delete a bank. Do not run it against data you need.

```bash
# First run - the crew has no memories yet
python research_crew.py "What are the benefits of Rust?"

# Second run - the crew remembers the Rust research
python research_crew.py "Compare Rust with Go"

# Third run - the crew has context from both prior runs
python research_crew.py "Which language should I pick for a CLI tool?"

# Reset memory and start fresh
python research_crew.py --reset
```

## How It Works

### 1. Configure MemoraNexus

```python
from memoranexus_crewai import configure, MemoraNexusStorage

configure(memoranexus_api_url="http://localhost:8888", verbose=True)

storage = MemoraNexusStorage(
    bank_id="research-crew",
    mission="Track technology research findings, comparisons, and recommendations.",
)
```

### 2. Add the Reflect Tool

The `MemoraNexusReflectTool` lets agents explicitly query their memories with disposition-aware synthesis:

```python
from memoranexus_crewai import MemoraNexusReflectTool

reflect_tool = MemoraNexusReflectTool(bank_id="research-crew", budget="mid")

researcher = Agent(
    role="Researcher",
    goal="Research topics thoroughly",
    backstory="Always use memoranexus_reflect to check what you already know.",
    tools=[reflect_tool],
)
```

### 3. Wire Up the Crew

```python
from crewai.memory.external.external_memory import ExternalMemory

crew = Crew(
    agents=[researcher, writer],
    tasks=[research_task, summary_task],
    external_memory=ExternalMemory(storage=storage),
)

crew.kickoff()
```

CrewAI automatically:
- **Queries memories** at the start of each task
- **Stores task outputs** after each task completes

## Core Files

| File | Description |
|------|-------------|
| `research_crew.py` | Complete working example with Researcher + Writer agents |
| `requirements.txt` | Python dependencies |

## Customization

### Per-Agent Memory Banks

Give each agent isolated memory:

```python
storage = MemoraNexusStorage(
    bank_id="my-crew",
    per_agent_banks=True,  # "my-crew-researcher", "my-crew-writer"
)
```

### Custom Bank Resolver

Full control over bank naming:

```python
storage = MemoraNexusStorage(
    bank_id="my-crew",
    bank_resolver=lambda base, agent: f"{base}-{agent.lower()}" if agent else base,
)
```

### Configuration Options

| Parameter | Default | Description |
|-----------|---------|-------------|
| `bank_id` | (required) | Memory bank identifier |
| `mission` | `None` | Guide how MemoraNexus organizes memories |
| `budget` | `"mid"` | Recall budget: low/mid/high |
| `max_tokens` | `4096` | Target recall token budget; the first result may exceed it |
| `per_agent_banks` | `False` | Isolate memory per agent |
| `tags` | `None` | Tags applied when storing |
| `verbose` | `False` | Enable logging |

See the [memoranexus-crewai documentation](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/crewai) for the full API reference.

## Common Issues

**"Connection refused"**
- Make sure MemoraNexus is running on `localhost:8888`

**"OPENAI_API_KEY not set"**
```bash
export OPENAI_API_KEY=your-key
```

**"No module named 'memoranexus_crewai'"**
```bash
pip install -r requirements.txt
```

---

**Built with:**
- [CrewAI](https://crewai.com) - Multi-agent orchestration
- [memoranexus-crewai](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/crewai) - MemoraNexus storage backend for CrewAI
- [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) - Long-term memory for AI agents
