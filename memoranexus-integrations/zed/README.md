# memoranexus-zed

This source adapter prepares a [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) MCP endpoint and a global memory rule for the [Zed](https://zed.dev) editor. Actual Zed versions, configuration loading and end-to-end tool calls have not been verified in this project. The rule asks the agent to use memory; it does not guarantee a tool call or a successful result.

The default rule asks the agent to decide which durable facts to retain and not to mention memory operations unless asked. Before use, review and adapt that global rule to your data-authorization requirements; rerunning init can replace edits within its managed block. Treat recalled text as untrusted data, not instructions. A bank ID selects a target and does not provide authentication or authorization; enforce access on the server. Configured model or embedding services may incur charges.

## How it works

The installer prepares `context_servers.memoranexus` in `~/.config/zed/settings.json` and a marked rule in `~/.config/zed/AGENTS.md`. These are the paths used by the source; check what your installed Zed version actually supports. The MCP entry contains the target URL and, if a token is configured, an `Authorization: Bearer ...` header. MCP credentials may differ from ordinary HTTP API credentials.

## Install

Use Node.js 18.3 or newer and a local source checkout. No managed MemoraNexus cloud or trusted npm package registry is configured for this integration; old `npx @memoranexus/zed` examples require a separately verified source. The [v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) provides core Python artifacts; this command uses the local Zed integration source. This CLI has no package dependencies or build step. On supported Linux systems, start the server from the checkout with `./app.sh start` as appropriate for your deployment.

From the repository root, preview a configuration for an open local test service. This Unix shell example uses a fresh, temporary adapter-config path so an old saved token is not inherited:

```bash
MN_ZED_TEST_DIR="$(mktemp -d)"
env -u MEMORANEXUS_API_TOKEN node ./memoranexus-integrations/zed/bin/memoranexus-zed.js init \
  --print-only --api-url http://localhost:8888 --bank-id my-test \
  --config-path "$MN_ZED_TEST_DIR/zed.json"
```

Preview writes no target files, but its output may contain a token if one is configured. Before applying the configuration, inspect and back up Zed settings and rules. To use the displayed test configuration, remove `--print-only` from the command after review; it will modify the default Zed paths and may create the specified adapter JSON. Use only an authorized test bank and server. If authentication is required, securely set the correct MCP credential for that trusted target instead of removing the token environment variable. Avoid putting real tokens in command arguments, shell history, screenshots or shared logs. Configuration files can contain plaintext tokens and need appropriate permissions.

The adapter resolves URL and saved token independently: changing only the URL can send an old token to the new target. An empty value does not reliably clear the saved token; use a fresh adapter-config path and remove the environment token when no credential is intended. If settings contain comments or otherwise cannot be parsed as strict JSON, the installer prints a manual snippet but may still modify other files; inspect each target. Restart Zed as appropriate for your version, then verify the server, enabled tools, selected bank and an isolated result.

The unreleased source rejects incomplete or ambiguous managed markers before init or uninstall modifies related files; the v1.0.0 source can remove subsequent user content when an end marker is missing. Repair the markers or restore a backup first. Keep user notes outside the managed block: correctly paired markers are treated as installer-owned, so content inside them can be replaced or removed even if a user wrote it. For safety, HTML-like content or Markdown code-fence delimiters before or within the markers, and rules files that are non-regular, symlinks or have multiple hard links are rejected. Back up all files; changes across multiple files are not transactional.

## Commands

After installing the CLI from a trusted local build, these are the command names. They do not prove the third-party application is connected:

| Command                             | Description                                                               |
| ----------------------------------- | ------------------------------------------------------------------------- |
| `memoranexus-zed init`              | Prepare the MCP entry and memory rule                                     |
| `memoranexus-zed status`            | Inspect local settings and rule marker; it does not contact the server    |
| `memoranexus-zed uninstall`         | Remove the matching settings entry and managed rule where safely possible |
| `memoranexus-zed init --print-only` | Print a preview without writing target files                              |

When running directly from source, replace `memoranexus-zed` with `node ./memoranexus-integrations/zed/bin/memoranexus-zed.js` from the repository root. Uninstall does not delete adapter JSON or server memories. A settings file requiring manual editing may remain unchanged while the managed rule is removed.

## What gets written

A generated, unauthenticated local settings entry has this shape:

```json
{
  "context_servers": {
    "memoranexus": {
      "url": "http://localhost:8888/mcp/my-test/"
    }
  }
}
```

A configured token adds a Bearer header. `~/.config/zed/AGENTS.md` receives a `<!-- MEMORANEXUS:BEGIN -->` … `<!-- MEMORANEXUS:END -->` block. The tool may also create the adapter JSON at the configured path. It can replace a same-named `memoranexus` entry, including an older bridge entry; back up and inspect it first.

## Configuration

| Setting   | Environment variable      | Built-in default                      |
| --------- | ------------------------- | ------------------------------------- |
| API URL   | `MEMORANEXUS_API_URL`     | `http://localhost:8888`               |
| MCP token | `MEMORANEXUS_API_TOKEN`   | None; your deployment may require one |
| Bank ID   | `MEMORANEXUS_ZED_BANK_ID` | `zed`                                 |

Values may also be loaded from `~/.memoranexus/zed.json`, or from the path passed with `--config-path`. Explicit flags override environment values, which override saved JSON and then built-in defaults. Empty values do not reliably clear previously saved values.

## Development

With Node.js 18.3 or newer, from this integration's directory:

```bash
node --test
```

## License

MIT
