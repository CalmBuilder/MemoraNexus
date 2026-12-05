> **Package availability:** MemoraNexus-branded packages are not currently published. Package-manager installation commands on this page are historical examples and should not be run until a trusted release is configured. Use the source in this repository; on supported Linux systems, start the server from the repository root with `./app.sh start`. Individual integrations require separate validation.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.

# memoranexus-devin-desktop

Long-term memory for **Devin Desktop** (the editor formerly known as Windsurf / Codeium), powered by [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus).

`memoranexus-devin-desktop init` wires the MemoraNexus **MCP server** into Devin
Desktop and adds always-on recall/retain rules, so the agent has `recall` /
`retain` / `reflect` tools and — guided by the rules — recalls relevant memory at
the start of a task and retains durable facts as it works.

> **Note:** Cognition rebranded Windsurf to Devin Desktop (June 2026). This
> integration configures **both agents Devin Desktop ships** (see below), so
> memory works whichever one you use.

## Two agents, both covered

Devin Desktop runs two agents with **separate** configuration, so `init` wires
each:

| | **Cascade** (legacy Windsurf agent) | **Devin Local** (the successor agent) |
| --- | --- | --- |
| MCP server | `~/.codeium/windsurf/mcp_config.json` (`serverUrl`) | `~/.config/devin/config.json` (`url` + `transport` + `headers`) |
| Tool approval | automatic | pre-seeded allow-rule (`mcp__memoranexus__*`) so tools don't prompt |
| Per-project rule | `.devin/rules/memoranexus.md` | repo-root `AGENTS.md` |
| Global rule | `~/.codeium/windsurf/memories/global_rules.md` | `~/.config/devin/AGENTS.md` |
| Auto-recall | — (rule-driven) | **`SessionStart` hook** injects memory deterministically |
| Retain nudge | — | **`Stop` hook** forces a retain pass before the session ends |
| Visibility | **`post_mcp_tool_use` banner** (`hooks.json`) | native tool cards + rule narration |

Configuring one agent does **not** surface the server in the other, so the
integration writes both. All the file edits are surgical — dedicated files, or a
fenced managed block inside shared files (`AGENTS.md`, `global_rules.md`,
`hooks.json`). Paths above are macOS/Linux; on Windows the Devin Local config
lives under `%APPDATA%\devin\` (Cascade stays under `~/.codeium/windsurf\`).

### Hooks (Devin Local) — deterministic memory, always visible

The MCP tools + rules are *model-driven* — the agent recalls/retains because the
rule tells it to. For Devin Local, `init` also adds two hooks (opt out of both
with `--no-hooks`):

- **`SessionStart` auto-recall** — recalls project + global memory and injects it
  into the agent's context at the start of every session, so relevant memory
  loads **even if the model forgets to call `recall`**. It **always reports
  status** (loaded N / empty / unavailable) so memory use is never silent, and
  never blocks a session.
- **`Stop` retain-nudge** — before the agent stops, it forces one retain pass
  (the model decides *what* is durable and calls `retain`). Loop-guarded. Costs
  one extra turn per session; opt out with `--no-retain-hook`.

**Why not fully-automatic retain?** Devin's hooks can't hand a script the
conversation transcript, so a hook can't summarize-and-retain on its own — the
nudge is the closest deterministic option (guaranteed *trigger*, model authors
the content). Cascade can't do either hook (its hooks can't inject context), so
recall/retain there stay model-driven — but `init` adds a `post_mcp_tool_use`
banner (`show_output`) so Cascade **visibly shows** every `🧠 MemoraNexus: <tool>
used`.

## Two-tier memory: global + per-project

Memory is split across two MemoraNexus **banks** (isolated memory scopes), so work
on one repo never bleeds into another:

- **Global bank** (`devin-desktop`) — your cross-project memory: preferences,
  coding style, who you are. Shared across every project.
- **Project bank** (`devin-desktop-<slug>`) — this repository's memory:
  architecture, decisions, conventions. The `<slug>` is derived from the repo's
  **git remote**, so it's stable across machines and identical for teammates.

The MCP server runs in **multi-bank mode** (a single endpoint ending in `/mcp/`),
and the always-on rule tells the agent which `bank_id` to use — recall both banks
at task start, retain project facts to the project bank and user facts to the
global bank. An `X-Bank-Id` header names the global bank as the default.

### Opting out of the shared layer (`--no-global-bank`)

If you'd rather your preferences *not* follow you across repos, pass
`--no-global-bank` (local-only mode): everything — project facts **and** your
preferences — stays in that repo's project bank, nothing is shared, and the
global rule files aren't written. Good for keeping work and personal machines
separate, or when a shared profile isn't wanted.

## Install

```bash
pip install memoranexus-devin-desktop
cd your-project
memoranexus-devin-desktop init --api-token YOUR_MEMORANEXUS_API_KEY
```

`init` (run inside a repo) derives the project bank from your git remote and
wires **both agents**: the MCP server entries, the per-project rules (**commit
`./.devin/rules/memoranexus.md` and `./AGENTS.md`** so teammates share the project
bank), and the global rules. Then **activate the server** in whichever agent you
use (config isn't hot-reloaded):

- **Cascade** — open the MCP panel and press **Refresh**.
- **Devin Local** — open the **Devin MCP Marketplace**, find `memoranexus` under
  **Installed**, and click **Connect**.

The `memoranexus` tools then load and are used automatically. (Not sure which agent
you're on? Check the **agent selector** in the bottom-right of Devin Desktop.)

### Verify it's working

Start a session and you'll *see* memory is on — nothing is silent:

- **Devin Local** — the reply opens with a status line like
  `🧠 MemoraNexus preloaded 3 memories for this session` (or `no memory yet`, or
  `⚠️ memory unavailable this session`). Every hook run is also logged to
  `~/.memoranexus/devin-hook.log`, so you can confirm the recall/retain hooks fired.
- **Cascade** — each `recall`/`retain` shows as a tool card, and expanding the
  `post-tool hooks` line reveals the `🧠 MemoraNexus: <tool> used` banner.
- `memoranexus-devin-desktop status` lists every component as installed for both
  agents, and the banks it resolved.

Connect to your own server
with `--api-url http://localhost:8888` (no token needed for an open local
server). Pass `--bank-id <id>` to set the project bank explicitly, or
`--global-bank <id>` to change the cross-project bank. Run
`memoranexus-devin-desktop init --print-only` to see everything it would write
without touching a file.

## Commands

| Command | Description |
| --- | --- |
| `memoranexus-devin-desktop init` | Wire both agents' MCP server + memory rules (derives the project bank) |
| `memoranexus-devin-desktop status` | Show resolved banks + whether each agent is configured |
| `memoranexus-devin-desktop uninstall` | Remove the MCP server + memory rules from both agents |

## Configuration

| Setting | Env var | Default |
| --- | --- | --- |
| API URL | `MEMORANEXUS_API_URL` | `http://localhost:8888` |
| API token | `MEMORANEXUS_API_TOKEN` | _(none; required for Cloud)_ |
| Global bank | `MEMORANEXUS_DEVIN_DESKTOP_GLOBAL_BANK` | `devin-desktop` |
| Project bank | `MEMORANEXUS_DEVIN_DESKTOP_BANK_ID` | _(derived from git remote)_ |

## Development

```bash
uv sync
uv run pytest tests -v -m 'not requires_real_llm'   # deterministic suite
uv run pytest tests -v -m requires_real_llm          # gated MCP-endpoint check
```

## License

MIT
