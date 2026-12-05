import React, {type ReactNode} from 'react';
import Layout from '@theme/Layout';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import type {Props} from '@theme/BlogLayout';
import styles from './styles.module.css';

// Blog posts get a sticky contents list + Cloud CTA on the left and a
// "Back to top" button on the right. List pages (no toc) keep the centred column.
// eslint-disable-next-line @typescript-eslint/no-unused-vars
export default function BlogLayout({sidebar: _sidebar, toc, children, ...layoutProps}: Props): ReactNode {
  const chinese = useDocusaurusContext().i18n.currentLocale === 'zh-CN';
  const historicalNotice = (
    <p role="note" style={{padding: '12px', border: '1px solid #b7c7dc', borderRadius: '8px'}}>
      {chinese
        ? '历史文章提示：示例、性能数据和托管服务描述来自上游历史版本，尚未在 MemoraNexus 上验证。目前没有配置托管云服务。'
        : 'Historical article: examples, performance numbers, and hosted-service descriptions refer to an earlier upstream version and have not been verified for MemoraNexus. A hosted service is not currently configured.'}
    </p>
  );
  if (!toc) {
    return (
      <Layout {...layoutProps}>
        <div className="container margin-vert--lg">
          <div className="row">
            <main className="col col--8 col--offset-2">{historicalNotice}{children}</main>
          </div>
        </div>
      </Layout>
    );
  }
  return (
    <Layout {...layoutProps}>
      <div className="container margin-vert--lg">
        <div className="row">
          <aside className={`col col--3 ${styles.rail}`}>
            <div className={styles.sticky}>
              <div className={styles.railTitle}>{chinese ? '本页目录' : 'On this page'}</div>
              {toc}
            </div>
          </aside>
          <main className="col col--7">{historicalNotice}{children}</main>
          <aside className={`col col--2 ${styles.rail}`}>
            <div className={styles.stickyBottom}>
              <button type="button" className={styles.backToTop} onClick={() => window.scrollTo({top: 0, behavior: 'smooth'})}>
                {chinese ? '回到顶部 ↑' : 'Back to top ↑'}
              </button>
            </div>
          </aside>
        </div>
      </div>
    </Layout>
  );
}
