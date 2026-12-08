---
title: "Guide: Set Up ContextForge Memory with MemoraNexus"
authors: [benfrank241]
date: 2026-04-16
tags: [how-to, contextforge, mcp, memory]
description: "Plan a ContextForge gateway connection to a self-hosted MemoraNexus MCP server and verify its permissions."
image: /img/blog/guide-contextforge-memory-with-memoranexus-brand.svg
hide_table_of_contents: true
---

> **Deployment and verification:** ContextForge is a separate third-party project. This project has not verified a particular gateway version, client connection, SSO/RBAC configuration or end-to-end memory workflow. No managed MemoraNexus cloud service is configured. Use servers and credentials you operate.

![Guide: Set Up ContextForge Memory with MemoraNexus](/img/blog/guide-contextforge-memory-with-memoranexus-brand.svg)

A gateway can offer compatible clients a shared entry point to several MCP servers. MemoraNexus can supply memory operations behind that gateway. The connection, exposed tools, authentication and bank access still need to be configured and tested for both services.

<!-- truncate -->

> **Suggested sequence**
>
> 1. Start an isolated MemoraNexus API and a separately operated ContextForge instance.
> 2. Select a memory-bank endpoint and establish backend authentication and authorization.
> 3. Follow your ContextForge version's instructions to register the upstream server and expose selected tools through a virtual server.
> 4. Verify allowed and denied users, then test retain and recall with synthetic data in an authorized test bank.

## Prerequisites

You need a running MemoraNexus API with MCP enabled, a running ContextForge instance, network connectivity between them and permission to configure both sides. The API may run locally or in infrastructure you manage. Inside a container, `localhost` refers to the container itself; choose an address reachable from the gateway. For MemoraNexus setup, see the [quickstart guide](/developer/api/quickstart).

## Why pair ContextForge with MemoraNexus

A gateway can make it easier to expose selected MCP tools to multiple clients. MemoraNexus supplies retain, recall and reflect operations. Which users and tools actually work depends on the gateway version, transport, visibility, backend identity and authorization; it is not guaranteed merely by registration.

## Option 1: Register MemoraNexus in the ContextForge UI

Consult the [ContextForge server registration documentation](https://ibm.github.io/mcp-context-forge/latest/using/servers/) for your version. Register an upstream MCP endpoint reachable from the gateway and select a supported transport; then expose only the desired tools through a virtual server. Configure and test the identity and permissions presented to MemoraNexus. Screens and exact steps vary by ContextForge version, and have not been verified by this project.

## Option 2: Register MemoraNexus through the admin API

The [ContextForge API guide](https://ibm.github.io/mcp-context-forge/latest/manage/api-usage/) documents upstream gateway registration separately from virtual-server management. Use the paths, payloads and token scopes for your actual version. This guide's former login and registration commands were not verified and have been removed; do not paste secrets into scripts or shared configuration.

## Single-bank vs multi-bank mode

Both URLs select a MemoraNexus MCP mode; neither authenticates a caller or establishes tenant isolation. See the [MCP integration notes](/sdks/integrations/context-forge#bank-modes) for current behavior and the separate [authentication reference](/developer/mcp-server).

### Multi-bank mode

The root endpoint is `http://127.0.0.1:8888/mcp/` in a local deployment. Eligible tools may accept a `bank_id`, and bank-management tools may be exposed according to server configuration and permissions. The tool list is filtered for the session bank and does not by itself prove permissions on another bank.

### Single-bank mode

An example local endpoint is `http://127.0.0.1:8888/mcp/example-bank/`. Standard built-in memory tools use that bank and omit cross-bank management tools; custom MCP extensions may add other tools. Depending on configuration, tools such as `delete_bank` and `clear_memories` may still be present. Enforce authorization for callers, banks and operations independently.

## Connect clients to ContextForge

Use the actual virtual-server endpoint and authentication settings provided by your gateway administrator. Consult the [ContextForge client guide](https://ibm.github.io/mcp-context-forge/latest/using/clients/claude-desktop/) for the installed client and gateway versions. Gateway and backend credentials may be different; do not forward tokens indiscriminately. A connected client will not necessarily see every tool.

## Verify the tools are present

The [integration notes](/sdks/integrations/context-forge#verifying-the-integration) provide a read-only, session-aware tool-listing example for an isolated local MemoraNexus server. It checks the backend only. Then use a compatible client to initialize a session through the gateway's actual virtual-server endpoint, read all tool pages and inspect names and errors; the gateway may rename tools.

For an authorized functional test, use an isolated bank and a synthetic fact such as “Project Beacon owner is Lin Lan.” Wait for the asynchronous `retain` operation to finish, or use `sync_retain` if available, then ask `recall` who owns the project and inspect the returned data. A write may persist and configured models may incur charges. Reflect additionally requires a usable model. Test a permitted user and a user that must be denied; tool visibility or a successful HTTP response alone does not prove data isolation.

## Common mistakes

### Registering the wrong MemoraNexus URL

Use the MCP path reachable from the gateway's network namespace, rather than the API root or a different container's `localhost`.

### Choosing multi-bank when you really want strict isolation

A bank-specific URL simplifies selection but is not a security boundary. Verify backend and gateway authorization for every caller, bank and operation; don't rely solely on URL paths, tags or tool filtering.

### Testing MemoraNexus directly instead of through ContextForge

A direct MCP test checks the backend, not gateway registration or client permissions. Validate the actual path through the gateway separately.

### Forgetting to verify permissions

Check positive and negative cases at both layers and inspect operation errors. With the default tenant extension and no static MCP token, backend MCP operations are open. The legacy static token takes precedence over tenant-extension MCP authentication; see the [authentication reference](/developer/mcp-server). Do not blindly forward `Authorization` to every backend.

IBM's [CVE-2026-110278 advisory](https://www.ibm.com/support/pages/node/7296489) reports an identity-propagation issue in ContextForge v1.0.0–v1.1.0 and recommends v1.1.1. Check the vendor's current guidance for your installed version; this project has not inspected it.

## FAQ

### Should every client connect to MemoraNexus directly?

Not necessarily. A gateway can centralize the connection, while a direct connection may be simpler for a single client. In either case, configure and verify authentication and authorization.

### Is MemoraNexus Cloud compatible with this pattern?

This project has not configured a managed MemoraNexus cloud service. Use a self-operated API and verify the connection and permissions for your deployment.

### When should I use a bank per team?

A bank per team can help organize data, but a bank name is not a permission system. Enforce tenant, bank and operation permissions separately and test access from different user identities.

### Is this better than adding MemoraNexus to each tool manually?

A gateway can reduce repeated client configuration when multiple clients need access, but adds its own deployment and security configuration. Evaluate it against the direct connection for your environment.

## Next Steps

- Review the [ContextForge integration notes](/sdks/integrations/context-forge) and [MCP server reference](/developer/mcp-server).
- Follow the [quickstart guide](/developer/api/quickstart).
- Review the [recall API](/developer/api/recall) and [retain API](/developer/api/retain).
