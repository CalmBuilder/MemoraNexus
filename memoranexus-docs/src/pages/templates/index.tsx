import clsx from 'clsx';
import React, {useMemo, useState, useCallback} from 'react';
import {useBaseUrlUtils} from '@docusaurus/useBaseUrl';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import Link from '@docusaurus/Link';
import Layout from '@theme/Layout';
import catalog from '@site/src/data/templates.json';
import integrationsData from '@site/src/data/integrations.json';
import directiveLabels from '@site/src/data/template-directive-labels.zh-CN.json';
import {copyText} from '@site/src/utils/clipboard';
import styles from './index.module.css';

const SUBMIT_TEMPLATE_URL =
  'https://github.com/CalmBuilder/MemoraNexus/issues/new?template=feature_request.yml&title=Bank+template%3A+';

// Webpack's require.context eagerly bundles every .json file under
// src/data/templates/, so adding a template only requires creating
// the manifest file and adding a catalog entry — no code change here.
// eslint-disable-next-line @typescript-eslint/no-explicit-any
const manifestContext = (require as any).context('@site/src/data/templates', false, /\.json$/);
// Chinese manifests keep stable identifiers intact, so switching languages does
// not create duplicate directives when a template is imported again.
// eslint-disable-next-line @typescript-eslint/no-explicit-any
const chineseManifestContext = (require as any).context('@site/src/data/templates-zh-CN', false, /\.json$/);

interface Template {
  id: string;
  name: string;
  description: string;
  category: string;
  integrations?: string[];
  manifest: Record<string, unknown>;
  chineseManifest: Record<string, unknown>;
}

