import yaml from "js-yaml";
import type { SandboxPolicy } from "./types.js";
import { MEMORANEXUS_POLICY_NAME, OPENCLAW_BINARY } from "./types.js";

/**
 * Returns true if the policy already has a correct MemoraNexus network policy entry.
 */
export function hasMemoraNexusPolicy(policy: SandboxPolicy, apiUrl: string): boolean {
  const np = policy.network_policies?.[MEMORANEXUS_POLICY_NAME];
  if (!np) return false;
  const url = new URL(apiUrl);
  const port = Number(url.port || (url.protocol === "https:" ? 443 : 80));
  return np.endpoints?.some((e) => e.host === url.hostname && e.port === port) ?? false;
}

/**
 * Merge the MemoraNexus network policy block into a SandboxPolicy.
 * Idempotent — if the block already exists and is correct, returns policy unchanged.
 */
export function mergeMemoraNexusPolicy(policy: SandboxPolicy, apiUrl: string): SandboxPolicy {
  const url = new URL(apiUrl);
  if (!["http:", "https:"].includes(url.protocol))
    throw new Error("API URL must use HTTP or HTTPS");
  const endpoint = {
    host: url.hostname,
    port: Number(url.port || (url.protocol === "https:" ? 443 : 80)),
    protocol: "rest",
    ...(url.protocol === "https:" ? { tls: "terminate" } : {}),
    enforcement: "enforce",
    rules: [
      { allow: { method: "GET", path: "/**" } },
      { allow: { method: "POST", path: "/**" } },
      { allow: { method: "PUT", path: "/**" } },
    ],
  };
  const updated: SandboxPolicy = {
    ...policy,
    network_policies: {
      ...(policy.network_policies ?? {}),
      [MEMORANEXUS_POLICY_NAME]: {
        name: MEMORANEXUS_POLICY_NAME,
        endpoints: [endpoint],
        binaries: [{ path: OPENCLAW_BINARY }],
      },
    },
  };
  return updated;
}

/**
 * Serialize a SandboxPolicy to a YAML string suitable for `openshell policy set`.
 */
export function serializePolicy(policy: SandboxPolicy): string {
  return yaml.dump(policy, {
    indent: 2,
    lineWidth: -1,
    noRefs: true,
    quotingType: '"',
    forceQuotes: false,
  });
}
