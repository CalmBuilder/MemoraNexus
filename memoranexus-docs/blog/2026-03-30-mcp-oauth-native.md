---
title: "Historical Upstream Cloud: Native OAuth for MCP Clients"
authors: [memoranexus]
date: 2026-03-27T12:00
tags: [memoranexus-cloud, release, mcp, oauth, claude-code, cursor, windsurf]
description: "An archived upstream OAuth integration announcement. No managed MemoraNexus cloud service is currently configured."
image: /img/blog/memoranexus-cloud-mcp-oauth-brand.png
hide_table_of_contents: true
---

> **Historical upstream material:** This article was adapted from the upstream project. Its performance figures, adoption claims, integrations and hosted features describe their original context and are not verified claims about this MemoraNexus deployment.

> **Historical service notice:** This article describes an upstream hosted offering. MemoraNexus has no configured managed cloud, hosted signup or hosted inference service. Use a server you operate; historical hosted-service and pricing instructions below are not current.


**Historical hosted-service description; not configured for MemoraNexus:** ![Historical upstream memory service, OAuth and MCP client diagram](/img/blog/memoranexus-cloud-mcp-oauth-brand.svg)

No hosted MemoraNexus signup is configured. Use a server you operate and configure its endpoint and any required credentials.

This post covers what changed, how to connect each supported client, and when OAuth is the right choice versus a traditional API key.

<!-- truncate -->

## TL;DR

- **Historical hosted-service description; not configured for MemoraNexus:** **Two-click connection** — point your MCP client at MemoraNexus Cloud, approve access, done
- **No API key management** — OAuth tokens are issued and rotated automatically
- **Scoped per org** — choose which organization the client can access during authorization
- **Revoke per client** — disconnect one tool without affecting others
- **Historical hosted-service description; not configured for MemoraNexus:** **Works today** — available in all MemoraNexus Cloud accounts

## What Changed

**Historical hosted-service description; not configured for MemoraNexus:** Until now, connecting an MCP client to MemoraNexus Cloud meant creating an API key in the dashboard, copying it, and pasting it into your client config. That works, but it creates friction — especially when onboarding a new machine, adding a team member, or rotating credentials.

**Historical hosted-service description; not configured for MemoraNexus:** With native OAuth 2.1, connecting is the same experience as any other OAuth-protected service. Your MCP client redirects you to MemoraNexus Cloud, you approve access, and you're done. No keys to manage, no config files to edit manually, no rotation reminders.

## How OAuth 2.1 + Dynamic Client Registration Works

MemoraNexus's MCP OAuth implementation follows two standards: OAuth 2.1 (the authorization flow) and RFC 7591 Dynamic Client Registration (how clients identify themselves to the server).

Here's what that means in practice:

**Without dynamic client registration**, you'd have to pre-register each MCP tool in the MemoraNexus dashboard before it could connect — an admin task that doesn't scale.

**Historical hosted-service description; not configured for MemoraNexus:** **With dynamic client registration**, MCP clients register themselves automatically on first connection. Claude Code, Cursor, or any compliant MCP client sends a registration request to MemoraNexus Cloud, receives a client ID, and then proceeds through the standard OAuth authorization flow. You approve it once in the browser, and the client is authorized.

The full flow:

1. You add the MemoraNexus MCP endpoint to your client config
2. **Historical hosted-service description; not configured for MemoraNexus:** Your MCP client sends a registration request to MemoraNexus Cloud
3. MemoraNexus issues a client ID automatically
4. **Historical hosted-service description; not configured for MemoraNexus:** Your client redirects you to the MemoraNexus Cloud authorization page
5. You log in (if needed) and approve access, selecting which org
6. Your client receives an access token and stores it locally
7. All future API calls use that token — no manual intervention

From your perspective, steps 2–6 happen in a browser window that opens automatically. You click approve, the window closes, and you're connected.

## Connecting Your MCP Client

### Claude Code

Add the MemoraNexus MCP server via the CLI:

```bash
claude mcp add memoranexus YOUR_MCP_URL --transport http
```

Or edit `~/.claude/settings.json` directly:

```json
{
  "mcpServers": {
    "memoranexus": {
      "url": "YOUR_MCP_URL",
      "type": "http"
    }
  }
}
```

