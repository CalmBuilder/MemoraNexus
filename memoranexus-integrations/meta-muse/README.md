> **Deployment and verification:** No MemoraNexus hosted service, signup page, public package registry or hosted inference endpoint is configured. Use a server and credentials you operate. The client, its connector, authentication flow, automatic memory behavior and end-to-end integration have not been verified for this project.

# MemoraNexus × Meta Muse

This directory contains a proposed MCP [connect prompt](./connect-prompt.md) and an endpoint preflight; it does not contain a Meta Muse client. The historical guide linked [muse.ai](https://muse.ai), but this project has not verified the site's ownership or its relationship to the client in that guide. The presence of a prompt is not evidence that a third-party client supports MCP or follows the instructions.

## How it works

A compatible, authorized MCP client can request tools made available by an operator-managed [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) server. These may include `recall`, `retain`, `reflect`, mental-model tools and, on a multi-bank endpoint, bank management. Availability and access depend on server settings and permissions. A prompt cannot enforce those permissions, guarantee a tool call, or guarantee that a memory was stored.

The earlier prompt requested cross-bank access and a nightly conversation-summary task. Review and adapt any prompt before use, and obtain explicit user consent before reading other banks, writing memories, creating models or scheduling tasks. Limit operations using server authentication and authorization; do not rely on an agent's instructions to prevent destructive calls. Scheduled tasks and automatic memory behavior remain unverified.

```text
Compatible MCP client (not verified)
        |
        | MCP and operator-configured authentication
        v
Operator-managed MemoraNexus endpoint  https://YOUR_MCP_HOST/mcp
```

## Setup

1. Prepare a self-hosted test server with an endpoint reachable by the client. A remote client's `localhost` is not your computer. Configure authentication, authorization and network access before exposing the server; the default MCP setup may accept unauthenticated requests. No MemoraNexus hosted service is configured.
2. Prefer a dedicated test bank and grant only required access. `/mcp/<bank>/` scopes the built-in bank tools to a bank, but the URL is not an authorization boundary; verify that the caller cannot reach disallowed endpoints. `/mcp/` is the multi-bank endpoint and can expose bank management. Actual access is subject to server authorization.
3. Review [`connect-prompt.md`](./connect-prompt.md) before using it. It assumes multi-bank tools and bank-selection arguments; adapt it for a single-bank endpoint. A client's connector, UI and login behavior must be validated separately.
4. With synthetic test data and explicit user approval, verify each permitted read or write and inspect the tool trace and server results. No part of this workflow has been verified end to end against a real Meta Muse client.

`list_banks` and `list_mental_models` are paged (100 items by default). Check errors and page through the reported total; these are permission-filtered, potentially changing views, not proof that an ID is unused or yours. Have the operator allocate and confirm a separate test-bank ID. `create_bank` creates or returns a bank; `name` or `mission` may update an existing bank with the same ID. Model creation schedules content generation: check the returned `operation_id` with `get_operation`, and inspect existing state before retrying a partial failure.

LLM-backed extraction, Reflect, consolidation and mental-model refresh can incur provider costs. Initial `app.sh` configuration uses LLM provider `none` and forces Retain into `chunks` mode; Reflect returns HTTP 400 if its effective provider is also `none`. Do not assume the historical free/paid or account-credit claims apply to your deployment.

## Self-hosted MemoraNexus

Check the actual client's HTTPS and authentication requirements. A static Bearer token is not OAuth discovery or dynamic client registration. The optional [`cloudflare-oauth-proxy`](../cloudflare-oauth-proxy/) must be independently configured and evaluated; this project has not verified it with the client.

The following preflight can be run from the repository root after replacing the example URL with a trusted server you operate. It may install dependencies and sends requests to the endpoint and metadata URLs returned by it:

```bash
uvx --from ./memoranexus-integrations/meta-muse memoranexus-muse-preflight https://memory.example.com/mcp
```

It expects a 401 OAuth challenge, reads OAuth resource/server metadata and checks for registration and PKCE S256 fields. If `MEMORANEXUS_API_KEY` is provided in the environment, it also attempts MCP `initialize` and `tools/list`; otherwise tool checks are skipped. It does not perform OAuth client registration, authorization, a PKCE exchange or memory operations, and it does not check `list_mental_models` or `get_operation` even though the prompt references them. A no-auth or static-token deployment can fail the OAuth check despite having a usable MCP endpoint. The preflight infers multi-bank mode only from a URL path ending in `/mcp`, which a reverse proxy can change. It examines one `tools/list` response without following a pagination cursor and does not call the tools. Passing the preflight does not prove actual client compatibility or correct authorization.

## Verify it works

Use a dedicated test bank and synthetic facts. Verify the allowed tools, read and write separately, check asynchronous operation status when applicable, and inspect persisted server data. Verify that disallowed banks and destructive operations are denied by your server controls. A scheduled summary, cross-client sharing or automatic retain requires separate user approval, configuration and testing.
