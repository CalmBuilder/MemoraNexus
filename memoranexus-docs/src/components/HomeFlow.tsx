import React, {type ReactNode} from 'react';
import Link from '@docusaurus/Link';
import {useBaseUrlUtils} from '@docusaurus/useBaseUrl';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import {SiPostgresql} from 'react-icons/si';
import {LuArrowRight} from 'react-icons/lu';
import styles from './HomeFlow.module.css';

/**
 * The one-glance version of how MemoraNexus is used, and the homepage's router.
 *
 * It exists because three kinds of visitor arrive on this page wanting
 * different answers to the same question: someone running a coding agent wants
 * to know it plugs into the tool they already use, someone running a personal
 * assistant wants the plugin for it, someone building an app wants the SDK. The
 * interactive figure further down explains the pipeline, which is the second
 * question, not the first.
 *
 * Each card opens on hover and shows what that path actually looks like: the
 * benchmark for coding agents, a remembered exchange for assistants, three
 * calls for an app. An earlier version did this on scroll — pinning the section
 * and advancing a step at a time — which looked good and read badly, because
 * taking the scroll away from someone on a docs site is a toll rather than a
 * feature. Hover costs the reader nothing and skips nothing: it is their
 * pointer, their timing, and the page still scrolls at the speed they expect.
 *
 * It is CSS only (`:hover`, plus `:focus-within` so a keyboard gets the same
 * thing). Where there is no pointer — touch, and any narrow screen — every card
 * is simply open, because a reveal nobody can trigger is content nobody can
 * read.
 *
 * The memory bank is drawn INSIDE the MemoraNexus boundary, not as a third stage
 * beside it: an earlier version put it in its own box on the right, which read
 * as a separate product you had to bring yourself. What actually sits outside
 * is the database, so Postgres is the thing on the right-hand end.
 *
 * Logos come from static/img/icons — the same set the integrations hub uses.
 */
const AGENTS = [
  {label: 'Claude Code', src: '/img/icons/claude-code.png'},
  {label: 'Cursor', src: '/img/icons/cursor.svg'},
  {label: 'Codex', src: '/img/icons/codex.svg'},
  {label: 'Copilot', src: '/img/icons/github-copilot.svg'},
  {label: 'Gemini CLI', src: '/img/icons/gemini.svg'},
  {label: 'opencode', src: '/img/icons/opencode.png'},
];

/* The second arrival: someone who runs a personal assistant and wants it to
   remember. These are separate products with separate install paths, so each
   logo is its own link — one card-wide destination would send half of them to
   the wrong page. Two names and two arrows, nothing else: this card is a
   signpost, and the page it points at does the explaining. */
const ASSISTANTS = [
  {label: 'Hermes', src: '/img/icons/hermes.png', to: '/sdks/integrations/hermes'},
  {label: 'OpenClaw', src: '/img/icons/openclaw.svg', to: '/sdks/integrations/openclaw'},
];

const CLIENTS = [
  {label: 'Python', src: '/img/icons/python.svg'},
  {label: 'TypeScript', src: '/img/icons/typescript.png'},
  {label: 'Go', src: '/img/icons/golang.png'},
  {label: 'MCP', src: '/img/icons/mcp.png'},
];

function Icons({items}: {items: {label: string; src: string}[]}): ReactNode {
  const {withBaseUrl} = useBaseUrlUtils();
  return (
    <div className={styles.icons}>
      {items.map((i) => (
        <img key={i.label} src={withBaseUrl(i.src)} alt={i.label} title={i.label} loading="lazy" />
      ))}
    </div>
  );
}

