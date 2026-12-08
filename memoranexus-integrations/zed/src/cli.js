/**
 * CLI for the MemoraNexus Zed integration.
 *
 * `memoranexus-zed init` wires Zed's MCP `context_servers` to the MemoraNexus MCP
 * endpoint and writes a recall/retain rule into Zed's global instructions file.
 * After that, Zed's Agent Panel has `recall`/`retain`/`reflect` tools and is told
 * (via the rule) to use them automatically. There is no background process.
 */

import { writeFileSync, mkdirSync } from "node:fs";
import { dirname } from "node:path";
import { parseArgs } from "node:util";

import { VERSION } from "./version.js";
import { isFile } from "./fsutil.js";
import { USER_CONFIG_FILE, loadConfig } from "./config.js";
import {
  RULE_TEXT,
  MalformedManagedBlockError,
  validateRuleFile,
  clearRule,
  defaultRulesPath,
  writeRule,
  isInstalled as ruleInstalled,
} from "./rulesFile.js";
import {
  applyToSettings,
  buildContextServer,
  defaultSettingsPath,
  removeFromSettings,
  renderSnippet,
  isInstalled as serverInstalled,
} from "./zedSettings.js";

/** Apply the MCP server entry and the recall/retain rule (the testable core). */
export function buildInstall(config, settingsPath, rulesPath) {
  validateRuleFile(rulesPath);
  const server = buildContextServer(
    config.memoranexusApiUrl,
    config.memoranexusApiToken,
    config.bankId
  );
  const settings = applyToSettings(settingsPath, server);
  writeRule(rulesPath);
  return { settings, rulesPath };
}

function configPath(values) {
  return values["config-path"] || USER_CONFIG_FILE;
}

/** Config from file/env, overridden by any explicitly-passed CLI flags. */
function resolveConfig(values) {
  const cfg = loadConfig({ configFile: configPath(values) });
  if (values["api-url"]) cfg.memoranexusApiUrl = values["api-url"];
  if (values["api-token"]) cfg.memoranexusApiToken = values["api-token"];
  if (values["bank-id"]) cfg.bankId = values["bank-id"];
  return cfg;
}

/** Persist the resolved connection settings so re-runs remember them. */
function scaffoldConfig(cfg, path) {
  if (isFile(path)) return;
  const data = { memoranexusApiUrl: cfg.memoranexusApiUrl, bankId: cfg.bankId };
  if (cfg.memoranexusApiToken) data.memoranexusApiToken = cfg.memoranexusApiToken;
  mkdirSync(dirname(path), { recursive: true });
  writeFileSync(path, JSON.stringify(data, null, 2) + "\n", "utf-8");
}

function cmdInit(values) {
  const cfg = resolveConfig(values);
  const settingsPath = values["settings-path"] || defaultSettingsPath();
  const rulesPath = values["rules-path"] || defaultRulesPath();
  const server = buildContextServer(cfg.memoranexusApiUrl, cfg.memoranexusApiToken, cfg.bankId);

  if (values["print-only"]) {
    console.log("Add this to your Zed settings.json:\n");
    console.log(renderSnippet(server));
    console.log("\nAnd add this rule to ~/.config/zed/AGENTS.md:\n");
    console.log(RULE_TEXT);
    return 0;
  }

  validateRuleFile(rulesPath);
  console.log("Setting up MemoraNexus for Zed ...");
  scaffoldConfig(cfg, configPath(values));
  const outcome = buildInstall(cfg, settingsPath, rulesPath);

  if (outcome.settings.action === "manual") {
    console.log(`  Your ${outcome.settings.path} has comments, so I won't rewrite it.`);
    console.log("  Add this `context_servers` entry yourself:\n");
    console.log(renderSnippet(server));
  } else {
    const verb = { created: "Created", merged: "Updated", unchanged: "Already configured in" }[
      outcome.settings.action
    ];
    console.log(
      `  ${verb} ${outcome.settings.path} (MCP server: memoranexus → bank '${cfg.bankId}')`
    );
  }
  console.log(`  Wrote recall/retain rule to ${outcome.rulesPath}`);

  console.log("\nDone. Restart Zed, open the Agent Panel, and the `memoranexus` MCP server");
  console.log("should show a green dot. Memory recall/retain then happen automatically.");
  return 0;
}

function cmdStatus(values) {
  const settingsPath = values["settings-path"] || defaultSettingsPath();
  const rulesPath = values["rules-path"] || defaultRulesPath();
  console.log(
    `MCP server in ${settingsPath}: ${serverInstalled(settingsPath) ? "installed" : "not installed"}`
  );
  console.log(
    `Recall/retain rule in ${rulesPath}: ${ruleInstalled(rulesPath) ? "installed" : "not installed"}`
  );
  return 0;
}

function cmdUninstall(values) {
  const settingsPath = values["settings-path"] || defaultSettingsPath();
  const rulesPath = values["rules-path"] || defaultRulesPath();
  validateRuleFile(rulesPath);
  const result = removeFromSettings(settingsPath);
  if (result.action === "manual") {
    console.log(
      `  ${settingsPath} has comments — remove the \`memoranexus\` context_servers entry yourself.`
    );
  } else if (result.action === "removed") {
    console.log(`  Removed the memoranexus MCP server from ${settingsPath}`);
  } else {
    console.log(`  No memoranexus MCP server found in ${settingsPath}`);
  }
  clearRule(rulesPath);
  console.log(`  Removed the recall/retain rule from ${rulesPath}`);
  return 0;
}

function printHelp() {
  console.log(`memoranexus-zed — MemoraNexus memory for Zed (via MCP)

Usage: memoranexus-zed <command> [options]

Commands:
  init         Configure Zed's MCP server + recall/retain rule
  status       Show whether the MCP server + rule are configured
  uninstall    Remove the MCP server + rule

init options:
  --api-url <url>      MemoraNexus API URL (built-in default: http://localhost:8888)
  --api-token <token>  MemoraNexus MCP token (optional; no built-in default)
  --bank-id <id>       Memory bank for the MCP server (default: zed)
  --print-only         Print the config to add manually; write nothing

  --version            Print version`);
}

const OPTIONS = {
  version: { type: "boolean" },
  help: { type: "boolean" },
  "api-url": { type: "string" },
  "api-token": { type: "string" },
  "bank-id": { type: "string" },
  "print-only": { type: "boolean" },
  // Hidden overrides used by tests and advanced setups.
  "settings-path": { type: "string" },
  "rules-path": { type: "string" },
  "config-path": { type: "string" },
};

export function main(argv = process.argv.slice(2)) {
  let parsed;
  try {
    parsed = parseArgs({ args: argv, allowPositionals: true, options: OPTIONS });
  } catch (err) {
    process.stderr.write(`${err.message}\n`);
    return 2;
  }

  const { values, positionals } = parsed;
  if (values.version) {
    console.log(`memoranexus-zed ${VERSION}`);
    return 0;
  }

  const command = positionals[0];
  if (!command || values.help) {
    printHelp();
    return command ? 0 : 1;
  }

  try {
    switch (command) {
      case "init":
        return cmdInit(values);
      case "status":
        return cmdStatus(values);
      case "uninstall":
        return cmdUninstall(values);
      default:
        process.stderr.write(`Unknown command: ${command}\n`);
        printHelp();
        return 2;
    }
  } catch (err) {
    if (!(err instanceof MalformedManagedBlockError)) throw err;
    process.stderr.write(`Error: ${err.message}\n`);
    return 1;
  }
}
