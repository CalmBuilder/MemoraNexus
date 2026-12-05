> **Package availability:** MemoraNexus-branded packages are not currently published. Package-manager installation commands on this page are historical examples and should not be run until a trusted release is configured. Use the source in this repository; on supported Linux systems, start the server from the repository root with `./app.sh start`. Individual integrations require separate validation.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.

# memoranexus-openhands

Long-term memory for [OpenHands](https://github.com/OpenHands/OpenHands) (formerly OpenDevin), powered by [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus).

`memoranexus-openhands init` wires the MemoraNexus **MCP server** into OpenHands'
`config.toml` and adds a recall/retain rule to your project's `AGENTS.md`. The
agent then has `recall` / `retain` / `reflect` tools and — guided by the rule —
recalls relevant memory at the start of a task and retains durable facts as it
works.

## How it works

OpenHands has **native Streamable-HTTP MCP support**, so the MemoraNexus MCP
endpoint connects directly (no bridge):

```toml
[mcp]
shttp_servers = [
    {url = "http://localhost:8888/mcp/my-project/", api_key = "example-api-key"}
]
```

OpenHands also loads `AGENTS.md` (and repo microagents) into the agent's context
on every task — that's where the recall/retain rule lives.

## Install

```bash
pip install memoranexus-openhands
cd your-project
memoranexus-openhands init --api-token YOUR_MEMORANEXUS_API_KEY --bank-id my-project
```

`init` merges the `[mcp]` entry into `./config.toml` and writes the rule into
`./AGENTS.md`. Connect to your own server
with `--api-url http://localhost:8888` (no token needed for an
open local server).

> If `config.toml` can't be parsed safely, `init` prints the exact `[mcp]`
> snippet to paste instead of touching the file. `memoranexus-openhands init
> --print-only` shows the snippet + rule anytime.

### Running the OpenHands Docker app?

The containerized OpenHands app loads MCP servers from its **UI settings**, not
from a project `config.toml`. So add the server in **Settings → MCP** as a
**Streamable HTTP** server (not SSE — MemoraNexus's endpoint is streamable HTTP):

- **URL:** `http://host.docker.internal:8888/mcp/<bank>/` (use `host.docker.internal`,
  not `localhost`, so the container can reach a MemoraNexus server on your host;
  launch the app with `--add-host host.docker.internal:host-gateway`)
- **API key:** your server's API key if authentication is enabled, or none for an open local server

The MCP tools load when a conversation starts. The `AGENTS.md` rule still applies
when you open the project as a repository.

## Commands

| Command | Description |
| --- | --- |
| `memoranexus-openhands init` | Add the MCP server + recall/retain rule |
| `memoranexus-openhands status` | Show whether the server + rule are configured |
| `memoranexus-openhands uninstall` | Remove the server + rule |

## Configuration

| Setting | Env var | Default |
| --- | --- | --- |
| API URL | `MEMORANEXUS_API_URL` | `http://localhost:8888` |
| API token | `MEMORANEXUS_API_TOKEN` | _(none; required for Cloud)_ |
| Bank id | `MEMORANEXUS_OPENHANDS_BANK_ID` | `openhands` |

## Development

```bash
uv sync
uv run pytest tests -v -m 'not requires_real_llm'   # deterministic suite
uv run pytest tests -v -m requires_real_llm          # gated MCP-endpoint check
```

## License

MIT
