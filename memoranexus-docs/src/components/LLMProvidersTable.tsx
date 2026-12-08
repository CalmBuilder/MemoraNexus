import React from 'react';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import {LLM_PROVIDERS} from '../data/llmProviders';

/**
 * Renders the "Provider Default Models" table from the single-source-of-truth
 * provider list in `src/data/llmProviders.tsx`. Skips entries without a default
 * model (e.g. the "OpenAI Compatible" pseudo-entry).
 */
export function LLMProvidersTable() {
  const chinese = useDocusaurusContext().i18n.currentLocale === 'zh-CN';
  const rows = LLM_PROVIDERS.filter(p => p.id && p.defaultModel);
  return (
    <table>
      <thead>
        <tr>
          <th>{chinese ? '服务提供方' : 'Provider'}</th>
          <th>{chinese ? '默认模型' : 'Default Model'}</th>
        </tr>
      </thead>
      <tbody>
        {rows.map(({id, defaultModel, defaultModelNote}) => (
          <tr key={id}>
            <td><code>{id}</code></td>
            <td>
              <code>{defaultModel}</code>
              {defaultModelNote && <> ({chinese && defaultModelNote === 'auto-downloaded GGUF' ? '自动下载 GGUF' : defaultModelNote})</>}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
