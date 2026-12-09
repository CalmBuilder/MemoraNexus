> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.

# @memoranexus/n8n-nodes-memoranexus

[MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) memory nodes for [n8n](https://n8n.io) — give any n8n workflow persistent long-term memory with **retain**, **recall**, and **reflect** operations.

Drop a MemoraNexus node anywhere in a workflow to:

- **Retain** facts emerging from a workflow (form submissions, CRM updates, customer chat) into a memory bank
- **Recall** relevant context before an LLM step so the AI sees prior history
- **Reflect** to get an LLM-synthesized answer over the bank's accumulated knowledge

## Installation

The MemoraNexus-branded npm package is not published to a configured registry. Build this directory from source and validate installation in your n8n environment; installing and running the node has not been verified for this release.

## Setup

> **Deployment:** No MemoraNexus hosted service or signup is configured. Use a server you operate.

1. Start a MemoraNexus server you operate and determine an API URL reachable from n8n. If n8n runs in a container, its `localhost` refers to that container.
2. Create a **MemoraNexus API** credential in n8n with that URL and, if your deployment requires one, an operator-provided bearer token. The default server has no account authentication; configure appropriate network access controls.

## Operations

### Retain — store content in a bank

| Field   | Description                                                                                                                                                                                                     |
| ------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Bank ID | The memory bank to store in; first-use creation requires a valid ID and permission                                                                                                                              |
| Content | Free text to retain. The node uses the API's synchronous default; fact extraction depends on the server configuration. If retain batch mode is enabled, the API rejects this synchronous request with HTTP 400. |
| Tags    | Comma-separated tags applied to the stored memory                                                                                                                                                               |

### Recall — search a bank

| Field       | Description                                                                                   |
| ----------- | --------------------------------------------------------------------------------------------- |
| Bank ID     | Memory bank to search                                                                         |
| Query       | Natural-language query                                                                        |
| Budget      | `low` / `mid` / `high` — controls retrieval depth                                             |
| Max Tokens  | Target budget for returned memory tokens; a first result may exceed it                        |
| Tags Filter | Optional tags; default `any` can include untagged memories. This node exposes no strict mode. |

Returns: `{ results: [{ text, score, ... }, ...] }`

### Reflect — LLM-synthesized answer

| Field   | Description               |
| ------- | ------------------------- |
| Bank ID | Memory bank to reflect on |
| Query   | Question to answer        |
| Budget  | `low` / `mid` / `high`    |

The API response contains `text`. A working model is required; Reflect fails when its effective provider is `none`.

When **Continue On Fail** is enabled, a failed item may contain `error` instead of a successful API response. Check for it before using `results` or `text`.

## Example workflows

**Customer-support assistant** — every closed Zendesk ticket retains the resolution; every new ticket starts with a recall against the bank to surface similar past issues.

**Sales-call coach** — Gong webhook → MemoraNexus Retain (call summary). Before each next prep call, recall on the prospect's name to pull every prior touchpoint.

**Personal Slack bot** — Slack DM trigger → MemoraNexus Recall on the user's question, pass through to OpenAI node, reply.

## License

MIT
