import React, {useEffect, useMemo, useRef, useState} from 'react';
import {flushSync} from 'react-dom';
import clsx from 'clsx';
import Link from '@docusaurus/Link';
import useBaseUrl, {useBaseUrlUtils} from '@docusaurus/useBaseUrl';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import Layout from '@theme/Layout';
import {useLocation, useHistory} from '@docusaurus/router';
import type {Props} from '@theme/BlogListPage';
import type {PropBlogPostContent} from '@docusaurus/plugin-content-blog';
import PageHero from '@site/src/components/PageHero';
import featured from '@site/src/data/featured-posts.json';
import styles from './styles.module.css';

type Category = {slug: string; label: string; zhLabel: string; tag: string | null};

const CATEGORIES: Category[] = [
  {slug: 'all', label: 'All', zhLabel: '全部', tag: null},
  {slug: 'cloud', label: 'MemoraNexus Cloud', zhLabel: '云服务历史资料', tag: 'memoranexus-cloud'},
  {slug: 'deep-dives', label: 'Deep Dives', zhLabel: '技术解析', tag: 'deep-dive'},
  {slug: 'releases', label: 'Announcements & Releases', zhLabel: '公告与版本', tag: 'release'},
  {slug: 'tutorials', label: 'Tutorials & Integrations', zhLabel: '教程与集成', tag: 'tutorial'},
];

const PAGE_SIZE = 9;

type DocumentWithViewTransition = Document & {
  startViewTransition?: (updateCallback: () => void) => unknown;
};

// Wrap filter-state updates in a View Transition so filtered-out cards fade
// away and surviving cards glide to their new grid position instead of
// snapping. flushSync is required: the DOM must be updated inside the
// callback, before the browser captures the "new" snapshot. Browsers without
// the API just get the instant update.
function withViewTransition(update: () => void): void {
  const doc = document as DocumentWithViewTransition;
  if (doc.startViewTransition) {
    doc.startViewTransition(() => flushSync(update));
  } else {
    update();
  }
}

// Each card needs a unique view-transition-name for the browser to track it
// across filter changes; derive it from the (unique) permalink.
function cardTransitionName(permalink: string): string {
  return `post-${permalink.replace(/[^a-zA-Z0-9-]/g, '-')}`;
}

function formatDate(dateString: string, chinese: boolean): string {
  const date = new Date(dateString);
  // Front-matter dates are midnight UTC; formatting in the reader's zone shows the day before in the Americas.
  return date.toLocaleDateString(chinese ? 'zh-CN' : 'en-US', {month: 'short', day: 'numeric', year: 'numeric', timeZone: 'UTC'});
}

// First category (skipping "All") whose tag the post carries, for the card badge.
function categoryLabelFor(content: PropBlogPostContent, chinese: boolean): string | null {
  const match = CATEGORIES.find((cat) => cat.tag && postHasTag(content, cat.tag));
  return match ? (chinese ? match.zhLabel : match.label) : null;
}

