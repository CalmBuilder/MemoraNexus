// Redoc's labels option mutates module-wide defaults, leaking between locales,
// and does not cover all built-in controls. Translate only known UI text nodes
// after hydration; never touch schema names or samples.
const LABELS: Record<string, string> = {
  'License:': '许可证：',
  Enum: '可选值',
  'Enum:': '可选值：',
  Value: '值',
  'Value:': '值：',
  Items: '条目',
  Default: '默认值',
  'Default:': '默认值：',
  Deprecated: '已弃用',
  Example: '示例',
  'Example:': '示例：',
  Examples: '示例',
  'Examples:': '示例：',
  Recursive: '递归',
  'Array of': '数组元素：',
  Event: '事件',
  'No results found': '没有找到结果',
  Download: '下载',
  'Download OpenAPI specification': '下载 OpenAPI 规范',
  Responses: '响应',
  'Callback responses': '回调响应',
  'Request samples': '请求示例',
  'Response samples': '响应示例',
  required: '必填',
  optional: '可选',
  'Content type': '内容类型',
  Copy: '复制',
  Copied: '已复制',
  'Expand all': '全部展开',
  'Collapse all': '全部收起',
  'Request Body schema:': '请求正文结构：',
};
const PARAMETER_KINDS: Record<string, string> = {
  path: '路径', query: '查询', header: '请求头', cookie: 'Cookie', 'Parameters': '参数',
  'path Parameters': '路径参数', 'query Parameters': '查询参数',
  'header Parameters': '请求头参数', 'cookie Parameters': 'Cookie 参数',
};

export function localizeRedoc(root: HTMLElement): () => void {
  const changedText = new Map<Text, {original: string; translated: string}>();
  const changedAttributes = new Map<Element, Map<string, {original: string; translated: string}>>();
  // Weak references allow a node detached and later reused by React to retain
  // its original text, without keeping discarded nodes alive.
  const rememberedText = new WeakMap<Text, {original: string; translated: string}>();
  const rememberedAttributes = new WeakMap<Element, Map<string, {original: string; translated: string}>>();

  function updateText(node: Text) {
    const parent = node.parentElement;
    if (!parent) return;
    if (parent.closest('pre, code, .token, .property-name, [role="code"]')) {
      // If React moves a previously localized node into an example, restore
      // it before the user can copy anything from that example.
      const remembered = rememberedText.get(node);
      if (remembered && node.data === remembered.translated) node.data = remembered.original;
      changedText.delete(node);
      rememberedText.delete(node);
      return;
    }
    const original = node.data;
    const trimmed = original.trim();
    const lookup = parent.tagName === 'H5' && Object.prototype.hasOwnProperty.call(PARAMETER_KINDS, trimmed)
      ? PARAMETER_KINDS
      : LABELS;
    const translation = Object.prototype.hasOwnProperty.call(lookup, trimmed) ? lookup[trimmed] : undefined;
    if (!translation) {
      const remembered = rememberedText.get(node);
      if (remembered && node.data === remembered.translated) changedText.set(node, remembered);
      return;
    }
    const translated = original.replace(trimmed, translation);
    if (translated === original) return;
    // Redoc may reuse a text node for another label (e.g. Copy -> Copied).
    // Remember its latest English value so locale cleanup can restore it.
    const change = {original, translated};
    changedText.set(node, change);
    rememberedText.set(node, change);
    node.data = translated;
  }

  function updateElement(element: Element) {
    if (!element.matches('input.search-input')) return;
    for (const [attribute, expected, translated] of [
      ['placeholder', 'Search...', '搜索…'],
      ['aria-label', 'Search', '搜索'],
    ]) {
      if (element.getAttribute(attribute) !== expected) {
        const remembered = rememberedAttributes.get(element)?.get(attribute);
        if (remembered && element.getAttribute(attribute) === remembered.translated) {
          const changes = changedAttributes.get(element) ?? new Map();
          changes.set(attribute, remembered);
          changedAttributes.set(element, changes);
        }
        continue;
      }
      const changes = changedAttributes.get(element) ?? new Map();
      const change = {original: expected, translated};
      changes.set(attribute, change);
      changedAttributes.set(element, changes);
      const remembered = rememberedAttributes.get(element) ?? new Map();
      remembered.set(attribute, change);
      rememberedAttributes.set(element, remembered);
      element.setAttribute(attribute, translated);
    }
  }

  function updateTree(node: Node) {
    if (node.nodeType === Node.TEXT_NODE) {
      updateText(node as Text);
      return;
    }
    if (node.nodeType !== Node.ELEMENT_NODE) return;
    updateElement(node as Element);
    const walker = document.createTreeWalker(node, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT);
    let child: Node | null;
    while ((child = walker.nextNode())) {
      if (child.nodeType === Node.TEXT_NODE) updateText(child as Text);
      else updateElement(child as Element);
    }
  }

  function forgetTree(node: Node) {
    if (node.nodeType === Node.TEXT_NODE) {
      changedText.delete(node as Text);
      return;
    }
    if (node.nodeType !== Node.ELEMENT_NODE) return;
    changedAttributes.delete(node as Element);
    const walker = document.createTreeWalker(node, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT);
    let child: Node | null;
    while ((child = walker.nextNode())) {
      if (child.nodeType === Node.TEXT_NODE) changedText.delete(child as Text);
      else changedAttributes.delete(child as Element);
    }
  }

  updateTree(root);
  const observer = new MutationObserver((mutations) => {
    for (const mutation of mutations) {
      if (mutation.type === 'characterData') updateText(mutation.target as Text);
      else if (mutation.type === 'attributes') updateElement(mutation.target as Element);
      else {
        mutation.removedNodes.forEach((node) => {
          if (!root.contains(node)) forgetTree(node);
        });
        mutation.addedNodes.forEach(updateTree);
      }
    }
  });
  observer.observe(root, {subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ['placeholder', 'aria-label']});
  return () => {
    observer.disconnect();
    for (const [node, change] of changedText) if (node.isConnected && node.data === change.translated) node.data = change.original;
    for (const [element, attributes] of changedAttributes) {
      if (!element.isConnected) continue;
      for (const [name, change] of attributes) if (element.getAttribute(name) === change.translated) element.setAttribute(name, change.original);
    }
  };
}
