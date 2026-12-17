/**
 * Shared MemoraNexus API client instance for the control plane.
 * Configured to connect to the dataplane API server.
 */

import {
  MemoraNexusClient,
  MemoraNexusError,
  createClient,
  createConfig,
  sdk,
} from "memoranexus-sdk";
import { version } from "../../package.json";

export const DATAPLANE_URL =
  process.env.MEMORANEXUS_CP_DATAPLANE_API_URL || "http://localhost:8888";
const DATAPLANE_API_KEY = process.env.MEMORANEXUS_CP_DATAPLANE_API_KEY || "";

/** Sent on every dataplane request so the API can tell control-plane traffic apart. */
export const USER_AGENT = `memoranexus-console/${version}`;

/**
 * Auth headers for direct fetch calls to the dataplane API.
 */
export function getDataplaneHeaders(extra?: Record<string, string>): Record<string, string> {
  const headers: Record<string, string> = { "User-Agent": USER_AGENT, ...extra };
  if (DATAPLANE_API_KEY) {
    headers["Authorization"] = `Bearer ${DATAPLANE_API_KEY}`;
  }
  return headers;
}

/**
 * Build a dataplane URL for a bank-scoped endpoint with the bank id properly encoded.
 * Bank ids may contain `:`, `/`, `%`, etc. (e.g. openclaw `agent::channel::user`),
 * which must be percent-encoded before being interpolated into a URL path.
 */
export function dataplaneBankUrl(bankId: string, suffix = ""): string {
  return `${DATAPLANE_URL}/v1/default/banks/${encodeURIComponent(bankId)}${suffix}`;
}

/**
 * Build a dataplane download URL from an operation's storage key.
 * Object-store download URLs can point outside the dataplane.
 */
export function dataplaneFileDownloadUrl(storageKey: string): string | null {
  const segments = storageKey.split("/");
  if (
    // eslint-disable-next-line no-control-regex -- URL parsers may interpret these bytes as separators.
    /[\\\x00-\x1f\x7f-\x9f]/.test(storageKey) ||
    segments.some((segment) => !segment || segment === "." || segment === "..")
  ) {
    return null;
  }
  return `${DATAPLANE_URL}/v1/default/files/download/${segments.map(encodeURIComponent).join("/")}`;
}

/**
 * High-level client with convenience methods
 */
export const memoranexusClient = new MemoraNexusClient({
  baseUrl: DATAPLANE_URL,
  apiKey: DATAPLANE_API_KEY || undefined,
  userAgent: USER_AGENT,
});

/**
 * Low-level client for direct SDK access
 */
export const lowLevelClient = createClient(
  createConfig({
    baseUrl: DATAPLANE_URL,
    headers: getDataplaneHeaders(),
  })
);

/**
 * Export SDK functions for direct API access
 */
export { sdk };

/**
 * Export MemoraNexusError for error handling
 */
export { MemoraNexusError };
