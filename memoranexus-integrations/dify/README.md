> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.

# MemoraNexus for Dify

Persistent long-term memory for [Dify](https://dify.ai) workflows via [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus).

Three tools — **Retain**, **Recall**, **Reflect** — drop into any Dify workflow alongside your other nodes.

- **Author**: MemoraNexus contributors
- **Repository**: <https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/dify>
- **Contact**: [GitHub Issues](https://github.com/CalmBuilder/MemoraNexus/issues)

## Setup

> **Deployment:** No MemoraNexus hosted service or signup is configured. Use a server you operate.

1. Start a MemoraNexus server you operate and determine an API URL reachable from the Dify plugin. If Dify runs in a container, its `localhost` refers to that container.
2. Build and install the plugin according to your Dify environment; Marketplace publication and this integration have not been verified for MemoraNexus.
3. Configure the API URL and, if your deployment requires one, a bearer token. The default self-hosted server does not provide account authentication; configure appropriate access controls for your network.

## Tools

### Retain

Store content in a bank. MemoraNexus extracts facts asynchronously after the call returns.

| Field | Description |
|---|---|
| Bank ID | Memory bank to store in (auto-created on first use) |
| Content | Free-text content to retain |
| Tags | Optional comma-separated tags |

### Recall

Search a bank for memories relevant to a query. Returns a `results` array.

| Field | Description |
|---|---|
| Bank ID | Memory bank to search |
| Query | Natural-language query |
| Budget | `low` / `mid` / `high` |
| Max Tokens | Cap on tokens returned |
| Tags | Optional comma-separated tag filter |

### Reflect

Get an LLM-synthesized answer over the bank. Returns a `text` field.

| Field | Description |
|---|---|
| Bank ID | Memory bank |
| Query | Question to answer |
| Budget | `low` / `mid` / `high` |

## Example workflow

**Customer-support assistant** — every closed Zendesk ticket triggers a Retain. Every new ticket starts with a Recall against the bank, then passes the context to your LLM node to draft a first reply.

## Source

- GitHub: [`CalmBuilder/MemoraNexus`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/dify)
- Docs: [local documentation/sdks/integrations/dify](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-docs/docs-integrations/dify.md)
