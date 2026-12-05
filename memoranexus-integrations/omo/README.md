> **Availability:** The MemoraNexus website, managed cloud, public package and image registries, and historical benchmark services are not configured. Replace example values with services you operate.

# MemoraNexus × OMO (oh-my-openagent)

Long-term memory for [OMO](https://github.com/code-yeongyu/oh-my-openagent) agents via [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). Automatically recalls relevant context before each prompt and retains session learnings for future use.

## Setup

### 1. Get an API key

Use a MemoraNexus server you operate and obtain a key from its operator if authentication is enabled. No managed cloud is configured.

### 2. Install the integration

From the `memoranexus-integrations/omo/` directory:

```bash
# Hooks (global)
mkdir -p ~/.omo/hooks
cp hooks/hooks.json ~/.omo/hooks/memoranexus-hooks.json

# Scripts + settings (global)
mkdir -p ~/.omo/plugins/memoranexus/scripts
cp -r scripts/ ~/.omo/plugins/memoranexus/scripts/
cp settings.json ~/.omo/plugins/memoranexus/settings.json

# Rules (per-project — run from your project root)
mkdir -p /path/to/your/project/.omo/rules
cp rules/memoranexus-memory.md /path/to/your/project/.omo/rules/memoranexus-memory.md
```

### 3. Set your API key

```bash
export MEMORANEXUS_API_TOKEN=example-api-key
```

Or persistently in `~/.memoranexus/omo.json`:

```json
{
  "memoranexusApiToken": "example-api-key"
}
```

### 4. Allow env vars in OMO config

In `~/.config/opencode/oh-my-openagent.jsonc`:

```jsonc
{
  "mcp_env_allowlist": [
    "MEMORANEXUS_API_URL",
    "MEMORANEXUS_API_TOKEN",
    "MEMORANEXUS_BANK_ID"
  ]
}
```

That's it. Start OMO and memory works automatically.

## Self-Hosted (optional)

Configure a server you operate:

```bash
export MEMORANEXUS_API_URL=http://localhost:8888
```

Or in `~/.memoranexus/omo.json`:

```json
{
  "memoranexusApiUrl": "http://localhost:8888",
  "memoranexusApiToken": null
}
```

No API token is required for local instances.

## How It Works

| Hook Event | When | Action |
|---|---|---|
| `SessionStart` | Session begins | Health check; warn if API key missing |
| `UserPromptSubmit` | Before each prompt | Query MemoraNexus for relevant memories; inject as context |
| `Stop` | Agent finishes | Extract transcript; send to MemoraNexus for fact extraction |
| `SubagentStop` | Sub-agent finishes | Same as Stop — captures sub-agent learnings |
| `SessionEnd` | Session terminates | Force final retain for short sessions |

All hooks degrade gracefully: if MemoraNexus is unreachable, OMO continues working normally without memory.

## Configuration

Settings are loaded in order (later wins):

1. `settings.json` (plugin defaults — local URL example)
2. `~/.memoranexus/omo.json` (user overrides)
3. `MEMORANEXUS_*` environment variables

### Key Settings

| Setting | Env Var | Default | Description |
|---|---|---|---|
| `memoranexusApiUrl` | `MEMORANEXUS_API_URL` | `http://localhost:8888` | API endpoint |
| `memoranexusApiToken` | `MEMORANEXUS_API_TOKEN` | — | Bearer token supplied by your server operator if authentication is required |
| `bankId` | `MEMORANEXUS_BANK_ID` | `omo` | Memory bank name |
| `autoRecall` | `MEMORANEXUS_AUTO_RECALL` | `true` | Auto-recall before prompts |
| `autoRetain` | `MEMORANEXUS_AUTO_RETAIN` | `true` | Auto-retain after responses |
| `retainEveryNTurns` | — | `10` | Retain frequency (turns) |
| `recallBudget` | `MEMORANEXUS_RECALL_BUDGET` | `mid` | Recall depth (`low`/`mid`/`high`) |
| `dynamicBankId` | `MEMORANEXUS_DYNAMIC_BANK_ID` | `false` | Per-project bank isolation |
| `debug` | `MEMORANEXUS_DEBUG` | `false` | Enable debug logging to stderr |

### Dynamic Bank IDs

Enable per-project memory isolation:

```json
{
  "dynamicBankId": true,
  "dynamicBankGranularity": ["agent", "project"]
}
```

This creates banks like `omo::myproject`, `omo::other-repo`, etc.

### Multi-Bank Recall

Query additional banks alongside the primary one:

```json
{
  "recallAdditionalBanks": ["shared-team-knowledge"]
}
```

## Architecture

```
OMO (orchestrator)
 ├── SessionStart hook → health check
 ├── UserPromptSubmit hook → recall memories → inject as additionalContext
 ├── Stop hook → retain session transcript (async)
 ├── SubagentStop hook → retain sub-agent findings (async)
 └── SessionEnd hook → force final retain
```

## Testing

```bash
# Run unit tests
cd memoranexus-integrations/omo
pip install pytest
python -m pytest tests/ -v

# Run interactive demo against a local MemoraNexus server
MEMORANEXUS_API_URL=http://localhost:8888 python demo.py
```