const templatesData: Template[] = catalog.templates.map((entry) => {
  // catalog's manifest_file is 'templates/<id>.json'; require.context keys are './<id>.json'
  const key = './' + entry.manifest_file.replace(/^templates\//, '');
  const manifest = manifestContext(key);
  const chineseManifest = chineseManifestContext(key);
  if (!manifest) {
    throw new Error(`No manifest found for ${entry.manifest_file}`);
  }
  return {
    id: entry.id,
    name: entry.name,
    description: entry.description,
    category: entry.category,
    integrations: entry.integrations,
    manifest,
    chineseManifest,
  };
});

const CATEGORIES = ['all', 'chat', 'coding', 'assistant', 'business', 'orchestration', 'support', 'research', 'retrieval'] as const;
type Category = (typeof CATEGORIES)[number];

const CATEGORY_LABELS: Record<Category, string> = {
  all: 'All',
  chat: 'Chat',
  coding: 'Coding',
  assistant: 'Assistant',
  business: 'Business',
  orchestration: 'Orchestration',
  support: 'Support',
  research: 'Research',
  retrieval: 'Retrieval',
};

const CATEGORY_LABELS_ZH: Record<Category, string> = {
  all: '全部', chat: '对话', coding: '编码', assistant: '助手', business: '业务',
  orchestration: '协作编排', support: '客户支持', research: '研究', retrieval: '检索',
};

const TEMPLATE_COPY_ZH: Record<string, {name: string; description: string}> = {
  conversation: {name: '对话', description: '适用于对话智能体和助手，逐步记录用户偏好、对话习惯与用户背景。'},
  'coding-agent': {name: '编码智能体', description: '跨会话记录项目架构、技术决策、编码习惯、审查偏好和工作流程。'},
  'personal-assistant': {name: '个人助手', description: '适用于管理任务、记住偏好、跟踪承诺和日常习惯的个人助手。'},
  'business-executive': {name: '业务管理', description: '从会议记录中整理客户、销售机会、项目交付与产品进展，并记录决定、负责人和状态变化。'},
  'hermes-gateway-bot': {name: '社区机器人', description: '面向多个聊天平台，分别维护用户背景、社区习惯和未完成的话题。'},
  'hermes-orchestrator': {name: '多智能体协作', description: '记录任务决策、原因、职责边界、交接和历史问题处理方式。'},
  'customer-support': {name: '客户支持', description: '记录客户问题、解决过程、情绪和账户背景，帮助后续沟通。'},
  'research-assistant': {name: '研究助手', description: '追踪研究兴趣和需要忽略的信息，并逐步整理带来源的知识。'},
  'plain-retrieval': {name: '基础检索', description: '作为向量存储使用：保存文本分块并进行混合检索，写入和召回不调用大模型。'},
};

// Build a lookup from integration ID to icon path and name
const INTEGRATION_MAP = Object.fromEntries(
  integrationsData.integrations.map((i) => [i.id, {icon: i.icon, name: i.name}]),
);

function IntegrationIcons({ids}: {ids: string[]}) {
  const {withBaseUrl} = useBaseUrlUtils();
  return (
    <div className={styles.integrationIcons}>
      {ids.map((id) => {
        const info = INTEGRATION_MAP[id];
        if (!info?.icon) return null;
        const src = withBaseUrl(info.icon);
        return <img key={id} src={src} alt={info.name} title={info.name} className={styles.integrationIcon} />;
      })}
    </div>
  );
}

function TemplateCard({template, onSelect}: {template: Template; onSelect: () => void}) {
  const chinese = useDocusaurusContext().i18n.currentLocale === 'zh-CN';
  return (
    <button className={styles.card} onClick={onSelect}>
      <div className={styles.cardHeader}>
        <span className={styles.categoryBadge}>{chinese ? (CATEGORY_LABELS_ZH[template.category as Category] ?? template.category) : template.category}</span>
        {template.integrations && template.integrations.length > 0 && (
          <IntegrationIcons ids={template.integrations} />
        )}
      </div>
      <div className={styles.cardBody}>
        <h3 className={styles.cardTitle}>{template.name}</h3>
        <p className={styles.cardDescription}>{template.description}</p>
      </div>
      <div className={styles.cardFooter}>
        <span className={styles.viewLabel}>{chinese ? '查看配置 →' : 'View manifest →'}</span>
      </div>
    </button>
  );
}

function ManifestModal({
  template,
  onClose,
}: {
  template: Template;
  onClose: () => void;
}) {
  const chinese = useDocusaurusContext().i18n.currentLocale === 'zh-CN';
  const [copied, setCopied] = useState(false);
  const [copyFailed, setCopyFailed] = useState(false);
  const json = JSON.stringify(template.manifest, null, 2);
  const directiveNames = Array.isArray(template.manifest.directives)
    ? template.manifest.directives.map((directive: {name?: unknown}) => directive.name)
      .filter((name): name is string => typeof name === 'string')
    : [];

  const handleCopy = useCallback(async () => {
    setCopyFailed(false);
    try {
      await copyText(json);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      setCopied(false);
      setCopyFailed(true);
    }
  }, [json]);

  return (
    <div className={styles.modalOverlay} onClick={onClose}>
      <div className={styles.modal} onClick={(e) => e.stopPropagation()}>
        <div className={styles.modalHeader}>
          <div>
            <h2 className={styles.modalTitle}>{template.name}</h2>
            <p className={styles.modalDescription}>{template.description}</p>
          </div>
          <button className={styles.modalClose} onClick={onClose} aria-label={chinese ? '关闭' : 'Close'}>
            &times;
          </button>
        </div>
        <div className={styles.modalBody}>
          <div className={styles.manifestHeader}>
            <span className={styles.manifestLabel}>{chinese ? '模板配置' : 'Template Manifest'}</span>
            <button className={styles.copyButton} onClick={handleCopy}>
              {copied ? (chinese ? '已复制' : 'Copied!') : (chinese ? '复制 JSON' : 'Copy JSON')}
            </button>
          </div>
          {copyFailed && <p role="status">{chinese ? '复制失败，请手动选取下方内容。' : 'Copy failed. Please select the content below manually.'}</p>}
          <pre className={styles.manifestCode}>
            <code>{json}</code>
          </pre>
        </div>
        <div className={styles.modalFooter}>
          <p className={styles.usageHint}>
            {chinese ? '可通过 ' : 'Use this manifest with '}
            <code>POST /v1/default/banks/&#123;bank_id&#125;/import</code>
            {chinese ? ' 导入此配置，或将其粘贴到管理界面的记忆库创建对话框中。' : ' or paste it in the bank creation dialog in the control plane.'}
          </p>
          {chinese && directiveNames.length > 0 && <>
            <p className={styles.usageHint}>指令的 <code>name</code> 同时是导入识别键，因此保留原文，避免重复导入时新增同名指令：</p>
            <ul>{directiveNames.map((name) => <li key={name}>{name}：{(directiveLabels as Record<string, string>)[name] ?? name}</li>)}</ul>
          </>}
        </div>
      </div>
    </div>
  );
}

export default function TemplateGallery(): React.ReactElement {
  const chinese = useDocusaurusContext().i18n.currentLocale === 'zh-CN';
  const [search, setSearch] = useState('');
  const [selectedCategory, setSelectedCategory] = useState<Category>('all');
  const [selectedTemplate, setSelectedTemplate] = useState<Template | null>(null);

  const templates = useMemo(
    () => chinese ? templatesData.map((template) => ({...template, ...TEMPLATE_COPY_ZH[template.id], manifest: template.chineseManifest})) : templatesData,
    [chinese],
  );

  const filtered = useMemo(() => {
    const q = search.toLowerCase().trim();
    return templates.filter((t) => {
      if (selectedCategory !== 'all' && t.category !== selectedCategory) return false;
      if (q && !t.name.toLowerCase().includes(q) && !t.description.toLowerCase().includes(q)) return false;
      return true;
    });
  }, [templates, search, selectedCategory]);

  return (
    <Layout title={chinese ? '记忆库模板' : 'Bank Templates Hub'} description={chinese ? '适用于常见场景的记忆库模板' : 'Pre-built bank templates for common use cases'}>
      <div className={clsx('hs-hero-band', styles.heroSection)}>
        <h1 className={styles.heroTitle}>{chinese ? '记忆库模板' : 'Bank Templates Hub'}</h1>
        <p className={styles.heroSubtitle}>
          {chinese ? '浏览和预览常见场景的预置模板，将其导入记忆库。' : 'Pre-built bank templates to get started fast. Browse, preview, and import into your MemoraNexus banks.'}
          {' '}<Link to="/developer/api/bank-templates" className={styles.heroLink}>{chinese ? '了解模板 →' : 'Learn how templates work →'}</Link>
        </p>

        <div className={styles.hubSearchWrapper}>
          <input
            type="text"
            className={styles.hubSearchInput}
            placeholder={chinese ? '搜索模板…' : 'Search templates...'}
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            aria-label={chinese ? '搜索模板' : 'Search templates'}
            autoComplete="off"
            autoFocus
          />
          {search && (
            <button className={styles.hubSearchClear} onClick={() => setSearch('')} aria-label={chinese ? '清空搜索' : 'Clear search'}>
              &times;
            </button>
          )}
        </div>

        <div className={styles.heroStats}>
          <span className={styles.stat}>
            <strong>{templates.length}</strong> {chinese ? '个模板' : 'templates'}
          </span>
          <span className={styles.statDivider}>&middot;</span>
          <span className={styles.stat}>
            <strong>{new Set(templates.map((t) => t.category)).size}</strong> {chinese ? '个分类' : 'categories'}
          </span>
        </div>
      </div>

      <div className={styles.page}>
        <div className={styles.toolbar}>
          <div className={styles.filterGroup}>
            {CATEGORIES.map((c) => (
              <button
                key={c}
                className={`${styles.filterPill} ${selectedCategory === c ? styles.filterPillActive : ''}`}
                onClick={() => setSelectedCategory(c)}>
                {(chinese ? CATEGORY_LABELS_ZH : CATEGORY_LABELS)[c]}
              </button>
            ))}
          </div>
          <span className={styles.resultCount}>
            {chinese ? `${filtered.length} 个模板` : `${filtered.length} template${filtered.length !== 1 ? 's' : ''}`}
          </span>
        </div>

        {filtered.length === 0 ? (
          <div className={styles.empty}>
            <p>{chinese ? '没有找到匹配的模板。' : 'No templates match your search.'}</p>
            <button
              className={styles.resetButton}
              onClick={() => {
                setSearch('');
                setSelectedCategory('all');
              }}>
              {chinese ? '重置筛选' : 'Reset filters'}
            </button>
          </div>
        ) : (
          <div className={styles.grid}>
            {filtered.map((t) => (
              <TemplateCard key={t.id} template={t} onSelect={() => setSelectedTemplate(t)} />
            ))}
          </div>
        )}

        <div className={styles.submitBanner}>
          <div className={styles.submitBannerContent}>
            <h3 className={styles.submitBannerTitle}>{chinese ? '有模板希望分享？' : 'Have a template to share?'}</h3>
            <p className={styles.submitBannerText}>
              {chinese ? '欢迎向社区分享。提交包含模板的 issue，即可申请加入模板列表。' : 'Share it with the community. Open an issue with your template and we will add it to the bank templates.'}
            </p>
            <Link
              href={SUBMIT_TEMPLATE_URL}
              className={styles.submitButton}
              target="_blank"
              rel="noopener noreferrer">
              {chinese ? '提交模板 →' : 'Submit a template →'}
            </Link>
          </div>
        </div>
      </div>

      {selectedTemplate && <ManifestModal template={selectedTemplate} onClose={() => setSelectedTemplate(null)} />}
    </Layout>
  );
}
