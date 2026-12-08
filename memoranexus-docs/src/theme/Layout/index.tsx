import React, {type ReactNode} from 'react';
import type {Props} from '@theme/Layout';
import Layout from '@theme-original/Layout';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';

/**
 * Documents without a Chinese translation continue to use the English source.
 * Tell readers about that fallback until every historical document is covered.
 */
export default function LayoutWithTranslationNotice(props: Props): ReactNode {
  const {i18n} = useDocusaurusContext();
  return (
    <Layout {...props}>
      {i18n.currentLocale === 'zh-CN' && (
        <div
          className="translation-notice"
          role="note"
          lang="zh-CN"
          style={{
            padding: '0.6rem 1.25rem',
            borderBottom: '1px solid var(--ifm-color-emphasis-200)',
            background: 'var(--ifm-color-emphasis-100)',
            color: 'var(--ifm-font-color-base)',
            fontSize: '0.875rem',
            textAlign: 'center',
          }}>
          文档正在逐步翻译，尚未翻译的内容会显示英文原文。
        </div>
      )}
      {props.children}
    </Layout>
  );
}
