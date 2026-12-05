import { describe, it, expect } from "vitest";
import { hasMemoraNexusPolicy, mergeMemoraNexusPolicy, serializePolicy } from "./policy-writer.js";
import { parseSandboxPolicy } from "./policy-reader.js";
import type { SandboxPolicy } from "./types.js";
import { OPENCLAW_BINARY } from "./types.js";

const API_URL = "https://memory.example.invalid";
const MEMORANEXUS_HOST = "memory.example.invalid";

const BASE_POLICY: SandboxPolicy = {
  version: 1,
  filesystem_policy: {
    include_workdir: true,
    read_only: ["/usr", "/lib"],
    read_write: ["/sandbox", "/tmp"],
  },
  network_policies: {
    claude_code: {
      name: "claude_code",
      endpoints: [
        {
          host: "api.anthropic.com",
          port: 443,
          rules: [{ allow: { method: "*", path: "/**" } }],
        },
      ],
      binaries: [{ path: "/usr/local/bin/claude" }],
    },
  },
};

describe("hasMemoraNexusPolicy", () => {
  it("returns false when no memoranexus policy exists", () => {
    expect(hasMemoraNexusPolicy(BASE_POLICY, API_URL)).toBe(false);
  });

  it("returns false when network_policies is undefined", () => {
    expect(hasMemoraNexusPolicy({ version: 1 }, API_URL)).toBe(false);
  });

  it("returns true when memoranexus policy is present", () => {
    const withMemoraNexus = mergeMemoraNexusPolicy(BASE_POLICY, API_URL);
    expect(hasMemoraNexusPolicy(withMemoraNexus, API_URL)).toBe(true);
  });
});

describe("mergeMemoraNexusPolicy", () => {
  it("uses the configured URL port for local HTTP", () => {
    const result = mergeMemoraNexusPolicy(BASE_POLICY, "http://localhost:8888");
    expect(result.network_policies?.memoranexus?.endpoints[0]).toMatchObject({
      host: "localhost",
      port: 8888,
    });
  });

  it("adds the memoranexus network policy block", () => {
    const result = mergeMemoraNexusPolicy(BASE_POLICY, API_URL);
    expect(result.network_policies?.memoranexus).toBeDefined();
    expect(result.network_policies?.memoranexus?.endpoints[0].host).toBe(MEMORANEXUS_HOST);
  });

  it("preserves all existing network policies", () => {
    const result = mergeMemoraNexusPolicy(BASE_POLICY, API_URL);
    expect(result.network_policies?.claude_code).toBeDefined();
    expect(result.network_policies?.claude_code?.name).toBe("claude_code");
  });

  it("sets the correct binary path", () => {
    const result = mergeMemoraNexusPolicy(BASE_POLICY, API_URL);
    const binaries = result.network_policies?.memoranexus?.binaries ?? [];
    expect(binaries.some((b) => b.path === OPENCLAW_BINARY)).toBe(true);
  });

  it("includes GET, POST, and PUT rules", () => {
    const result = mergeMemoraNexusPolicy(BASE_POLICY, API_URL);
    const rules = result.network_policies?.memoranexus?.endpoints[0].rules ?? [];
    const methods = rules.map((r) => r.allow.method);
    expect(methods).toContain("GET");
    expect(methods).toContain("POST");
    expect(methods).toContain("PUT");
  });

  it("is idempotent — merging twice yields the same result", () => {
    const once = mergeMemoraNexusPolicy(BASE_POLICY, API_URL);
    const twice = mergeMemoraNexusPolicy(once, API_URL);
    expect(JSON.stringify(twice.network_policies?.memoranexus)).toBe(
      JSON.stringify(once.network_policies?.memoranexus)
    );
  });

  it("does not mutate the original policy", () => {
    const original = JSON.parse(JSON.stringify(BASE_POLICY)) as SandboxPolicy;
    mergeMemoraNexusPolicy(BASE_POLICY, API_URL);
    expect(BASE_POLICY.network_policies?.memoranexus).toBeUndefined();
    expect(JSON.stringify(BASE_POLICY)).toBe(JSON.stringify(original));
  });
});

describe("serializePolicy", () => {
  it("produces valid YAML that round-trips through parseSandboxPolicy", () => {
    const merged = mergeMemoraNexusPolicy(BASE_POLICY, API_URL);
    const yamlStr = serializePolicy(merged);
    // Wrap in Policy: header as parseSandboxPolicy expects
    const wrapped =
      "Policy:\n" +
      yamlStr
        .split("\n")
        .map((l) => `  ${l}`)
        .join("\n");
    const reparsed = parseSandboxPolicy(wrapped);
    expect(reparsed.version).toBe(merged.version);
    expect(reparsed.network_policies?.memoranexus?.endpoints[0].host).toBe(MEMORANEXUS_HOST);
    expect(reparsed.network_policies?.claude_code).toBeDefined();
  });

  it("includes all network policies in output", () => {
    const merged = mergeMemoraNexusPolicy(BASE_POLICY, API_URL);
    const yaml = serializePolicy(merged);
    expect(yaml).toContain("claude_code:");
    expect(yaml).toContain("memoranexus:");
    expect(yaml).toContain(MEMORANEXUS_HOST);
  });
});
