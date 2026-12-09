import { describe, it, expect, vi } from "vitest";
import { MemoraNexusServer } from "./server.js";

const spawnMock = vi.hoisted(() => vi.fn());
vi.mock("child_process", () => ({ spawn: spawnMock }));

describe("MemoraNexusServer construction", () => {
  it("defaults base URL to http://127.0.0.1:8888", () => {
    const server = new MemoraNexusServer();
    expect(server.getBaseUrl()).toBe("http://127.0.0.1:8888");
    expect(server.getProfile()).toBe("default");
  });

  it("honours custom profile, port, and host", () => {
    const server = new MemoraNexusServer({ profile: "app", port: 9077, host: "0.0.0.0" });
    expect(server.getProfile()).toBe("app");
    expect(server.getBaseUrl()).toBe("http://127.0.0.1:9077");
  });

  it("accepts open env pass-through without complaining about unknown keys", () => {
    const server = new MemoraNexusServer({
      env: {
        MEMORANEXUS_API_LLM_PROVIDER: "openai",
        MEMORANEXUS_API_LLM_MODEL: "gpt-4o-mini",
        // A field that does not exist today — should still be accepted
        MEMORANEXUS_FUTURE_FLAG: "enabled",
      },
    });
    expect(server).toBeInstanceOf(MemoraNexusServer);
  });

  it("exposes checkHealth that returns false when no daemon is running", async () => {
    // Random high port that nothing is listening on.
    const server = new MemoraNexusServer({ port: 1, readyTimeoutMs: 100 });
    const healthy = await server.checkHealth();
    expect(healthy).toBe(false);
  });

  it("hides daemon command windows on Windows", async () => {
    const child = {
      stdout: { on: vi.fn() },
      stderr: { on: vi.fn() },
      on: vi.fn((event: string, handler: (code?: number) => void) => {
        if (event === "exit") handler(0);
        return child;
      }),
    };
    spawnMock.mockReturnValueOnce(child);

    const server = new MemoraNexusServer({ embedPackagePath: "/local/memoranexus-embed" });
    await server.stop();

    expect(spawnMock).toHaveBeenCalledWith(
      "uv",
      [
        "run",
        "--directory",
        "/local/memoranexus-embed",
        "memoranexus-embed",
        "daemon",
        "--profile",
        "default",
        "stop",
      ],
      expect.objectContaining({ stdio: "pipe", windowsHide: true })
    );
  });

  it("uses the same caller-supplied environment for startup and shutdown", async () => {
    const child = {
      stdout: { on: vi.fn() },
      stderr: { on: vi.fn() },
      on: vi.fn((event: string, handler: (code?: number) => void) => {
        if (event === "exit") handler(0);
        return child;
      }),
    };
    spawnMock.mockReset();
    spawnMock.mockReturnValue(child);
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response("ready")));
    try {
      const server = new MemoraNexusServer({
        embedPackagePath: "/local/memoranexus-embed",
        env: {
          PATH: "/caller-toolchain/bin",
          MEMORANEXUS_TEST_SENTINEL: "same-environment",
          MEMORANEXUS_OMITTED: undefined,
        },
        platformCpuWorkaround: false,
      });
      await server.start();
      await server.stop();
      expect(spawnMock).toHaveBeenCalledTimes(3);
      for (const call of spawnMock.mock.calls) {
        expect(call[2].env).toEqual(
          expect.objectContaining({
            PATH: "/caller-toolchain/bin",
            MEMORANEXUS_TEST_SENTINEL: "same-environment",
          })
        );
        expect(call[2].env.MEMORANEXUS_OMITTED).toBeUndefined();
      }
    } finally {
      vi.unstubAllGlobals();
      spawnMock.mockReset();
    }
  });
});
