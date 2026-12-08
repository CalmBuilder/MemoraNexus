#!/usr/bin/env node
// Export the reviewed SVG archival covers used as social-card PNGs.
const sharp = require('sharp');
const fs = require('node:fs');
const path = require('node:path');

const base = path.resolve(__dirname, '../../memoranexus-docs/static/img/blog');
const names = ['inkling-agent-memory-memoranexus-brand', 'vercel-chat-brand'];
const check = process.argv.includes('--check');

(async () => {
  let stale = 0;
  for (const name of names) {
    const svg = path.join(base, name + '.svg');
    const png = path.join(base, name + '.png');
    const result = await sharp(svg).png().toBuffer();
    if (check) {
      if (!fs.existsSync(png) || !fs.readFileSync(png).equals(result)) {
        console.error(`Out of date: ${name}.png`);
        stale += 1;
      }
    } else {
      fs.writeFileSync(png, result);
    }
  }
  console.log(`${names.length} archival social cards ${check ? 'checked' : 'rendered'}.`);
  if (stale) process.exitCode = 1;
})().catch((error) => { console.error(error); process.exitCode = 1; });
