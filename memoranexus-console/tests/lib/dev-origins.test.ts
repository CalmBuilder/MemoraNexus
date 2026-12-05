import { describe, expect, it } from "vitest";

import { resolveAllowedDevOrigins } from "@/lib/dev-origins";

describe("development resource origins", () => {
  it("allows the machine's IPv4, IPv6, and hostname while keeping unrelated hosts out", () => {
    const origins = resolveAllowedDevOrigins(
      {
        lan: [{ address: "192.168.42.23" }, { address: "2001:db8::1" }],
        loopback: [{ address: "127.0.0.1" }, { address: "::1" }],
      },
      "MemoryHost"
    );

    expect(origins).toEqual(
      expect.arrayContaining(["127.0.0.1", "[::1]", "192.168.42.23", "[2001:db8::1]", "memoryhost"])
    );
    expect(origins).not.toContain("unrelated.example");
    expect(origins.filter((host) => host === "127.0.0.1")).toHaveLength(1);
  });

  it("allows explicitly configured proxy hostnames and IPv6 addresses", () => {
    const origins = resolveAllowedDevOrigins({}, "memoryhost", " console.example.com, [2001:db8::2] ");
    expect(origins).toContain("console.example.com");
    expect(origins).toContain("[2001:db8::2]");
  });

  it("canonicalizes IPv6 addresses and does not allow opaque origins", () => {
    const origins = resolveAllowedDevOrigins(
      { lan: [{ address: "2001:0db8:0000:0000:0000:0000:0000:0001" }, { address: "::ffff:192.0.2.1" }] },
      "null"
    );
    expect(origins).toContain("[2001:db8::1]");
    expect(origins).toContain("[::ffff:c000:201]");
    expect(origins).not.toContain("null");
  });

  it.each(["*", "**", "*.example.com", "https://console.example.com", "console.example.com:9999", "null"])(
    "rejects invalid or overbroad configured origin %s",
    (value) => {
      expect(() => resolveAllowedDevOrigins({}, "memoryhost", value)).toThrow(
        /MEMORANEXUS_ALLOWED_DEV_ORIGINS/
      );
    }
  );
});
