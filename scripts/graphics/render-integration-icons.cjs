#!/usr/bin/env node
// Render the approved logo mark to the PNG sizes expected by bundled plugins.
const sharp = require('sharp');
const path = require('node:path');

const root = path.resolve(__dirname, '../..');
const source = path.join(root, 'memoranexus-docs/static/img/memoranexus-mark.svg');
const targets = [
  ['memoranexus-integrations/dify/_assets/icon.png', 1072],
  ['memoranexus-integrations/n8n/nodes/MemoraNexus/memoranexus.png', 1072],
  ...['Recall', 'Reflect', 'Retain'].map((kind) => [
    `memoranexus-integrations/flowise/nodes/tools/MemoraNexus${kind}/memoranexus.png`, 186,
  ]),
];

(async () => {
  for (const [target, size] of targets) {
    await sharp(source, {density: 180})
      .resize(size, size)
      .png()
      .toFile(path.join(root, target));
  }
  console.log(`Rendered ${targets.length} transparent integration icons.`);
})().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
