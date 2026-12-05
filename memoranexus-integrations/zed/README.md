> **Package availability:** MemoraNexus-branded packages are not currently published. Package-manager installation commands on this page are historical examples and should not be run until a trusted release is configured. Use the source in this repository; on supported Linux systems, start the server from the repository root with `./app.sh start`. Individual integrations require separate validation.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.

# memoranexus-zed

Long-term memory for the [Zed](https://zed.dev) editor's AI assistant, powered by
[MemoraNexus](https://github.com/CalmBuilder/MemoraNexus).

`memoranexus-zed init` wires Zed's Agent Panel to the MemoraNexus **MCP server** and
adds a rule telling the agent to use it — so it recalls relevant memory at the
start of a task and retains durable facts as it goes. Recall happens at query
time against your actual message (no lag), and from your seat it's automatic.

## How it works

Zed has no pre-prompt hook, but it does support two things this integration uses:

- **MCP context servers** — Zed runs MCP servers configured under
  `context_servers` in `settings.json` and exposes their tools in the Agent
  Panel. We register the MemoraNexus MCP server there, giving the agent
  `recall` / `retain` / `reflect` tools.
- **A global instructions file** (`~/.config/zed/AGENTS.md`) that Zed includes in
  every conversation. We add a small rule there telling the agent to recall
  first and retain what it learns.

Zed connects to the MemoraNexus MCP endpoint natively by URL (with your API key
as a Bearer header), so no bridge process runs. Node.js is only needed to run
this setup tool.

## Install

No global install needed — run it straight from npm with `npx`:

```bash
npx @memoranexus/zed init --api-token YOUR_MEMORANEXUS_API_KEY --bank-id my-memory
```

Or install it for a persistent command:

```bash
npm install -g @memoranexus/zed
memoranexus-zed init --api-token YOUR_MEMORANEXUS_API_KEY --bank-id my-memory
```

`init` adds the `memoranexus` MCP server to `~/.config/zed/settings.json` and the
recall/retain rule to `~/.config/zed/AGENTS.md`. Restart Zed, open the Agent
Panel, and the `memoranexus` server should show a green dot.

Connect to your own server
with `--api-url http://localhost:8888` (no token needed for an
open local server).

> If your `settings.json` contains comments (JSONC), `init` won't rewrite it —
> it prints the exact `context_servers` entry for you to paste instead. Use
> `memoranexus-zed init --print-only` any time to see the snippet without writing.

## Commands

| Command                             | Description                                   |
| ----------------------------------- | --------------------------------------------- |
| `memoranexus-zed init`              | Add the MCP server + recall/retain rule       |
| `memoranexus-zed status`            | Show whether the server + rule are configured |
| `memoranexus-zed uninstall`         | Remove the server + rule                      |
| `memoranexus-zed init --print-only` | Print the config to add manually              |

(Prefix any of these with `npx ` if you didn't install globally.)

## What gets written

`~/.config/zed/settings.json`:

```jsonc
{
  "context_servers": {
    "memoranexus": {
      "url": "http://localhost:8888/mcp/my-memory/",
      "headers": {
        "Authorization": "Bearer YOUR_MEMORANEXUS_API_KEY",
      },
    },
  },
}
```

Re-running `init` replaces an older `npx mcp-remote` entry with this form.

`~/.config/zed/AGENTS.md` (inside a fenced `<!-- MEMORANEXUS -->` block that leaves
the rest of the file untouched): a short rule telling the agent to `recall` at
the start of each task and `retain` durable facts.

## Configuration

| Setting   | Env var                   | Default                      |
| --------- | ------------------------- | ---------------------------- |
| API URL   | `MEMORANEXUS_API_URL`     | `http://localhost:8888`      |
| API token | `MEMORANEXUS_API_TOKEN`   | _(none; required for Cloud)_ |
| Bank id   | `MEMORANEXUS_ZED_BANK_ID` | `zed`                        |

These can also live in `~/.memoranexus/zed.json` (written by `init`).

## Development

Requires Node.js ≥ 18.3. There are no dependencies to install.

```bash
node --test        # run the test suite
```

## License

MIT
