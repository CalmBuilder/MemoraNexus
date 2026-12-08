import { describe, expect, it, vi, beforeEach } from "vitest";

// Mock the MemoraNexus client so init() never makes real HTTP calls. The
// instance is shared so individual tests can stub the methods.
const mockRetain = vi.fn();
const mockRecall = vi.fn();
const mockReflect = vi.fn();
const clientOpts: unknown[] = [];

vi.mock("memoranexus-sdk", () => ({
  MemoraNexusClient: class {
    retain = mockRetain;
    recall = mockRecall;
    reflect = mockReflect;
    constructor(opts: unknown) {
      clientOpts.push(opts);
    }
  },
}));

import * as retainModule from "../nodes/tools/MemoraNexusRetain/MemoraNexusRetain";
import * as recallModule from "../nodes/tools/MemoraNexusRecall/MemoraNexusRecall";
import * as reflectModule from "../nodes/tools/MemoraNexusReflect/MemoraNexusReflect";

const MemoraNexusRetain = (retainModule as any).nodeClass;
const MemoraNexusRecall = (recallModule as any).nodeClass;
const MemoraNexusReflect = (reflectModule as any).nodeClass;

describe("MemoraNexusRetain node", () => {
  beforeEach(() => {
    mockRetain.mockReset();
    mockRecall.mockReset();
    mockReflect.mockReset();
  });

  const node = new MemoraNexusRetain();

  it("declares the expected metadata", () => {
    expect(node.label).toBe("MemoraNexus Retain");
    expect(node.name).toBe("memoranexusRetain");
    expect(node.category).toBe("Tools");
    expect(node.icon).toBe("memoranexus.png");
    expect(node.version).toBe(1.0);
  });

  it("requires the memoranexusApi credential", () => {
    expect(node.credential.credentialNames).toEqual(["memoranexusApi"]);
  });

  it("init() returns a structured tool exposing the retain schema", async () => {
    const credential = JSON.stringify({ apiUrl: "http://127.0.0.1:8888", apiKey: "" });
    const tool: any = await node.init({ credential, inputs: { bankId: "flowise-test" } }, "", {});
    expect(tool.name).toBe("memoranexus_retain");
    expect(typeof tool.func).toBe("function");
    expect(tool.schema).toBeDefined();
  });

  it("identifies itself to the API with the integration's User-Agent", async () => {
    const credential = JSON.stringify({ apiUrl: "http://127.0.0.1:8888" });
    await node.init({ credential, inputs: {} }, "", {});
    expect(clientOpts.at(-1)).toMatchObject({ userAgent: "memoranexus-flowise" });
  });

  it("forwards retain calls to the client with bankId, content, and tags", async () => {
    mockRetain.mockResolvedValue({ ok: true });
    const credential = JSON.stringify({ apiUrl: "http://127.0.0.1:8888" });
    const tool: any = await node.init({ credential, inputs: { bankId: "default-bank" } }, "", {});
    await tool.func({ bankId: "override-bank", content: "hello world", tags: ["t1"] });
    expect(mockRetain).toHaveBeenCalledWith("override-bank", "hello world", { tags: ["t1"] });
  });

  it("falls back to the default bankId when the agent does not pass one", async () => {
    mockRetain.mockResolvedValue({ ok: true });
    const credential = JSON.stringify({ apiUrl: "http://127.0.0.1:8888" });
    const tool: any = await node.init({ credential, inputs: { bankId: "fallback-bank" } }, "", {});
    await tool.func({ bankId: "", content: "hi" });
    expect(mockRetain).toHaveBeenCalledWith("fallback-bank", "hi", undefined);
  });
});

describe("MemoraNexusRecall node", () => {
  beforeEach(() => {
    mockRetain.mockReset();
    mockRecall.mockReset();
    mockReflect.mockReset();
  });

  const node = new MemoraNexusRecall();

  it("declares the expected metadata", () => {
    expect(node.label).toBe("MemoraNexus Recall");
    expect(node.name).toBe("memoranexusRecall");
    expect(node.category).toBe("Tools");
  });

  it("exposes a default budget input with low/mid/high options", () => {
    const budget = node.inputs.find((i: { name: string }) => i.name === "budget");
    expect(budget).toBeDefined();
    const values = (budget.options as Array<{ name: string }>).map((o) => o.name);
    expect(values).toEqual(["low", "mid", "high"]);
  });

  it("init() forwards budget, maxTokens, and tags to the client", async () => {
    mockRecall.mockResolvedValue({ results: [] });
    const credential = JSON.stringify({ apiUrl: "http://127.0.0.1:8888" });
    const tool: any = await node.init(
      { credential, inputs: { bankId: "b1", budget: "high" } },
      "",
      {}
    );
    await tool.func({ bankId: "b2", query: "q", budget: "low", maxTokens: 256, tags: ["x"] });
    expect(mockRecall).toHaveBeenCalledWith("b2", "q", {
      budget: "low",
      maxTokens: 256,
      tags: ["x"],
    });
  });

  it("uses node default budget when the agent does not pass one", async () => {
    mockRecall.mockResolvedValue({ results: [] });
    const credential = JSON.stringify({ apiUrl: "http://127.0.0.1:8888" });
    const tool: any = await node.init(
      { credential, inputs: { bankId: "b1", budget: "high" } },
      "",
      {}
    );
    await tool.func({ bankId: "b1", query: "q" });
    expect(mockRecall).toHaveBeenCalledWith("b1", "q", { budget: "high" });
  });
});

describe("MemoraNexusReflect node", () => {
  beforeEach(() => {
    mockRetain.mockReset();
    mockRecall.mockReset();
    mockReflect.mockReset();
  });

  const node = new MemoraNexusReflect();

  it("declares the expected metadata", () => {
    expect(node.label).toBe("MemoraNexus Reflect");
    expect(node.name).toBe("memoranexusReflect");
    expect(node.category).toBe("Tools");
  });

  it("init() forwards bankId, query, and budget to the client", async () => {
    mockReflect.mockResolvedValue({ text: "synthesis" });
    const credential = JSON.stringify({ apiUrl: "http://127.0.0.1:8888" });
    const tool: any = await node.init(
      { credential, inputs: { bankId: "b1", budget: "mid" } },
      "",
      {}
    );
    await tool.func({ bankId: "b2", query: "q", budget: "high" });
    expect(mockReflect).toHaveBeenCalledWith("b2", "q", { budget: "high" });
  });
});

describe("All three nodes share the memoranexusApi credential", () => {
  it("uses the same credential name", () => {
    const r = new MemoraNexusRetain();
    const c = new MemoraNexusRecall();
    const f = new MemoraNexusReflect();
    expect(r.credential.credentialNames).toEqual(["memoranexusApi"]);
    expect(c.credential.credentialNames).toEqual(["memoranexusApi"]);
    expect(f.credential.credentialNames).toEqual(["memoranexusApi"]);
  });
});
