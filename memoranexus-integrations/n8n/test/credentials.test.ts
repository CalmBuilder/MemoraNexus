import { describe, expect, it } from "vitest";

import { MemoraNexusApi } from "../credentials/MemoraNexusApi.credentials";

describe("MemoraNexusApi credentials", () => {
  const cred = new MemoraNexusApi();

  it("declares the expected name and displayName", () => {
    expect(cred.name).toBe("memoranexusApi");
    expect(cred.displayName).toBe("MemoraNexus API");
  });

  it("exposes apiUrl and apiKey properties", () => {
    const propNames = cred.properties.map((p) => p.name);
    expect(propNames).toContain("apiUrl");
    expect(propNames).toContain("apiKey");
  });

  it("uses a local example and explains where localhost points", () => {
    const apiUrlProp = cred.properties.find((p) => p.name === "apiUrl");
    expect(apiUrlProp?.default).toBe("http://localhost:8888");
    expect(apiUrlProp?.description).toContain("n8n host or container");
  });

  it("marks apiKey as a password field", () => {
    const apiKeyProp = cred.properties.find((p) => p.name === "apiKey");
    expect(apiKeyProp?.typeOptions?.password).toBe(true);
    expect(apiKeyProp?.description).toContain("Optional bearer token");
  });

  it("uses a generic Bearer-token auth scheme", () => {
    expect(cred.authenticate.type).toBe("generic");
    const props = cred.authenticate.properties as { headers?: Record<string, string> };
    expect(props.headers?.Authorization).toContain("Bearer");
  });

  it("identifies every request as coming from the n8n integration", () => {
    const props = cred.authenticate.properties as { headers?: Record<string, string> };
    expect(props.headers?.["User-Agent"]).toBe("memoranexus-n8n");
  });

  it("tests against /health", () => {
    expect(cred.test.request.url).toBe("/health");
    expect(cred.test.request.method).toBe("GET");
  });
});