// `animate` is off for the featured copy: the same post also sits in the grid, and two
// elements sharing a view-transition-name make the browser skip the whole transition.
function BlogCard({content, animate = true}: {content: PropBlogPostContent; animate?: boolean}) {
  const chinese = useDocusaurusContext().i18n.currentLocale === 'zh-CN';
  const {metadata, assets} = content;
  const {title, description, date, readingTime, permalink, frontMatter} = metadata;
  const contentLang = chinese && !metadata.source.includes('/i18n/zh-CN/') ? 'en' : undefined;
  const image = useBaseUrl(assets.image ?? frontMatter.image ?? '/img/blog-default-brand.svg');
  const categoryLabel = categoryLabelFor(content, chinese);

  return (
    <Link
      to={permalink}
      className={styles.card}
      style={animate ? {viewTransitionName: cardTransitionName(permalink)} : undefined}
    >
      <div className={styles.cardImageWrapper}>
        {image ? (
          <img src={image} alt={title} className={styles.cardImage} />
        ) : (
          <div className={styles.cardImagePlaceholder} />
        )}
      </div>
      <div className={styles.cardBody}>
        {categoryLabel && <span className={styles.cardBadge}>{categoryLabel}</span>}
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

function postHasTag(content: PropBlogPostContent, tag: string): boolean {
  return (content.metadata.tags ?? []).some((t) => t.label === tag);
}

export default function BlogListPage({items, metadata}: Props): React.ReactElement {
  const chinese = useDocusaurusContext().i18n.currentLocale === 'zh-CN';
  const {withBaseUrl} = useBaseUrlUtils();
  const {blogTitle, blogDescription} = metadata;
  const location = useLocation();
  const history = useHistory();

  const searchParams = new URLSearchParams(location.search);
  const requestedCat = searchParams.get('cat') ?? 'all';
  const activeCategory = CATEGORIES.find((c) => c.slug === requestedCat) ?? CATEGORIES[0];

  const [query, setQuery] = useState('');
  const [visibleCount, setVisibleCount] = useState(PAGE_SIZE);
  const sentinelRef = useRef<HTMLDivElement | null>(null);

  const filteredItems = useMemo(() => {
    const byCategory = activeCategory.tag
      ? items.filter(({content}) => postHasTag(content, activeCategory.tag!))
      : items;
    const q = query.trim().toLowerCase();
    if (!q) {
      return byCategory;
    }
    return byCategory.filter(
      ({content}) =>
        content.metadata.title.toLowerCase().includes(q) ||
        (content.metadata.description ?? '').toLowerCase().includes(q),
    );
  }, [items, activeCategory.tag, query]);

  useEffect(() => {
    setVisibleCount(PAGE_SIZE);
  }, [activeCategory.slug, query]);

  const hasMore = visibleCount < filteredItems.length;

  // Recreate the observer whenever visibleCount changes: IntersectionObserver
  // only fires on intersection *changes*, so if the sentinel is still in view
  // after a batch renders (short pages), re-observing triggers the initial
  // callback again and keeps loading until the sentinel scrolls out of range.
  useEffect(() => {
    if (!hasMore || !sentinelRef.current) {
      return undefined;
    }
    const observer = new IntersectionObserver(
      (entries) => {
        if (entries.some((entry) => entry.isIntersecting)) {
          setVisibleCount((count) => Math.min(count + PAGE_SIZE, filteredItems.length));
        }
      },
      {rootMargin: '400px 0px'},
    );
    observer.observe(sentinelRef.current);
    return () => observer.disconnect();
  }, [hasMore, visibleCount, filteredItems.length]);

  const visiblePosts = filteredItems.slice(0, visibleCount);

  // Same pins as the docs sidebar, only on the unfiltered view. Guides share this page and match none.
  const featuredItems =
    activeCategory.slug === 'all' && !query.trim()
      ? featured.posts.flatMap(
          (post) => items.find(({content}) => content.metadata.permalink === withBaseUrl(post.href)) ?? [],
        )
      : [];

  const selectCategory = (slug: string) => {
    const params = new URLSearchParams();
    if (slug !== 'all') {
      params.set('cat', slug);
    }
    const search = params.toString();
    withViewTransition(() => {
      history.push({pathname: location.pathname, search: search ? `?${search}` : ''});
    });
  };

  return (
    <Layout title={blogTitle} description={blogDescription}>
      <main className={styles.blogPage}>
        <PageHero title={blogTitle} subtitle={blogDescription} />

        {featuredItems.length > 0 && (
          <section className={styles.section}>
            <div className={styles.sectionHeader}>
              <h2 className={styles.sectionTitle}>{chinese ? '精选文章' : 'Featured'}</h2>
            </div>
            <div className={styles.grid}>
              {featuredItems.map(({content: BlogPostContent}) => (
                <BlogCard key={BlogPostContent.metadata.permalink} content={BlogPostContent} animate={false} />
              ))}
            </div>
          </section>
        )}

        <div className={styles.controls}>
          <nav className={styles.categoryStrip} aria-label={chinese ? '文章分类' : 'Blog categories'}>
            {CATEGORIES.map((cat) => (
              <button
                key={cat.slug}
                type="button"
                onClick={() => selectCategory(cat.slug)}
                className={clsx(
                  styles.categoryPill,
                  cat.slug === activeCategory.slug && styles.categoryPillActive,
                )}
                aria-pressed={cat.slug === activeCategory.slug}
              >
                {chinese ? cat.zhLabel : cat.label}
              </button>
            ))}
          </nav>
          <input
            type="search"
            value={query}
            onChange={(e) => {
              const value = e.target.value;
              withViewTransition(() => setQuery(value));
            }}
            placeholder={chinese ? '搜索文章…' : 'Search posts…'}
            aria-label={chinese ? '按标题搜索文章' : 'Search posts by title'}
            className={styles.postFilterInput}
          />
        </div>

        {visiblePosts.length > 0 ? (
          <section className={styles.section}>
            <div className={styles.grid}>
              {visiblePosts.map(({content: BlogPostContent}) => (
                <BlogCard key={BlogPostContent.metadata.permalink} content={BlogPostContent} />
              ))}
            </div>
          </section>
        ) : (
          <p className={styles.emptyState}>
            {query.trim()
              ? (chinese ? '没有找到匹配的文章。' : 'No posts match your search.')
              : (chinese ? '该分类暂无文章。' : 'No posts in this category yet.')}
          </p>
        )}

        {hasMore && <div ref={sentinelRef} className={styles.scrollSentinel} aria-hidden="true" />}
      </main>
    </Layout>
  );
}
