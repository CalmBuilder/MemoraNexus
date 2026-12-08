#!/usr/bin/env node
// Render the editable vector concept covers for social platforms.
const sharp = require('sharp');
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '../..');
const entries = JSON.parse(fs.readFileSync(path.join(__dirname, 'recovered-concept-inventory.json'), 'utf8'));
(async () => {
  for (const entry of entries) {
    const stem = path.parse(entry.old).name + '-brand';
    const dir = path.join(root, 'memoranexus-docs/static/img/blog');
    await sharp(path.join(dir, stem + '.svg')).png().toFile(path.join(dir, stem + '.png'));
  }
  console.log(`Rendered ${entries.length} conceptual cover PNG files.`);
})().catch((error) => { console.error(error); process.exitCode = 1; });
