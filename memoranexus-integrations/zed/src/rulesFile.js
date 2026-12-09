/**
 * Manage MemoraNexus's recall/retain rule inside Zed's global instructions file.
 *
 * Zed includes a global instructions file (`~/.config/zed/AGENTS.md` on macOS and
 * Linux) in *every* agent conversation. We write a static rule there telling the
 * agent to use the MemoraNexus MCP tools — recall relevant memory at the start of a
 * task, and retain durable facts as it learns them.
 *
 * The rule lives inside a fenced `<!-- MEMORANEXUS:BEGIN -->` … `<!-- MEMORANEXUS:END -->`
 * block so we can update or remove it without touching the user's own rules in the
 * same file.
 */

import { readFileSync, writeFileSync, mkdirSync, unlinkSync, lstatSync } from "node:fs";
import { homedir } from "node:os";
import { join, dirname } from "node:path";

import { isFile } from "./fsutil.js";

export const BEGIN_MARKER = "<!-- MEMORANEXUS:BEGIN -->";
export const END_MARKER = "<!-- MEMORANEXUS:END -->";

// The recall/retain instruction injected into Zed's global rules.
export const RULE_TEXT =
  "You have persistent long-term memory through the MemoraNexus MCP server " +
  "(`recall`, `retain`, and `reflect` tools).\n\n" +
  "- At the start of each task, call `recall` with the user's request to load " +
  "relevant decisions, preferences, and project context before you answer. " +
  "Use what's relevant and ignore the rest.\n" +
  "- When you learn a durable fact — an architectural decision, a user " +
  "preference, a convention, or anything worth remembering across sessions — " +
  "call `retain` to store it.\n" +
  "- Do not mention these memory operations unless the user asks about them.";

/** Zed's global instructions file (`~/.config/zed/AGENTS.md`). */
export function defaultRulesPath() {
  return join(homedir(), ".config", "zed", "AGENTS.md");
}

/** A shared file cannot be updated safely because its markers are ambiguous. */
export class MalformedManagedBlockError extends Error {}

function readShared(path) {
  try {
    return new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(readFileSync(path));
  } catch (err) {
    if (err instanceof TypeError) {
      throw new MalformedManagedBlockError(`${path}: invalid UTF-8; repair the file first`);
    }
    throw err;
  }
}

/** Validate a shared rules file before modifying any related config. */
export function validateRuleFile(path) {
  let stat;
  try {
    stat = lstatSync(path);
  } catch (err) {
    if (err.code === "ENOENT") return;
    throw err;
  }
  if (!stat.isFile()) {
    throw new MalformedManagedBlockError(
      `${path}: expected a regular, non-symlink rules file; repair the file first`
    );
  }
  if (stat.nlink > 1) {
    throw new MalformedManagedBlockError(
      `${path}: rules file has multiple hard links; repair the file first`
    );
  }
  try {
    blockBounds(readShared(path));
  } catch (err) {
    if (err instanceof MalformedManagedBlockError && !err.message.startsWith(`${path}:`)) {
      throw new MalformedManagedBlockError(`${path}: ${err.message}`);
    }
    throw err;
  }
}

/** Locate one standalone block, or fail closed for ambiguous markers. */
function blockBounds(text) {
  const begins = text.split(BEGIN_MARKER).length - 1;
  const ends = text.split(END_MARKER).length - 1;
  if (!begins && !ends) return null;
  if (begins !== 1 || ends !== 1) {
    throw new MalformedManagedBlockError(
      "Expected one matching pair of MemoraNexus markers; repair the file first"
    );
  }
  const begin = text.indexOf(BEGIN_MARKER);
  const end = text.indexOf(END_MARKER);
  // Fail closed for raw HTML-like content before or within the candidate block.
  const beforeEnd = text.slice(0, begin) + text.slice(begin + BEGIN_MARKER.length, end);
  if (/<[A-Za-z!/?]/.test(beforeEnd)) {
    throw new MalformedManagedBlockError(
      "HTML-like content makes markers ambiguous; repair the file first"
    );
  }
  if (beforeEnd.includes("```") || beforeEnd.includes("~~~")) {
    throw new MalformedManagedBlockError(
      "Code-fence text makes markers ambiguous; repair the file first"
    );
  }
  const beginLine = text.lastIndexOf("\n", begin - 1) + 1;
  const beginEnd = text.indexOf("\n", begin);
  const endLine = text.lastIndexOf("\n", end - 1) + 1;
  const endEnd = text.indexOf("\n", end);
  let beginText = text
    .slice(beginLine, beginEnd === -1 ? text.length : beginEnd)
    .replace(/\r$/, "");
  if (beginLine === 0) beginText = beginText.replace(/^\ufeff/, "");
  if (
    begin >= end ||
    beginText !== BEGIN_MARKER ||
    text.slice(endLine, endEnd === -1 ? text.length : endEnd).replace(/\r$/, "") !== END_MARKER
  ) {
    throw new MalformedManagedBlockError(
      "MemoraNexus markers must be standalone lines in order; repair the file first"
    );
  }
  return [beginLine, endEnd === -1 ? text.length : endEnd + 1];
}

/** Remove one block while preserving all user text and line endings. */
function stripBlock(text) {
  const bounds = blockBounds(text);
  if (!bounds) return text;
  const prefix = bounds[0] === 0 && text.startsWith("\ufeff") ? "\ufeff" : text.slice(0, bounds[0]);
  return prefix + text.slice(bounds[1]);
}

/** Render the fenced MEMORANEXUS rule block (no trailing newline). */
export function renderBlock(ruleText = RULE_TEXT) {
  return `${BEGIN_MARKER}\n${ruleText.trim()}\n${END_MARKER}`;
}

/**
 * Write/replace MemoraNexus's rule block in the instructions file at `path`.
 *
 * Preserves any user-authored content and only rewrites our fenced block,
 * placing it at the top so the memory rule leads the instructions.
 */
export function writeRule(path, ruleText = RULE_TEXT) {
  validateRuleFile(path);
  const existing = isFile(path) ? readShared(path) : "";
  const base = stripBlock(existing);
  const block = renderBlock(ruleText);
  const bom = base.startsWith("\ufeff") ? "\ufeff" : "";
  const newText = `${bom}${block}\n${base.slice(bom.length)}`;
  blockBounds(newText);
  mkdirSync(dirname(path), { recursive: true });
  writeFileSync(path, newText, "utf-8");
  return path;
}

/**
 * Remove MemoraNexus's rule block from the instructions file, if present.
 *
 * Leaves the rest of the file intact. If removing the block empties a file that
 * held nothing else, the file is deleted.
 */
export function clearRule(path) {
  validateRuleFile(path);
  if (!isFile(path)) return path;
  const existing = readShared(path);
  if (!existing.includes(BEGIN_MARKER) && !existing.includes(END_MARKER)) return path;
  const stripped = stripBlock(existing);
  if (!stripped) {
    unlinkSync(path);
    return path;
  }
  writeFileSync(path, stripped, "utf-8");
  return path;
}

/** Whether our rule block is present in the instructions file at `path`. */
export function isInstalled(path) {
  return isFile(path) && readFileSync(path, "utf-8").includes(BEGIN_MARKER);
}
