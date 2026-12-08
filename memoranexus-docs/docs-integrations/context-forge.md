---
sidebar_position: 21
title: "ContextForge and MemoraNexus | Integration Notes"
description: "Considerations for connecting a self-hosted MemoraNexus MCP server to an independently operated ContextForge gateway."
---

# ContextForge

[ContextForge](https://github.com/IBM/mcp-context-forge) is a separate MCP gateway project. It may be used to expose tools from multiple MCP servers to compatible clients. This repository does not contain ContextForge, and no particular ContextForge version, gateway-to-MemoraNexus connection, SSO/RBAC setup, team isolation or client workflow has been end-to-end verified here. This is a connection guide, not a claim of tested integration.

## Why ContextForge + MemoraNexus?

A gateway can provide a common entry point for clients, while MemoraNexus provides memory tools. The actual available tools, identity, network access and permissions depend on both deployments. A gateway login, team label, bank URL or tag alone does not authorize or isolate data in MemoraNexus.

## Architecture

```text
MCP client → ContextForge gateway → MemoraNexus MCP endpoint → memory store
```

The gateway authenticates its incoming client according to its own configuration. It is a separate client of MemoraNexus and must satisfy the backend's authentication and authorization rules. Decide explicitly how the backend receives a valid identity or credential.

## Prerequisites

- A running, self-operated MemoraNexus API with MCP enabled; this project has not configured a hosted MemoraNexus cloud service.
- A separately installed ContextForge version and a client supporting the required MCP transport and authentication.
- A network path from the gateway process to the API, appropriate TLS and a deployment-specific access-control plan. `localhost` inside a container refers to that container, not the host.
- Permission to configure the gateway and a synthetic test bank; use only authorized resources.

## Setup

### Option 1: Register via ContextForge Admin UI

Consult the [ContextForge server registration documentation](https://ibm.github.io/mcp-context-forge/latest/using/servers/) for your installed version. Its terminology distinguishes registering an upstream gateway from exposing selected tools through a virtual server; screens and permissions may vary. Select the MemoraNexus MCP URL reachable from ContextForge and the Streamable HTTP transport if supported. Configure backend authentication and tool visibility separately, then test access with the intended user. Merely saving a registration does not prove connectivity or authorization.

### Option 2: Register via Admin API

Use the [ContextForge API guide](https://ibm.github.io/mcp-context-forge/latest/manage/api-usage/) for the exact installed version. IBM's current guide documents separate gateway registration and virtual-server operations; the former example in this page used unverified `/auth/login` and `/admin/servers` calls and is intentionally not presented as a working script. API paths, payloads, token scopes and upstream credential handling must be checked against your deployment. Never place real passwords or tokens in examples or committed files.

### Option 3: Kubernetes (Helm)

Use the actual service DNS, namespace, port and network policy of your deployment. For example, a gateway in another pod needs an address reachable from that pod, not its own `127.0.0.1`. A service URL is not an authorization rule. Verify TLS, secrets and both gateway and backend permissions before connecting; this project has not verified a ContextForge Helm deployment.

## Verifying the Integration

First verify the MemoraNexus endpoint directly with a real MCP client. This example lists every page of tools on a locally running **unauthenticated isolated** API. Run it from the project root after its Python environment is installed; it does not write memories or call a model. For an authenticated deployment, configure the client using that deployment's credentials and the [MCP authentication reference](/developer/mcp-server#authentication), without copying secrets into the script.

```bash
.venv/bin/python - <<'PY_MCP'
import asyncio
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

async def main():
    async with streamable_http_client("http://127.0.0.1:8888/mcp/") as (reader, writer, _):
        async with ClientSession(reader, writer) as session:
            await session.initialize()
            cursor = None
            while True:
                page = await session.list_tools(cursor=cursor)
                for tool in page.tools:
                    print(tool.name)
                cursor = page.nextCursor
                if not cursor:
                    break

asyncio.run(main())
PY_MCP
```

This checks MemoraNexus only, not ContextForge. Next, connect a compatible MCP client to the gateway's actual virtual-server endpoint using the gateway's own authentication, initialize a session and list all pages of tools. Gateway names may differ. Test allowed and denied users and inspect operation errors, not just HTTP status or tool visibility. Use synthetic data in an isolated bank for an authorized retain/recall check. `retain` is asynchronous; follow its operation status, or use `sync_retain` when appropriate. Reflect requires a usable configured model and may incur provider charges. An accepted write or a healthy server alone does not prove a correct recall.

## Bank Modes

### Multi-bank mode (default)

The root endpoint is `http://127.0.0.1:8888/mcp/` in a local deployment. Eligible tools can accept an explicit `bank_id`; bank management tools may also be available, subject to configuration and permissions. The tool list can be filtered using the session bank, so its contents do not by themselves prove what another bank permits.

### Single-bank mode

An example bank URL is `http://127.0.0.1:8888/mcp/example-bank/`. The standard built-in memory tools use the bank from this path and omit cross-bank management tools. Custom MCP extensions may add other tools. The path selects a bank; it does not authenticate the caller or guarantee tenant isolation. Enforce and verify permissions at the backend as well as the gateway.

## Available Tools

Depending on endpoint, configuration and access rules, the standard server can expose:

| Tool | Purpose |
|------|---------|
| `retain`, `sync_retain` | Submit memory asynchronously, or wait for the write respectively |
| `recall` | Search the selected memory bank |
| `reflect` | Synthesize an answer when a usable model is configured |
| `list_banks` | List banks visible to the caller on the multi-bank endpoint, with pagination; operation permissions can differ |
| `create_bank` | Create or get a bank; supplying a name or mission can update an existing bank |
| `list_mental_models`, `create_mental_model` | Inspect or create mental models |
| `list_documents` | List ingested documents |

This table is not exhaustive. Depending on configuration, single-bank tools can also include destructive operations such as `delete_bank` and `clear_memories`. Tool filters and gateway visibility are not substitutes for authorization and may fall back on errors. See [MCP Server](/developer/mcp-server#available-tools) and verify the actual tools and permissions offered to each caller.

## Helm Auto-Registration

Automated registration changes gateway configuration and needs version-specific APIs, credentials and idempotency handling. This project has not validated such a job; consult the [ContextForge Helm documentation](https://ibm.github.io/mcp-context-forge/latest/deployment/helm/) and API documentation for your version. The former illustrative Job is omitted because its login, registration, error handling and update behavior were not verified.

## Connecting AI Tools via ContextForge

Use the virtual-server endpoint and authentication settings produced by your ContextForge deployment. The gateway may rename or restrict tools; a connected client does not automatically receive all tools or all bank permissions.

### Dust

Consult your installed Dust version's MCP connection documentation and your gateway administrator for the endpoint and authentication method. This project has not verified a Dust-to-ContextForge workflow.

### Claude Desktop

Consult the [ContextForge Claude Desktop guide](https://ibm.github.io/mcp-context-forge/latest/using/clients/claude-desktop/) and your actual Claude Desktop version. Client configuration formats and remote MCP support may differ; this project has not verified the combined workflow. Do not paste gateway tokens into shared configuration files.

## Troubleshooting

### MemoraNexus tools not appearing

Check the direct MCP session first, then gateway registration, virtual-server tool selection, pagination, user scope and backend tool filters. A successful `GET` probe or a visible tool does not prove that invoking it is authorized.

### Connection refused from ContextForge

Check the address from the gateway's network namespace, DNS, port, transport, TLS and network policy. Consult the installed ContextForge version's outbound network and SSRF settings; do not disable network protections globally merely to make the connection work.

### Auth errors

Gateway and MemoraNexus credentials may be different. Configure and test each layer independently; do not blindly forward a user's `Authorization` header to every backend. With the default tenant extension and no static MCP token, MemoraNexus operation requests are unauthenticated. If `MEMORANEXUS_API_MCP_AUTH_TOKEN` is set, its legacy static-token check takes precedence over `TenantExtension.authenticate_mcp()`; do not assume both are applied. See the [MCP authentication reference](/developer/mcp-server#authentication).

IBM's [CVE-2026-110278 bulletin](https://www.ibm.com/support/pages/node/7296489) reports an identity-propagation issue affecting ContextForge v1.0.0–v1.1.0 and recommends v1.1.1; consult the bulletin and current vendor guidance for your actual deployment. This project has not inspected your ContextForge version.
