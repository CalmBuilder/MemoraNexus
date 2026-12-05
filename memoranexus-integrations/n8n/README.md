> **Package availability:** MemoraNexus-branded packages are not currently published. Package-manager installation commands on this page are historical examples and should not be run until a trusted release is configured. Use the source in this repository; on supported Linux systems, start the server from the repository root with `./app.sh start`. Individual integrations require separate validation.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.

# @memoranexus/n8n-nodes-memoranexus

[MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) memory nodes for [n8n](https://n8n.io) — give any n8n workflow persistent long-term memory with **retain**, **recall**, and **reflect** operations.

Drop a MemoraNexus node anywhere in a workflow to:

- **Retain** facts emerging from a workflow (form submissions, CRM updates, customer chat) into a memory bank
- **Recall** relevant context before an LLM step so the AI sees prior history
- **Reflect** to get an LLM-synthesized answer over the bank's accumulated knowledge

## Installation

In n8n, go to **Settings → Community Nodes → Install** and enter:

```
@memoranexus/n8n-nodes-memoranexus
```

Or install via npm in your self-hosted n8n:

```bash
cd ~/.n8n/custom
npm install @memoranexus/n8n-nodes-memoranexus
```

Restart n8n and the **MemoraNexus** node appears in the node panel.

## Setup

> **Deployment:** No MemoraNexus hosted service or signup is configured. Use a server you operate.

1. Start a MemoraNexus server you operate and determine an API URL reachable from n8n. If n8n runs in a container, its `localhost` refers to that container.
2. Create a **MemoraNexus API** credential in n8n with that URL and, if your deployment requires one, an operator-provided bearer token. The default server has no account authentication; configure appropriate network access controls.

## Operations

### Retain — store content in a bank

| Field   | Description                                                               |
| ------- | ------------------------------------------------------------------------- |
| Bank ID | The memory bank to store in (auto-created on first use)                   |
| Content | Free text to retain. MemoraNexus extracts structured facts asynchronously |
| Tags    | Comma-separated tags applied to the stored memory                         |

### Recall — search a bank

| Field       | Description                                       |
| ----------- | ------------------------------------------------- |
| Bank ID     | Memory bank to search                             |
| Query       | Natural-language query                            |
| Budget      | `low` / `mid` / `high` — controls retrieval depth |
| Max Tokens  | Cap on returned memory tokens                     |
| Tags Filter | Filter memories by tag                            |

Returns: `{ results: [{ text, score, ... }, ...] }`

### Reflect — LLM-synthesized answer

| Field   | Description               |
| ------- | ------------------------- |
| Bank ID | Memory bank to reflect on |
| Query   | Question to answer        |
| Budget  | `low` / `mid` / `high`    |

Returns: `{ text: "...", citations: [...] }`

## Example workflows

**Customer-support assistant** — every closed Zendesk ticket retains the resolution; every new ticket starts with a recall against the bank to surface similar past issues.

**Sales-call coach** — Gong webhook → MemoraNexus Retain (call summary). Before each next prep call, recall on the prospect's name to pull every prior touchpoint.

**Personal Slack bot** — Slack DM trigger → MemoraNexus Recall on the user's question, pass through to OpenAI node, reply.

## License

MIT
