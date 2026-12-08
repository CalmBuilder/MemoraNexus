---
title: Connect Hermes Agent
description: Connect Hermes Agent to a self-hosted MemoraNexus server using MCP or the memory provider.
---

# Connect Hermes Agent

Hermes Agent can use MemoraNexus in two ways:

- **MCP connection:** the agent receives memory tools and calls them when needed. This is the simplest way to try the integration.
- **Memory provider plugin:** Hermes can also save conversation turns and inject relevant memories automatically. This requires the plugin and its Python dependencies.

The two paths are independent. Adding an MCP server does not by itself enable automatic saving or recall. This guide uses a self-hosted MemoraNexus server; no managed cloud or MemoraNexus package registry is configured.

## Before you start

Start MemoraNexus from its repository and check readiness:

```bash
./app.sh start
curl -fsS http://127.0.0.1:8888/health/ready
```

The response should report a healthy service and database. This check does not prove that an LLM provider is configured. Fact extraction and reflection need a working model; check the server configuration before using those features. For a separate Hermes machine, replace `127.0.0.1` with an address reachable from that machine. Use a server you control and protect it with your own network and authentication controls.

Create a separate test bank in the console, for example `hermes-demo`. Confirm the name is unused or choose a unique name, then replace it consistently in the commands and configuration below. Do not use another user's bank for testing. The examples below assume Hermes and the API run on the same machine.

## Option 1: connect through MCP

```bash
hermes mcp add memoranexus --url "http://127.0.0.1:8888/mcp/hermes-demo/"
hermes mcp test memoranexus
```

For a server without authentication, answer **no** to the authentication prompt. If the server requires a token, answer **yes** and enter the token through the prompt; do not place it in a shared document. Choose the tools the agent is allowed to use. A successful test reports `Connected` and lists tools such as `retain`, `recall`, and `reflect`; the count depends on the server's enabled features. Start a new Hermes session, or use `/reload-mcp` in an existing session.

For example, ask the agent to save “Project Starship owner is Lin Lan and the budget is 720,000 yuan”, then ask it to use the recall tool to find the project owner. Verify the source and stored memory in the MemoraNexus console. Tool calls can write or delete data: enable only the tools appropriate for the agent's permissions.

This MCP route and the `hermes mcp test` command were verified against the running service with a separate temporary Hermes profile. It does not mean a particular model will always choose a tool correctly; inspect the agent's tool trace when testing your own model.

## Option 2: use the automatic memory provider

:::warning Release and verification status
As of 2026-12-05, public `main` at `f7045db` does not include the standalone dependency-source fix present in the local worktree. The command below downloads the public repository, so it may fail until a revision containing that fix is published. Native plugin installation and automatic retain/recall have not yet been verified end to end for this project. Use the verified MCP connection above until the plugin release is published and tested in your Hermes environment.
:::

In a recent isolated local test, the Hermes loader loaded a copy of the current plugin with skill registration disabled. A test script explicitly called `sync_turn` with synchronous retain enabled, waited for its writer queue, and verified the synthetic conversation was persisted through the running API and PostgreSQL/pgvector. A new provider instance then explicitly ran synchronous `prefetch` and returned the synthetic project owner and budget. The disposable bank used chunks mode with consolidation disabled, local ONNX embeddings, and RRF; no model was deliberately invoked. The test reused dependencies from an existing Python environment. It does not verify plugin installation, automatic invocation during a real Hermes conversation, model tool selection, gateways, or the default asynchronous configuration. Test those separately in your own environment.

Use a Hermes version that supports native memory-provider plugins. Install the plugin from this repository, using a revision that includes the standalone dependency-source fix:

```bash
hermes plugins install CalmBuilder/MemoraNexus/memoranexus-integrations/hermes --yes-deps --enable
hermes memory setup memoranexus
hermes memory status
```

The plugin's dependency sources point to the SDK and Embed wheels in the project's GitHub Release; they are not installed from a MemoraNexus package registry. Other Python dependencies may still be downloaded from your configured Python index. If a corporate mirror cannot resolve Hermes dependencies, use a trusted index or ask its administrator. Keep the installed plugin and the referenced release assets available for later Hermes environment rebuilds.

For example, where the official Python index is allowed, retry a failed installation with:

```bash
UV_DEFAULT_INDEX=https://pypi.org/simple hermes plugins install CalmBuilder/MemoraNexus/memoranexus-integrations/hermes --force --yes-deps --enable
```

This configures the index for third-party dependencies; MemoraNexus wheels still come from the project Release.

In the setup wizard choose **local_external**, set the API URL to `http://127.0.0.1:8888` or your reachable server address, and supply an API key only if your server requires one. Skip the optional starter template if you want to avoid its extra configuration and refresh calls. The wizard defaults to a bank named `hermes`; it does not ask for a bank name. To use another bank, edit the existing profile configuration at `~/.hermes/memoranexus/config.json` (or the corresponding file under your `HERMES_HOME`):

```json
{
  "mode": "local_external",
  "api_url": "http://127.0.0.1:8888",
  "bank_id": "hermes-demo",
  "memory_mode": "hybrid",
  "auto_retain": true,
  "auto_recall": true,
  "recall_types": ["observation", "world", "experience"]
}
```

Merge these keys into any existing file instead of overwriting unrelated settings. The broader `recall_types` setting includes raw facts as well as consolidated observations; the plugin's default is observation-only. Hermes has one active memory provider per profile. Restart the relevant gateway after changing its settings, or start a new CLI session.

By default, auto-retain attempts to submit ordinary conversation turns asynchronously; submission or processing can fail, and subagent, scheduled, or kanban turns have separate rules. Auto-recall normally runs in the background and may inject its result on the next turn; the first turn waits only briefly. Set `recall_sync: true` in the JSON to wait for current-turn recall, accepting extra latency. `memory_mode` can be `hybrid`, `context`, or `tools`. `tools` disables automatic recall injection, not automatic retention: set `auto_retain: false` to stop automatic conversation-turn retention. Built-in memory mirroring is separate (`mirror_builtin_memory: false` disables it), and the retain tool may still write. Configure authentication and operation permissions for the API; the MCP tool allowlist does not govern native plugin calls.

To verify the provider, save a synthetic fact in a conversation, wait for processing, and ask a related question in a later turn. Check the bank's document and operation status in the console. A successful `hermes memory status` confirms the provider can load; it does not itself prove a fact was saved or recalled.

## Common problems

- **No MCP tools:** run `hermes mcp test memoranexus`, check the URL and bank ID, then start a new session or run `/reload-mcp`.
- **Provider unavailable:** run `hermes memory status` and `hermes plugins doctor memoranexus --ci`; ensure the plugin and its release dependencies installed successfully, then restart the affected gateway.
- **No recalled facts:** confirm the bank and tags, check that the write operation completed, and include `world` and `experience` in `recall_types` when observations have not yet been consolidated.
- **Unexpected model spending:** automatic retains can extract facts on every turn; reflection, consolidation, and page or mental-model refreshes can make additional calls. Test with a small bank and review the server's model traces.

For the available memory operations, see [API quick start](/developer/api/quickstart); for practical use cases, see [Business scenarios](/developer/business-scenarios).
