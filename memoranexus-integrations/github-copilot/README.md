> **Package availability:** MemoraNexus-branded packages are not currently published. Package-manager installation commands on this page are historical examples and should not be run until a trusted release is configured. Use the source in this repository; on supported Linux systems, start the server from the repository root with `./app.sh start`. Individual integrations require separate validation.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.

# memoranexus-copilot

Long-term memory for **GitHub Copilot** in VS Code, powered by [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus).

`memoranexus-copilot init` wires the MemoraNexus **MCP server** into VS Code's
`.vscode/mcp.json` and adds a recall/retain rule to `.github/copilot-instructions.md`.
Copilot's agent mode then has `recall` / `retain` / `reflect` tools and — guided
by the rule — recalls relevant memory at the start of a task and retains durable
facts as it works.

## How it works

VS Code Copilot supports two things this integration uses:

- **MCP servers** in `.vscode/mcp.json` (agent mode), including **HTTP servers**
  with headers — so the MemoraNexus MCP endpoint connects directly:

  ```json
  {
    "servers": {
      "memoranexus": {
        "type": "http",
        "url": "http://localhost:8888/mcp/my-project/",
        "headers": { "Authorization": "Bearer example-api-key" }
      }
    }
  }
  ```

- **`.github/copilot-instructions.md`**, which Copilot applies to every chat in
  the workspace — that's where the recall/retain rule lives.

## Install

```bash
pip install memoranexus-copilot
cd your-project
memoranexus-copilot init --api-token YOUR_MEMORANEXUS_API_KEY --bank-id my-project
```

`init` merges the `servers` entry into `./.vscode/mcp.json` and writes the rule
into `./.github/copilot-instructions.md`. Reload VS Code, open Copilot Chat in
**agent mode**, and start the `memoranexus` MCP server from the chat's tools menu.

Connect to your own server
with `--api-url http://localhost:8888` (no token needed for an open local
server). If `mcp.json` has comments, `init` prints the snippet to paste instead
of touching the file — or run `memoranexus-copilot init --print-only` anytime.

## Commands

| Command | Description |
| --- | --- |
| `memoranexus-copilot init` | Add the MCP server + recall/retain rule |
| `memoranexus-copilot status` | Show whether the server + rule are configured |
| `memoranexus-copilot uninstall` | Remove the server + rule |

## Configuration

| Setting | Env var | Default |
| --- | --- | --- |
| API URL | `MEMORANEXUS_API_URL` | `http://localhost:8888` |
| API token | `MEMORANEXUS_API_TOKEN` | _(none; required for Cloud)_ |
| Bank id | `MEMORANEXUS_COPILOT_BANK_ID` | `copilot` |

## Development

```bash
uv sync
uv run pytest tests -v -m 'not requires_real_llm'   # deterministic suite
uv run pytest tests -v -m requires_real_llm          # gated MCP-endpoint check
```

## License

MIT
