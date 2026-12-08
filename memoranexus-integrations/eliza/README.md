> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

# @memoranexus/eliza

Long-term memory for [elizaOS](https://github.com/elizaOS/eliza) agents, backed by [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus).

The plugin registers two components on your agent:

- **`MEMORANEXUS_MEMORY` provider** — recalls relevant memories and injects them into the prompt before each model call.
- **`MEMORANEXUS_RETAIN` evaluator** — retains conversation messages to MemoraNexus after each turn.

Both are enabled by default, layer on top of elizaOS's existing memory, and fail safe — a MemoraNexus outage never blocks the agent from responding.

## Installation

```bash
npm install @memoranexus/eliza memoranexus-sdk
```

Requires `@elizaos/core` `^1.7.2` (peer dependency).

## Usage

```ts
import { createMemoraNexusPlugin } from "@memoranexus/eliza";
import { MemoraNexus } from "memoranexus-sdk";

const memoranexusPlugin = createMemoraNexusPlugin({
  client: new MemoraNexus({ apiKey: process.env.MEMORANEXUS_API_KEY }),
  recall: { budget: "high", includeEntities: true },
  retain: { tags: ["source:eliza"] },
});

export const character = {
  name: "Ada",
  plugins: [memoranexusPlugin],
};
```

By default memories are stored per user (keyed by the message `entityId`). Pass a
`bank` string or `(message) => string` function to control this.

## Options

| Option                        | Description                                 | Default                         |
| ----------------------------- | ------------------------------------------- | ------------------------------- |
| `client`                      | A MemoraNexus client instance               | required                        |
| `bank`                        | Fixed bank string, or `(message) => string` | `message.entityId`              |
| `recall.enabled`              | Enable the recall provider                  | `true`                          |
| `recall.budget`               | `"low" \| "mid" \| "high"`                  | `"mid"`                         |
| `recall.types`                | Restrict to fact types                      | all                             |
| `recall.maxTokens`            | Cap recalled tokens                         | API default                     |
| `recall.includeEntities`      | Include entity observations                 | `false`                         |
| `recall.heading`              | Heading above recalled memories             | `# Relevant long-term memories` |
| `retain.enabled`              | Enable the retain evaluator                 | `true`                          |
| `retain.async`                | Fire-and-forget (no turn latency)           | `true`                          |
| `retain.tags`                 | Tags on every retained memory               | —                               |
| `retain.metadata`             | Metadata on every retained memory           | —                               |
| `retain.includeAgentMessages` | Also store the agent's replies              | `false`                         |

You can also use `createMemoraNexusProvider` and `createMemoraNexusEvaluator`
directly if you want to assemble your own plugin.

## Development

```bash
npm install
npm test
npm run build
```

## License

MIT
