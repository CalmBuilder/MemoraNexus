// Independent in-memory audit. Run from memoranexus-docs; no project files are written.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const ts = require(require.resolve('typescript', {paths:[process.cwd()]}));
const {JSDOM} = require('jsdom');
const flush = () => new Promise((resolve) => setImmediate(resolve));

(async () => {
  const dom = new JSDOM('<div id="root"><div id="a"><span id="label">Copy</span></div><div id="b"></div><code id="code">Copy</code><pre id="pre">Copy</pre><span class="property-name">optional</span><span class="token">Copy</span><span role="code">Copy</span><input class="search-input" placeholder="Search..." aria-label="Search"></div>');
  const doc = dom.window.document;
  const maps = [];
  class TrackingMap extends Map { constructor(...args) { super(...args); maps.push(this); } }
  let callbacks = 0;
  class GuardedObserver extends dom.window.MutationObserver {
    constructor(fn) { super((mutations, observer) => { callbacks++; if (callbacks > 100) observer.disconnect(); else fn(mutations); }); }
  }
  const context = {exports:{}, document:doc, Node:dom.window.Node, NodeFilter:dom.window.NodeFilter, MutationObserver:GuardedObserver, Map:TrackingMap};
  const source = fs.readFileSync('src/theme/ApiDoc/localizeRedoc.ts', 'utf8');
  const compiled = ts.transpileModule(source, {compilerOptions:{module:ts.ModuleKind.CommonJS, target:ts.ScriptTarget.ES2020}}).outputText;
  vm.runInNewContext(compiled, context);
  const root = doc.querySelector('#root');
  const label = doc.querySelector('#label');
  const text = label.firstChild;
  const input = root.querySelector('input');
  const cleanup = context.exports.localizeRedoc(root);
  assert.equal(text.data, '复制');
  assert.equal(input.getAttribute('placeholder'), '搜索…');
  assert.equal(input.getAttribute('aria-label'), '搜索');
  for (const selector of ['#code', '#pre', '.token', '[role="code"]']) assert.equal(doc.querySelector(selector).textContent, 'Copy');
  assert.equal(doc.querySelector('.property-name').textContent, 'optional');

  text.data = 'Copied';
  await flush();
  assert.equal(text.data, '已复制');
  for (let i = 0; i < 500; i++) {
    const item = doc.createElement('button'); item.textContent = 'Copy'; root.appendChild(item); item.remove();
  }
  await flush();
  assert.equal(maps[0].size, 1, 'detached text nodes remain strongly referenced');
  label.remove(); await flush();
  assert.equal(maps[0].size, 0);
  doc.querySelector('#b').appendChild(label); await flush();
  assert.equal(maps[0].size, 1);
  cleanup();
  assert.equal(text.data, 'Copied');
  assert.equal(input.getAttribute('placeholder'), 'Search...');
  assert.equal(input.getAttribute('aria-label'), 'Search');

  const cleanup2 = context.exports.localizeRedoc(root);
  assert.equal(text.data, '已复制');
  doc.querySelector('#a').appendChild(label); await flush();
  assert.equal(text.data, '已复制');
  doc.querySelector('#code').appendChild(label); await flush();
  assert.equal(text.data, 'Copied', 'a moved example must restore the machine text');
  cleanup2();

  const root2 = doc.createElement('div'); doc.body.appendChild(root2);
  const cleanup3 = context.exports.localizeRedoc(root2);
  for (const value of ['constructor', 'toString', '__proto__', 'valueOf']) {
    const span = doc.createElement('span'); span.textContent = value; root2.appendChild(span);
  }
  await flush();
  assert.deepEqual([...root2.children].map((e) => e.textContent), ['constructor', 'toString', '__proto__', 'valueOf']);
  assert.ok(callbacks < 100, `unexpected observer loop: ${callbacks}`);
  cleanup3();
  console.log('Redoc DOM audit passed: protected text, prototype keys, text reuse, move, detach, attributes, cleanup.');
})().catch((error) => { console.error(error); process.exitCode = 1; });
