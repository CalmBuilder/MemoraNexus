/**
 * MemoraNexus long-term memory for Vercel Eve agents.
 *
 * One authored file gives an Eve agent memory that just works: relevant memory
 * is recalled on the live user message before each turn, the exchange is
 * retained after, and every scope gets its own MemoraNexus bank.
 *
 * ```ts
 * // agent/memory/memoranexus.ts
 * import { memoranexusMemory } from "@memoranexus/eve";
 * import { defineMemory } from "eve/memory";
 * import { byPrincipal } from "eve/memory/scope";
 *
 * export default defineMemory({
 *   description: "Long-term memory about the current user.",
 *   provider: memoranexusMemory(),
 *   scope: byPrincipal,
 * });
 * ```
 *
 * Configure via env: `MEMORANEXUS_API_URL` (defaults to `http://localhost:8888`)
 * and `MEMORANEXUS_API_KEY` if your server requires authentication.
 */
export { memoranexusMemory, type MemoryProviderOptions } from "./memory-provider.js";

export {
  bankFromScope,
  buildRecallContent,
  buildRecallQuery,
  completedTurn,
  resolveMemoryProvider,
  EMPTY_RECALL_CONTENT,
  RECALL_MESSAGE_ID,
  type BankResolver,
  type MemoryPhase,
  type MemoryScopeLike,
  type ResolvedMemoryProvider,
} from "./provider-core.js";

// v0.2 hooks/instructions entrypoints — deprecated, removed in the next release.
export {
  memoranexusAutoRecall,
  memoranexusRetainHook,
  type AutoMemoryOptions,
} from "./auto-memory.js";

export {
  resolveAutoMemory,
  resolveConnection,
  isMemoraNexusCloudUrl,
  DEFAULT_MEMORANEXUS_API_URL,
  MEMORANEXUS_CLOUD_API_URL,
  DEFAULT_RECALL_QUERY,
  DEFAULT_BANK_ID,
  type ConnectionOptions,
  type ResolvedConnection,
  type ResolvedAutoMemory,
} from "./config.js";

export {
  MemoraNexusRestClient,
  MemoraNexusHttpError,
  buildRecallMarkdown,
  stripSentinelBlocks,
  type RecallResult,
  type RecallResponse,
  type ReflectResponse,
  type RetainItem,
  type RecallBudget,
  type RecallOptions,
  type RetainOptions,
  type ReflectOptions,
} from "./client.js";
