import clsx from 'clsx';
import React, {useMemo, useState} from 'react';
import Link from '@docusaurus/Link';
import useBaseUrl, {useBaseUrlUtils} from '@docusaurus/useBaseUrl';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import Layout from '@theme/Layout';
import {usePluginData} from '@docusaurus/useGlobalData';
import IntegrationsBanner from '@site/src/components/IntegrationsBanner';
import {integrationsSorted, CATEGORY_LABELS, groupByCategory} from '@site/src/lib/integrations';
// Agents covered by the Coding Agents plugin. Shared with the sidebar preview so the two cannot
// drift.
import {
  CODING_AGENT_HARNESSES,
  harnessDocLink,
  harnessIconPath,
} from '@site/src/lib/coding-agent-harnesses';
import styles from './index.module.css';

/**
 * Pinned above the grid. These three are the ones we want a first-time visitor to see: the umbrella
 * coding-agent plugin, and the two agent harnesses that ship MemoraNexus as a first-class memory
 * provider — Hermes lists it in its own plugin catalog, so `hermes plugins install memoranexus` is
 * the whole setup.
 */
const FEATURED_IDS = ['coding-agents', 'hermes', 'openclaw'];

const SUBMIT_INTEGRATION_URL =
  'https://github.com/CalmBuilder/MemoraNexus/issues/new?template=feature_request.yml&title=Integration%3A+';

const CATEGORY_LABELS_ZH: Record<string, string> = {
  'coding-agent': '其他编码智能体',
  framework: '框架与 SDK',
  mcp: 'MCP',
  tool: '工具与应用',
  community: '社区',
  legacy: '历史集成',
};

type IntegrationType = 'official' | 'community';

interface Integration {
  id: string;
  name: string;
  description: string;
  type: IntegrationType;
  by: string;
  category: string;
  link: string;
  icon?: string;
}

/**
 * The gallery is a browse surface, not a reading surface: 60 three-line cards with a repeated
 * "MemoraNexus Team" byline made the page long enough that scanning it meant scrolling past what you
 * were looking for. This is the same row the changelog listing uses — icon, name, two lines of
 * description — grouped by category so the shape of the catalogue is visible at a glance.
 *
 * Featured uses the same row, tinted and spanning wider tracks, so the page reads as one list with
 * three entries lifted out of it rather than two competing card designs.
 */
function IntegrationCard({
  integration,
  changelogSlug,
  featured = false,
}: {
  integration: Integration;
  changelogSlug?: string;
  featured?: boolean;
}) {
  const chinese = useDocusaurusContext().i18n.currentLocale === 'zh-CN';
  const iconSrc = useBaseUrl(integration.icon ?? '');
  const isExternal = integration.link.startsWith('http');

  return (
    <div className={`${styles.compactCard} ${featured ? styles.compactCardFeatured : ''}`}>
      <div className={styles.compactHeader}>
        {integration.icon && <img src={iconSrc} alt="" className={styles.compactIcon} aria-hidden />}
        <Link
          to={integration.link}
          className={styles.compactName}
          {...(isExternal ? {target: '_blank', rel: 'noopener noreferrer'} : {})}>
          {integration.name}
        </Link>
        {integration.type === 'community' && (
          <img
            src={`https://github.com/${integration.by}.png?size=40`}
            alt={chinese ? `社区集成，作者 @${integration.by}` : `Community integration by @${integration.by}`}
            title={chinese ? `社区集成，作者 @${integration.by}` : `Community integration by @${integration.by}`}
            className={styles.compactAuthor}
            loading="lazy"
          />
        )}
      </div>

      <p className={styles.compactDescription} lang={chinese ? 'en' : undefined}>{integration.description}</p>

      <div className={styles.compactActions}>
        <Link
          to={integration.link}
          className={styles.actionPill}
          {...(isExternal ? {target: '_blank', rel: 'noopener noreferrer'} : {})}>
          {isExternal ? (chinese ? '网站 ↗' : 'Site ↗') : (chinese ? '文档' : 'Docs')}
        </Link>
        {/* Only integrations that publish a package have a changelog; the rest would link to a 404. */}
        {changelogSlug && (
          <Link to={`/changelog/integrations/${changelogSlug}`} className={styles.actionPill}>
            {chinese ? '更新日志' : 'Changelog'}
          </Link>
        )}
      </div>
    </div>
  );
}

