> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Availability:** The MemoraNexus website, managed cloud, public package and image registries, and historical benchmark services are not configured. Replace example values with services you operate.

# MemoraNexus for Flowise

Persistent long-term memory for [Flowise](https://flowiseai.com) chatflows and agents via [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus).

Three Tool nodes — **MemoraNexus Retain**, **MemoraNexus Recall**, **MemoraNexus Reflect** — drop into any Flowise chatflow or agent flow alongside your other Tools.

- **Author**: MemoraNexus contributors
- **Repository**: <https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/flowise>
- **Contact**: [GitHub Issues](https://github.com/CalmBuilder/MemoraNexus/issues)

## Status

This package is the source-of-truth copy of the MemoraNexus Flowise nodes. Flowise distributes nodes only inside its main monorepo, so the user-facing distribution is an upstream PR to [`FlowiseAI/Flowise`](https://github.com/FlowiseAI/Flowise) under `packages/components/`.

## Installation (local Flowise dev fork)

While the upstream PR is in flight, you can use the nodes by copying them into a Flowise checkout:

```bash
git clone https://github.com/FlowiseAI/Flowise.git
cd Flowise
# Copy the three tool nodes
cp -r /path/to/memoranexus/memoranexus-integrations/flowise/nodes/tools/MemoraNexus* \
   packages/components/nodes/tools/
# Copy the credential class
cp /path/to/memoranexus/memoranexus-integrations/flowise/credentials/MemoraNexusApi.credential.ts \
   packages/components/credentials/
# Add the client dep
cd packages/components && pnpm add memoranexus-sdk
cd ../.. && pnpm install && pnpm build
pnpm start  # opens http://localhost:3000
```

## Setup

1. Start your own MemoraNexus server, for example with `./app.sh start` from the repository root.
2. In Flowise create a credential of type **MemoraNexus API** and enter the server URL, such as `http://localhost:8888` when Flowise and MemoraNexus share the same host.
3. Supply an API key only if your deployment requires one. The default local setup has no managed cloud signup or key-creation service.


## Tools

### MemoraNexus Retain

Stores free-text content in a memory bank. MemoraNexus extracts facts asynchronously after the call returns.

| Field           | Description                                                |
| --------------- | ---------------------------------------------------------- |
| Default Bank ID | Memory bank to retain into when the agent doesn't pass one |

Tool input schema (the agent passes these): `bankId`, `content`, optional `tags`.

### MemoraNexus Recall

Searches a bank for memories relevant to a query. Returns ranked results.

| Field           | Description                                           |
| --------------- | ----------------------------------------------------- |
| Default Bank ID | Memory bank to search when the agent doesn't pass one |
| Default Budget  | `low` / `mid` / `high`                                |

Tool input schema: `bankId`, `query`, optional `budget`, `maxTokens`, `tags`.

### MemoraNexus Reflect

Returns an LLM-synthesized answer over a bank.

| Field           | Description                                               |
| --------------- | --------------------------------------------------------- |
| Default Bank ID | Memory bank to reflect on when the agent doesn't pass one |
| Default Budget  | `low` / `mid` / `high`                                    |

Tool input schema: `bankId`, `query`, optional `budget`.

## Example chatflow

A typical conversational agent recipe:

1. **ChatOpenAI** (or any chat LLM)
2. **Conversational Agent** with three tools attached: MemoraNexus Retain + MemoraNexus Recall + MemoraNexus Reflect
3. Set a default Bank ID like `user-${sessionId}` on each tool
4. The agent learns to call Recall before answering and Retain after meaningful exchanges

Bank IDs and tags select or filter memory; they do not enforce access permissions. Configure and verify authentication and authorization separately for each deployment.

## Source

- GitHub: [`CalmBuilder/MemoraNexus`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/flowise)
- Docs: [local documentation/sdks/integrations/flowise](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-docs/docs-integrations/flowise.md)
