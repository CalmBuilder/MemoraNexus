> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.

# @memoranexus/chat

Give your [Vercel Chat SDK](https://github.com/vercel/chat) bots persistent, per-user memory with a single handler wrapper. Works with Slack, Discord, Teams, Google Chat, GitHub, and Linear.

## Setup

> **Deployment:** No MemoraNexus hosted service or signup is configured. Use a server you operate.

## Quick Start

```bash
npm install @memoranexus/chat
```

```typescript
import { Chat } from "chat";
import { MemoraNexusClient } from "memoranexus-sdk";
import { withMemoraNexusChat } from "@memoranexus/chat";
import { streamText } from "ai";
import { openai } from "@ai-sdk/openai";

const chat = new Chat({
  connectors: [
    /* your connectors */
  ],
});
const memoranexus = new MemoraNexusClient({ apiKey: process.env.MEMORANEXUS_API_KEY });

chat.onNewMention(
  withMemoraNexusChat(
    {
      client: memoranexus,
      bankId: (msg) => msg.author.userId, // per-user memory
    },
    async (thread, message, ctx) => {
      await thread.subscribe();

      const result = await streamText({
        model: openai("gpt-4o"),
        system: ctx.memoriesAsSystemPrompt(),
        messages: [{ role: "user", content: message.text }],
      });

      // Stream the response
      const chunks: string[] = [];
      for await (const chunk of result.textStream) {
        chunks.push(chunk);
      }
      const fullResponse = chunks.join("");
      await thread.post(fullResponse);

      // Store the conversation in memory
      await ctx.retain(`User: ${message.text}\nAssistant: ${fullResponse}`);
    }
  )
);
```

## Configuration

### `withMemoraNexusChat(options, handler)`

Returns a standard Chat SDK handler `(thread, message) => Promise<void>`.

#### Options

| Option                   | Type                        | Default     | Description                           |
| ------------------------ | --------------------------- | ----------- | ------------------------------------- |
| `client`                 | `MemoraNexusClient`         | _required_  | MemoraNexus client instance           |
| `bankId`                 | `string \| (msg) => string` | _required_  | Memory bank ID or resolver function   |
| `recall.enabled`         | `boolean`                   | `true`      | Auto-recall memories before handler   |
| `recall.budget`          | `'low' \| 'mid' \| 'high'`  | `'mid'`     | Processing budget for recall          |
| `recall.maxTokens`       | `number`                    | API default | Max tokens for recall results         |
| `recall.types`           | `FactType[]`                | all         | Filter to specific fact types         |
| `recall.tags`            | `string[]`                  | –           | Tags used to filter recalled memories |
| `recall.includeEntities` | `boolean`                   | `true`      | Include entity observations           |
| `retain.enabled`         | `boolean`                   | `false`     | Auto-retain inbound messages          |
| `retain.async`           | `boolean`                   | `true`      | Fire-and-forget retain                |
| `retain.tags`            | `string[]`                  | –           | Tags for retained memories            |
| `retain.metadata`        | `Record<string, string>`    | –           | Metadata for retained memories        |

### Context (`ctx`)

The third argument passed to your handler:

| Property/Method                        | Description                           |
| -------------------------------------- | ------------------------------------- |
| `ctx.bankId`                           | Resolved bank ID                      |
| `ctx.memories`                         | Array of recalled memories            |
| `ctx.entities`                         | Entity observations (or null)         |
| `ctx.memoriesAsSystemPrompt(options?)` | Format memories for LLM system prompt |
| `ctx.retain(content, options?)`        | Store content in memory               |
| `ctx.recall(query, options?)`          | Search memories                       |
| `ctx.reflect(query, options?)`         | Reason over memories                  |

## Examples

### Subscribed Message Handler

```typescript
chat.onSubscribedMessage(
  withMemoraNexusChat(
    {
      client: memoranexus,
      bankId: (msg) => msg.author.userId,
      recall: { budget: "high", maxTokens: 1000 },
    },
    async (thread, message, ctx) => {
      const result = await generateText({
        model: openai("gpt-4o"),
        system: ctx.memoriesAsSystemPrompt(),
        messages: [{ role: "user", content: message.text }],
      });
      await thread.post(result.text);
    }
  )
);
```

### Auto-Retain Inbound Messages

```typescript
chat.onNewMention(
  withMemoraNexusChat(
    {
      client: memoranexus,
      bankId: (msg) => msg.author.userId,
      retain: { enabled: true, tags: ["slack", "inbound"] },
    },
    async (thread, message, ctx) => {
      // Inbound message is already being retained automatically
      const result = await generateText({
        model: openai("gpt-4o"),
        system: ctx.memoriesAsSystemPrompt(),
        messages: [{ role: "user", content: message.text }],
      });
      await thread.post(result.text);

      // Retain the assistant response separately
      await ctx.retain(`Assistant: ${result.text}`, {
        tags: ["slack", "outbound"],
      });
    }
  )
);
```

### Static Bank ID (Shared Memory)

```typescript
// All users share the same memory bank
chat.onNewMention(
  withMemoraNexusChat(
    { client: memoranexus, bankId: "shared-team-memory" },
    async (thread, message, ctx) => {
      // ...
    }
  )
);
```

## Error Handling

Memory failures never break your bot. Auto-recall and auto-retain errors are logged as warnings and the handler continues with empty memories. Manual `ctx.retain()`, `ctx.recall()`, and `ctx.reflect()` calls propagate errors normally so you can handle them as needed.

## License

MIT
