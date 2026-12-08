---
sidebar_position: 41
title: "Meta Muse and MemoraNexus | Experimental Integration"
description: "Review an unverified MCP connection example and endpoint preflight for Meta Muse."
---

# Meta Muse

[View Changelog →](/changelog/integrations/meta-muse)

This repository contains a [connection prompt](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-integrations/meta-muse/connect-prompt.md) and an endpoint preflight for a proposed [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) MCP integration. It does not contain a Meta Muse client or prove that such a client can connect. The earlier guide linked [muse.ai](https://muse.ai); the ownership of that site and its relationship to this example have not been verified here.

:::warning Verification and deployment
The client, its connector UI, OAuth flow, scheduled tasks, automatic memory use and end-to-end interaction have not been verified for this project. No MemoraNexus hosted service or signup page is configured. Use a server you operate, and verify client and server behavior in your own environment before relying on it.
:::

## How It Works

If a client supports the deployed MCP transport and authorization, it can request tools exposed by that server. The operator's configuration determines which tools and banks are available; the client may not call a tool just because a prompt asks it to.

| Tool | Intended operation, subject to configuration and authorization |
|---|---|
| `recall` | Search a memory bank for relevant facts. |
| `retain` | Submit content to a memory bank. |
| `reflect` | Request a model-generated answer based on memories. |
| `list_mental_models`, `get_mental_model`, `create_mental_model` | List, read or create a mental model. |
| `list_banks`, `create_bank` | List or create banks when the multi-bank endpoint and permissions expose those tools. |

The historical prompt requests multi-bank access and a nightly task. Those are requests, not verified client capabilities or security controls. Review the prompt and approve each data access, write, model creation or scheduled task before enabling it. Configure and test authorization at the server; a prompt asking an agent not to call `delete_bank`, `clear_memories` or `invalidate_memory` does not prevent those calls.

## Setup

1. Prepare a test server you operate. If the client runs elsewhere, provide an address it can actually reach; a remote client's `localhost` refers to that client's host. Configure authentication, authorization and network access before exposing the service. The default MCP configuration may accept requests without authentication.
2. Prefer a dedicated test bank and grant only the access required for your test. A bank-specific endpoint `/mcp/<bank>/` scopes the built-in bank tools to that bank; the URL alone is not authorization and does not prevent a caller from reaching another endpoint. Test the access restrictions in your deployment. The multi-bank endpoint `/mcp/` may expose bank management and requests targeting multiple banks, subject to server permissions.
3. Review the [connect prompt](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-integrations/meta-muse/connect-prompt.md) before using it. If using a bank-specific endpoint, adapt the prompt: it assumes a multi-bank endpoint and refers to `list_banks`, `create_bank` and bank-selection arguments. Do not enable automatic writes, cross-bank access or scheduled jobs without the user's informed consent and server-side controls.
4. If the actual client supports a compatible connector, configure it using that client's current instructions. Verify connection, authorization and each requested operation separately with synthetic data. A prompt or a preflight report is not evidence that the client executed a tool or saved a memory.

`list_banks` and `list_mental_models` return pages (default 100 items); inspect errors and page through the reported total. Results reflect the caller's permitted view and are not guaranteed to be a stable snapshot, so absence does not prove an ID is unused or belongs to you. Have the operator confirm a separately allocated test-bank ID. `create_bank` creates or returns a bank; supplying `name` or `mission` can update an existing bank with the same ID. Model creation schedules content generation asynchronously: use the returned `operation_id` with `get_operation` and verify the final result; if creation or scheduling fails, inspect the bank before retrying.

LLM-backed extraction, Reflect, consolidation and mental-model refresh may incur model-provider costs. The initial `app.sh` configuration uses LLM provider `none`, which forces Retain into `chunks` mode; Reflect returns HTTP 400 if its effective provider is also `none`. Check your own provider and deployment rather than assuming the historical free/paid or account-credit claims apply.

## Self-Hosted MemoraNexus

A remote client may require HTTPS and a particular authentication flow. Confirm those requirements in the client and implement them for your deployment; a static Bearer token does not by itself provide OAuth discovery or dynamic client registration. The repository includes an optional [`cloudflare-oauth-proxy`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/cloudflare-oauth-proxy), but its deployment and compatibility with this client have not been verified. It is an external service you must configure and assess, not a configured MemoraNexus cloud.

The following historical preflight command can be run from the repository root after replacing the example URL with a trusted endpoint you operate; it may install dependencies and sends requests to that endpoint and the metadata URLs it returns:

```bash
uvx --from ./memoranexus-integrations/meta-muse memoranexus-muse-preflight https://memory.example.com/mcp
```

The [integration directory](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/meta-muse) contains the preflight source. It expects an unauthenticated 401 challenge, reads OAuth resource/server metadata and checks for registration and PKCE S256 fields. Only when `MEMORANEXUS_API_KEY` is provided in the environment does it also attempt MCP `initialize` and `tools/list`; otherwise those checks are skipped. It does not perform client registration, OAuth authorization, PKCE exchange or any memory operation. It also does not check `list_mental_models` or `get_operation`, which the prompt uses. An unauthenticated or static-token-only server may fail the OAuth probe even when its own MCP connection is usable. The preflight guesses whether the endpoint is multi-bank only from whether its URL path ends in `/mcp`; reverse-proxy path rewriting can make that guess wrong. It checks only one `tools/list` response without following a pagination cursor and does not invoke the listed tools. A passing report does not establish client compatibility, data permissions or end-to-end functionality. See the [MCP server reference](/developer/mcp-server) for endpoint behavior and authentication options.

## Verifying Setup

If the actual client can connect, use a dedicated test bank and synthetic facts to check the operations you have authorized. Inspect the tool trace, response, asynchronous operation status where applicable, and the server's stored data. Verify read and write separately; a request accepted for processing does not by itself prove that a fact was stored or retrieved. Confirm that denied banks and destructive operations are actually blocked by your server policy.

A scheduled summary or use of the same bank by another client requires separate configuration, consent and testing. Do not assume cross-tool sharing or automatic retention from this example.
