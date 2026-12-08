import { existsSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

/**
 * Resolve the command that invokes the `memoranexus-embed` Python CLI.
 *
 * - If `embedPackagePath` is set, runs the package from a local checkout via
 *   `uv run --directory <path> memoranexus-embed`. Used for in-repo development.
 * - An explicit `embedVersion` opts in to resolving that version with `uvx`.
 * - Otherwise use the sibling checkout, if available, and fail with a useful
 *   message rather than fetching a package from an unconfigured registry.
 *
 * Returns the argv as `[command, ...baseArgs]` suitable for `spawn()` /
 * `execFile()` (never shell-interpolated).
 */
export interface EmbedCommandOptions {
  /** Explicitly opt in to resolving a published version with uvx. */
  embedVersion?: string;
  /** Local checkout path. When set, overrides `embedVersion` and uses `uv run`. */
  embedPackagePath?: string;
}

export function getEmbedCommand(opts: EmbedCommandOptions = {}): string[] {
  if (opts.embedPackagePath) {
    return ["uv", "run", "--directory", opts.embedPackagePath, "memoranexus-embed"];
  }
  if (opts.embedVersion) {
    return ["uvx", `memoranexus-embed@${opts.embedVersion}`];
  }

  // Both src/ and dist/ are directly inside memoranexus-all-npm/.
  const checkout = resolve(dirname(fileURLToPath(import.meta.url)), "../../memoranexus-embed");
  if (existsSync(join(checkout, "pyproject.toml"))) {
    return ["uv", "run", "--directory", checkout, "memoranexus-embed"];
  }
  throw new Error(
    "No local memoranexus-embed checkout was found. Set embedPackagePath to a local checkout, " +
      "or explicitly set embedVersion after configuring a package registry."
  );
}
