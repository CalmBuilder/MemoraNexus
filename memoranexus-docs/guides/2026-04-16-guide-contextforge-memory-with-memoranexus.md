---
title: "Guide: Set Up ContextForge Memory with MemoraNexus"
authors: [benfrank241]
date: 2026-04-16
tags: [how-to, contextforge, mcp, memory]
description: "Set up ContextForge memory with MemoraNexus so every client behind the gateway can use retain, recall, and reflect through one unified MCP endpoint."
image: /img/blog/guide-contextforge-memory-with-memoranexus-brand.svg
hide_table_of_contents: true
---

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


![Guide: Set Up ContextForge Memory with MemoraNexus](/img/blog/guide-contextforge-memory-with-memoranexus-brand.svg)

If you want **ContextForge memory with MemoraNexus**, the core idea is simple: register MemoraNexus as an MCP backend inside ContextForge, then let your AI tools connect to ContextForge instead of talking to MemoraNexus directly. That gives you one gateway, one authentication layer, and one place to expose long-term memory to every compatible client.

This is a strong pattern for teams because ContextForge already solves gateway problems like auth, RBAC, and central endpoint management. MemoraNexus adds the memory layer on top: retain for storing durable context, recall for searching it, and reflect for synthesizing what the system has learned over time.

This guide walks through the registration flow, explains when single-bank vs multi-bank mode matters, and shows how to verify that MemoraNexus tools are actually surfacing through ContextForge. Keep the [docs home](/) and the [quickstart guide](/developer/api/quickstart) nearby while you work.

<!-- truncate -->

> **Quick answer**
>
> 1. Run MemoraNexus and ContextForge so they can reach each other.
> 2. Register MemoraNexus as an MCP server in ContextForge.
> 3. Choose whether ContextForge should expose MemoraNexus in single-bank or multi-bank mode.
> 4. Connect your client to ContextForge's endpoint, not directly to MemoraNexus.
> 5. Verify that retain, recall, and reflect are visible and callable.

## Prerequisites

Before you start, make sure you have:

- A running MemoraNexus deployment, either local, Kubernetes, or Cloud
- A running ContextForge instance
- Network connectivity from ContextForge to MemoraNexus
- Admin access to the ContextForge registration flow

If you are still deciding how to run MemoraNexus itself, start with MemoraNexus Cloud (managed service not configured) or the [quickstart guide](/developer/api/quickstart) before adding the gateway layer.

## Why pair ContextForge with MemoraNexus

ContextForge is useful when you want a single MCP entry point for several systems. MemoraNexus is useful when your agents need durable memory instead of a stateless prompt loop. Put them together and you get:

- one authenticated endpoint for many MCP backends
- memory exposed alongside your other servers
- centralized access control
- the ability to scope memory by team or bank design

This is cleaner than wiring MemoraNexus directly into every downstream client one by one.

## Option 1: Register MemoraNexus in the ContextForge UI

Inside ContextForge:

1. Sign in as an admin.
2. Open **Servers**.
3. Click **Add Server**.
4. Fill in:
   - **Name**: `memoranexus`
   - **URL**: your MemoraNexus MCP endpoint, usually `http://<host>:8888/mcp`
   - **Transport**: Streamable HTTP
5. Save the server.

That is the fastest path when you are testing or doing one-off setup.

## Option 2: Register MemoraNexus through the admin API

If you prefer automation, register the server through the ContextForge API.

```bash
TOKEN=$(curl -s -X POST https://your-contextforge.com/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@example.com", "password": "your-password"}' \
  | jq -r '.access_token')

curl -X POST https://your-contextforge.com/admin/servers \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "memoranexus",
    "url": "http://memoranexus-api:8888/mcp",
    "transport": "streamable_http",
    "description": "MemoraNexus memory"
  }'
```

This approach is useful when you want repeatable environment setup instead of manual admin clicks.

## Single-bank vs multi-bank mode

MemoraNexus's MCP endpoint supports two patterns.

### Multi-bank mode

Use the root MCP path:

```text
http://memoranexus-api:8888/mcp
```

This exposes bank management tools and lets clients choose or create banks dynamically.

Use this when:

- many teams or workflows need different banks
- the gateway needs flexibility
- you want runtime bank selection

### Single-bank mode

Use a bank-pinned URL:

```text
http://memoranexus-api:8888/mcp/my-team-bank/
```

This removes bank selection from the client side and pins all memory operations to one bank.

Use this when:

- one ContextForge team should map to one shared memory bank
- you want simpler client behavior
- you want tighter isolation by configuration

For deeper recall behavior, see [MemoraNexus's recall API](/developer/api/recall). For storage semantics, see [MemoraNexus's retain API](/developer/api/retain).

## Connect clients to ContextForge

Once MemoraNexus is registered, clients should connect to ContextForge's MCP endpoint instead of MemoraNexus directly.

For example, Claude Desktop might use:

```json
{
  "mcpServers": {
    "context-forge": {
      "url": "https://your-contextforge.com/mcp",
      "headers": {
        "Authorization": "Bearer <your-contextforge-token>"
      }
    }
  }
}
```

From the client's point of view, MemoraNexus is now just one capability behind the gateway.

## Verify the tools are present

After registration, list tools through ContextForge and confirm MemoraNexus appears.

```bash
curl -s -X POST https://your-contextforge.com/mcp \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc": "2.0", "id": 1, "method": "tools/list"}'
```

You should see MemoraNexus tools such as retain, recall, and reflect.

A practical test is:

1. store a fact with retain
2. recall it through the gateway
3. ask reflect for a synthesis over the saved memory

If all three work through ContextForge, the integration is doing what it should.

## Common mistakes

### Registering the wrong MemoraNexus URL

Make sure you point ContextForge at MemoraNexus's MCP path, not just the API root.

### Choosing multi-bank when you really want strict isolation

If a team should always operate in one bank, a bank-pinned URL is often simpler and safer.

### Testing MemoraNexus directly instead of through ContextForge

That proves MemoraNexus works, but not that the gateway registration is correct.

### Forgetting to verify permissions

If ContextForge auth is mis-scoped, the MemoraNexus server can be healthy while the client still cannot use the tools.

## FAQ

### Should every client connect to MemoraNexus directly?

Not if ContextForge is the pattern you want. The point of the gateway is to centralize the connection surface.

### Is MemoraNexus Cloud compatible with this pattern?

Yes. The key question is whether ContextForge can reach the MemoraNexus endpoint you register.

### When should I use a bank per team?

When memory should be shared inside a team but isolated from other teams.

### Is this better than adding MemoraNexus to each tool manually?

For teams with many tools, usually yes. For a single client, direct setup is often simpler.

## Next Steps

- Start with MemoraNexus Cloud (managed service not configured) if you want the easiest managed backend
- Read the [full MemoraNexus docs](/)
- Follow the [quickstart guide](/developer/api/quickstart)
- Review [MemoraNexus's recall API](/developer/api/recall)
- Review [MemoraNexus's retain API](/developer/api/retain)
- Compare cross-tool memory patterns in Team Shared Memory for AI Coding Agents (historical page unavailable)