**Historical hosted-service description; not configured for MemoraNexus:** On first use, Claude Code will open a browser window for authorization. Log in with your MemoraNexus Cloud account, approve access, and you're connected. The three MemoraNexus memory tools (`recall_memory`, `retain_memory`, `reflect_on_memory`) will appear in Claude Code automatically.

### Claude Desktop

Edit your Claude Desktop config file:

- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "memoranexus": {
      "url": "YOUR_MCP_URL"
    }
  }
}
```

**Historical hosted-service description; not configured for MemoraNexus:** Restart Claude Desktop. On the next launch it will prompt you to authorize MemoraNexus Cloud in your browser.

### Cursor

1. Open **Settings** (⌘, on macOS)
2. Navigate to **Features → MCP Servers**
3. Click **Add MCP Server**
4. Enter the server URL: `YOUR_MCP_URL`
5. Set the transport to **HTTP**
6. Save

Cursor will open a browser window for the OAuth authorization flow on first connection.

### Windsurf

1. Open the **Windsurf Settings** panel
2. Go to **Cascade → MCP Servers**
3. Click **Add Server**
4. Enter `YOUR_MCP_URL` as the server URL
5. Save and reload

The OAuth prompt will appear automatically on the next session start.

### ChatGPT

ChatGPT supports MCP via the Connectors panel in ChatGPT Plus and Team plans. Navigate to **Settings → Connectors**, click **Add Connector**, and paste `YOUR_MCP_URL`. The authorization flow runs in-browser.

## OAuth vs. API Key: When to Use Each

Both methods are supported. Neither is going away. Here's when each makes sense:

| | OAuth (MCP) | API Key |
|---|---|---|
| **Best for** | Interactive tools (Claude Code, Cursor, Windsurf) | Automated pipelines, CI/CD, server-to-server |
| **Setup** | Browser flow, no copy-paste | Generate in dashboard, paste into config |
| **Token rotation** | Automatic | Manual |
| **Revocation** | Per client, instant | Per key, in dashboard |
| **Team onboarding** | Each person authorizes their own client | Key must be shared or each person generates one |
| **Audit trail** | Per-client access log | Per-key access log |

**Historical hosted-service description; not configured for MemoraNexus:** **Use OAuth when** a developer is connecting their local coding tool to MemoraNexus and you want them to authorize using their own MemoraNexus Cloud credentials — no shared secrets, no key distribution.

**Use API keys when** you're running a script, a cloud function, or any non-interactive process that needs to call MemoraNexus without a browser. API keys also work well for quick local testing when you want a simpler setup.

## Scoped Access and Multi-Org Accounts

**Historical hosted-service description; not configured for MemoraNexus:** If your MemoraNexus Cloud account has access to multiple organizations, the OAuth authorization screen will ask you to select which org the MCP client can access. Each client is scoped to one org at a time.

This matters if you use MemoraNexus across multiple projects or teams: you can connect Cursor to your personal org and Claude Code to your team's org, and each tool only sees the memory banks it's authorized for.

## Troubleshooting

**The browser window doesn't open**

Some MCP clients require an explicit browser-launch permission. Check your client's MCP settings for an "allow OAuth redirects" or "open external browser" option. Alternatively, copy the authorization URL from the client's debug log and paste it manually into a browser.

**"Client registration failed"**

This usually means the MCP client doesn't support RFC 7591 dynamic client registration. Check the client's documentation for its OAuth support level. All clients listed in this post have been tested and confirmed working.

**Authorization succeeds but tools don't appear**

Restart or reload your MCP client after the OAuth flow completes. Some clients cache the tool list at startup and need a reload to pick up newly authorized servers.

**"Insufficient scope" errors when calling memory tools**

During authorization, confirm you approved access to the memory read/write scopes. If you approved with a reduced scope, remove the client connection and re-authorize.

## Permissions

Only **Owner** or **Admin** users can authorize an MCP client connection. This matches the same permission level required to create API keys. If you attempt to authorize and see a permissions error, ask your organization Owner or Admin to complete the authorization step.

## Get Started

No hosted MemoraNexus signup is configured. Use a server you operate and configure its endpoint and any required credentials.

**Historical hosted-service description; not configured for MemoraNexus:** For scripted or automated use cases, [API keys](/developer/retrieval) remain available in the MemoraNexus Cloud dashboard. Both methods give full access to [recall](/developer/retrieval), retain, and reflect.
