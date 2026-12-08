---
title: "elizaOS Long-Term Memory with MemoraNexus | Integration"
description: "Give elizaOS agents persistent long-term memory. The MemoraNexus plugin recalls relevant memories into the prompt before each model call and retains conversations after each turn."
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

# elizaOS

The `@memoranexus/eliza` package gives [elizaOS](https://github.com/elizaOS/eliza) agents long-term memory backed by [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus).

It registers two components on your agent:

- A **provider** (`MEMORANEXUS_MEMORY`) that recalls relevant memories and injects them into the prompt before each model call.
- An **evaluator** (`MEMORANEXUS_RETAIN`) that retains conversation messages to MemoraNexus after each turn.

Both are enabled by default, layer on top of elizaOS's existing memory, and fail safe — a memory-service hiccup never blocks your agent from responding.

[View Changelog →](/changelog/integrations/eliza)

## Installation

```bash
npm install @memoranexus/eliza memoranexus-sdk
```

This package targets `@elizaos/core` `^1.7.2` (declared as a peer dependency).

## Usage

Create the plugin and add it to your character's plugin list:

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
  plugins: [
    // ...your other plugins
    memoranexusPlugin,
  ],
};
```

By default each agent message is stored under a memory **bank** keyed by the
message's `entityId`, giving every user an isolated memory store.

## Configuration

```ts
createMemoraNexusPlugin({
  client,

  // Which memory bank to read/write. A string uses one fixed bank for all
  // messages; a function derives the bank per message. Defaults to
  // `message.entityId` (one bank per user).
  bank: (message) => message.entityId,

  recall: {
    enabled: true,            // set false to disable recall
    budget: "mid",            // "low" | "mid" | "high" — latency vs. depth
    types: ["world", "experience"], // restrict to fact types
    maxTokens: 1000,          // cap recalled tokens
    includeEntities: false,   // include entity observations
    heading: "# Relevant long-term memories", // prompt heading
  },

  retain: {
    enabled: true,            // set false to disable retain
    async: true,              // fire-and-forget; never adds turn latency
    tags: ["source:eliza"],   // tags on every retained memory
    metadata: { env: "prod" },
    includeAgentMessages: false, // also store the agent's own replies
  },
});
```

### Using only recall or only retain

Disable either side with `recall.enabled: false` or `retain.enabled: false`. You
can also build the components directly with `createMemoraNexusProvider` and
`createMemoraNexusEvaluator` if you want to wire them into a plugin yourself.

## How it works

| Component | elizaOS seam | When it runs | What it does |
| --- | --- | --- | --- |
| `MEMORANEXUS_MEMORY` | Provider | During prompt composition, before the model call | Calls MemoraNexus `recall` with the incoming message and injects the results into context |
| `MEMORANEXUS_RETAIN` | Evaluator | After the agent processes the turn | Calls MemoraNexus `retain` to persist the message (and optionally the agent's replies) |
