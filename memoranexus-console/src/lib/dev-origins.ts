import { isIP } from "node:net";

type NetworkAddresses = Record<string, readonly { address: string }[] | undefined>;

/** Convert an IP or DNS hostname to the hostname format used by Next.js. */
function normalizeHost(value: string): string | null {
  const trimmed = value.trim().toLowerCase();
  // Browsers use the literal "null" for opaque origins; it is not a host.
  if (trimmed === "null") return null;
  const address = trimmed.startsWith("[") && trimmed.endsWith("]")
    ? trimmed.slice(1, -1)
    : trimmed;
  const version = isIP(address);
  if (version === 6) {
    try {
      // Match URL's canonical representation, which Next uses for Origin.
      return new URL(`http://[${address}]/`).hostname.toLowerCase();
    } catch {
      return null;
    }
  }
  if (version === 4) return address;

  // Next compares hostnames, not URLs or ports. Do not accept wildcard origins.
  const dnsName = /^(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)*[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/;
  return dnsName.test(trimmed) ? trimmed : null;
}

/**
 * Permit local interface addresses and explicitly configured proxy hostnames
 * to load Next development resources. This does not enable API authentication.
 */
export function resolveAllowedDevOrigins(
  interfaces: NetworkAddresses,
  hostname: string,
  configuredHosts = ""
): string[] {
  const origins = new Set(["127.0.0.1", "[::1]"]);
  const localHost = normalizeHost(hostname);
  if (localHost) origins.add(localHost);

  for (const addresses of Object.values(interfaces)) {
    for (const entry of addresses ?? []) {
      const host = normalizeHost(entry.address);
      if (host) origins.add(host);
    }
  }

  for (const value of configuredHosts.split(",")) {
    if (!value.trim()) continue;
    const host = normalizeHost(value);
    if (!host) {
      throw new Error(
        "MEMORANEXUS_ALLOWED_DEV_ORIGINS must contain comma-separated hostnames or IP addresses without protocols, ports, or wildcards."
      );
    }
    origins.add(host);
  }
  return [...origins];
}