export default function HomeFlow(): ReactNode {
  const {withBaseUrl} = useBaseUrlUtils();
  const chinese = useDocusaurusContext().i18n.currentLocale === 'zh-CN';
  return (
    <div className={styles.flow}>
      <div className={styles.sources}>
        <Link className={styles.source} to="/sdks/integrations/coding-agents">
          <span className={styles.sourceLabel}>{chinese ? '编码智能体' : 'Coding agents'}</span>
          <Icons items={AGENTS} />
          <span className={styles.sourceNote}>
            {chinese ? '连接多种编码工具' : 'Connect coding tools'}
            <LuArrowRight size={13} />
          </span>

          <div className={styles.reveal}>
            <div>
              <span className={styles.revealNote}>
                {chinese ? '为编码智能体提供共享的项目背景写入与召回能力。' : 'Give coding agents a shared place to retain and recall project context.'}
              </span>
            </div>
          </div>
        </Link>

        <div className={styles.source}>
          <span className={styles.sourceLabel}>{chinese ? '个人智能体' : 'Personal agents'}</span>
          <div className={styles.assistants}>
            {ASSISTANTS.map((a) => (
              <Link key={a.label} className={styles.assistant} to={a.to}>
                <img src={withBaseUrl(a.src)} alt="" loading="lazy" />
                {a.label}
                <LuArrowRight size={12} />
              </Link>
            ))}
          </div>

          {/* What having memory sounds like, rather than a description of it.
              Invented, and obviously so — it is an illustration, not a claim. */}
          <div className={styles.reveal}>
            <div>
              <div className={styles.chat}>
                <span className={styles.ask}>{chinese ? '里斯本旅行最后怎么安排的？' : 'Where did we land on the Lisbon trip?'}</span>
                <span className={styles.reply}>
                  {chinese ? '你定了 5 月 12 日至 19 日，希望避开电车排队，并让我记住 Cais do Sodré 附近的两家海鲜餐厅。' : 'You settled on 12–19 May, said you wanted to skip the tram queues, and asked me to hold the two seafood places near Cais do Sodré.'}
                </span>
              </div>
            </div>
          </div>
        </div>

        <Link className={styles.source} to="/developer/api/quickstart">
          <span className={styles.sourceLabel}>{chinese ? '你的应用' : 'Your apps'}</span>
          <Icons items={CLIENTS} />
          <span className={styles.sourceNote}>
            {chinese ? '通过 SDK、MCP 或 HTTP 接入' : 'SDKs, MCP or plain HTTP'}
            <LuArrowRight size={13} />
          </span>

          <div className={styles.reveal}>
            <div>
              <pre className={styles.code}>
                <code>
                  {chinese ? `await client.retain(bank, transcript)
await client.recall(bank, "她更喜欢什么？")
await client.reflect(bank, "是否应该建议使用 Vue？")` : `await client.retain(bank, transcript)
await client.recall(bank, "what does she prefer?")
await client.reflect(bank, "should I suggest Vue?")`}
                </code>
              </pre>
              <span className={styles.revealNote}>
                {chinese ? '三个方法背后完成事实提取、实体关联、多路检索和重排序。' : 'Three methods. Extraction, entity linking, four-way retrieval and reranking happen behind them.'}
              </span>
            </div>
          </div>
        </Link>
      </div>

      <div className={styles.connector} aria-hidden="true" />

      <div className={styles.core}>
        <span className={styles.coreName}>MemoraNexus</span>

        <div className={styles.ops}>
          <span><code>retain</code> {chinese ? '写入记忆' : 'store what happened'}</span>
          <span><code>recall</code> {chinese ? '检索记忆' : 'search it back'}</span>
          <span><code>reflect</code> {chinese ? '基于记忆推理' : 'reason over it'}</span>
        </div>

        {/* Inside the boundary: the bank is what MemoraNexus builds, not a
            component you supply. */}
        <div className={styles.bank}>
          <span className={styles.bankName}>{chinese ? '记忆库' : 'Memory bank'}</span>
          <div className={styles.bankItems}>
            <span>{chinese ? '事实与实体' : 'Facts & entities'}</span>
            <span>{chinese ? '观察结果' : 'Observations'}</span>
            <span>{chinese ? '知识页面' : 'Pages'}</span>
          </div>
          <span className={styles.bankNote}>{chinese ? '按用户或智能体分别建立记忆库' : 'Separate banks per user or agent'}</span>
        </div>
      </div>

      <div className={styles.connector} aria-hidden="true" />

      <div className={styles.store}>
        <SiPostgresql className={styles.storeIcon} size={30} />
        <span className={styles.storeName}>Postgres</span>
        <span className={styles.storeNote}>{chinese ? '配合 pgvector' : 'with pgvector'}</span>

        <ul className={styles.options}>
          <li>
            {chinese ? '内嵌数据库' : 'Embedded'}
            <span>{chinese ? '按需在本地初始化' : 'initialized locally'}</span>
          </li>
          <li>
            {chinese ? '自有数据库' : 'Your own cluster'}
            <span>{chinese ? '配置数据库连接地址' : 'bring a connection string'}</span>
          </li>
        </ul>
      </div>
    </div>
  );
}
