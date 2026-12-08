#!/usr/bin/env node
/**
 * Generate docs-integrations/hermes.md from the integration's README.
 *
 * The two pages were maintained by hand and drifted badly: by the time MemoraNexus left the Hermes
 * tree the doc page documented 15 config keys the plugin never read (`apiPort`, `retainRoles`,
 * camelCase spellings of real ones) and omitted 24 that it did, while still describing the bundled
 * provider as the copy that wins. The README is the single source now; this rewrites the doc page
 * from it so "keep them in sync" is mechanical instead of a habit.
 *
 * Same shape as sync-coding-agents-doc.mjs, and the adjustments are for the same reasons:
 *   - Docusaurus frontmatter replaces the README's H1 (the title comes from frontmatter), and
 *     carries the title/description that check-integration-seo.mjs requires.
 *   - Repo-relative links are dropped to plain text: they resolve on GitHub but 404 on the site.
 *   - Contributor-only sections are dropped — a reader of the docs site is not editing this tree.
 *
 * Run: node memoranexus-docs/scripts/sync-hermes-doc.mjs [--check]
 * `--check` fails when the doc page is out of date instead of writing it (for CI).
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const readme = join(here, '..', '..', 'memoranexus-integrations', 'hermes', 'README.md');
const page = join(here, '..', 'docs-integrations', 'hermes.md');

// Kept here rather than derived, so title/description stay tuned for search without touching the
// README's own heading. sidebar_position preserves the page's existing slot in the sidebar.
const FRONTMATTER = `---
sidebar_position: 10
title: "Hermes Agent Persistent Memory with MemoraNexus | Integration"
description: "Configure the Hermes memory-provider plugin with a self-hosted MemoraNexus service; verify installation and automated memory in your own environment."
---

{/* GENERATED from memoranexus-integrations/hermes/README.md — edit that file, then run
    node memoranexus-docs/scripts/sync-hermes-doc.mjs */}
`;

/** Sections that only make sense inside the repo (contributor-facing), dropped from the doc page. */
const DROP_SECTIONS = ['Development'];

/**
 * Prepended after the frontmatter: site-only context that has no place in a README read from the
 * plugin directory (the Desktop app is a different surface, and the old pip plugin is a docs-era
 * migration note pointing at a guide that only exists on the site).
 */
const SITE_ONLY_INTRO = `:::tip
The historical **Hermes desktop app** integration is described at [Hermes Desktop](/sdks/integrations/hermes-desktop). This project has not verified current desktop installation or end-to-end behavior.
:::

:::warning Deprecated: the standalone \`memoranexus-hermes\` plugin
A historical standalone **\`memoranexus-hermes\`** pip plugin was deprecated after reports of \`{"error": "Timeout context manager should be used inside a task"}\`. The historical [Migrate memoranexus-hermes to Native Hermes Memory](/guides/2026/04/14/guide-migrate-memoranexus-hermes-to-native-hermes-memory) guide describes a migration; verify the installed versions and back up data before changing a working setup.
:::
`;

function build() {
  const src = readFileSync(readme, 'utf8');
  const out = [];
  let dropping = false;
  let fence = null;
  for (const line of src.split('\n')) {
    const marker = /^ {0,3}(`{3,}|~{3,})(.*)$/.exec(line);
    if (fence) {
      if (!dropping) out.push(line);
      if (marker && marker[1][0] === fence.char && marker[1].length >= fence.length && /^\s*$/.test(marker[2])) fence = null;
      continue;
    }
    if (marker) {
      fence = {char: marker[1][0], length: marker[1].length};
      if (!dropping) out.push(line);
      continue;
    }
    const heading = /^(#{1,6})\s+(.*)$/.exec(line);
    if (heading) {
      const [, hashes, text] = heading;
      if (hashes.length === 1) continue; // the H1 becomes frontmatter `title`
      // Only an H2 opens or closes a dropped section. Recomputing on every heading would let an
      // H3 *inside* a dropped section switch dropping back off and leak the rest of it.
      if (hashes.length === 2) {
        dropping = DROP_SECTIONS.includes(text.trim());
        if (dropping) continue;
      } else if (dropping) {
        continue;
      }
    }
    if (!dropping) out.push(line);
  }
  // Protect fenced examples from link rewriting and whitespace normalization too.
  const codeBlocks = [];
  const prose = [];
  let code = null;
  for (const line of out) {
    const marker = /^ {0,3}(`{3,}|~{3,})(.*)$/.exec(line);
    if (code) {
      code.lines.push(line);
      if (marker && marker[1][0] === code.char && marker[1].length >= code.length && /^\s*$/.test(marker[2])) {
        prose.push(`\u0000MN_CODE_${codeBlocks.length}\u0000`);
        codeBlocks.push(code.lines.join('\n'));
        code = null;
      }
    } else if (marker) {
      code = {char: marker[1][0], length: marker[1].length, lines: [line]};
    } else {
      prose.push(line);
    }
  }
  if (code) {
    prose.push(`\u0000MN_CODE_${codeBlocks.length}\u0000`);
    codeBlocks.push(code.lines.join('\n'));
  }
  const body = prose
    .join('\n')
    // Repository links point to real files in the README; on the docs site they stay within this build.
    .replace(/https:\/\/github\.com\/CalmBuilder\/MemoraNexus\/blob\/main\/memoranexus-docs\/src\/pages\/changelog\/integrations\/([a-z0-9-]+)\.md/g, '/changelog/integrations/$1')
    .replace(/https:\/\/github\.com\/CalmBuilder\/MemoraNexus\/blob\/main\/memoranexus-docs\/docs\/developer\/observations\.mdx/g, '/developer/observations')
    .replace(/https:\/\/github\.com\/CalmBuilder\/MemoraNexus\/tree\/main\/memoranexus-docs\/src\/data\/templates/g, '/templates')
    .replace(/https:\/\/github\.com\/CalmBuilder\/MemoraNexus\/blob\/main\/memoranexus-docs\/docs\/developer\/hermes-agent-integration\.md/g, '/developer/hermes-agent-integration')
    // README images use repository-relative paths; resolve them through this site's base URL.
    .replace(/\bsrc="\.\.\/\.\.\/memoranexus-docs\/static(\/[^"]*)"/g, 'src={useBaseUrl("$1")}')
    // Repo-relative links 404 on the docs site; preserve in-page anchors.
    .replace(/\[([^\]]+)\]\((?!https?:|\/|#)[^)]+\)/g, '$1')
    .replace(/\n{3,}/g, '\n\n')
    .trim()
    .replace(/\u0000MN_CODE_(\d+)\u0000/g, (_match, index) => codeBlocks[Number(index)]);
  return `${FRONTMATTER}\n${body.includes('useBaseUrl(') ? "import useBaseUrl from '@docusaurus/useBaseUrl';\n\n" : ''}${SITE_ONLY_INTRO}\n${body}\n`;
}

const generated = build();
if (process.argv.includes('--check')) {
  if (readFileSync(page, 'utf8') !== generated) {
    console.error(
      '[hermes] ❌ docs page is out of date with the README.\n' +
        '  Run: node memoranexus-docs/scripts/sync-hermes-doc.mjs',
    );
    process.exit(1);
  }
  console.log('[hermes] ✅ docs page matches the README.');
} else {
  writeFileSync(page, generated);
  console.log(`[hermes] wrote ${page} from the README.`);
}
