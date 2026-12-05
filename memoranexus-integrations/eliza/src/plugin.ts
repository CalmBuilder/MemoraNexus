import type { Plugin } from "@elizaos/core";
import { createMemoraNexusEvaluator } from "./evaluator.js";
import type { MemoraNexusPluginOptions } from "./options.js";
import { createMemoraNexusProvider } from "./provider.js";

/**
 * Creates an elizaOS plugin that gives an agent long-term memory backed by
 * MemoraNexus.
 *
 * - A **provider** recalls relevant memories and injects them into the prompt
 *   before each model call.
 * - An **evaluator** retains conversation messages after each turn.
 *
 * Both sides default to enabled. Disable either via `recall.enabled` /
 * `retain.enabled`.
 *
 * @example
 * ```ts
 * import { createMemoraNexusPlugin } from "@memoranexus/eliza";
 * import { MemoraNexus } from "memoranexus-sdk";
 *
 * const plugin = createMemoraNexusPlugin({
 *   client: new MemoraNexus({ apiKey: process.env.MEMORANEXUS_API_KEY }),
 *   recall: { budget: "high", includeEntities: true },
 *   retain: { tags: ["source:eliza"] },
 * });
 * ```
 */
export function createMemoraNexusPlugin(options: MemoraNexusPluginOptions): Plugin {
  const { client, bank, recall = {}, retain = {} } = options;

  const providers =
    recall.enabled === false ? [] : [createMemoraNexusProvider(client, bank, recall)];
  const evaluators =
    retain.enabled === false ? [] : [createMemoraNexusEvaluator(client, bank, retain)];

  return {
    name: "@memoranexus/eliza",
    description: "MemoraNexus long-term memory: recall relevant memories and retain conversations.",
    providers,
    evaluators,
  };
}
