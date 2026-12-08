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
2. Prepare the dependencies for your Dify environment from a trusted source. The plugin requires `memoranexus-sdk>=0.4.0`, and this project has not configured a trusted public PyPI index. Build and install the plugin according to your environment; Marketplace publication and end-to-end compatibility have not been verified for MemoraNexus.
3. Configure the API URL and, if your deployment requires one, a bearer token. The default self-hosted server does not provide account authentication; configure appropriate access controls for your network.

## Tools

Missing required fields or SDK-call exceptions caught by a tool produce an error text message rather than its usual JSON result. Inspect Retain's `success` and `bank_id`, Recall's `results` and `count`, or Reflect's `text` (which may be empty), and handle error text in the workflow. Verify how your Dify version marks node failures; node status alone is not sufficient.

### Retain

With the current repository SDK, the plugin calls synchronous `retain` and waits for the server's response; it does not set `retain_async` or return an asynchronous operation ID. If observations and automatic consolidation are enabled, their separate consolidation can run in the background after retain. The SDK request timeout is 30 seconds; check whether a write was committed before retrying after a timeout or error.

The server must use `MEMORANEXUS_API_RETAIN_BATCH_ENABLED=false` (the default) for this plugin. When the server setting is `true`, it rejects synchronous Retain with HTTP 400. Coordinate any change to this server-wide setting with its operator.

| Field | Description |
|---|---|
| Bank ID | Memory bank to store in; a missing bank may be created on the first retain if the ID is valid and configured creation authorization permits it |
| Content | Free-text content to retain |
| Tags | Optional comma-separated tags |

### Recall

Search a bank for memories relevant to a query. Returns a `results` array.

| Field | Description |
|---|---|
| Bank ID | Memory bank to search |
| Query | Natural-language query |
| Budget | `low` / `mid` / `high` |
| Max Tokens | Fact-text token budget, default `4096`; the plugin also treats `0` as the default. The top fact may exceed the budget. |
| Tags | Optional comma-separated filter; default `any` matching can also return untagged memories |

Bank IDs and tags select data; enforce access restrictions separately. A successful `/health` check does not prove the configured bearer token is authorized for memory operations.

### Reflect

Get an LLM-synthesized answer over the bank. Returns a `text` field.

| Field | Description |
|---|---|
| Bank ID | Memory bank |
| Query | Question to answer |
| Budget | `low` / `mid` / `high` |

Retain and Reflect may incur model-provider charges. Depending on deployment configuration, Recall may also use billed remote embedding, reranking, or decision-model services.

## Example workflow

**Customer-support assistant** — every closed Zendesk ticket triggers a Retain. Every new ticket starts with a Recall against the bank, then passes the context to your LLM node to draft a first reply.

## Source

- GitHub: [`CalmBuilder/MemoraNexus`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/dify)
- Docs: [local documentation/sdks/integrations/dify](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-docs/docs-integrations/dify.md)
