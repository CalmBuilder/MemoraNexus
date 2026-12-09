import { beforeEach, describe, it, expect, vi } from "vitest";

const exists = vi.hoisted(() => vi.fn());
vi.mock("node:fs", async (importOriginal) => ({
  ...(await importOriginal<typeof import("node:fs")>()),
  existsSync: exists,
}));
import { getEmbedCommand } from "./command.js";

describe("getEmbedCommand", () => {
  beforeEach(() => exists.mockReturnValue(true));
  it("uses the sibling source checkout by default", () => {
    expect(getEmbedCommand()).toEqual([
      "uv",
      "run",
      "--directory",
      expect.stringMatching(/memoranexus-embed$/),
      "memoranexus-embed",
    ]);
  });

  it("honours an explicit version", () => {
    expect(getEmbedCommand({ embedVersion: "0.5.0" })).toEqual(["uvx", "memoranexus-embed@0.5.0"]);
  });

  it("treats an empty version as a request for the local checkout", () => {
    expect(getEmbedCommand({ embedVersion: "" })[0]).toBe("uv");
  });

  it("fails clearly rather than downloading an unconfigured package", () => {
    exists.mockReturnValue(false);
    expect(() => getEmbedCommand()).toThrow(/Set embedPackagePath/);
  });

  it("uses uv run --directory when a local path is given", () => {
    expect(getEmbedCommand({ embedPackagePath: "/abs/path" })).toEqual([
      "uv",
      "run",
      "--directory",
      "/abs/path",
      "memoranexus-embed",
    ]);
  });

  it("local path takes precedence over version", () => {
    expect(getEmbedCommand({ embedPackagePath: "/abs/path", embedVersion: "0.5.0" })).toEqual([
      "uv",
      "run",
      "--directory",
      "/abs/path",
      "memoranexus-embed",
    ]);
  });
});
