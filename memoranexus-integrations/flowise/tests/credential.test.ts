import { describe, expect, it } from "vitest";

import * as credModule from "../credentials/MemoraNexusApi.credential";

const MemoraNexusApi = (credModule as any).credClass;

describe("MemoraNexusApi credential", () => {
  const cred = new MemoraNexusApi();

  it("declares the expected name and label", () => {
    expect(cred.name).toBe("memoranexusApi");
    expect(cred.label).toBe("MemoraNexus API");
    expect(cred.version).toBe(1.0);
  });

  it("exposes apiUrl and apiKey inputs", () => {
    const names = cred.inputs.map((i: { name: string }) => i.name);
    expect(names).toContain("apiUrl");
    expect(names).toContain("apiKey");
  });

  it("defaults apiUrl to the local server", () => {
    const apiUrl = cred.inputs.find((i: { name: string }) => i.name === "apiUrl");
    expect(apiUrl.default).toBe("http://localhost:8888");
    expect(apiUrl.description).toContain("Flowise host or container");
  });

  it("marks apiKey as a password input", () => {
    const apiKey = cred.inputs.find((i: { name: string }) => i.name === "apiKey");
    expect(apiKey.type).toBe("password");
  });

  it("marks apiKey as optional (self-hosted unauthenticated case)", () => {
    const apiKey = cred.inputs.find((i: { name: string }) => i.name === "apiKey");
    expect(apiKey.optional).toBe(true);
  });
});
