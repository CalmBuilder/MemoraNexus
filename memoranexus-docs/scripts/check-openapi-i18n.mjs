#!/usr/bin/env node
// The reference UI may translate explanatory text only; API paths, examples,
// code and the downloadable OpenAPI contract must retain their original bytes.
import {readFileSync} from 'node:fs';
import {dirname, join} from 'node:path';
import {fileURLToPath} from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const spec = JSON.parse(readFileSync(join(root, 'static/openapi.json'), 'utf8'));
const translations = JSON.parse(readFileSync(join(root, 'src/data/openapi.zh-CN.json'), 'utf8'));
const visible = new Set(['title', 'summary', 'description']);
const excluded = new Set(['example', 'examples', 'default', 'enum', 'const', 'pattern']);
const protectedText = /(```[\s\S]*?```|``[^`\r\n]+``|`[^`\r\n]+`|https?:\/\/[^\s<>\]\["']+)/g;
const issues = [];
let count = 0;
// Enum values are part of the API contract and must not be translated away.
const enumValues = new Set();
function collectEnumValues(node) {
  if (Array.isArray(node)) return node.forEach(collectEnumValues);
  if (!node || typeof node !== 'object') return;
  if (Array.isArray(node.enum)) {
    for (const value of node.enum) {
      if (typeof value === 'string' && /^[a-z][a-z0-9_-]{2,30}$/.test(value)) enumValues.add(value);
    }
  }
  Object.values(node).forEach(collectEnumValues);
}
collectEnumValues(spec);

function inspect(node, path = '') {
  if (Array.isArray(node)) return node.forEach((item, index) => inspect(item, `${path}/${index}`));
  if (!node || typeof node !== 'object') return;
  for (const [key, value] of Object.entries(node)) {
    const itemPath = `${path}/${key}`;
    if (visible.has(key) && typeof value === 'string' && /[A-Za-z]{2}/.test(value)) {
      count++;
      const translated = translations[value];
      if (typeof translated !== 'string' || !translated.trim()) {
        issues.push(`${itemPath}: missing Chinese explanation`);
      } else {
        for (const token of new Set(value.match(protectedText) ?? [])) {
          if (value.split(token).length !== translated.split(token).length) {
            issues.push(`${itemPath}: code or URL changed`);
          }
        }
        for (const match of value.matchAll(/'([a-z][a-z0-9_-]{2,30})'/g)) {
          const token = match[1];
          if (enumValues.has(token) && !new RegExp(`(?<![\\w])${token}(?![\\w])`, 'i').test(translated)) {
            issues.push(`${itemPath}: enum ${token} missing from Chinese explanation`);
          }
        }
      }
    }
    if (!excluded.has(key)) inspect(value, itemPath);
  }
}

inspect(spec);
if (issues.length) {
  console.error(`API Chinese translation check failed (${issues.length} issues):\n${issues.slice(0, 30).join('\n')}`);
  process.exit(1);
}
console.log(`API Chinese translation: ${count} visible descriptions checked; protected code and URLs match.`);
