#!/usr/bin/env node
// Exercise the real synchronization script against an isolated documentation tree.
import assert from 'node:assert/strict';
import {execFileSync, spawnSync} from 'node:child_process';
import {mkdtempSync, mkdirSync, readFileSync, rmSync, writeFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {dirname, join} from 'node:path';
import {fileURLToPath} from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const temporaryRoot = mkdtempSync(join(tmpdir(), 'memoranexus-hermes-sync-'));
const scriptsDir = join(temporaryRoot, 'memoranexus-docs', 'scripts');
const docsDir = join(temporaryRoot, 'memoranexus-docs', 'docs-integrations');
const readmeDir = join(temporaryRoot, 'memoranexus-integrations', 'hermes');
const script = join(scriptsDir, 'sync-hermes-doc.mjs');
const page = join(docsDir, 'hermes.md');
const readme = join(readmeDir, 'README.md');

try {
  for (const directory of [scriptsDir, docsDir, readmeDir]) mkdirSync(directory, {recursive: true});
  writeFileSync(script, readFileSync(join(here, 'sync-hermes-doc.mjs')));
  writeFileSync(readme, `# Hermes

## Overview

Jump to [settings](#settings). A [repository file](./local.md) remains readable.

\`\`\`bash
# Preserve this comment
## Preserve this heading-like comment
printf '[literal](./local.md)\\n'
\`\`\`

## Development

This contributor-only section is omitted.

### Nested contributor heading

This content is also omitted.

## Settings

Visible settings.
`);
  execFileSync(process.execPath, [script], {stdio: 'pipe'});
  const generated = readFileSync(page, 'utf8');
  assert(generated.includes('[settings](#settings)'), 'in-page anchors must remain links');
  assert(generated.includes('A repository file remains readable.'), 'repository-relative link labels must remain');
  assert(generated.includes('# Preserve this comment\n## Preserve this heading-like comment'), 'fenced comments must survive');
  assert(generated.includes("printf '[literal](./local.md)\\n'"), 'fenced example contents must not be rewritten');
  assert(!generated.includes('contributor-only section'), 'development section must be omitted');
  assert(!generated.includes('Nested contributor heading'), 'nested development sections must be omitted');
  assert(generated.includes('Visible settings.'), 'content after development must remain');
  execFileSync(process.execPath, [script, '--check'], {stdio: 'pipe'});
  writeFileSync(readme, readFileSync(readme, 'utf8') + '\nChanged.\n');
  const stale = spawnSync(process.execPath, [script, '--check'], {stdio: 'pipe'});
  assert.equal(stale.status, 1, 'the sync check must reject stale generated pages');
  console.log('Hermes documentation synchronization checks passed.');
} finally {
  rmSync(temporaryRoot, {recursive: true, force: true});
}
