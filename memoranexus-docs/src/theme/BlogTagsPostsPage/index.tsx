import React from 'react';
import Link from '@docusaurus/Link';
import useBaseUrl from '@docusaurus/useBaseUrl';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import Layout from '@theme/Layout';
import type {Props} from '@theme/BlogTagsPostsPage';
import type {PropBlogPostContent} from '@docusaurus/plugin-content-blog';
import {useIsPublished} from '@site/src/lib/use-is-published';
import styles from '../BlogListPage/styles.module.css';

function formatDate(dateString: string, chinese: boolean): string {
  const date = new Date(dateString);
  return date.toLocaleDateString(chinese ? 'zh-CN' : 'en-US', {month: 'short', day: 'numeric', year: 'numeric', timeZone: 'UTC'});
}

function BlogCard({content}: {content: PropBlogPostContent}) {
  const chinese = useDocusaurusContext().i18n.currentLocale === 'zh-CN';
  const {metadata, assets} = content;
  const {title, description, date, readingTime, permalink, frontMatter} = metadata;
  const contentLang = chinese && !metadata.source.includes('/i18n/zh-CN/') ? 'en' : undefined;
  const image = useBaseUrl(assets.image ?? frontMatter.image ?? '/img/blog-default-brand.svg');

  return (
    <Link to={permalink} className={styles.card}>
      <div className={styles.cardImageWrapper}>
        {image ? (
          <img src={image} alt={title} className={styles.cardImage} />
        ) : (
          <div className={styles.cardImagePlaceholder} />
        )}
      </div>
      <div className={styles.cardBody}>
        <h2 className={styles.cardTitle} lang={contentLang}>{title}</h2>
        {description && <p className={styles.cardDescription} lang={contentLang}>{description}</p>}
        <div className={styles.cardFooter}>
          <span className={styles.cardDate}>{formatDate(date, chinese)}</span>
          {readingTime !== undefined && (
            <span className={styles.cardReadTime}>{chinese ? `阅读约 ${Math.ceil(readingTime)} 分钟` : `${Math.ceil(readingTime)} min read`}</span>
          )}
        </div>
      </div>
    </Link>
  );
}

const TAG_LABELS: Record<string, {title: string; subtitle: string}> = {
  'memoranexus-cloud': {
    title: 'MemoraNexus Cloud',
    subtitle: 'News and updates from MemoraNexus Cloud',
  },
  'deep-dive': {
    title: 'Deep Dives',
    subtitle: 'Architecture, engineering, and benchmarks',
  },
  'release': {
    title: 'Announcements & Releases',
    subtitle: 'New versions, milestones, and product news',
  },
  'tutorial': {
    title: 'Tutorials & Integrations',
    subtitle: 'How to use MemoraNexus with your stack',
  },
};

const TAG_LABELS_ZH: Record<string, {title: string; subtitle: string}> = {
  'memoranexus-cloud': {title: '云服务历史资料', subtitle: '上游云服务的历史文章；本项目尚未配置托管服务'},
  'deep-dive': {title: '技术解析', subtitle: '架构、工程和基准测试'},
  release: {title: '公告与版本', subtitle: '版本、里程碑和产品动态'},
  tutorial: {title: '教程与集成', subtitle: '如何将 MemoraNexus 接入现有系统'},
};

export default function BlogTagsPostsPage({tag, items: allItems, listMetadata}: Props): React.ReactElement {
  const isPublished = useIsPublished();
  const items = allItems.filter(({content}) => isPublished(content.metadata.permalink));
  const chinese = useDocusaurusContext().i18n.currentLocale === 'zh-CN';
  const {totalPages, page, nextPage, previousPage} = listMetadata;
  const tagInfo = (chinese ? TAG_LABELS_ZH : TAG_LABELS)[tag.label] ?? {title: tag.label, subtitle: undefined};

  return (
    <Layout title={tagInfo.title} description={tagInfo.subtitle}>
      <main className={styles.blogPage}>
        <header className={styles.header}>
          <h1 className={styles.headerTitle}>{tagInfo.title}</h1>
          {tagInfo.subtitle && <p className={styles.headerSubtitle}>{tagInfo.subtitle}</p>}
        </header>

        <div className={styles.grid}>
          {items.map(({content: BlogPostContent}) => (
            <BlogCard key={BlogPostContent.metadata.permalink} content={BlogPostContent} />
          ))}
        </div>

        {totalPages > 1 && (
          <nav className={styles.pagination}>
            {previousPage && (
              <Link to={previousPage} className={styles.paginationButton}>
                {chinese ? '← 上一页' : '← Previous'}
              </Link>
            )}
            <span className={styles.paginationInfo}>
              {chinese ? `第 ${page} / ${totalPages} 页` : `Page ${page} of ${totalPages}`}
            </span>
            {nextPage && (
              <Link to={nextPage} className={styles.paginationButton}>
                {chinese ? '下一页 →' : 'Next →'}
              </Link>
            )}
          </nav>
        )}
      </main>
    </Layout>
  );
}
