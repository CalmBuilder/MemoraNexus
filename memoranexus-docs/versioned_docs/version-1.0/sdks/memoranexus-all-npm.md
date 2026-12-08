---
sidebar_position: 6
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) provides Python and CLI artifacts. No trusted public npm or PyPI registry is configured. Package-manager commands require a trusted index or locally built packages and their dependencies; they do not automatically use GitHub Release artifacts. On supported Linux systems, start the source checkout with `./app.sh start`. Validate integrations separately.

> **Historical documentation:** This versioned page retains an earlier feature description and may not apply to the current version. The options and example below are checked against the current repository; historical releases may behave differently. Verify the installed package version and deployment before running them.

# Programmatic API (Node.js)

The `@memoranexus/all` npm package is the Node.js equivalent of the Python [`memoranexus-all`](./memoranexus-all.md) package. It lets your Node code spawn and supervise a local MemoraNexus daemon without deploying any server infrastructure — pair it with [`memoranexus-sdk`](./nodejs.mdx) for memory operations.

The daemon runs as a **separate OS process**, not inside the Node process. The default client and health-check host is `127.0.0.1`; the daemon bind address is configured separately. Your code talks to it over HTTP via `MemoraNexusClient`.

This package **does not ship an HTTP client** — it only owns the server process. Once the daemon is running, talk to it with [`memoranexus-sdk`](./nodejs.mdx) against `server.getBaseUrl()`. The two packages compose: one owns the process, the other owns the API surface.

## How it works

1. `server.start()` resolves the `memoranexus-embed` command: an explicit `embedPackagePath` uses `uv run --directory <path>`; an explicit `embedVersion` opts into `uvx`; otherwise it uses the sibling checkout when available, or reports that a source or version must be configured.
2. Runs `profile create <name> --merge --port <port> [--env KEY=VALUE ...]` with every entry from `options.env` forwarded as `--env`.
3. Runs `daemon --profile <name> start`.
4. Polls `http://host:port/health` until it returns a successful 2xx status or the `readyTimeoutMs` budget is exhausted.
5. `server.stop()` runs `daemon --profile <name> stop`.

The server forwards daemon settings through `env`, `extraProfileCreateArgs`, or `extraDaemonStartArgs`. Values supplied via `env` are passed as `--env` command arguments and written to the profile configuration; credentials can therefore be visible to local process observers and persist in that profile. Protect the local account and profile files.

## Requirements

- **Node.js ≥ 22** — uses global `fetch` and `AbortSignal.timeout`.
- **`uv` / `uvx`** on `PATH` — `uv` runs a local checkout, while an explicitly configured released version uses `uvx`. Install via [docs.astral.sh/uv](https://docs.astral.sh/uv/).

## Install

```bash
npm install @memoranexus/all memoranexus-sdk
```

## Example

This example uses a random profile and bank ID and probes a local port to avoid modifying or stopping an existing profile. The probe does not reserve the port after it closes; retry with a new port if another process claims it. Configure an LLM provider and credentials when required; Retain may incur model usage charges.

```ts
import { createServer } from 'node:net';
import { randomUUID } from 'node:crypto';
import { MemoraNexusServer, consoleLogger } from '@memoranexus/all';
import { MemoraNexusClient } from 'memoranexus-sdk';

// Probe a free local port; another process may claim it before startup.
const probe = createServer();
await new Promise<void>((resolve, reject) => {
  probe.once('error', reject);
  probe.listen(0, '127.0.0.1', resolve);
});
const address = probe.address();
if (!address || typeof address === 'string') throw new Error('No local port available');
const port = address.port;
await new Promise<void>((resolve, reject) => probe.close(error => error ? reject(error) : resolve()));

const exampleId = `example-${randomUUID()}`;
const server = new MemoraNexusServer({
  profile: exampleId,
  port,
  embedPackagePath: process.env.MN_EMBED_CHECKOUT,
  env: {
    MEMORANEXUS_API_LLM_PROVIDER: process.env.MEMORANEXUS_API_LLM_PROVIDER,
    MEMORANEXUS_API_LLM_API_KEY: process.env.MEMORANEXUS_API_LLM_API_KEY,
    MEMORANEXUS_API_LLM_MODEL: process.env.MEMORANEXUS_API_LLM_MODEL,
    MEMORANEXUS_API_LLM_BASE_URL: process.env.MEMORANEXUS_API_LLM_BASE_URL,
  },
  logger: consoleLogger,
});

try {
  await server.start();
  const client = new MemoraNexusClient({ baseUrl: server.getBaseUrl() });
  await client.retain(exampleId, 'Alice prefers dark mode.');
  const recall = await client.recall(exampleId, 'What are Alice’s preferences?');
  console.log(recall.results);
  // Optional: delete only this example bank after inspecting the result.
  // await client.deleteBank(exampleId);
} finally {
  // Stops the uniquely named example profile, not an existing profile.
  await server.stop();
}
```

For a remote MemoraNexus API, skip the server entirely and point `MemoraNexusClient` directly at the remote URL.

## `MemoraNexusServerOptions`

| Option | Type | Default | Description |
|---|---|---|---|
| `profile` | `string` | `"default"` | Profile name passed to `--profile` on every sub-command. |
| `port` | `number` | `8888` | TCP port the daemon listens on. |
| `host` | `string` | `"127.0.0.1"` | Host used for health checks and the returned client URL; this option alone does not set the daemon bind address. |
| `embedVersion` | `string` | unset | Explicitly select a released `memoranexus-embed` version to run via `uvx`; without it, use a local checkout. |
| `embedPackagePath` | `string` | — | Local checkout path — takes precedence over `embedVersion`. Uses `uv run --directory` instead of `uvx`. |
| `env` | `Record<string, string \| undefined>` | `{}` | Environment variables passed to the daemon process **and** written into the profile config via `--env KEY=VALUE`. The preferred way to surface any `MEMORANEXUS_API_*` / `MEMORANEXUS_EMBED_*` setting. |
| `extraProfileCreateArgs` | `string[]` | `[]` | Extra args appended verbatim to `profile create`. |
| `extraDaemonStartArgs` | `string[]` | `[]` | Extra args appended verbatim to `daemon start`. |
| `platformCpuWorkaround` | `boolean` | `true` on macOS | Auto-set `MEMORANEXUS_API_EMBEDDINGS_LOCAL_FORCE_CPU=1` and `MEMORANEXUS_API_RERANKER_LOCAL_FORCE_CPU=1` to avoid Metal/MPS crashes. Caller-supplied `env` values win over the auto-applied ones. |
| `readyTimeoutMs` | `number` | `30000` | Max time to wait for `/health` to return a successful 2xx status. |
| `readyPollIntervalMs` | `number` | `1000` | Polling interval while waiting for `/health`. |
| `logger` | `Logger` | silent | Pluggable logger (`debug`/`info`/`warn`/`error`). `consoleLogger` and `silentLogger` helpers are exported. |

## Server methods

| Method | Returns | Description |
|---|---|---|
| `start()` | `Promise<void>` | Configure profile, spawn the daemon and wait for `/health`. Repeated starts merge settings into the same named profile. |
| `stop()` | `Promise<void>` | Stop the daemon. Never throws; logs and resolves even on failure. |
| `checkHealth()` | `Promise<boolean>` | One-shot `/health` probe with a 2 s timeout. |
| `getBaseUrl()` | `string` | `http://host:port` — pass this straight to `MemoraNexusClient`. |
| `getProfile()` | `string` | The profile name this server operates on. |

For memory operations (retain, recall, reflect, bank management) use [`memoranexus-sdk`](./nodejs.mdx).
