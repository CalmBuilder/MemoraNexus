import { describe, expect, it, vi } from "vitest";
import {
  MEMORANEXUS_CLOUD_API_URL,
  DEFAULT_MEMORANEXUS_API_URL,
  isMemoraNexusCloudUrl,
  buildRetainContent,
  resolveConnection,
} from "./config";

const EMPTY_ENV = {} as NodeJS.ProcessEnv;

describe("resolveAutoMemory", () => {
  it("defaults to the local server + the broad recall query", () => {
    const r = resolveAutoMemory({}, EMPTY_ENV);
    expect(r.apiUrl).toBe("http://localhost:8888");
    expect(r.apiUrl).toBe(DEFAULT_MEMORANEXUS_API_URL);
    expect(r.apiKey).toBeNull();
    expect(r.bankId).toBe("default");
    expect(r.recallQuery).toBe(DEFAULT_RECALL_QUERY);
    expect(r.budget).toBe("mid");
  });

  it("keeps the old URL export as a compatible local-server alias", () => {
    expect(MEMORANEXUS_CLOUD_API_URL).toBe(DEFAULT_MEMORANEXUS_API_URL);
  });

  it("reads url/key/bank from the environment", () => {
    const r = resolveAutoMemory({}, {
      MEMORANEXUS_API_URL: "http://localhost:8000",
      MEMORANEXUS_API_KEY: "env_key",
    } as NodeJS.ProcessEnv);
    expect(r.apiUrl).toBe("http://localhost:8000");
    expect(r.apiKey).toBe("env_key");
  });

  it("prefers explicit options over the environment", () => {
    const r = resolveConnection({ apiUrl: "http://opt", apiKey: "opt_key" }, {
      MEMORANEXUS_API_URL: "http://env",
      MEMORANEXUS_API_KEY: "env_key",
    } as NodeJS.ProcessEnv);
    expect(r.apiUrl).toBe("http://opt");
    expect(r.apiKey).toBe("opt_key");
  });

  it("treats apiKey: null as a no-auth opt-out", () => {
    const r = resolveConnection({ apiUrl: "http://localhost:8000", apiKey: null }, EMPTY_ENV);
    expect(r.apiKey).toBeNull();
  });

  it("allows the local default without a key", () => {
    expect(resolveAutoMemory({}, EMPTY_ENV).apiKey).toBeNull();
  });

  it("does not read a cloud host from process.env when an explicit env is supplied", () => {
    vi.stubEnv("MEMORANEXUS_CLOUD_URL", "http://localhost:8888");
    try {
      expect(resolveAutoMemory({}, EMPTY_ENV).apiKey).toBeNull();
    } finally {
      vi.unstubAllEnvs();
    }
  });

  it("allows a self-hosted url with no auth", () => {
    const r = resolveConnection({ apiUrl: "http://localhost:8000", apiKey: null }, EMPTY_ENV);
    expect(r.apiUrl).toBe("http://localhost:8000");
  });
});

describe("isMemoraNexusCloudUrl", () => {
  const cloud = "https://cloud.example.invalid";

  it("only matches the explicitly configured cloud host", () => {
    expect(isMemoraNexusCloudUrl("http://localhost:8888", "")).toBe(false);
    expect(isMemoraNexusCloudUrl(cloud, cloud)).toBe(true);
    expect(isMemoraNexusCloudUrl("https://region.cloud.example.invalid", cloud)).toBe(true);
    expect(isMemoraNexusCloudUrl("https://notcloud.example.invalid", cloud)).toBe(false);
    expect(isMemoraNexusCloudUrl("not a url", cloud)).toBe(false);
  });

  it("requires a key for the configured cloud", () => {
    expect(() => resolveAutoMemory({ apiUrl: cloud }, { MEMORANEXUS_CLOUD_URL: cloud })).toThrow(
      /API key/
    );
    expect(
      resolveAutoMemory({ apiUrl: cloud, apiKey: "key" }, { MEMORANEXUS_CLOUD_URL: cloud }).apiKey
    ).toBe("key");
  });
});

describe("buildRetainContent", () => {
  it("stores both the user message and assistant reply by default", () => {
    expect(buildRetainContent({ user: "I prefer tabs", assistant: "Noted." })).toBe(
      "User: I prefer tabs\n\nAssistant: Noted."
    );
  });

  it("drops the assistant reply when includeAssistant is false", () => {
    expect(buildRetainContent({ user: "I prefer tabs", assistant: "Noted." }, false)).toBe(
      "User: I prefer tabs"
    );
  });

  it("skips a turn with no user text", () => {
    expect(buildRetainContent({ assistant: "hello" })).toBeNull();
    expect(buildRetainContent(undefined)).toBeNull();
  });

  it("keeps just the user text when there is no assistant answer", () => {
    expect(buildRetainContent({ user: "remember this" })).toBe("User: remember this");
  });
});
