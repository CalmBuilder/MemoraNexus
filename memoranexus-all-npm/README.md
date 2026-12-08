> **Availability:** Model and package publishing locations are not configured. Historical installation examples require locally built artifacts or explicitly configured services.

# @memoranexus/all

Node.js equivalent of the Python `memoranexus-all` (not configured) package — programmatic lifecycle manager for a local MemoraNexus daemon. Use this when you want to embed MemoraNexus in a Node application without hand-rolling subprocess management.

This package deliberately does **not** ship an HTTP client. Once the daemon is running, talk to it with `memoranexus-sdk` (not configured) against `server.getBaseUrl()`. The two packages compose — one owns the daemon process, the other owns the HTTP API surface.

## Requirements

- **Node.js >= 22** — uses global `fetch` and `AbortSignal.timeout`.
- **`uv`** on `PATH` — used to run the local `memoranexus-embed` checkout. Install via <https://docs.astral.sh/uv/>.

## Install

The renamed packages are not published yet. Build and use them from this repository; do not install them from a public registry until a package location is configured.

## Example

```ts
import { MemoraNexusServer, consoleLogger } from "@memoranexus/all";
import { MemoraNexusClient } from "memoranexus-sdk";

const server = new MemoraNexusServer({
  profile: "my-app",
  port: 9077,
  env: {
    MEMORANEXUS_API_LLM_PROVIDER: "anthropic",
    MEMORANEXUS_API_LLM_API_KEY: process.env.ANTHROPIC_API_KEY,
    MEMORANEXUS_API_LLM_MODEL: "claude-sonnet-4-20250514",
  },
  logger: consoleLogger,
});

await server.start();

const client = new MemoraNexusClient({ baseUrl: server.getBaseUrl() });

await client.retain("user-123", "User prefers dark mode and concise answers.", {
  documentId: "pref-2026-04-01",
});

const recall = await client.recall("user-123", "what are the user preferences?");
console.log(recall.results);

await server.stop();
```

For a remote MemoraNexus API, skip `MemoraNexusServer` entirely and just point `MemoraNexusClient` at the remote URL.

## Open config — forward-compatible with new daemon flags

`MemoraNexusServerOptions` is designed so every new environment variable or CLI flag in the underlying MemoraNexus daemon can be used without waiting for a wrapper release:

- **`env`** accepts an arbitrary `Record<string, string>`. Every entry is exported into the daemon process and written into the profile config via `--env KEY=VALUE`.
- **`extraProfileCreateArgs`** / **`extraDaemonStartArgs`** append raw args to the respective commands.

## Development against a local checkout

If you're hacking on the Python `memoranexus-embed` package in the same monorepo, point the server at the local path — it'll use `uv run --directory <path>` instead of `uvx`:

```ts
new MemoraNexusServer({
  embedPackagePath: "/path/to/memoranexus-embed",
  // ...
});
```

When used directly from this monorepo, the sibling checkout is detected automatically. Outside the checkout, set `embedPackagePath` explicitly. Once a package registry has been configured, setting `embedVersion` explicitly opts in to running that version with `uvx`.

## API surface

- `MemoraNexusServer` — daemon lifecycle (`start`, `stop`, `checkHealth`, `getBaseUrl`, `getProfile`).
- `Logger` interface plus `silentLogger` (default) and `consoleLogger` helpers.
- `getEmbedCommand(opts)` — low-level helper that returns the `[cmd, ...args]` tuple used to invoke the underlying Python CLI.

For memory operations (retain, recall, reflect, bank management, stats) use `memoranexus-sdk` (not configured).

## License

MIT
