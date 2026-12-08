---
sidebar_position: 5
title: "Right Agent and MemoraNexus | Integration Notes"
description: "Connection considerations for Right Agent and a self-hosted MemoraNexus server; compatibility is unverified."
---

> **Deployment and verification:** No MemoraNexus managed cloud, signup page, public package registry or hosted inference endpoint is configured. Right Agent is a separate third-party project. This repository does not contain its native provider implementation, and this project has not verified Right Agent installation, a MemoraNexus provider or end-to-end automatic memory.

# Right Agent

[Right Agent](https://github.com/onsails/right-agent) is a separate agent project. Its capabilities and setup can change independently of [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). The older integration guide described a different upstream memory provider; replacing its name with `memoranexus` does not establish that Right Agent recognizes such a provider or can connect to this project.

## Quick Start

Use the third-party [installation guide](https://right-agent.ai/docs/install/) for the version of Right Agent you choose. Historical instructions showed these commands for initializing and starting Right Agent:

```bash
right init
right up
```

They affect Right Agent's own configuration and services; consult its current documentation and inspect any existing setup first. They do not configure or prove a MemoraNexus connection. Check the actual client version and its supported MCP or API configuration before attempting integration.

For a separate MemoraNexus-only check, the following Bash example uses a unique test bank and synthetic data. It assumes an already running local server that does not require authentication. The Retain call writes persistent data and may incur model-provider charges; use an isolated server and bank. This does not test Right Agent:

```bash
mn_api_url="http://127.0.0.1:8888"
mn_test_bank="right-agent-demo-$(python3 -c 'import uuid; print(uuid.uuid4().hex)')"
curl -fsS "$mn_api_url/health/ready"
curl -fsS -X POST "$mn_api_url/v1/default/banks/$mn_test_bank/memories" \
  -H 'Content-Type: application/json' \
  -d '{"items":[{"content":"Project Beacon owner is Lin Lan."}],"async":false}'
curl -fsS -X POST "$mn_api_url/v1/default/banks/$mn_test_bank/memories/recall" \
  -H 'Content-Type: application/json' \
  -d '{"query":"Who owns Project Beacon?","budget":"low"}'
```

Inspect the responses and stored data; an accepted request does not guarantee extraction or a relevant recall result. For a protected server, configure authentication using your deployment's instructions instead of putting a credential in the example. No automatic cleanup is performed.

## Features

The historical guide described automatic recall and retention, explicit memory tools, a local retry queue and Telegram chat tagging. Those behaviors belong to a third-party implementation and have not been verified with this project. Do not assume that writes are queued, retried or durable, or that the agent will automatically invoke memory tools. Verify the actual client, version, requests and server results.

## How It Works

### Memory flow

A compatible client may call MemoraNexus's Retain, Recall and Reflect APIs or its MCP tools, if its own configuration supports the deployed transport and authentication. Whether Right Agent can do so is not established by this page. Review what data the client sends and when, inspect its tool trace, and separately check write completion and subsequent retrieval.

### Per-chat scoping

Tags filter results; they do not authenticate users or authorize bank access. For nonempty tags, `tags_match: "any"` can also return untagged memories. Empty tags do not constrain the `any`/`all` and strict variants. Use appropriate nonempty strict filters when untagged data must be excluded, and enforce tenant, bank and operation permissions independently on the server. Do not treat chat IDs, tags or a bank-specific URL as a security boundary by themselves.

### Where the MemoraNexus client runs

The repository does not establish where a particular Right Agent version runs its memory client or holds credentials. Verify the actual process, sandbox/network policy, credential storage and endpoint access in your own deployment; do not assume credentials cannot reach a sandbox.

## Memory Tools

MemoraNexus can expose MCP tools such as `retain`, `recall` and `reflect`, subject to server configuration and permissions. The older Right Agent guide used names such as `mcp__right__memory_retain`, `mcp__right__memory_recall` and `mcp__right__memory_reflect`; those names and their availability in an actual Right Agent deployment with MemoraNexus are unverified. Inspect the client's tool list and test only operations you authorize. See the [MCP server reference](/developer/mcp-server).

## Configuration

The earlier guide showed a provider-specific `agent.yaml` and implied that `provider: memoranexus` was a supported Right Agent setting. This repository provides no evidence for that setting, its field names, or automatic credential forwarding. Use the installed Right Agent version's configuration documentation and a server endpoint you control; do not copy those historical settings into a working installation without validation.

The initial `app.sh` configuration uses LLM provider `none`, which forces Retain into `chunks` mode. Reflect returns HTTP 400 if its effective provider is also `none`. Fact extraction, reflection and other model-backed operations may incur provider charges; test with a small synthetic example.

### Using an environment variable

The historical guide claimed that Right Agent reads `MEMORANEXUS_API_KEY` as a fallback. This has not been verified for that client. An environment variable is only useful if the actual process supports and receives it; consult the client's documentation and your secret-management method. Do not publish credentials or assume a variable automatically configures authorization.

## Troubleshooting

- **Cannot connect:** Check the actual client supports the desired transport, the server address is reachable from that process, and the configured authentication and authorization match. A remote client's `localhost` is not your server.
- **No memories returned:** Verify the bank, tag filters, model configuration and completed write in the MemoraNexus server. A successful connection alone does not prove data was retained or recalled.
- **Queue, restart or quota behavior unclear:** Inspect the actual Right Agent version and the operator's deployment. Local retries, error handling, provider switching and quotas are not verified by this project; preserve existing data and configuration before changing them.

## Links

- [Right Agent on GitHub](https://github.com/onsails/right-agent)
- [Right Agent installation guide](https://right-agent.ai/docs/install/)
- [MemoraNexus MCP server reference](/developer/mcp-server)
