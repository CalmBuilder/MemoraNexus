import React, {type ReactNode} from 'react';
import Link from '@docusaurus/Link';
import clsx from 'clsx';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import {LuArrowRight} from 'react-icons/lu';
import MemoryConstellation from './MemoryConstellation';
import styles from './HomeHero.module.css';

/**
 * The first screen of local documentation.
 *
 * The site root is the docs Overview page, so until this existed the highest
 * traffic page on the site opened on prose: no claim, no number, no call to
 * action.
 *
 * It says three things and nothing else: what MemoraNexus is, the two things you
 * can do now, and what it actually looks like. The benchmarks used to live here
 * too; they are a section of their own below, because a band carrying both
 * charts ran past 900px and stopped reading as a hero at all.
 *
 * Everything is deliberately container-less apart from the graph — the
 * navbar and sidebar already supply all the chrome this page can carry. An
 * earlier draft had glowing cards behind an aurora and a promo pill, which read
 * as a landing-page template rather than an infrastructure project.
 *
 * The two paths are visually unequal on purpose: Cloud is the commercial
 * conversion and stays the one filled button; GitHub is social proof and sits
 * beside it as a ghost. They are also named apart — "Start free on Cloud" next
 * to "Start free with GitHub" made "GitHub" mean two different things.
 *
 * It lives in src/components rather than in the page body because the page is
 * versioned: production serves versioned_docs/version-0.10/developer/index.mdx.
 * A component keeps each version's include to one line.
 */
export default function HomeHero(): ReactNode {
  const chinese = useDocusaurusContext().i18n.currentLocale === 'zh-CN';
  return (
    <div className={clsx('hs-hero-band', styles.hero)}>
      <div className={styles.grid}>
        <div className={styles.copy}>
          <h1 className={styles.title}>
            MemoraNexus <span className={styles.titleAccent}>{chinese ? '记忆中枢' : 'Memory Engine'}</span>
          </h1>

          <p className={styles.subtitle}>
            {chinese ? '企业级统一智能记忆引擎 · 让记忆沉淀，让智能进化。' : 'Enterprise Unified Memory Engine. Remember. Reflect. Evolve.'}
          </p>

          <div className={styles.ctas}>
            <Link className={styles.primary} to="/developer/installation">
              {chinese ? '开始使用' : 'Get started'}
              <LuArrowRight size={16} />
            </Link>
            <Link className={styles.ghost} to="/api-reference">
              {chinese ? 'API 参考' : 'API reference'}
            </Link>
          </div>
        </div>

        {/* The band shows the product, not a chart. MemoraNexus is a server most
            people meet through an API, so the one thing the hero can say that
            prose cannot is that there is a UI, and that a bank is a graph you
            can actually look at — so it is the control plane's own graph view
            running here, hoverable, rather than a screenshot of it. */}
        <div className={styles.shot}>
          <MemoryConstellation />
        </div>
      </div>
    </div>
  );
}
