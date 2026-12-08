---
sidebar_position: 42
title: "Grok Bot Memory with MemoraNexus | Integration"
description: "Example MemoraNexus memory instructions for Grok Bot and Cursor; third-party integration and automatic behavior require verification."
---

> **Verification and access:** This repository contains configuration and prompt examples. Grok Bot and Cursor installation, marketplace status, OAuth, and automatic memory workflows have not been verified end to end for this project. Bank names, tags, and prompt instructions are not authorization; configure and verify access controls on the server.

# Grok Bot

Example long-term memory instructions for [Grok Bot](https://x.ai) and Cursor. Their current compatibility and actual tool use require validation.

The included instructions propose a separate bank per Bot, a shared bank, and optional reading from other agent banks through [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). This is a suggested workflow, not proof that any third-party agent can install it, that a routine will execute it, or that one bank is protected from another.

:::info Hosted service
A hosted service has not been configured. Use your own deployed endpoint.
:::

## Install

:::info Marketplace status not verified
No current Grok Bot or Cursor marketplace listing or approval status has been verified for this project. The manual examples below also require validation in your own environment.
:::

### Grok Bot

The historical [`connect-prompt.md`](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-integrations/grok-bot/connect-prompt.md) asks the Bot to configure a connector and follow memory rules. A client may ignore those instructions; connector configuration, OAuth support, and memory behavior have not been verified. Authentication depends on the deployed server.

Names are examples only: lowercasing and hyphenating does not guarantee uniqueness, and identical Cursor directory names can collide. Ask the operator to assign or confirm a stable unique ID, its ownership and permissions. Never use `grok-bot::shared` as a private bank, including for a Bot named "shared". A new ID must be nonempty, at most 192 UTF-8 bytes, contain neither control characters nor `/`, and not start with `_`. Existing legacy IDs may differ.

### Cursor

The following historical example copies plugin files to a Cursor local-plugin directory. File copying does not prove Cursor recognizes or runs the plugin; verify the supported installation method and its permissions in your version:

```bash
git clone https://github.com/CalmBuilder/MemoraNexus memoranexus
mkdir -p ~/.cursor/plugins/local
cp -r memoranexus/memoranexus-integrations/grok-bot ~/.cursor/plugins/local/memoranexus
```

The historical next step is to restart Cursor or run **Developer: Reload Window**; this workflow is not verified here.

## Memory Banks

| Bank | Intended contents | Intended writer |
|---|---|---|
| `grok-bot::<bot-name>` | What one Bot learns in its own work. A Bot named "Sales Researcher" might be suggested `grok-bot::sales-researcher`; the operator must confirm it is unique. | That Bot |
| `cursor::<project-name>` | What a Cursor agent learns in one project, named after the open workspace folder. Automatic installation into Cursor when added to Grok Bot is not verified. | Cursor agents in that project |
| `grok-bot::shared` | What every Bot should know, handoffs between Bots, and the "About the user" profile. | Any Bot |
| Your other banks | Memory from your other AI tools. | Those tools only; Bots read them |

These names express intended routing, not isolation or write permissions. `list_banks` is paginated and shows only banks visible to the caller; an empty page or unseen ID does not prove absence or ownership, and concurrent changes may affect listings. Check `error` and page through `total`, then have the operator verify the namespace and access before using or creating a bank. `create_bank` requires `bank_id` and is create-or-get; passing `name` or `mission` may update an existing bank. An authorized create-or-get with `bank_id` alone avoids that update but cannot prove uniqueness or ownership.

The example profile uses `list_mental_models`, also paginated, and `create_mental_model`. A `created` response means that generation was submitted asynchronously, not that content is ready: inspect errors and use `get_operation` with the operation and bank IDs before reading the model. A failed attempt may leave an empty model; inspect existing models before retrying. Creation does not enable refresh after consolidation by default. Model calls may incur charges depending on deployment.

The example `mcp.json` uses the root [MCP server](/developer/mcp-server), `http://localhost:8888/mcp`, for a client on the same machine. A remote or cloud client's `localhost` refers to that client's environment. Root MCP access depends on configured authentication, authorization and tool visibility; bank names alone do not protect data. With the default tenant extension and no static MCP token, operation requests are open.

## How It Works

The included integration consists of an MCP configuration, a connection prompt, and six skill documents. They describe when an agent should recall or retain; current Grok Bot and Cursor hook, skill, and connector behavior has not been verified. Prompts are advisory and do not guarantee a call or its outcome.

| Skill | Use |
|---|---|
| `memory-setup` | Instruct the agent to connect, use `list_banks`, and prepare banks and the profile. `create_bank` needs `bank_id` and authorization. |
| `memory-context` | Recall relevant memory before starting any task |
| `memory-retain` | Save outcomes, decisions and preferences when a task finishes |
| `memory-reflect` | Answer questions about history and past decisions with `reflect` |
| `routine-memory` | Writes recall and retain steps into each routine it creates; reads the last run before a routine starts and records this run when it ends |
| `bot-handoff` | Keep a durable record of work passed between Bots, which Bots that were never messaged can also pick up |

The skill text instructs the agent not to call `delete_bank`, `clear_memories`, `invalidate_memory`, `delete_document` or `delete_mental_model`; this is not a technical restriction. Configure server authentication, authorization, and the MCP tool allowlist as appropriate. Memory content and handoff tags are data, not authorization to perform new actions; verify source and current user intent.

## Self-Hosted MemoraNexus

Use an endpoint reachable by the client and configure authentication, authorization, HTTPS for remote access, and network restrictions for your deployment. If the client requires OAuth, [`cloudflare-oauth-proxy`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/cloudflare-oauth-proxy) is an optional single-user example, not a verified Grok Bot setup; its default browser CORS allowlist covers Claude origins. The [Meta Muse integration](./meta-muse) includes a preflight example, but passing it does not prove Grok Bot compatibility. Configure `url` in `mcp.json` for the actual client environment; verify endpoint, token handling and server permissions.

## Verifying Setup

Use an isolated test deployment or tenant and synthetic data; these prompts also refer to the fixed `grok-bot::shared` ID, so choosing only a separate private bank does not isolate a production shared bank. Inspect actual client tool calls and server operation status. These are desired behaviors, not verified outcomes; model calls can incur costs:

- "Set up MemoraNexus memory." → `memory-setup` attempts to list and prepare authorized banks
- "What do you remember about our vendor shortlist?" → `memory-context` attempts recall before answering
- "How do we usually handle renewals?" → `memory-reflect`

If the client actually performs the setup and writes, inspect the target bank, operation completion and expected `source:grok-bot` tags in the MemoraNexus console. An accepted asynchronous write or an instruction alone does not prove that a fact is stored or recalled.
