import { mkdtempSync, mkdirSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { afterEach, describe, expect, it } from "vitest";
import { detectLegacyClaudePlugin, readLegacyEndpoint } from "./legacy";

const homes: string[] = [];

function homeWith(config: unknown, file = "claude-code.json"): string {
  const home = mkdtempSync(join(tmpdir(), "memoranexus-legacy-"));
  homes.push(home);
  if (config !== undefined) {
    mkdirSync(join(home, ".memoranexus"), { recursive: true });
    writeFileSync(
      join(home, ".memoranexus", file),
      typeof config === "string" ? config : JSON.stringify(config)
    );
  }
  return home;
}

/** Both old plugins that shipped a user config; same keys, different filename. */
function homeWithBoth(claude: unknown, codex: unknown): string {
  const home = homeWith(claude);
  mkdirSync(join(home, ".memoranexus"), { recursive: true });
  writeFileSync(join(home, ".memoranexus", "codex.json"), JSON.stringify(codex));
  return home;
}

afterEach(() => {
  while (homes.length) rmSync(homes.pop()!, { recursive: true, force: true });
});

describe("readLegacyEndpoint", () => {
  it("is undefined when the old plugin was never configured", () => {
    expect(readLegacyEndpoint(homeWith(undefined))).toBeUndefined();
  });

  it("carries a self-hosted server and its token", () => {
    const e = readLegacyEndpoint(
      homeWith({ memoranexusApiUrl: "http://box:8888", memoranexusApiToken: "t" })
    );
    expect(e?.serverMode).toBe("self-hosted");
    expect(e?.apiUrl).toBe("http://box:8888");
    expect(e?.apiToken).toBe("t");
  });

  it("recognises the Cloud URL as cloud, not self-hosted", () => {
    const e = readLegacyEndpoint(homeWith({ memoranexusApiUrl: "http://localhost:8888" }));
    expect(e?.serverMode).toBe("self-hosted");
  });

  // The old plugin treated an empty URL as "use the local daemon" (daemon.py:get_api_url), so a
  // config that never sets one describes daemon mode rather than an unconfigured user.
  it("reads an absent URL as daemon mode", () => {
    const e = readLegacyEndpoint(homeWith({ retainMode: "full-session" }));
    expect(e?.serverMode).toBe("daemon");
    expect(e?.apiUrl).toBeUndefined();
  });

  it("carries a non-default daemon port, since in daemon mode the port is the endpoint", () => {
    expect(readLegacyEndpoint(homeWith({ apiPort: 9100 }))?.apiPort).toBe(9100);
    expect(readLegacyEndpoint(homeWith({ apiPort: 9077 }))?.apiPort).toBeUndefined();
  });

  // A config we cannot parse is not a decision we can honour — fall through to the normal flow
  // rather than guessing an endpoint.
  it("ignores an unparseable config", () => {
    expect(readLegacyEndpoint(homeWith("{not json"))).toBeUndefined();
  });

  // Behavioural settings are deliberately not translated.
  it("carries no behavioural settings", () => {
    const e = readLegacyEndpoint(
      homeWith({
        memoranexusApiUrl: "http://box:8888",
        recallBudget: "high",
        retainMode: "chunked",
      })
    );
    expect(Object.keys(e ?? {}).sort()).toEqual(["apiUrl", "harness", "serverMode", "source"]);
  });

  it("reads the Codex plugin's config too", () => {
    const e = readLegacyEndpoint(homeWith({ memoranexusApiUrl: "http://cx:8888" }, "codex.json"));
    expect(e?.harness).toBe("codex");
    expect(e?.apiUrl).toBe("http://cx:8888");
  });

  // Installing Codex must not pick up a stale claude-code.json that points somewhere else.
  it("prefers the config of the agent being installed", () => {
    const home = homeWithBoth(
      { memoranexusApiUrl: "http://claude:8888" },
      { memoranexusApiUrl: "http://codex:8888" }
    );
    expect(readLegacyEndpoint(home, ["codex"])?.apiUrl).toBe("http://codex:8888");
    expect(readLegacyEndpoint(home, ["claude-code"])?.apiUrl).toBe("http://claude:8888");
  });

  // A harness with no legacy plugin still benefits: the common case is one server for both.
  it("falls back to any known legacy config", () => {
    const home = homeWith({ memoranexusApiUrl: "http://cx:8888" }, "codex.json");
    expect(readLegacyEndpoint(home, ["cursor-cli"])?.apiUrl).toBe("http://cx:8888");
  });
});

describe("detectLegacyClaudePlugin", () => {
  /** A fake `~/.claude` with the given plugin registry and user settings. */
  function claudeDir(plugins: unknown, settings?: unknown): string {
    const dir = mkdtempSync(join(tmpdir(), "memoranexus-claude-"));
    homes.push(dir);
    mkdirSync(join(dir, "plugins"), { recursive: true });
    writeFileSync(join(dir, "plugins", "installed_plugins.json"), JSON.stringify(plugins));
    if (settings !== undefined) writeFileSync(join(dir, "settings.json"), JSON.stringify(settings));
    return dir;
  }
  const userInstall = { scope: "user", installPath: "/x", version: "0.7.5" };

  it("finds a user-scope install, whatever the marketplace is called", () => {
    const dir = claudeDir({
      version: 2,
      plugins: { "memoranexus-memory@memoranexus": [userInstall] },
    });
    expect(detectLegacyClaudePlugin("/any/repo", dir)).toBe("memoranexus-memory@memoranexus");
  });

  it("reads the v1 registry shape (one install object, not an array)", () => {
    const dir = claudeDir({ plugins: { "memoranexus-memory@legacy-marketplace": userInstall } });
    expect(detectLegacyClaudePlugin("/any/repo", dir)).toBe(
      "memoranexus-memory@legacy-marketplace"
    );
  });

  it("ignores other plugins, including similarly named ones", () => {
    const dir = claudeDir({
      version: 2,
      plugins: { "memoranexus-memory-extra@x": [userInstall], "telegram@official": [userInstall] },
    });
    expect(detectLegacyClaudePlugin("/any/repo", dir)).toBeUndefined();
  });

  it("skips a plugin the user explicitly disabled", () => {
    const dir = claudeDir(
      { version: 2, plugins: { "memoranexus-memory@memoranexus": [userInstall] } },
      { enabledPlugins: { "memoranexus-memory@memoranexus": false } }
    );
    expect(detectLegacyClaudePlugin("/any/repo", dir)).toBeUndefined();
  });

  it("honours a disable in the project's own settings, local over shared over user (#5729)", () => {
    const key = "memoranexus-memory@memoranexus";
    const dir = claudeDir(
      { version: 2, plugins: { [key]: [userInstall] } },
      { enabledPlugins: { [key]: false } }
    );
    const repo = mkdtempSync(join(tmpdir(), "memoranexus-repo-"));
    homes.push(repo);
    mkdirSync(join(repo, ".claude"));
    writeFileSync(
      join(repo, ".claude", "settings.json"),
      JSON.stringify({ enabledPlugins: { [key]: true } })
    );
    expect(detectLegacyClaudePlugin(repo, dir)).toBe(key);
    writeFileSync(
      join(repo, ".claude", "settings.local.json"),
      JSON.stringify({ enabledPlugins: { [key]: false } })
    );
    expect(detectLegacyClaudePlugin(repo, dir)).toBeUndefined();
  });

  it("counts a project-scope install only inside that project", () => {
    const dir = claudeDir({
      version: 2,
      plugins: {
        "memoranexus-memory@memoranexus": [{ scope: "project", projectPath: "/work/app" }],
      },
    });
    expect(detectLegacyClaudePlugin("/work/app", dir)).toBe("memoranexus-memory@memoranexus");
    expect(detectLegacyClaudePlugin("/work/app/src", dir)).toBe("memoranexus-memory@memoranexus");
    expect(detectLegacyClaudePlugin("/work/app-other", dir)).toBeUndefined();
  });

  it("is undefined when Claude has no plugin registry or it is unreadable", () => {
    const dir = mkdtempSync(join(tmpdir(), "memoranexus-claude-"));
    homes.push(dir);
    expect(detectLegacyClaudePlugin("/any/repo", dir)).toBeUndefined();
    mkdirSync(join(dir, "plugins"));
    writeFileSync(join(dir, "plugins", "installed_plugins.json"), "{not json");
    expect(detectLegacyClaudePlugin("/any/repo", dir)).toBeUndefined();
  });
});
