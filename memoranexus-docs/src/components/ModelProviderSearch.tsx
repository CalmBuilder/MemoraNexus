import React, {useEffect, useMemo, useState} from 'react';
import useBaseUrl from '@docusaurus/useBaseUrl';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import {LuBox} from 'react-icons/lu';
import {MODEL_PROVIDERS, KIND_LABELS, type ModelKind, type ModelProvider} from '../data/modelProviders';
import styles from './ModelProviderSearch.module.css';
import {revealProvider} from './ProviderSetup';

/**
 * The Models page lists ~60 providers across four kinds of model. This grid finds one by name or
 * id and jumps to its setup, the way the Integrations hub finds an integration.
 */
const KIND_LABELS_ZH: Record<ModelKind, string> = {
  llm: '大语言模型',
  embeddings: '向量嵌入模型',
  reranker: '重排序模型',
  decision: '决策模型',
};

const PROVIDER_LABELS_ZH: Record<string, string> = {
  'Local (SentenceTransformers)': '本地（SentenceTransformers）',
  'Cohere and compatible endpoints': 'Cohere 及兼容端点',
  'RRF only (no model)': '仅 RRF（无模型）',
  'TypeSafe (deprecated)': 'TypeSafe（已弃用）',
  'OpenAI Compatible': '兼容 OpenAI 的服务',
};

function providerLabel(provider: ModelProvider, chinese: boolean): string {
  if (provider.id === 'memoranexus') {
    return chinese ? 'MemoraNexus Inference（需自行配置服务）' : 'MemoraNexus Inference (endpoint must be configured)';
  }
  return chinese ? (PROVIDER_LABELS_ZH[provider.label] ?? provider.label) : provider.label;
}

function Card({provider, showKind, chinese}: {provider: ModelProvider; showKind: boolean; chinese: boolean}) {
  const imgSrc = useBaseUrl(provider.imgSrc ?? '');
  const imgSrcDark = useBaseUrl(provider.imgSrcDark ?? '');
  const Icon = provider.icon ?? LuBox;
  return (
    <a
      href={`#${provider.anchor}`}
      className={styles.card}
      // After the browser's own jump, so the bar is measured where the section landed.
      onClick={() => setTimeout(() => revealProvider(provider.anchor), 50)}>
      <span className={styles.icon} aria-hidden>
        {provider.imgSrcDark ? (
          <>
            <img src={imgSrc} alt="" className={styles.lightOnly} />
            <img src={imgSrcDark} alt="" className={styles.darkOnly} />
          </>
        ) : provider.imgSrc ? (
          <img src={imgSrc} alt="" />
        ) : (
          <Icon size={20} />
        )}
      </span>
      <span className={styles.name}>{providerLabel(provider, chinese)}</span>
      <span className={styles.meta}>
        <code className={styles.id}>{provider.id}</code>
        {showKind && <span className={styles.kind}>{chinese ? KIND_LABELS_ZH[provider.kind] : KIND_LABELS[provider.kind]}</span>}
      </span>
      {(provider.defaultModel || provider.batchApi || provider.promptCaching) && (
        <span className={styles.caps}>
          {provider.defaultModel && (
            <code className={styles.model} title={chinese ? '未指定模型时使用的默认模型' : 'Default model, used when none is set'}>
              {provider.defaultModel}
            </code>
          )}
          {provider.batchApi && <span className={styles.cap} title={chinese ? '配置并启用后，批量记忆写入可使用服务提供方的 Batch API' : "Bulk retain can use the provider's Batch API when configured and enabled"}>{chinese ? '批处理 API' : 'Batch API'}</span>}
          {provider.promptCaching && <span className={styles.cap} title={chinese ? 'MemoraNexus 会缓存固定的提示词前缀' : 'MemoraNexus caches the fixed prompt prefix'}>{chinese ? '提示词缓存' : 'Prompt caching'}</span>}
        </span>
      )}
    </a>
  );
}

/** `only` locks the grid to one kind of model, for that kind's section of the page. */
export function ModelProviderSearch({only}: {only?: ModelKind}) {
  const chinese = useDocusaurusContext().i18n.currentLocale === 'zh-CN';
  const [search, setSearch] = useState('');
  const [picked, setKind] = useState<ModelKind | 'all'>('all');
  const kind = only ?? picked;

  // A link with a provider's anchor (shared, or from the table of contents) opens it too. Every
  // grid on the page runs this; revealing the same section twice is harmless.
  useEffect(() => {
    const onHash = () => revealProvider(decodeURIComponent(window.location.hash.slice(1)));
    const initial = setTimeout(onHash, 400);
    window.addEventListener('hashchange', onHash);
    return () => {
      clearTimeout(initial);
      window.removeEventListener('hashchange', onHash);
    };
  }, []);

  const filtered = useMemo(() => {
    const q = search.toLowerCase().trim();
    return MODEL_PROVIDERS.filter(
      (p) =>
        (kind === 'all' || p.kind === kind) &&
        (!q || p.label.toLowerCase().includes(q) || providerLabel(p, chinese).toLowerCase().includes(q) || p.id.toLowerCase().includes(q)),
    );
  }, [search, kind, chinese]);

  return (
    <div className={styles.wrapper}>
      <div className={styles.searchRow}>
        <input
          type="text"
          className={styles.input}
          placeholder={chinese
            ? (only ? `搜索${KIND_LABELS_ZH[only]}服务提供方…` : '搜索服务提供方…（OpenAI、Ollama、Cohere 等）')
            : (only ? `Search ${KIND_LABELS[only].toLowerCase()} providers…` : 'Search providers… (OpenAI, Ollama, Cohere, memoranexus)')}
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          aria-label={chinese ? '搜索模型服务提供方' : 'Search model providers'}
          autoComplete="off"
        />
        {search && (
          <button className={styles.clear} onClick={() => setSearch('')} aria-label={chinese ? '清空搜索' : 'Clear search'}>
            ×
          </button>
        )}
      </div>
      <div className={styles.toolbar}>
        {!only && (['all', 'llm', 'embeddings', 'reranker', 'decision'] as const).map((k) => (
          <button
            key={k}
            className={`${styles.pill} ${kind === k ? styles.pillActive : ''}`}
            onClick={() => setKind(k)}>
            {k === 'all' ? (chinese ? '全部' : 'All') : (chinese ? KIND_LABELS_ZH[k] : KIND_LABELS[k])}
          </button>
        ))}
        <span className={styles.count}>
          {chinese ? `${filtered.length} 个服务提供方` : `${filtered.length} provider${filtered.length !== 1 ? 's' : ''}`}
        </span>
      </div>
      {filtered.length === 0 ? (
        <p className={styles.empty}>
          {chinese ? <>
            没有匹配的服务提供方。兼容 OpenAI 的端点可通过{' '}
            <a href="#openai-and-compatible-endpoints">openai 服务提供方</a>使用，还可通过{' '}
            <a href="#litellm-and-litellm-router">LiteLLM</a>使用更多服务。
          </> : <>
            No provider matches. Any OpenAI-compatible endpoint works through the{' '}
            <a href="#openai-and-compatible-endpoints">openai provider</a>, and 100+ more through{' '}
            <a href="#litellm-and-litellm-router">LiteLLM</a>.
          </>}
        </p>
      ) : (
        <div className={styles.grid}>
          {filtered.map((p) => (
            <Card key={`${p.kind}-${p.id}`} provider={p} showKind={!only} chinese={chinese} />
          ))}
        </div>
      )}
    </div>
  );
}
