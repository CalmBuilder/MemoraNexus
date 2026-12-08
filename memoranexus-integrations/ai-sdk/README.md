> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

# MemoraNexus Memory Integration for Vercel AI SDK

Give your AI agents persistent, human-like memory using [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) with the [Vercel AI SDK](https://ai-sdk.dev).

## Quick Start

```bash
npm install @memoranexus/ai-sdk memoranexus-sdk ai zod
```

```typescript
import { MemoraNexusClient } from "memoranexus-sdk";
import { createMemoraNexusTools } from "@memoranexus/ai-sdk";
import { generateText } from "ai";
import { anthropic } from "@ai-sdk/anthropic";

// 1. Initialize MemoraNexus client
const memoranexusClient = new MemoraNexusClient({
  apiUrl: "http://localhost:8000",
});

// 2. Create memory tools
const tools = createMemoraNexusTools({ client: memoranexusClient });

// 3. Use with AI SDK
const result = await generateText({
  model: anthropic("claude-sonnet-4-20250514"),
  tools,
  system: `You have long-term memory. Use:
  - 'recall' to search past conversations
  - 'retain' to remember important information
  - 'reflect' to synthesize insights from memories`,
  prompt: "Remember that Alice loves hiking and prefers spicy food",
});

console.log(result.text);
```

## Features

✅ **Three Memory Tools**: `retain` (store), `recall` (retrieve), and `reflect` (reason over memories)
✅ **AI SDK 6 Native**: Works with `generateText`, `streamText`, and `ToolLoopAgent`
✅ **Multi-User Support**: Dynamic bank IDs per call for multi-user scenarios
✅ **Type-Safe**: Full TypeScript support with Zod schemas
✅ **Flexible Client**: Works with the official TypeScript client or custom HTTP clients

## Documentation

📖 **[Full Documentation](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-docs/docs-integrations/ai-sdk.mdx)**

The complete documentation includes:

- Detailed tool descriptions and parameters
- Advanced usage patterns (streaming, multi-user, ToolLoopAgent)
- HTTP client example (no dependencies)
- TypeScript types and API reference
- Best practices and system prompt examples

## Running MemoraNexus Locally

```bash
# Install and run with embedded mode (no setup required)
uvx memoranexus-embed@latest -p myapp daemon start

# The API will be available at http://localhost:8000
```

## Examples

Full examples are available in the [GitHub repository](https://github.com/CalmBuilder/MemoraNexus/tree/main/examples/ai-sdk).

## Support

- [Repository](https://github.com/CalmBuilder/MemoraNexus)
- [GitHub Issues](https://github.com/CalmBuilder/MemoraNexus/issues)

## License

MIT
