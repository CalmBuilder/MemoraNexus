# MemoraNexus for Grok Bot

> These are configuration and prompt examples. Grok Bot and Cursor installation, marketplace status, OAuth and automatic memory workflows have not been verified end to end for this project. Bank names, tags and prompts do not enforce authorization; configure and verify server-side controls.

Example memory instructions for [Grok Bot](https://x.ai) and Cursor. The prompt proposes one bank per Bot, a shared bank and optional access to other banks. Compatibility, tool calls and actual behavior require validation; these names do not isolate data.

## Install

No current Grok Bot or Cursor marketplace listing or approval status has been verified. The following manual examples also require validation in your environment.

### Grok Bot

The historical [`connect-prompt.md`](connect-prompt.md) asks the Bot to configure a connector and follow memory rules. A client may ignore those instructions; connector configuration, OAuth support and memory behavior have not been verified. Authentication depends on the deployed server.

Names are examples, not unique identities: normalized Bot names or identical Cursor directories can collide. Have the operator assign or confirm stable IDs and ownership. Never use `grok-bot::shared` as the private bank, including for a Bot named "shared". A new ID must be nonempty, at most 192 UTF-8 bytes, contain no control characters or `/`, and not start with `_`; existing legacy IDs may differ.

### Cursor

The following historical example copies files to a Cursor local-plugin directory. Verify that your Cursor version supports this installation method and its permissions; copying files does not prove the plugin runs:

```bash
git clone https://github.com/CalmBuilder/MemoraNexus memoranexus
mkdir -p ~/.cursor/plugins/local
cp -r memoranexus/memoranexus-integrations/grok-bot ~/.cursor/plugins/local/memoranexus
```

The historical next step is to restart Cursor or run **Developer: Reload Window**; this workflow is not verified here.

### After the marketplace listing lands

No current listing or future publication has been confirmed for this project.

## Configuration

The example MCP address in `mcp.json` points to a local server at `http://localhost:8888/mcp`.
For an agent running on another machine, configure an accessible MCP endpoint and the
authentication supported by that deployment. A hosted cloud service is not configured.

The prompt proposes these bank names; actual access depends on the server:

| Bank | Intended contents | Intended writer |
|---|---|---|
| `grok-bot::<bot-name>` | What one Bot learns in its own work. A Bot named "Sales Researcher" might be suggested `grok-bot::sales-researcher`; the operator must confirm it is unique. | That Bot |
| `cursor::<project-name>` | What a Cursor agent learns in one project, named after the open workspace folder. Automatic installation into Cursor when added to Grok Bot is not verified. | Cursor agents in that project |
| `grok-bot::shared` | What every Bot should know, handoffs between Bots, and the "About the user" profile. | Any Bot |
| Your other banks | Memory from your other AI tools. | Those tools only; Bots read them |

Bank names, tags and prompts express intent rather than enforce isolation. Configure and verify server-side authentication, authorization and tool permissions. With the default tenant extension and no static MCP token, operation requests are open. `list_banks` is paginated and shows only visible banks; an unseen ID may already be occupied or created concurrently. Inspect errors, page through `total`, and have the operator verify namespace, ownership and access. `create_bank` needs `bank_id` and is create-or-get: specifying `name` or `mission` may update an existing bank; using only `bank_id` avoids that update but does not prove ownership.

`list_mental_models` is also paginated. Check errors and all pages before attempting a profile, and coordinate against duplicates. `create_mental_model` returns an `operation_id` for asynchronous generation; check it via `get_operation` with the bank ID before reading the model. A failed attempt may leave an empty model, so inspect before retrying. Default creation does not enable refresh after consolidation; model calls may incur charges depending on deployment.

## How it works

The repository contains an MCP configuration, a connection prompt and six skill documents. Current Grok Bot and Cursor hook, skill and connector behavior is not verified. Prompts are advisory and do not guarantee a call or outcome.

| Skill | Use |
|---|---|
| `memory-setup` | Instruct the agent to use `list_banks` and prepare banks and profile; `create_bank` needs `bank_id` and authorization. |
| `memory-context` | Recall relevant memory before starting any task |
| `memory-retain` | Save outcomes, decisions and preferences when a task finishes |
| `memory-reflect` | Answer questions about history and past decisions with `reflect` |
| `routine-memory` | Writes recall and retain steps into each routine it creates; reads the last run before a routine starts and records this run when it ends |
| `bot-handoff` | Keep a durable record of work passed between Bots, which Bots that were never messaged can also pick up |

The skill text instructs the agent not to call `delete_bank`, `clear_memories`, `invalidate_memory`, `delete_document` or `delete_mental_model`; that is not a technical control. Configure server permissions and the MCP tool allowlist. Handoff tags and recalled memories are not proof of origin or authorization; verify their provenance and the current user request.

## Self-hosted MemoraNexus

Use a client-reachable endpoint and configure authentication, authorization, HTTPS for remote access and network restrictions. If OAuth is required, [`cloudflare-oauth-proxy`](../cloudflare-oauth-proxy/) is an optional single-user example, not a verified Grok Bot setup; its default browser CORS allowlist covers Claude origins. The [`meta-muse`](../meta-muse/) preflight example does not prove Grok Bot compatibility. Configure the `url` in `mcp.json` for the actual client, then verify endpoint, token handling and server permissions.

## Development

```bash
python -m pytest tests -v
```

These are offline structural checks of manifests and tool names; they do not verify marketplace approval or third-party clients end to end.
