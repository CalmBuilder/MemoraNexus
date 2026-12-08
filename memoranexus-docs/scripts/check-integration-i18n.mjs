import {readFileSync} from 'node:fs';

const source = JSON.parse(readFileSync(new URL('../src/data/integrations.json', import.meta.url), 'utf8'));
const chinese = JSON.parse(readFileSync(new URL('../src/data/integrations.zh-CN.json', import.meta.url), 'utf8'));
const ids = new Set(source.integrations.map((entry) => entry.id));
const missing = [...ids].filter((id) => typeof chinese[id] !== 'string' || !/[\u3400-\u9fff]/u.test(chinese[id]));
const stale = Object.keys(chinese).filter((id) => !ids.has(id));
if (missing.length || stale.length) {
  console.error('[integration-i18n] Missing Chinese descriptions:', missing.join(', ') || 'none');
  console.error('[integration-i18n] Unknown integration IDs:', stale.join(', ') || 'none');
  process.exit(1);
}
console.log(`[integration-i18n] All ${ids.size} integration descriptions have Chinese text.`);