export default function IntegrationsHub(): React.ReactElement {
  const chinese = useDocusaurusContext().i18n.currentLocale === 'zh-CN';
  const [search, setSearch] = useState('');
  const {withBaseUrl} = useBaseUrlUtils();

  // Which integrations have a changelog page, from the same build-time index the /changelog
  // listing uses — so a card grows a Changelog button the release after its first release,
  // with nothing here to update.
  const {entries: changelogEntries} = usePluginData('integration-changelogs') as {
    entries: {id: string; slug: string}[];
  };
  const changelogSlugs = useMemo(
    () => new Map(changelogEntries.map((e) => [e.id, e.slug])),
    [changelogEntries],
  );

  // Superseded pages stay published and linked from the docs sidebar, but the gallery is where
  // people come to CHOOSE an integration — offering something we are actively migrating them off
  // would be pointing them at a dead end.
  const integrations = useMemo(
    () => (integrationsSorted as unknown as Integration[]).filter((i) => i.category !== 'legacy'),
    [],
  );

  const filtered = useMemo(() => {
    const q = search.toLowerCase().trim();
    return integrations.filter((i) => {
      if (q && !i.name.toLowerCase().includes(q) && !i.description.toLowerCase().includes(q)) return false;
      return true;
    });
  }, [integrations, search]);

  // Featured only makes sense on the unfiltered view: once someone searches, pinned
  // cards would sit above results that don't match them and read as noise.
  const showFeatured = !search.trim();
  const featured = useMemo(
    () =>
      FEATURED_IDS.map((id) => integrations.find((i) => i.id === id)).filter(
        (i): i is Integration => Boolean(i),
      ),
    [integrations],
  );
  const rest = useMemo(
    () => (showFeatured ? filtered.filter((i) => !FEATURED_IDS.includes(i.id)) : filtered),
    [filtered, showFeatured],
  );

  // The individual coding agents are not catalogue entries — one plugin installs all of them — but
  // people search this page for the agent they use, not for the plugin's name, and found nothing.
  // A card each, pointing at that agent's install section on the plugin page.
  const harnesses = useMemo(() => {
    const q = search.toLowerCase().trim();
    return CODING_AGENT_HARNESSES.filter((h) => !q || h.label.toLowerCase().includes(q));
  }, [search]);

  const officialCount = integrations.filter((i) => i.type === 'official').length;
  const communityCount = integrations.filter((i) => i.type === 'community').length;

  return (
    <Layout title={chinese ? '集成中心' : 'Integrations Hub'} description={chinese ? '浏览 MemoraNexus 的官方与社区集成' : 'Browse official and community integrations for MemoraNexus agent memory'}>

      {/* Full-width hero with its own background */}
      <div className={clsx('hs-hero-band', styles.heroSection)}>
        <h1 className={styles.heroTitle}>{chinese ? '集成中心' : 'Integrations Hub'}</h1>
        <p className={styles.heroSubtitle}>
          {chinese ? '将 MemoraNexus 接入现有系统，浏览官方和社区提供的连接方式。' : 'Connect MemoraNexus to your stack. Browse official integrations and community-built connectors.'}
        </p>

        <div className={styles.hubSearchWrapper}>
          <input
            type="text"
            className={styles.hubSearchInput}
            placeholder={chinese ? '搜索集成…' : 'Search integrations…'}
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            aria-label={chinese ? '搜索集成' : 'Search integrations'}
            autoComplete="off"
          />
          {search && (
            <button className={styles.hubSearchClear} onClick={() => setSearch('')} aria-label={chinese ? '清空搜索' : 'Clear search'}>
              ×
            </button>
          )}
        </div>

        <div className={styles.heroStats}>
          <span className={styles.stat}><strong>{officialCount}</strong> {chinese ? '官方集成' : 'official'}</span>
          <span className={styles.statDivider}>·</span>
          <span className={styles.stat}><strong>{communityCount}</strong> {chinese ? '社区集成' : 'community'}</span>
        </div>
      </div>

      {/* Scrolling banner */}
      <IntegrationsBanner />

      {/* Main content */}
      <div className={styles.page}>
        {showFeatured && featured.length > 0 && (
          <section className={styles.featuredSection}>
            <h2 className={styles.featuredTitle}>{chinese ? '推荐' : 'Featured'}</h2>
            <div className={styles.featuredGrid}>
              {featured.map((integration) => (
                <IntegrationCard
                  key={integration.id}
                  integration={integration}
                  changelogSlug={changelogSlugs.get(integration.id)}
                  featured
                />
              ))}
            </div>
          </section>
        )}

        {harnesses.length > 0 && (
          <section className={styles.group}>
            <h3 className={styles.groupTitle}>
              {chinese ? '编码智能体' : 'Coding agents'}
              <span className={styles.groupCount}>{harnesses.length}</span>
            </h3>
            <p className={styles.harnessNote}>
              {chinese ? '这些智能体均由同一个 ' : 'Each installed by the one '}
              <Link to="/sdks/integrations/coding-agents">Coding Agents</Link>
              {chinese ? ' 插件接入。' : ' plugin.'}
            </p>
            <div className={styles.harnessGrid}>
              {harnesses.map((h) => (
                <Link key={h.id} to={harnessDocLink(h)} className={styles.harnessCard}>
                  <img
                    src={withBaseUrl(harnessIconPath(h))}
                    alt=""
                    className={styles.compactIcon}
                    aria-hidden
                    loading="lazy"
                  />
                  <span className={styles.compactName}>{h.label}</span>
                </Link>
              ))}
            </div>
          </section>
        )}

        {showFeatured && (
          <>
            <hr className={styles.sectionDivider} />
            <h2 className={styles.sectionTitle}>{chinese ? '所有集成' : 'All integrations'}</h2>
          </>
        )}

        {filtered.length === 0 && harnesses.length === 0 ? (
          <div className={styles.empty}>
            <p>{chinese ? '没有找到匹配的集成。' : 'No integrations match your search.'}</p>
            <button className={styles.resetButton} onClick={() => setSearch('')}>
              {chinese ? '清空搜索' : 'Clear search'}
            </button>
          </div>
        ) : (
          <div className={styles.groups}>
            {groupByCategory(
              rest.map((i) => (i.type === 'community' ? {...i, category: 'community'} : i)),
            ).map(([category, items]) => (
              <section key={category} className={styles.group}>
                <h3 className={styles.groupTitle}>
                  {(chinese ? CATEGORY_LABELS_ZH[category] : CATEGORY_LABELS[category]) ?? category}
                  <span className={styles.groupCount}>{items.length}</span>
                </h3>
                <div className={styles.compactGrid}>
                  {items.map((integration) => (
                    <IntegrationCard
                      key={integration.id}
                      integration={integration}
                      changelogSlug={changelogSlugs.get(integration.id)}
                    />
                  ))}
                </div>
              </section>
            ))}
          </div>
        )}

        <div className={styles.submitBanner}>
          <div className={styles.submitBannerContent}>
            <h2 className={styles.submitBannerTitle}>{chinese ? '使用 MemoraNexus 构建了集成？' : 'Built something with MemoraNexus?'}</h2>
            <p className={styles.submitBannerText}>
              {chinese ? '欢迎向社区分享。提交包含集成链接的 issue，即可申请加入集成列表。' : 'Share your integration with the community. Open an issue with a link to it and we will add it to the integrations list.'}
            </p>
            <Link
              href={SUBMIT_INTEGRATION_URL}
              className={styles.submitButton}
              target="_blank"
              rel="noopener noreferrer">
              {chinese ? '提交集成 →' : 'Submit an integration →'}
            </Link>
          </div>
        </div>
      </div>
    </Layout>
  );
}
