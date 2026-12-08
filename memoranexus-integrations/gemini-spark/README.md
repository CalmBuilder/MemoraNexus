> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Use a server and credentials you operate.
>
> **Verification:** The Gemini Spark client, configuration formats, optional OAuth proxy, and end-to-end retain/recall have not been verified for this project. Treat these as historical examples; check current client documentation and test with synthetic data.

# MemoraNexus × Gemini Spark

Historical [Gemini Spark](https://blog.google/products/gemini/gemini-spark/) integration examples for the MemoraNexus API's MCP endpoint. Current client compatibility has not been verified.

> **Deployment:** No MemoraNexus hosted service or signup is configured. Use a server you operate.

## How it works

Historical integration material described Spark as a Google-hosted agent using MCP. The following hook and tool claims require verification with current third-party versions:

| Capability | Spark support |
|---|---|
| Hook-based auto-recall (prepend context to prompt) | Historical material reported no hook; actual `recall` use depends on the client and model. |
| Hook-based auto-retain (save transcripts on turn end) | Historical material reported no hook; actual `retain` use depends on the client and model. |
| MCP tools (`recall`, `retain`, etc.) | Historical material described an MCP client; availability and calls require end-to-end validation. |

## Architecture

### With a hosted service (not configured)

Historical illustration only; neither a managed endpoint nor third-party connectivity is configured or verified.

```
Gemini Spark (Google Cloud)
        |
        | HTTPS + MCP (Streamable HTTP)
        v
Operator-configured hosted endpoint (not provided by default)
```

### With self-hosted MemoraNexus

Illustrative configuration only; gateway and client compatibility have not been verified end to end.

```
Gemini Spark / compatible MCP client (not verified)
        |
        | HTTPS + deployment-specific authentication
        v
Authenticated gateway (if needed)
        |
        | MCP (Streamable HTTP)
        v
MemoraNexus API /mcp/{bank_id}/
```

## Setup

### Option 1: Hosted service (not configured)

There is no managed signup configured. Use the self-hosted option below until a compatible service has been deployed and explicitly configured.

### Option 2: Self-hosted

1. Deploy the MemoraNexus API — see the [self-hosting quickstart](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-docs/docs/developer/installation.md). MCP is built into the API: `/mcp/{bank_id}/` targets a bank and `/mcp/` is multi-bank; a separate `memoranexus-embed` MCP process is not required. See the [MCP server guide](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-docs/docs/developer/mcp-server.md).
2. Configure and verify authentication and authorization before remote access. With the default tenant extension and no static MCP token, operation requests are open. For a remote client, use a reachable HTTPS gateway and suitable network restrictions. A bank path is not an authorization boundary.
3. If required by the client, the [`cloudflare-oauth-proxy`](../cloudflare-oauth-proxy/) is an optional single-user example, not a verified Spark deployment. Its default browser CORS allowlist covers Claude origins. Verify client compatibility, origin controls, token handling, and proxy paths in your own deployment.

### Register MemoraNexus in Spark

Historical examples list these possible configuration locations. Check whether they apply to your current client version:

- **Hosted agent / Spark cloud:** an `antigravity.yaml` manifest — see
  [`manifest.example.yaml`](./manifest.example.yaml)
- **Antigravity desktop / IDE:** `~/.gemini/antigravity/mcp_config.json` —
  see [`mcp_config.example.json`](./mcp_config.example.json)

Replace the placeholder URL with an endpoint or optional proxy you operate; configure authentication according to your deployment.

### Verify it works

Use synthetic data in an isolated test bank, ask the client to use memory tools, and inspect the actual calls and results. Prompting does not guarantee a tool call or successful write:

- "What were my open API decisions from last week?" → `recall`
- "Remember that I prefer TypeScript strict mode for new projects." →
  `retain`

## Example configs

- [`manifest.example.yaml`](./manifest.example.yaml) — Antigravity 2.0 agent
  manifest snippet
- [`mcp_config.example.json`](./mcp_config.example.json) — Desktop/IDE MCP
  config for local development
