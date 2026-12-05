/**
 * The v0.2 entrypoints: automatic memory built on eve's generic hooks and
 * dynamic instructions, from before eve had a memory provider contract.
 *
 * @deprecated Use {@link memoranexusMemory} from `./memory-provider` with
 * `defineMemory()` instead — it recalls on the live user message, isolates
 * scopes, and needs one authored file. These stay for one release so existing
 * agents keep working, then go away.
 *
 * Two authored files give an agent memory that works without the model ever
 * choosing to call a tool:
 *
 * ```ts
 * // agent/instructions/memoranexus.ts  — recall: inject memory before each turn
 * import { memoranexusAutoRecall } from "@memoranexus/eve";
 * export default memoranexusAutoRecall();
 *
 * // agent/hooks/memoranexus.ts          — retain: save each exchange after the turn
 * import { memoranexusRetainHook } from "@memoranexus/eve";
 * export default memoranexusRetainHook();
 * ```
 *
 * This module is the only one that imports `eve`. The HTTP client and config
 * resolution are kept pure (in `./client` and `./config`) so they unit-test
 * without the framework.
 */
import { defineHook, type HookDefinition } from "eve/hooks";
import {
  defineDynamic,
  defineInstructions,
  type DynamicInstructionsResult,
  type DynamicSentinel,
} from "eve/instructions";

import { MemoraNexusRestClient, buildRecallMarkdown } from "./client.js";
import {
  buildRetainContent,
  recordAssistantMessage,
  recordUserMessage,
  resolveAutoMemory,
  takeTurn,
  type AutoMemoryOptions,
  type TurnBuffer,
} from "./config.js";

export type { AutoMemoryOptions } from "./config.js";

/**
 * Inject the user's stored memory as a system message before each turn.
 * Drop the returned value as the default export of `agent/instructions/memoranexus.ts`.
 *
 * @deprecated Use `memoranexusMemory()` with `defineMemory()` instead.
 *
 * Recall uses a fixed broad query (not the live message — eve's instruction
 * resolver can't see it), which surfaces the user's ambient profile/context.
 * Tune it with `recallQuery`.
 */
export function memoranexusAutoRecall(options: AutoMemoryOptions = {}): DynamicSentinel {
  const cfg = resolveAutoMemory(options);
  const client = new MemoraNexusRestClient(cfg.apiUrl, cfg.apiKey, cfg.timeoutMs);

  return defineDynamic({
    events: {
      "turn.started": async (): Promise<DynamicInstructionsResult> => {
        try {
          const { results } = await client.recall(cfg.bankId, cfg.recallQuery, {
            budget: cfg.budget,
            maxTokens: cfg.maxTokens,
          });
          if (results.length === 0) return null;
          return defineInstructions({ markdown: buildRecallMarkdown(results) });
        } catch (error) {
          cfg.onError(error, "recall");
          return null;
        }
      },
    },
  });
}

/**
 * Retain each completed exchange to MemoraNexus. Drop the returned value as the
 * default export of `agent/hooks/memoranexus.ts`.
 *
 * @deprecated Use `memoranexusMemory()` with `defineMemory()` instead.
 *
 * Pairs the user message (`message.received`) with the final assistant answer
 * (`message.completed` where `finishReason === "stop"`) by `turnId`, then
 * retains on `turn.completed`. All side effects are guarded — a failure warns
 * via `onError` and never breaks the turn.
 */
export function memoranexusRetainHook(options: AutoMemoryOptions = {}): HookDefinition {
  const cfg = resolveAutoMemory(options);
  const client = new MemoraNexusRestClient(cfg.apiUrl, cfg.apiKey, cfg.timeoutMs);
  const buffer: TurnBuffer = new Map();

  return defineHook({
    events: {
      "message.received": (event) => {
        recordUserMessage(buffer, event.data.turnId, event.data.message);
      },
      "message.completed": (event) => {
        // Only the terminal assistant text; intermediate steps end in "tool-calls".
        if (event.data.finishReason === "stop" && event.data.message) {
          recordAssistantMessage(buffer, event.data.turnId, event.data.message);
        }
      },
      "turn.completed": async (event, ctx) => {
        try {
          const content = buildRetainContent(
            takeTurn(buffer, event.data.turnId),
            cfg.includeAssistantReply
          );
          if (content === null) return;
          const metadata: Record<string, string> = {
            sessionId: ctx.session.id,
            turnId: event.data.turnId,
          };
          if (ctx.channel.kind) metadata.channel = ctx.channel.kind;
          await client.retain(
            cfg.bankId,
            [{ content, context: cfg.context, metadata, timestamp: new Date().toISOString() }],
            { async: true }
          );
        } catch (error) {
          cfg.onError(error, "retain");
        }
      },
    },
  });
}
