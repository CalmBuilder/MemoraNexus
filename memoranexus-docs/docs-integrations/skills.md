---
sidebar_position: 3
title: "MemoraNexus Agent Memory Skill | AI Coding Assistant Integration"
description: "Give AI coding assistants like Claude Code and Codex persistent memory across sessions with MemoraNexus's Agent Skill — a reusable prompt template for long-term context retention."
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


# Skills

MemoraNexus provides an Agent Skill that gives AI coding assistants persistent memory across sessions. Skills are reusable prompt templates that agents can load when needed to gain specialized capabilities.

## Supported Platforms

| Platform | Skills Directory |
|----------|-----------------|
| [Claude Code](https://docs.anthropic.com/en/docs/claude-code) | `~/.claude/skills/` |
| [OpenCode](https://github.com/opencode-ai/opencode) | `~/.opencode/skills/` |
| [Codex CLI](https://github.com/openai/codex) | `~/.codex/skills/` |

## Deployment Modes

The skill supports two deployment modes:

| Mode | Best For | Data Location |
|------|----------|---------------|
| **Local** | Individual developers | Your machine (`~/.pg0/`) |
| **Remote server** (historically called cloud) | Teams with a configured server | Server operated by you or your organization |

## Quick Install

### Historical interactive installer (not configured)

```bash
# Hosted installer is not configured; see the integration source in the repository.
```

The upstream installer historically performed these steps:
1. Prompt you to select your AI coding assistant
2. Select deployment mode (local or cloud)
3. Configure the appropriate settings
4. Install the skill to the appropriate directory

### Install for a Specific Platform

```bash
# Claude Code (interactive mode selection)
# Hosted installer is not configured; see the integration source in the repository.

# OpenCode
# Hosted installer is not configured; see the integration source in the repository.

# Codex CLI
# Hosted installer is not configured; see the integration source in the repository.
```

### Install with Cloud Mode

```bash
# Direct cloud setup (skips interactive prompts for mode)
# Hosted installer is not configured; see the integration source in the repository.
```

### Option 2: Using add-skill

If you use [add-skill](https://add-skill.org/) to manage your agent skills:

```bash
# For local mode (individual developers)
npx add-skill CalmBuilder/MemoraNexus --skill memoranexus-local

# For a remote server you operate (historically called cloud mode)
npx add-skill CalmBuilder/MemoraNexus --skill memoranexus-cloud

# For self-hosted MemoraNexus servers
npx add-skill CalmBuilder/MemoraNexus --skill memoranexus-self-hosted
```

On first use, the AI will guide you through the remaining setup:
- **Local**: Run `uvx memoranexus-embed configure` to set up your LLM provider
- **Remote server**: Provide your server URL, credentials if required, and bank ID
- **Self-hosted**: Provide your server URL, API key, and bank ID

## What the Skill Provides

Once installed, your AI assistant gains the ability to:

- **Retain** - Store user preferences, learnings, and procedure outcomes
- **Recall** - Search for relevant context before starting tasks
- **Reflect** - Synthesize memories into contextual answers

The skill uses the `memoranexus-embed` CLI which runs a lightweight local daemon with an embedded database.

## How Skills Work

Skills are **model-invoked**, meaning the AI assistant automatically decides when to use them based on the context of your conversation. You don't need to explicitly trigger the skill.

The assistant will:
- **Store** when you share preferences, when tasks succeed/fail, or when learnings emerge
- **Recall** before starting non-trivial tasks to get relevant context

### What Gets Stored

The skill is optimized to store:

| Category | Examples |
|----------|----------|
| **User Preferences** | Coding style, tool preferences, language choices |
| **Procedure Outcomes** | Commands that worked, configurations that resolved issues |
| **Learnings** | Bug solutions, workarounds, architecture decisions |

## Architecture

### Local Mode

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

The daemon stores memory locally and shuts down after inactivity. A configured external model provider may receive data for processing.

### Cloud Mode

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

Data is stored on the configured server. Bank IDs organize memory; server-side authentication and authorization must enforce access.

---

## Local Mode Setup

The skill uses configuration stored in `~/.memoranexus/config.env`. Reconfigure anytime:

```bash
uvx memoranexus-embed configure
```

---

## Cloud Mode Setup

The historical cloud mode can target a remote server you operate. Managed cloud is not configured. Sharing a bank ID does not by itself enforce authorization; restrict access through your server configuration.

### Prerequisites

1. A MemoraNexus server that you operate and its endpoint
2. An API key from your team admin
3. A bank ID for your project (e.g., `team-acme-frontend`)

### Installation

Run the installer with cloud mode:

```bash
# Hosted installer is not configured; see the integration source in the repository.
```

You'll be prompted for:

| Setting | Description | Example |
|---------|-------------|---------|
| **API URL** | Endpoint operated by you or your organization | `http://localhost:8888` |
| **API Key** | Your authentication key | `hs_xxx...` |
| **Bank ID** | Shared memory bank for your team | `team-acme-frontend` |

### Configuration Files

Cloud mode creates two files:

**`~/.memoranexus/config`** — API connection settings (TOML format):
```toml
api_url = "http://localhost:8888"
api_key = "hs_xxx..."
```

**`~/.claude/skills/memoranexus/SKILL.md`** — Skill definition with your bank ID baked in.

### Team Setup

To set up cloud mode for your team:

1. **Team admin** creates a bank on their server (e.g., `team-acme-frontend`) and configures authorization
2. **Team admin** provides credentials if authentication is enabled
3. **Each developer** runs the installer with their API key and the shared bank ID
4. All team members now share the same memory bank

### What to Store in Team Banks

Cloud mode uses a **shared team bank**. Be thoughtful about what goes in:

| Type | Examples | How to Store |
|------|----------|--------------|
| **Project conventions** | Linting rules, testing requirements, Node version | `"Project uses ESLint with Airbnb config"` |
| **Team knowledge** | Architecture decisions, common pitfalls, domain logic | `"Auth module requires Redis 7+"` |
| **Individual preferences** | Personal coding style, communication preferences | `"Alice prefers verbose commit messages"` |

**Key distinction**: Project conventions apply to everyone. Individual preferences should include the person's name so the AI knows when to apply them.

### Example Workflow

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

### Testing Cloud Connection

After installation, verify the connection:

```bash
# Store a test memory
memoranexus memory retain team-acme-frontend "Alice works at Google as a software engineer"

# Recall it
memoranexus memory recall team-acme-frontend "Alice"
```

### Switching Between Banks

If you work on multiple projects, you can have different skills installed for each AI assistant, or manually switch banks:

```bash
# Environment variable override (temporary)
MEMORANEXUS_API_URL=http://localhost:8888 \
MEMORANEXUS_API_KEY=hs_xxx \
memoranexus memory recall different-bank "query"
```

For permanent multi-bank setups, reinstall the skill with a different bank ID.

## Troubleshooting

### Skill not activating

The skill activates based on its description matching your request. Try being explicit:
- "Remember that..." triggers storage
- "What do you know about..." triggers recall

### Local Mode Issues

**Daemon not starting:**
```bash
uvx memoranexus-embed daemon status
uvx memoranexus-embed daemon logs
```

**Reconfigure LLM provider:**
```bash
uvx memoranexus-embed configure
```

### Cloud Mode Issues

**Authentication errors:**
```bash
# Verify your config
cat ~/.memoranexus/config

# Test connection manually
memoranexus bank list
```

**Wrong bank ID:**

Check your SKILL.md file to see which bank ID is configured:
```bash
cat ~/.claude/skills/memoranexus/SKILL.md | grep "memory retain"
```

To change the bank ID, reinstall the skill:
```bash
# Hosted installer is not configured; see the integration source in the repository.
```

**Network/firewall issues:**
```bash
# Test connectivity to your configured server (adjust URL if needed)
curl -I http://localhost:8888/health
```

## Requirements

### Local Mode
- Python 3.10+ (for `uvx`)
- An LLM API key (OpenAI, Anthropic, Groq, etc.)

### Cloud Mode
- Python 3.10+ (for `uvx`)
- A configured MemoraNexus server and credentials if required
- Network access to the configured server endpoint
