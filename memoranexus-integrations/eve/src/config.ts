/**
 * Pure connection resolution and retain formatting. No `eve` import, so the
 * precedence rules unit-test without the framework.
 */

/** Local REST base used when no API URL is configured. */
export const DEFAULT_MEMORANEXUS_API_URL = "http://localhost:8888";

/** @deprecated Use DEFAULT_MEMORANEXUS_API_URL. This alias is a local URL, not a hosted service. */
export const MEMORANEXUS_CLOUD_API_URL = DEFAULT_MEMORANEXUS_API_URL;

/** Default broad recall query — surfaces the user's ambient profile/context. */
export const DEFAULT_RECALL_QUERY = "user preferences, identity, and working context";

/** First non-empty string among the candidates, or `null`. */
function firstNonEmpty(...values: Array<string | null | undefined>): string | null {
  for (const value of values) {
    if (typeof value === "string" && value.length > 0) return value;
  }
  return null;
}

/** Whether a URL points to the explicitly configured cloud domain. */
export function isMemoraNexusCloudUrl(
  url: string,
  cloudUrl: string | undefined = process.env.MEMORANEXUS_CLOUD_URL
): boolean {
  if (!cloudUrl) return false;
  try {
    const host = new URL(url).hostname;
    const cloudHost = new URL(cloudUrl).hostname;
    return host === cloudHost || host.endsWith(`.${cloudHost}`);
  } catch {
    return false;
  }
}

/** How to reach a MemoraNexus server; shared by every entrypoint in this package. */
export interface ConnectionOptions {
  /** MemoraNexus REST base URL. Defaults to `MEMORANEXUS_API_URL`, then the local server. */
  apiUrl?: string;
  /**
   * API key sent as `Authorization: Bearer <key>`. Defaults to `MEMORANEXUS_API_KEY`.
   * Pass `null` for a no-auth self-hosted server.
   */
  apiKey?: string | null;
}

export interface ResolvedConnection {
  apiUrl: string;
  apiKey: string | null;
}

/** Resolve URL + key against env defaults; require a key for an explicitly configured cloud host. */
export function resolveConnection(
  options: ConnectionOptions,
  env: NodeJS.ProcessEnv = process.env
): ResolvedConnection {
  const apiUrl =
    options.apiUrl ?? firstNonEmpty(env.MEMORANEXUS_API_URL) ?? DEFAULT_MEMORANEXUS_API_URL;

  // `apiKey: null` is an explicit no-auth opt-out; `undefined` falls back to the env var.
  const apiKey =
    options.apiKey === undefined ? firstNonEmpty(env.MEMORANEXUS_API_KEY) : options.apiKey;

  if (isMemoraNexusCloudUrl(apiUrl, env.MEMORANEXUS_CLOUD_URL ?? "") && !apiKey) {
    throw new Error(
      "The host configured by MEMORANEXUS_CLOUD_URL requires an API key. Set MEMORANEXUS_API_KEY " +
        "or pass `apiKey`; for a server without authentication, configure its address in `apiUrl`/MEMORANEXUS_API_URL."
    );
  }
  return { apiUrl, apiKey };
}

/** Resolve options against env defaults, including the configured cloud-host key check. */
export function resolveAutoMemory(
  options: AutoMemoryOptions = {},
  env: NodeJS.ProcessEnv = process.env
): ResolvedAutoMemory {
  const { apiUrl, apiKey } = resolveConnection(options, env);
  return {
    apiUrl,
    apiKey,
    bankId: options.bankId ?? firstNonEmpty(env.MEMORANEXUS_BANK_ID) ?? DEFAULT_BANK_ID,
    recallQuery: options.recallQuery ?? DEFAULT_RECALL_QUERY,
    budget: options.budget ?? "mid",
    maxTokens: options.maxTokens ?? 1024,
    context: options.context ?? "eve",
    includeAssistantReply: options.includeAssistantReply ?? true,
    timeoutMs: options.timeoutMs ?? 15_000,
    // eslint-disable-next-line no-console
    onError: options.onError ?? ((error) => console.warn("[memoranexus-eve] memory error:", error)),
  };
}

// ---------------------------------------------------------------------------
// Turn pairing buffer — collects the user message and assistant answer for a
// turn so they can be retained together once the turn completes.
// ---------------------------------------------------------------------------

export interface TurnPair {
  user?: string;
  assistant?: string;
}
/**
 * Build the retain `content` for a turn, or `null` to skip. Skips turns with no
 * user text. By default appends the assistant reply (that is usually where the
 * answer lives); pass `includeAssistant: false` to store only the user's message.
 */
export function buildRetainContent(
  pair: TurnPair | undefined,
  includeAssistant = true
): string | null {
  const user = (pair?.user ?? "").trim();
  if (!user) return null;
  if (!includeAssistant) return `User: ${user}`;
  const assistant = (pair?.assistant ?? "").trim();
  return assistant ? `User: ${user}\n\nAssistant: ${assistant}` : `User: ${user}`;
}
