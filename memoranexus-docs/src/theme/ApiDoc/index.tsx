import React, {useEffect, useMemo, useRef} from 'react';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import Layout from '@theme/Layout';
import Redoc from '@theme/Redoc';
import type {ApiDocProps} from 'docusaurus-theme-redoc/src/types/common';
import translations from '@site/src/data/openapi.zh-CN.json';
import {localizeRedoc} from './localizeRedoc';

const VISIBLE_FIELDS = new Set(['title', 'summary', 'description']);
const PROTECTED_FIELDS = new Set(['example', 'examples', 'default', 'enum', 'const', 'pattern']);
const copy = translations as Record<string, string>;

// Only the rendered reference is localized. The downloadable OpenAPI file,
// operation IDs, paths, parameter names, schemas and examples stay unchanged.
function translateSpec(value: unknown, field = ''): unknown {
  if (PROTECTED_FIELDS.has(field)) return value;
  if (typeof value === 'string') {
    return VISIBLE_FIELDS.has(field) && Object.prototype.hasOwnProperty.call(copy, value) ? copy[value] : value;
  }
  if (Array.isArray(value)) return value.map((item) => translateSpec(item));
  if (!value || typeof value !== 'object') return value;
  return Object.fromEntries(Object.entries(value).map(([key, item]) => [key, translateSpec(item, key)]));
}

const TAG_LABELS: Record<string, string> = {
  Audit: '审计', 'Bank Templates': '记忆库模板', 'Bank Transfer': '记忆库迁移',
  Banks: '记忆库', Directives: '指令', 'Document Transfer': '文档迁移',
  Documents: '文档', Entities: '实体', Files: '文件', 'Knowledge Banks': '知识库',
  'Knowledge Base': '知识库（旧版）', 'LLM Traces': '模型调用追踪', Memory: '记忆',
  'Mental Models': '心智模型', Monitoring: '监控', Operations: '操作任务', Pages: '页面', Webhooks: 'Webhook',
};

export default function ApiDoc({layoutProps, specProps}: ApiDocProps): React.ReactElement {
  const chinese = useDocusaurusContext().i18n.currentLocale === 'zh-CN';
  const redocRoot = useRef<HTMLDivElement>(null);
  const spec = useMemo(() => {
    if (!chinese || !specProps.spec) return specProps.spec;
    const translated = translateSpec(specProps.spec) as typeof specProps.spec;
    // Redoc uses x-displayName for the visible group name while retaining its
    // original name as the tag identity and fragment-link target.
    const existingTags = translated.tags ?? [];
    const knownNames = new Set(existingTags.map((tag) => tag.name));
    translated.tags = [
      ...existingTags.map((tag) => ({...tag, ...(Object.prototype.hasOwnProperty.call(TAG_LABELS, tag.name) ? {'x-displayName': TAG_LABELS[tag.name]} : {})})),
      ...Object.entries(TAG_LABELS).filter(([name]) => !knownNames.has(name)).map(([name, label]) => ({name, 'x-displayName': label})),
    ];
    return translated;
  }, [chinese, specProps.spec]);
  useEffect(() => chinese && redocRoot.current ? localizeRedoc(redocRoot.current) : undefined, [chinese]);

  return (
    <Layout
      title={spec?.info?.title || 'API Docs'}
      description={spec?.info?.description || 'Open API Reference Docs for the API'}
      {...layoutProps}>
      {chinese && <div className="alert alert--info" role="note">接口说明包含机器翻译；涉及重要配置和参数时，请同时核对英文版及原始 OpenAPI 定义。</div>}
      <div ref={redocRoot}>
        <Redoc {...specProps} spec={spec} />
      </div>
    </Layout>
  );
}
