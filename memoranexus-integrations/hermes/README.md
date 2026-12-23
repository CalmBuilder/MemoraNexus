> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.

# MemoraNexus Memory Provider for Hermes Agent

Long-term memory with knowledge graph, entity resolution, and multi-strategy retrieval. Supports cloud, local embedded, and local external modes.

This repository includes a [Hermes Agent](https://github.com/NousResearch/hermes-agent) memory-provider plugin at [CalmBuilder/MemoraNexus](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/hermes). Catalog publication, plugin installation, and automated retain/recall have not been verified end to end for this project. The separate self-hosted MCP path and `hermes mcp test` were verified against a running service; see [Connect Hermes Agent](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-docs/docs/developer/hermes-agent-integration.md).

As of 2026-12-05, public `main` at `f7045db` does not contain the standalone dependency-source fix in the local worktree. Source installation may fail until a revision containing the fix is published. Use the verified MCP path until native plugin installation and automatic memory have been tested in your environment.

In a recent isolated local test, the Hermes loader loaded a copy of the current plugin with skill registration disabled. A test script explicitly called `sync_turn` with synchronous retain enabled, waited for its writer queue, and verified the synthetic conversation was persisted through the running API and PostgreSQL/pgvector. A new provider instance then explicitly ran synchronous `prefetch` and returned the synthetic project owner and budget. The disposable bank used chunks mode with consolidation disabled, local ONNX embeddings, and RRF; no model was deliberately invoked. The test reused dependencies from an existing Python environment. It does not verify plugin installation, automatic invocation during a real Hermes conversation, model tool selection, gateways, or the default asynchronous configuration. Test those separately in your own environment.

[View Changelog →](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-docs/src/pages/changelog/integrations/hermes.md)

## Install

The following is a historical catalog-install example; the current catalog listing and these commands have not been verified for this project. The source-path installation steps in the connection guide also require validation in your own Hermes version:

```bash
hermes plugins install memoranexus
hermes memory setup           # select "memoranexus"
```

Historical Hermes versions may prompt to enable a plugin or install dependencies. Flags and dependency behavior depend on the installed Hermes version; check its current help and test unattended setup separately. The plugin declares SDK and embed wheel dependencies in `pyproject.toml` and points to this project's GitHub Release assets.

The historical integration describes memory providers as exclusive and configured by `memory.provider` in `config.yaml`; verify how your Hermes version enables and selects providers. A successful MCP connection does not enable this plugin or automatic memory.

### How `local_embedded` runs

The MemoraNexus server is **not** a dependency of Hermes' venv. `local_embedded` starts it as a
separate process and talks HTTP to it. The embed manager prefers local source or an installed
`memoranexus-api`. It will not download an unpublished package by default;
`MEMORANEXUS_EMBED_ALLOW_PACKAGE_DOWNLOAD=1` explicitly enables package download fallback. The manager does not verify the source; `uvx` can use its configured or default index, so verify that source yourself.
The plugin and its dependencies must be installed and validated from available source.

A historical dependency analysis reported incompatible Hermes environment pins and large platform-dependent local-ML packages. These figures and version pins are not measurements of the current deployment; dependency resolution and disk usage depend on the selected Hermes release and platform.

`_new_embedded_client` combines `memoranexus_embed.get_embed_manager()` and `memoranexus_client.MemoraNexus`. Existing profile paths are intended to be reused where compatible; preserve and back up the configured database, profile, and environment before changing versions. Automatic migration or data compatibility has not been verified end to end for this project.

To run the daemon on a database you already have instead of its own pg0, set
`MEMORANEXUS_API_DATABASE_URL` (or `MEMORANEXUS_EMBED_API_DATABASE_URL`) in `$HERMES_HOME/.env` or in the
profile env. The plugin writes it into the profile env, so every daemon it launches connects to that
database.

The current plugin does not call `tools.lazy_deps.install_specs`. Hermes package management and update behavior depend on the installed Hermes version; verify dependencies and gateway behavior locally.

## Coming from the built-in provider

The following describes a historical built-in-provider migration. Current catalog availability, automatic installation, and compatibility with existing configurations have not been verified for this project; back up the configured data and inspect your Hermes installation before changing it.

Some historical Hermes builds reported migrating a configured memory provider to a catalog plugin. The following log is a historical example, not evidence that the current plugin is published or will install automatically:

```
✓ Memory provider 'memoranexus' moved out of core — installed its plugin from the catalog
  (your memory.memoranexus settings and data are unchanged).
```

Memory data belongs to the configured server or embedded profile. Before changing a provider, verify which database and profile are actually in use, preserve their configuration, and confirm that the chosen version can read the data.

An older guide suggested the following manual catalog command if migration failed; catalog availability and this command remain unverified:

```bash
hermes plugins install memoranexus
```

## Updating

Plugin update and dependency-rebuild behavior varies with the Hermes release and installation source. The commands below describe historical catalog and source workflows; neither has been verified end to end for this project.

Historical documentation reported a catalog refresh interval; do not assume a current listing, cache interval, or published pin without checking the installed Hermes version.

### Follow the official pin (default)

Historically this command selected a catalog pin. The existence and provenance of a current catalog entry have not been verified:

```bash
hermes plugins update memoranexus    # move to the catalog's current pin
```

The meaning of `hermes plugins list`, update notices, and update commands depends on the installed Hermes version. Verify them before using an unattended update.

### Pin a specific release

For a version you choose and freeze, the following source-path command is a historical example; validate the installer and the exact commit in your environment:

```bash
hermes plugins install CalmBuilder/MemoraNexus/memoranexus-integrations/hermes \
  --force --ref <40-character-commit-sha>
```

Replace the whole placeholder, angle brackets included: `<` and `>` are redirection operators in
most shells, so leaving them in makes the command fail to parse. And if you copy both lines, keep
the trailing `\` at the end of the first one or join them into a single line, since a `\` followed
by anything other than a newline is also a parse error.

The historical installer expected a full 40-character commit SHA for `--ref`; check your Hermes version. Inspect the [release](https://github.com/CalmBuilder/MemoraNexus/releases) and [the plugin's history](https://github.com/CalmBuilder/MemoraNexus/commits/main/memoranexus-integrations/hermes) before selecting a revision.

Pinning and updates are installer-version dependent; verify the actual installed revision and dependency sources after changes.

### Track the latest development code

The following historical source-path example tracks development code. Its exact behavior and installation have not been verified end to end:

```bash
hermes plugins install CalmBuilder/MemoraNexus/memoranexus-integrations/hermes
hermes plugins update memoranexus    # now a git pull of our main branch
```

Development code can change. Review and pin a known revision when reproducibility matters.

Historical documentation referenced [`plugin-catalog/memoranexus.yaml`](https://github.com/NousResearch/hermes-agent/blob/main/plugin-catalog/memoranexus.yaml); it does not establish that this project has a currently published or verified entry.

## Requirements

- **Cloud:** An explicitly configured HTTP(S) server URL and API key are required. No managed cloud is configured.
- **Local Embedded:** A locally available API/daemon, database, and a compatible LLM for extraction or synthesis. An API key is only needed if the selected model provider requires one. Local model dependencies and files must be available.
- **Local External:** A running MemoraNexus instance (Docker or self-hosted) reachable over HTTP.

## Setup

```bash
hermes memory setup    # select "memoranexus"
```

The setup wizard configures the plugin and may offer an optional starter template. Skip it to avoid additional setup and refresh operations. Memory extraction, reflection, consolidation, or scheduled refreshes can incur model costs depending on your deployment; the current plugin workflow has not been verified end to end.

Historical local-external configuration example (set a reachable server address and verify how your Hermes version applies these settings; the environment-only mode is ignored when a config file already exists):
```bash
export MEMORANEXUS_MODE=local_external
export MEMORANEXUS_API_URL=http://localhost:8888
# Set MEMORANEXUS_API_KEY only if your server requires a bearer token.
hermes config set memory.provider memoranexus
```

### Cloud

No managed cloud is configured. The retained `cloud` mode requires an explicit HTTP(S) URL and API key, including through `MEMORANEXUS_API_URL` and `MEMORANEXUS_API_KEY`. You can also use Local External with an operator-provided server.

### Local Embedded

The `local_embedded` integration starts a separate daemon. It can use its embedded PostgreSQL or an explicitly configured database; an available LLM is needed for extraction and synthesis, with a key only when its provider requires one. The configured idle timeout defaults to 300 seconds. The daemon is selected from local source or installed components; downloading a package is disabled unless `MEMORANEXUS_EMBED_ALLOW_PACKAGE_DOWNLOAD=1` explicitly enables fallback. The manager does not verify the source; check the configured or default `uvx` index yourself. This path has not been validated end to end for the current project.

An OpenAI-compatible endpoint can be configured with `openai_compatible`; verify your endpoint and model.

Daemon startup logs: `~/.hermes/logs/memoranexus-embed.log`
Daemon runtime logs: `~/.memoranexus/profiles/<profile>.log`

To open the MemoraNexus web UI (local embedded mode only):
```bash
memoranexus-embed -p hermes ui start
```

### Local External

Points the plugin at an existing MemoraNexus instance you're already running (Docker, self-hosted, etc.). No daemon management — just a URL and an optional API key.

## Config

Each Hermes profile has its own config file: `$HERMES_HOME/memoranexus/config.json` (`~/.hermes/memoranexus/config.json`
for the default profile). `hermes memory setup` writes it. The plugin reads the first of these that exists and is
not empty:

1. `$HERMES_HOME/memoranexus/config.json` — this profile only
2. `~/.memoranexus/config.json` — shared by every profile
3. Environment variables (see [Environment Variables](#environment-variables))

A profile has exactly one config file. To change settings for one platform, chat or thread (another bank, no
auto-recall, extra recall banks, different tags), add a [`chats`](#per-chat-settings--chats) entry. To derive banks
from the repository, workspace, platform, user or chat, use `bank_id_template` or the
[multiple banks](#multiple-banks) settings below. For fully separate setups, use separate Hermes profiles.

Some keys also accept an older name: `apiKey` for `api_key`, `budget` for `recall_budget`, `prefetch_method` for
`recall_prefetch_method`, `llmApiKey` for `llm_api_key`.

### Connection

| Key | Default | Description |
|-----|---------|-------------|
| `mode` | setup defaults to `local_external` | `cloud`, `local_embedded`, or `local_external`. With no configuration the plugin does not enable itself. |
| `api_url` | local external: `http://localhost:8888`; cloud: none | Address reachable from Hermes. Cloud requires an explicit HTTP(S) URL; `MEMORANEXUS_API_URL` is also supported. |
| `api_key` | — | MemoraNexus API key. Required for cloud, optional for local_external. Falls back to `MEMORANEXUS_API_KEY` when unset; the setup wizard stores it there. |
| `timeout` | `120` | Seconds to wait for each MemoraNexus API request. Falls back to `MEMORANEXUS_TIMEOUT` when unset. The reply waits on a memory tool call, so `memoranexus_recall` and the page tools give up after 30 seconds at most; `memoranexus_reflect`, which can legitimately run for a minute on a big bank, keeps the full `timeout`. |

### Memory Bank

| Key | Default | Description |
|-----|---------|-------------|
| `bank_id` | `hermes` | Memory bank name (static fallback used when `bank_id_template` is unset or resolves empty) |
| `bank_id_template` | — | Optional template to derive the bank name dynamically. Placeholders: `{profile}`, `{workspace}`, `{project}`, `{platform}`, `{user}`, `{session}`, `{chat}` (the chat id), `{thread}` (the thread or topic id). `{project}` is the name of the git repository Hermes runs in; every worktree of a repository resolves to the same name, and it is empty outside a repository or for one rooted at your home directory. Example: `hermes-{profile}` isolates memory per active Hermes profile, `{project}` gives each repository its own bank. Empty placeholders collapse cleanly (e.g. `hermes-{user}` with no user becomes `hermes`). |
| `mirror_to_own_bank` | `false` | Also write to `bank_id` when the template resolves to a different bank, so a profile keeps its own memory while working in project banks. |
| `additional_banks` | — | Extra banks to write to and recall from, in priority order. |
| `recall_additional_banks` | — | Extra banks to recall from but never write to, searched after the write banks. Alias `recallAdditionalBanks`, the name the Claude Code integration uses. A bank also listed in `additional_banks` stays writable. |
| `trusted_project_dirs` | — | Absolute folders whose git repositories may choose their own bank with a `.memoranexus/config.toml`. Empty by default, so a cloned repository cannot redirect your memory. |

A bank's missions, dispositions, mental models and directives come from a [bank template](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-docs/src/data/templates), which `hermes memory setup` can offer, or from the bank's config (control plane or `PATCH /v1/default/banks/{bank_id}/config`). The old `bank_mission` and `bank_retain_mission` keys are not read. Selecting a bank or filtering by tag does not provide authentication or authorization; configure those on the server.

#### Multiple banks

The primary bank is chosen in this order: a [`chats`](#per-chat-settings--chats) entry's `bank_id`, then a `.memoranexus/config.toml` in a trusted repository, then `bank_id_template`, then `MEMORANEXUS_BANK_ID` or `bank_id`. Writes go to the primary, then `bank_id` when `mirror_to_own_bank` is on, then each `additional_banks` entry. Recall searches the same banks and then each `recall_additional_banks` entry, all at once, each with the configured budget and `recall_max_tokens` (or an even share of it when `recall_max_tokens_mode` is `split`); results are merged in that order and deduplicated by text. Reflect uses the primary bank only.

The three list settings take a JSON list or comma-separated text; use the JSON form for a value that contains a comma.

A failing extra bank is skipped for five minutes (a recall that failed because the connection dropped skips the bank for that turn only: every bank sharing the connection fails at once, and none of them is down), with one warning when it goes down and one info line when it answers again; recall and writes cool down separately. An automatic save an extra bank missed, by failing or by cooling down, is kept and sent to that bank once it answers again, without holding back the primary. An extra bank that has not answered after 80% of `timeout` counts as failing, so it never costs the primary its results. A failing primary bank fails the call exactly as it does with a single bank, and a write stops there, before any extra bank is touched.

A repository that is itself inside one of the `trusted_project_dirs` (a linked worktree is judged by where the worktree is) can name its bank in `.memoranexus/config.toml` at its root or in any folder below it:

```toml
bank_id = "acme-billing"
```

The lookup stops at the repository root. Only `bank_id` is read.

The folder is the one the Hermes session runs in, for `{project}` too. Sessions the gateway hosts (Desktop, Webapp,
`hermes -z`, Kanban workers) take it from the session, and the init log says `folder from session cwd`. A session with
no folder, such as a Telegram chat or an API-server call, keeps the static `bank_id`: the folder the gateway was started
in never counts.

### Per-chat settings — `chats`

One profile often serves several places at once: Telegram topics, a Discord DM, a capture channel, the CLI. `chats`
changes settings for some of them. Each key names a place, each value holds settings, and **any setting on this page
can go in an entry**, with the same name and meaning as at the top level:

```json
{
  "bank_id": "hermes",
  "auto_recall": true,
  "chats": {
    "pocket": { "auto_recall": false },
    "telegram/-1009999999999": { "recall_additional_banks": ["peptides"] },
    "telegram/-1001234567890": { "bank_id_template": "project-a-{thread}" },
    "telegram/-1001234567890/42": { "bank_id": "home-automation" },
    "discord": { "retain_tags": ["chat:{chat}"], "recall_indicator": false }
  }
}
```

- `pocket` (a platform alone): every chat on that platform. Here, no auto-recall on a capture channel.
- `telegram/-1009999999999` (platform and chat): one chat. Here, it also reads the `peptides` bank; other chats don't.
- `telegram/-1001234567890` with a template: a bank per forum topic (`project-a-17`, `project-a-42`, …), and
  `project-a` for messages outside a topic.
- `telegram/-1001234567890/42` (platform, chat and thread): one topic. Here, its own bank.

**Finding the key.** Hermes tells the plugin where each conversation happens, and the key is those values joined by
`/`: `platform`, then `chat_id`, then `thread_id` when there is one. To get it, send one message in the chat and look
for this line in Hermes' log (`~/.hermes/logs/agent.log`):

```
MemoraNexus initialized: chat=telegram/-1001234567890/42 (no chats entry), mode=cloud, …, bank=hermes (from bank_id), …
```

Copy the `chat=` value into `chats`. After the next message the same line shows which entry matched
(`chats['telegram/-1001234567890/42']`) and which bank it picked. The three values are also stored on every memory
the plugin saves (`platform`, `chat_id`, `thread_id` in its metadata), so a chat that already has memories can be
read off them in the control plane. Use ids, not chat names: names can change, ids don't. `platform` is Hermes'
own name for it (`telegram`, `discord`, `slack`, `whatsapp`, `cli`, a platform plugin's name, …).

**Which entry applies.** The most specific key that exists: `platform/chat/thread`, then `platform/chat`, then
`platform`. Only that one entry applies. Entries don't stack, so a topic entry doesn't inherit its group's entry;
repeat a setting in both if both need it. With no matching entry, the top level applies unchanged.

**How an entry merges.** A setting in the entry replaces the top-level value. Lists are replaced, not added to:
`"recall_additional_banks": ["shared", "peptides"]` reads exactly those two, and `[]` reads none. An entry's
`bank_id` is that chat's bank. It wins over `MEMORANEXUS_BANK_ID`, a repository's `.memoranexus/config.toml` and the
top-level `bank_id_template`, unless the same entry also sets `bank_id_template`. Settings that don't exist yet
work the same way: anything the plugin reads from its config can go in an entry.

**Things to know.**

- The entry is picked when Hermes sets up the agent for a chat. After editing `chats`, restart the gateway
  (`hermes gateway restart`) so every chat picks up the change.
- Moving a chat to another bank doesn't move its memories. Earlier memories stay in the old bank; add it to that
  entry's `recall_additional_banks` to keep reading them.
- Whether the plugin is available at all (`mode`, and the API key for cloud) is checked with the top-level settings
  before a chat is known. An entry can still point one chat at another server with `mode`, `api_url` and `api_key`.
- With `local_embedded`, the daemon's own settings (the [Local Embedded LLM](#local-embedded-llm) keys) belong to
  its `profile`. To change them for one chat, set a different `profile` in the same entry, so that chat gets its
  own daemon instead of restarting the shared one.
- A Discord thread has its own `chat_id`, and Hermes doesn't tell the plugin its parent channel. Give each thread
  its own entry, or use a `discord` platform entry.
- `chats` is read from `config.json` only; there is no environment variable for it. Entries don't nest.

#### Tag placeholders

`retain_tags`, `recall_tags`, `recall_exclude_tags` and `reflect_tags` accept `{platform}`, `{chat}`, `{thread}`, `{user}`, `{profile}`,
`{workspace}` and `{project}`, so one bank can be split softly by chat or topic:

```json
{ "retain_tags": ["topic:{thread}"], "recall_tags": ["topic:{thread}"], "recall_tags_match": "any_strict" }
```

A tag whose placeholder is empty is omitted (`topic:{thread}` outside a thread adds no tag), so this example does not restrict by topic in a chat without topics. Values are not normalized like bank names. Tags are filters, not an access-control boundary; non-strict matching can also include untagged memories.

### Recall

| Key | Default | Description |
|-----|---------|-------------|
| `recall_budget` | `mid` | Recall thoroughness: `low` / `mid` / `high` |
| `reflect_budget` | same as `recall_budget` | Reflect thoroughness for the `memoranexus_reflect` tool and `recall_prefetch_method: reflect`: `low` / `mid` / `high`. Keep it `low` on a large bank where a `mid` reflect runs past the server's timeout, while recall stays `mid`. |
| `recall_prefetch_method` | `recall` | Auto-recall method: `recall` (raw facts) or `reflect` (LLM synthesis) |
| `recall_max_tokens` | `4096` | Target fact-text token budget for recall; it is not a hard cap on the complete response. If no fact fits, the server can return the highest-ranked fact whole even when it exceeds the budget. |
| `recall_max_tokens_mode` | `per_bank` | With several recall banks, `per_bank` requests the full budget per bank; `split` divides the requested budget across banks, with at least one token each. Individual server results can exceed their share, so the combined result is not a hard cap. |
| `recall_max_input_chars` | `800` | Maximum input query length for auto-recall |
| `recall_prompt_preamble` | — | Custom preamble for recalled memories in context |
| `recall_query_strip_patterns` | — | Regexes, one per line (or a JSON list): lines of the incoming message that match any of them are removed from the auto-recall query before `recall_max_input_chars` is applied. Use it for boilerplate that repeats on every message, such as a provenance header, which would otherwise fill the query and make recall find nothing. If every line matches, the full message is used. The message the model sees is unchanged, and the `memoranexus_recall` tool is not affected. |
| `session_context` | — | Mental models and pages to add to the system prompt when a session starts, in the order listed: a JSON list or comma-separated text of `mental_model:<id>` or `page:<id>` (a bare id is a mental model). Each is read once per session (no LLM call, 5 s limit) and stays the same for the whole session, so prompt caching keeps working; an update shows up in the next session. One that cannot be read is skipped with a warning. In `local_embedded` mode it is skipped when the local daemon is not running yet. |
| `recall_tags` | — | Tags to filter when searching memories: a JSON list (e.g. `["project-x", "team"]`) or comma-separated text (`"project-x, team"`). Accepts the [tag placeholders](#tag-placeholders). |
| `recall_tags_match` | `any` | Tag matching mode: `any` / `all` / `any_strict` / `all_strict`. Non-strict modes can include untagged memories; tags do not enforce access control. |
| `recall_exclude_tags` | — | Tags to keep out of recall (auto-recall and the `memoranexus_recall` tool), as a JSON list or comma-separated text (e.g. `"draft, scratch"`). A memory carrying any of them is skipped but stays in the bank; untagged memories and other tags are unaffected. Combines with `recall_tags`; does not apply to reflect. Accepts the [tag placeholders](#tag-placeholders). |
| `reflect_tags` | — | Tags that scope what reflect reasons over (the `memoranexus_reflect` tool and `recall_prefetch_method: reflect`), as a JSON list or comma-separated text. Unset, reflect uses the whole bank; `recall_tags` does not apply to reflect. Accepts the [tag placeholders](#tag-placeholders). |
| `reflect_tags_match` | `any` | Tag matching mode for `reflect_tags` |
| `recall_types` | `observation` | Fact types surfaced by recall (both auto-recall and the `memoranexus_recall` tool). Comma-separated string or JSON list. **Default narrowed to `observation` only** (see "Behavior change" below). Set to `observation,world,experience` to also include raw facts. |
| `recall_min_scores` | — | Minimum relevance per score field, as a JSON object (e.g. `{"reranker": 0.25}` or `{"semantic": 0.5}`). Applies to both auto-recall and the `memoranexus_recall` tool. See the tip below. |
| `auto_recall` | `true` | Automatically recall memories before each turn |
| `recall_cron` | `false` | Also auto-recall in scheduled (cron) runs. Off by default: Hermes starts every cron prompt with a fixed notice longer than `recall_max_input_chars`, so the recall would search for that notice instead of the job and inject unrelated memories. The `memoranexus_recall` and `memoranexus_reflect` tools still work in cron runs. |
| `recall_sync` | `false` | Recall synchronously against the *current* message each turn (higher relevance, adds recall latency). Default off: recall runs in the background and is injected on the next turn. The first message of a session starts its own recall and waits up to 3s for it, since nothing ran before it; a slower server leaves that message without memory and injects the result on the next turn. |
| `recall_indicator` | `true` | Show a `💭 MemoraNexus — recalled N memories` status line when auto-recall injects memory. Turn off for customer-facing agents. |

Each recalled memory, in auto-recall and in the `memoranexus_recall` tool, carries its dates so the model can tell an old fact from a fresh one: `- <text> (mentioned: 2026-10-18) [occurred: 2026-09-01 → 2026-09-03]`. `mentioned` is when the fact was stated, `occurred` is when the event itself happened. Dates are shown in Hermes' configured timezone; a memory without a date shows none.

> **Behavior change — `recall_types` defaults to `observation` only.**
>
> Previously recall returned all three fact types. It now returns only observations.
>
> Per [MemoraNexus's docs](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-docs/docs/developer/observations.mdx), observations are the **consolidated** knowledge layer MemoraNexus builds on top of raw facts: deduplicated beliefs grounded in evidence, refined as new facts arrive, with proof counts and freshness signals. Raw `world` / `experience` facts are the individual supporting evidence that feeds them. For per-turn context injection, observations are denser per token and avoid feeding the model multiple raw facts that one observation already summarizes.
>
> Restore the broad recall with `"recall_types": "observation,world,experience"` (string or JSON list) in `~/.hermes/memoranexus/config.json`. This applies to **both** auto-recall and the `memoranexus_recall` tool — both read the same `recall_types` setting (the tool schema has no per-call `types` argument), so narrowing the default narrows both paths.

> **Tip — `recall_min_scores` against off-topic recall.** Thresholds such as `{"reranker": 0.25}` and `{"semantic": 0.5}` are examples, not guarantees. `final` applies to merged results; `reranker` depends on the configured reranker and can be skipped after a rank-based fallback, while some rerankers reject that threshold. For a result with a `scores` object, the plugin filters a missing requested field or a value below its floor; if `scores` itself is absent, it keeps the result. Evaluate thresholds on your own data and do not treat them as a strict access gate. This setting is unset by default.

### Pages

Pages are documents MemoraNexus writes from the bank's memories and keeps up to date, each answering one question. The agent reaches them through tools only; nothing is injected automatically. To put a page in every session's system prompt, use `session_context`.

| Key | Default | Description |
|-----|---------|-------------|
| `page_tools` | `true` | Give the agent `memoranexus_search_pages` (find pages about a topic: name, id and opening text), `memoranexus_read_page` (one page in full) and `memoranexus_list_pages` (every page and folder by name). |
| `page_create_tool` | `false` | Also give the agent `memoranexus_create_page` (a name and the question the page answers). Off by default: every page costs model calls each time it refreshes, and the tool tells the agent to create one only when the user asks. Kanban workers that cannot write never get it. |

Renaming, moving and deleting pages are left to the MemoraNexus UI.

### Retain

**What gets saved.** A turn is cleaned the same way whichever way it is saved (one retain per turn,
the sessions API, or the checkpoint before Hermes compresses a conversation):

- the recalled-memory block Hermes adds to a turn is never saved, so a bank's recall does not go back into it, or into another bank;
- files and pages attached with `@file:`/`@url:` are saved as a one-line note naming them, not their content, so an attached page's first person is not read as the user's;
- notices Hermes injects itself (a background process or delegation finishing, a runtime notice) are not saved as the user's words; the agent's reply to one is kept, and a notice nobody answered is not saved at all;
- a tool call keeps only the web addresses among its arguments: paths and commands became facts like "User's scratch directory is ...";
- tool output (command output, file contents, fetched pages) is not sent unless you turn on `retain_tool_outputs`. Off, the session and the checkpoint get a short note in its place. On, they get the output whole: the server keeps it with the session's turns, and the document it saves into memory keeps one short line per tool call, not the output. The per-turn retain never sends it;
- a turn Hermes marks as written by another agent is saved under that agent's name (`Bot` when it has none), not as the user's.

| Key | Default | Description |
|-----|---------|-------------|
| `auto_retain` | `true` | Automatically retain conversation turns. Sub-agent (`delegate_task`) runs are never auto-retained, and kanban workers only with `retain_kanban`; their parent session keeps its own turns. |
| `retain_cron` | `false` | Also auto-retain scheduled (cron) runs. Off by default, so job output stays out of the user's memory; the `memoranexus_retain` tool still works in cron runs. |
| `retain_kanban` | `false` | Let kanban workers write to memory: auto-retain of their turns, the `memoranexus_retain` tool and the copy of built-in memory writes. Off by default, so a worker recalls and reflects on its profile's bank but never writes to it. Turn it on when the workers' runs are the only record of their work. Every run on a task appends to one document per task and profile (`kanban-<task>-<profile>`, tagged `kanban:<task>`), so the task card each run repeats is not stored again as new. |
| `mirror_builtin_memory` | `true` | Copy built-in memory writes (`MEMORY.md`, `USER.md` adds and replaces) into the bank, tagged `builtin-memory`. Turn it off to keep those notes out of a curated bank; the `memoranexus_retain` tool and auto-retain are not affected. |
| `retain_async` | `true` | Process retain asynchronously on the MemoraNexus server |
| `retain_every_n_turns` | `1` | Retain every N turns (1 = every turn) |
| `retain_context` | `conversation between Hermes Agent and the User` | Context label for retained memories. A sentence saying that what a tool fetched belongs to its source, not to the User or the agent, is always added after it |
| `retain_tags` | — | Default tags applied to retained memories; merged with per-call tool tags. JSON list or comma-separated text. Accepts the [tag placeholders](#tag-placeholders). |
| `observation_scopes` | `shared` | How observations are grouped by tag during consolidation: `shared` (one scope for the whole bank, so observations merge across sessions; the `session:`/`parent:` tags stay on the facts for filtering), `combined` (one scope per exact tag set, which here means one per session), `per_tag` (one pass per tag), `all_combinations` (every tag subset, expensive), or a JSON list of tag lists for custom scopes (e.g. `[["user:alice"], ["project-x"]]`). |
| `retain_source` | — | Opt-in `metadata.source` attached to retained memories (identifies the storing client, e.g. `hermes`). Empty by default — no attribution tag ships unless you set it. |
| `retain_strategy` | — | Named retain strategy sent with every stored item (`MEMORANEXUS_RETAIN_STRATEGY`). The bank must define it under `retain_strategies`; an unknown name is ignored by the server. Empty lets the bank decide. |
| `retain_indicator` | `true` | Show a `💭 MemoraNexus — saving to memory…` status line when a turn is saved (or that earlier saves failed, so a broken save path is not silent). Turn off for customer-facing agents. |
| `retain_user_prefix` | `User` | Label used before user turns in auto-retained transcripts. (see [What gets saved](#retain) for a turn another agent wrote) |
| `retain_assistant_prefix` | `Assistant` | Label used before assistant turns in auto-retained transcripts. The tools the agent called that turn go just before it, as one `Tool call: name(url, ...)` line each, so a reply that summarises a page or video is not stored as the agent's or the user's own experience |
| `prefetch_waits_for_retain` | `true` | Before the background recall for the next turn, wait until the turn just saved can be found, so recall includes it. Runs off the reply path and adds no response time. |
| `prefetch_retain_drain_timeout` | `10` | Most seconds that background recall waits for the save above before recalling anyway |

**When a save fails.** Automatic saves are not dropped on the first error:

- If the server can't be reached, times out, answers with a 5xx, or answers 401, 403 or 404 (a wrong `api_url`, port or key), the save is kept and sent again before the next one (and once more at exit), up to 5 tries. After that it is written to `~/.hermes/memoranexus/unsent-retains/` for the next session instead of being dropped. Each save carries its own operation id, so a resend the server already received is not stored twice.
- Five failed saves in a row with the same error log one ERROR naming the URL, at most once an hour.
- After three 404s in a row, the plugin asks the server for its version. If it is not a MemoraNexus API (another service on that port), the plugin reads the URL again (the config's `api_url`, or the profile's port in `local_embedded`), so fixing the config heals a running Hermes without a restart. One ERROR names the old and the new URL.
- If the server accepts a save and its processing fails later, the plugin asks the server to retry it, up to 3 times. It checks before each new save; operations still running at exit are checked by the next session.
- If the bank keeps no document text (`store_document_text` off), it can't append to a session document. The plugin then stops appending and stores the turns in a separate document per process instead.
- Any other 4xx (a 400 or 422, say: the server refused the save itself) is logged and the save is dropped.
- Saves still unsent when Hermes exits (queued, failed, or not finished within 10 seconds) are written to `~/.hermes/memoranexus/unsent-retains/`, and Hermes shows how many. The next session sends them first, to the banks they were meant for. The files are readable by you only, and past 200 files the oldest are deleted. A save that was mid-send at exit may be sent again; with `retain_async` on, the server treats that as a replay. A hard crash (`kill -9`, power loss) can still lose saves that were not written there yet.

**Context compression.** Automatic saves can be disabled, pending, or fail, so ordinary compression does not guarantee that every turn is preserved. With Hermes `compression.checkpoint_required: true`, the plugin attempts a synchronous `checkpoint:pre-compress` save before compression, up to `timeout` seconds. If that save fails or times out, a compatible Hermes caller is expected to retain the full conversation instead of compressing it. Workers without `retain_kanban` cannot write a required checkpoint. Validate this behavior in your installed Hermes version.

### Live session

| Key | Default | Description |
|-----|---------|-------------|
| `sessions_api` | `true` | Send the conversation through MemoraNexus's sessions API instead of retaining each turn. What is sent: each turn's messages and the agent's tool calls (name and the web addresses in the arguments); tool output only with `retain_tool_outputs`. Set `sessions_api: false` to go back to one retain per turn. MemoraNexus saves the turns into memory itself, several at a time (every 10 messages, or once the conversation goes quiet), so a conversation costs far fewer extraction and consolidation calls than one retain per turn (with `auto_retain: false` nothing is saved). A server with sessions turned off (`MEMORANEXUS_API_ENABLE_SESSIONS=false`), or one from before them, answers 404 on the first turn, and from then on every turn is retained per turn. The session saves into the primary bank; banks from `additional_banks` and `mirror_to_own_bank` still get each turn as one retain. |
| `retain_tool_outputs` | `false` | Send tool output (command output, file contents, fetched pages) to MemoraNexus with the conversation: the sessions API (each tool's result as part of the turn) and the context-compression checkpoint. Off, a tool call goes with its name and the web addresses in its arguments only, and its result is a note saying the output was not sent. |
| `thoughts` | `false` | With `sessions_api` on, the session also checks what the agent does against what memory records, and writes a thought when something conflicts. The prompt goes in when a turn starts and each tool call as soon as the tool returns (with its output only under `retain_tool_outputs`); a thought reaches the agent on the next tool result (or before the next turn), never delaying it, and the agent credits a thought it used to you with a `Thanks to MemoraNexus thought #N` line. Each check is a model call. |

### Integration

| Key | Default | Description |
|-----|---------|-------------|
| `memory_mode` | `hybrid` | How memories are integrated into the agent |

**memory_mode:**
- `hybrid` — automatic context injection + tools available to the LLM
- `context` — automatic injection only, no tools exposed
- `tools` — tools only, no automatic injection

`tools` disables automatic recall injection but does not disable automatic conversation retention. Set `auto_retain: false` to stop automatic retention of conversation turns. Built-in memory mirroring is separate and can be disabled with `mirror_builtin_memory: false`; the retain tool can still write. Configure authentication and operation permissions for the API; the MCP tool allowlist does not govern native plugin calls.

### Local Embedded LLM

| Key | Default | Description |
|-----|---------|-------------|
| `llm_provider` | — | `openai`, `anthropic`, `gemini`, `groq`, `openrouter`, `minimax`, `ollama`, `lmstudio`, `openai_compatible`. The setup wizard suggests `openai`. |
| `llm_model` | — | Model name (e.g. `gpt-6-luna`, `qwen/qwen3.5-9b`). The setup wizard suggests one per provider. |
| `llm_base_url` | — | Endpoint URL for `openai_compatible` (e.g. `http://192.168.1.10:8080/v1`). Falls back to `MEMORANEXUS_API_LLM_BASE_URL`. |
| `llm_api_key` | — | LLM API key. Usually left out of the file: the setup wizard stores it in `$HERMES_HOME/.env` as `MEMORANEXUS_LLM_API_KEY`. |
| `profile` | `hermes` | Name of the local daemon profile: its data, log and env file under `~/.memoranexus/profiles/` are named after it. Give two Hermes profiles different values to keep their local memory apart. |
| `idle_timeout` | `300` | Seconds of inactivity before the daemon stops; `0` keeps it running. Falls back to `MEMORANEXUS_IDLE_TIMEOUT`. |
| `port_health_grace_timeout` | `30` | Seconds to wait for a slow daemon health check before restarting it. Raise on busy or low-resource machines. `MEMORANEXUS_EMBED_PORT_HEALTH_GRACE_TIMEOUT` wins when set. |

The embedded daemon is a subprocess that cannot see the per-turn secret
scope, so it reads the key from `~/.memoranexus/profiles/<profile>.env`
(materialized owner-only at setup and on config change). Key resolution
order is explicit config → secret scope → the on-disk profile env, and the
rewrite path is fail-closed: a build with no key never clobbers a profile
file that already holds one.

The plugin owns only the LLM, log-level and idle-timeout keys in that file. Anything else in it
(the port memoranexus-embed records, a tenant extension and its `MEMORANEXUS_API_TENANT_API_KEY`) is
left alone and never counts as a config change, and the plugin's client sends that tenant key to
the daemon.

## Tools

Available in `hybrid` and `tools` memory modes:

| Tool | Description |
|------|-------------|
| `memoranexus_retain` | Store information with auto entity extraction; supports optional per-call `tags` |
| `memoranexus_recall` | Multi-strategy search (semantic + entity graph) |
| `memoranexus_reflect` | Cross-memory synthesis (LLM-powered) |
| `memoranexus_search_pages` | Find pages about a topic: one line per page with name, id and opening text (`page_tools`) |
| `memoranexus_read_page` | Read one page in full (`page_tools`) |
| `memoranexus_list_pages` | Every page and folder by name and id (`page_tools`) |
| `memoranexus_create_page` | Create a page from a name and a question, only when the user asks (`page_create_tool`, off by default) |

The plugin instructs the model to store corrections with `memoranexus_retain` when it finds a memory is wrong or outdated. Consolidation may reconcile newer and older facts, but model output and automatic replacement are not guaranteed. Verify the saved fact and resulting observation in the control plane.

## Environment Variables

Set these in the profile's `$HERMES_HOME/.env`. A value in `config.json` wins over its variable, except where noted.

These are used whenever the matching config key is not set:

| Variable | Description |
|----------|-------------|
| `MEMORANEXUS_API_KEY` | MemoraNexus API key (`api_key`) |
| `MEMORANEXUS_API_URL` | API endpoint (`api_url`) |
| `MEMORANEXUS_BANK_ID` | Bank name; when set, wins over `bank_id` in `config.json` (a `bank_id_template` and a `chats` entry's `bank_id` still take precedence) |
| `MEMORANEXUS_TIMEOUT` | API request timeout in seconds (`timeout`) |
| `MEMORANEXUS_LLM_API_KEY` | LLM API key for local_embedded (`llm_api_key`); `MEMORANEXUS_API_LLM_API_KEY` also works |
| `MEMORANEXUS_API_LLM_BASE_URL` | LLM endpoint for local_embedded (`llm_base_url`) |
| `MEMORANEXUS_IDLE_TIMEOUT` | Daemon idle timeout in seconds (`idle_timeout`) |
| `MEMORANEXUS_EMBED_PORT_HEALTH_GRACE_TIMEOUT` | Daemon health-check grace in seconds; wins over `port_health_grace_timeout` |
| `MEMORANEXUS_RETAIN_TAGS` | Default tags on retained memories (`retain_tags`) |
| `MEMORANEXUS_RETAIN_OBSERVATION_SCOPES` | Observation scopes (`observation_scopes`) |
| `MEMORANEXUS_RETAIN_SOURCE` | `metadata.source` on retained memories (`retain_source`) |
| `MEMORANEXUS_RETAIN_STRATEGY` | Named retain strategy (`retain_strategy`) |
| `MEMORANEXUS_RETAIN_USER_PREFIX` | Label before user turns (`retain_user_prefix`) |
| `MEMORANEXUS_RETAIN_ASSISTANT_PREFIX` | Label before assistant turns (`retain_assistant_prefix`) |

These are used **only when there is no config file at all**. Once `hermes memory setup` has written
`config.json`, they are ignored; set the config key instead:

| Variable | Description |
|----------|-------------|
| `MEMORANEXUS_MODE` | Mode: `cloud`, `local_embedded` or `local_external` (`mode`) |
| `MEMORANEXUS_BUDGET` | Recall budget (`recall_budget`) |
| `MEMORANEXUS_REFLECT_BUDGET` | Reflect budget (`reflect_budget`) |
| `MEMORANEXUS_RETAIN_CONTEXT` | Label stored with each retained conversation (`retain_context`) |
| `MEMORANEXUS_RETAIN_INDICATOR` | `false` hides the "saving to memory" status line (`retain_indicator`) |
| `MEMORANEXUS_RECALL_INDICATOR` | `false` hides the "recalled N memories" status line (`recall_indicator`) |
| `MEMORANEXUS_RECALL_SYNC` | `true` recalls against the current message before answering (`recall_sync`) |
| `MEMORANEXUS_SESSIONS_API` | `false` retains each turn instead of using the sessions API (`sessions_api`) |
| `MEMORANEXUS_THOUGHTS` | `true` turns on the live session's checks and thoughts (`thoughts`) |
| `MEMORANEXUS_RETAIN_TOOL_OUTPUTS` | `true` sends tool output to MemoraNexus with the conversation (`retain_tool_outputs`) |

## Client Version

This plugin's current `pyproject.toml` declares `memoranexus-sdk>=1.2.0,<2` and `memoranexus-embed>=1.2.0,<2`. Its dependency sources reference project Release wheels; verify that the installed versions satisfy these constraints. A historical `memoranexus-embed` 0.10.0 issue reported
`Timeout context manager should be used inside a task`. The old update advice and the current installer have not been verified end to end; inspect the installed version and dependency source before changing a working environment.

## Hermes Gateway (Telegram, Discord, Slack)

The plugin is designed for Hermes gateway contexts such as Telegram, Discord, and Slack. Platform availability, provider initialization, and automatic recall must be tested with your installed Hermes version; this project has not verified third-party gateway operation end to end.

Two settings are worth turning off for customer-facing bots: `recall_indicator` and
`retain_indicator`, which otherwise print a `💭 MemoraNexus` status line into the user's channel.

To use different settings in different chats, topics or platforms, see [Per-chat settings](#per-chat-settings--chats).

## Disabling Hermes' built-in memory

Hermes has its own memory store backed by local markdown (`MEMORY.md`, plus a slimmer `USER.md`
profile). If both stores are active, review your own behavior and back up settings before deciding whether to disable either one. The following commands change Hermes settings:

```bash
hermes config set memory.memory_enabled false
hermes config set memory.user_profile_enabled false   # optional: the USER.md profile
```

Setting both to `false` removes the built-in `memory` tool from the agent entirely. Re-enable later
by setting the same flags back to `true`.

When the built-in stores are enabled, the plugin is designed to mirror adds and replacements to its configured banks with `builtin-memory`, `builtin-target:<memory|user>` and `builtin-action:<add|replace>` tags. Removals are not mirrored. Verify successful writes rather than assuming all entries were saved.

## Troubleshooting

**Tools don't appear in `/tools`** — the provider skips tool registration when it isn't configured.
Check `hermes memory status` reports `memoranexus` as the active provider and `Status: available`. In
`memory_mode: context` the tools are hidden on purpose.

**`Status: not available`, or `No module named 'memoranexus_client'`** — this plugin's own packages
(`memoranexus-sdk`, and `memoranexus-embed` for `local_embedded`) are missing from the environment
Hermes is running in. That happens when a venv rebuild dropped the plugin member, or when the gateway
started before the plugin was installed: a running gateway keeps the environment it started with.
Historical troubleshooting suggests `hermes pm repair` and `hermes gateway restart`; verify these commands and dependency sources for your Hermes version. The MemoraNexus server runs as a separate process. The embed manager prefers usable local source or installed components and does not download a missing project package by default; opt-in fallback requires `MEMORANEXUS_EMBED_ALLOW_PACKAGE_DOWNLOAD=1`; the manager does not verify the source, so check the configured or default `uvx` index yourself.

**`Timeout context manager should be used inside a task`** — this was reported with historical `memoranexus-embed` 0.10.0. The current plugin requires `memoranexus-embed>=1.2.0,<2`; check the actual version and trusted dependency source before updating. The installer and upgrade path have not been verified end to end.

**Local daemon not starting** — check the logs. These paths use the default Hermes home and `hermes` profile; adjust them if customized. Logs may contain sensitive information:

```bash
cat ~/.hermes/logs/memoranexus-embed.log     # startup
cat ~/.memoranexus/profiles/hermes.log       # default Hermes profile; adjust if customized
```

**Recall returns nothing** — check the configured bank, tags, model, and completed retain operation; an asynchronously accepted write is not proof that a fact is ready. Observation-only recall can omit raw facts until consolidation. Test with a small synthetic fact and check operation status and results; model calls may incur charges.

## Development

The release and catalog steps below are historical and have not been verified for this project. Review them before use.

### Releasing

```bash
./scripts/release-integration.sh hermes patch    # or minor / major / an explicit semver
```

That bumps the version in **both** `pyproject.toml` and `plugin.yaml` (Hermes reads the latter —
it is the version `hermes plugins list` and the catalog card show), writes the changelog entry,
regenerates the docs skill, commits, and pushes the tag `integrations/hermes/vX.Y.Z`.

Then **open a follow-up PR against `NousResearch/hermes-agent`** bumping `sha` and `version`
together in `plugin-catalog/memoranexus.yaml`. Until that lands, installs stay on the old commit —
the tag alone reaches nobody.

Put the released **commit SHA** in the release notes. Hermes' `--ref` takes a 40-character SHA and
rejects tag names (`_EXACT_COMMIT_RE`), so a user pinning to a specific release needs the SHA, not
`v1.1.0`.

**First release only:** the release creates `changelog/integrations/hermes`, and
`check-integrations.mjs` then requires the doc page to link it. The page is generated, so add the
link to this README (as the other integrations do, absolute so it also works on GitHub):
`[View Changelog →](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-docs/src/pages/changelog/integrations/hermes.md)`. It cannot go in
earlier — the docs build runs `onBrokenLinks: 'throw'` and the page does not exist until the
release commit.

This README is the single source for the docs page. After editing it, regenerate:

```bash
node memoranexus-docs/scripts/sync-hermes-doc.mjs
```

The docs build runs the same script with `--check`, so a stale page fails the build.

```bash
uv sync
uv run pytest tests -v
```

Hermes Agent is not on PyPI, so `tests/conftest.py` stubs the Hermes core interfaces the
plugin imports (`MemoryProvider`, the secret scope, `cfg_get`, ...) and loads this directory
as a package, the way Hermes' plugin loader does. A recording fake client stands in for the
MemoraNexus SDK so the tests assert what the provider actually sends.

Things to know when changing this plugin:

- `config_schema.py` imports from `plugins.memory.config_schema` on purpose: Hermes core loads
  that file directly and its dashboard expects core's `ProviderConfigSchema` type, so it must
  not be vendored.
- The setup wizard imports private helpers from `hermes_cli.memory_setup` (`_curses_select`,
  `_prompt`, ...). Those are Hermes internals, not a public API — expect to own a copy or drop
  the wizard hook if they move.
- `pyproject.toml` is the only dependency authority; bump it when a newer client is needed.
