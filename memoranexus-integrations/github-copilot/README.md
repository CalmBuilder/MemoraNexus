> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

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

Before init or uninstall, back up the relevant files and inspect the rule markers. The unreleased source rejects incomplete or ambiguous markers before modifying related files; the v1.0.0 source can remove subsequent user content when the end marker is missing. Restore a backup or repair the markers first. If MCP JSON requires manual editing, other files may still be changed; the overall operation is not atomic. Keep personal notes outside the managed block: a single marker pair that passes the checks is treated as installer-owned, and its contents may be replaced or removed even if a user wrote them. For safety, HTML-like text or Markdown code-fence delimiters before or within the markers, and rule files that are symlinks, have multiple hard links or are not regular files are rejected. Back up targets; changes across files are not transactional.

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
