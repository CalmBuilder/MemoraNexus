import {themes as prismThemes} from 'prism-react-renderer';
import type {Config} from '@docusaurus/types';
import type * as Preset from '@docusaurus/preset-classic';

const umamiUrl = process.env.UMAMI_URL;
const umamiWebsiteId = process.env.UMAMI_WEBSITE_ID;

// Announcement bar - supports HTML for links
// Set to empty string '' to hide the bar
//
// This is the highest-traffic strip on the site (~45k impressions/month), so it
// points at the thing we want people to do, not off-site. The paper used to live
// here and now sits in the homepage hero, which is where a visitor who wants
// evidence is already looking.
// Path prefix the site is served under (see `baseUrl` below). Raw HTML strings
// in this file are not rewritten by Docusaurus, so internal links in them are
// built with this prefix.
// The default is a standalone local documentation site.
const BASE_URL = (process.env.DOCS_BASE_URL || '/').replace(/\/?$/, '/');

// Where the site is published (see `url` below).
const SITE_URL = (process.env.DOCS_SITE_URL || 'http://localhost:3000').replace(/\/$/, '');
// The site's own pages, as an absolute URL prefix.
const SITE_ROOT = `${SITE_URL}${BASE_URL.replace(/\/$/, '')}`;
// Served under a path prefix, the site is a section of the main website at
// SITE_URL, so the header and footer link back to it. Served at the root, it
// is its own site and the main website is the company's.
const EMBEDDED = BASE_URL !== '/';
const MAIN_SITE_URL = SITE_URL;
// A hosted app is optional and has no default address.
const APP_URL = (process.env.DOCS_APP_URL || '').replace(/\/$/, '');

// Markdown links written as absolute URLs to this site point at wherever it is
// published now, so a build for another host or prefix doesn't send readers to
// the published site (or to its old address). Only link targets change; URLs in
// code blocks and prose stay.
const PUBLISHED_SITE_ROOT = 'http://localhost:3000';
function rewriteSelfLinks(content: string): string {
  let out = content
    .replace(/\]\(https:\/\/memoranexus\.vectorize\.io(?=[/)#?\s])/g, `](${SITE_ROOT}`)
    .replace(/href="https:\/\/memoranexus\.vectorize\.io(?=[/"#?])/g, `href="${SITE_ROOT}`);
  if (SITE_ROOT !== PUBLISHED_SITE_ROOT) {
    out = out
      .replace(/\]\(https:\/\/memoranexus\.ai\/oss(?=[/)#?\s])/g, `](${SITE_ROOT}`)
      .replace(/href="https:\/\/memoranexus\.ai\/oss(?=[/"#?])/g, `href="${SITE_ROOT}`);
  }
  return out;
}

const config: Config = {
  title: 'MemoraNexus',
  tagline: 'Enterprise Unified Memory Engine — Remember. Reflect. Evolve.',
  favicon: 'img/memoranexus-mark.svg',

  future: {
    v4: true,
    // Docusaurus Faster, opted in one flag at a time. The full `true` preset
    // does not work here: both the SWC JS minifier and the SSG worker threads
    // crash while rendering /api-reference (Redoc needs a `Prism` global that
    // neither setup provides). Everything else is safe and roughly halves the
    // cold build.
    experimental_faster: {
      swcJsLoader: true,
      swcJsMinimizer: false, // breaks Redoc SSG: "ReferenceError: Prism is not defined"
      swcHtmlMinimizer: false,
      lightningCssMinimizer: true,
      mdxCrossCompilerCache: true,
      rspackBundler: true,
      // Off in light dev mode: restoring the cache loads every page it holds
      // back into memory, and pages there compile on demand anyway.
      rspackPersistentCache: process.env.DOCS_LIGHT !== 'true',
      ssgWorkerThreads: false, // same Redoc SSG failure on /api-reference
    },
  },

  markdown: {
    mermaid: true,
    preprocessor: ({fileContent}) => rewriteSelfLinks(fileContent),
  },

  // Where the site is published. Overridable so the same source can be built
  // for another host or under a path prefix (e.g. DOCS_BASE_URL=/oss/); the
  // defaults are the current site.
  url: SITE_URL,
  baseUrl: BASE_URL,

  customFields: {
    appUrl: APP_URL,
    mainSiteUrl: MAIN_SITE_URL,
  },

  organizationName: process.env.DOCS_GITHUB_ORG || 'CalmBuilder',
  projectName: 'MemoraNexus',
  trailingSlash: false,

  onBrokenLinks: 'throw',
  onBrokenAnchors: 'throw',

  i18n: {
    // The original sources remain English. Explicitly enable translations for
    // the default Chinese locale so i18n/zh-CN can override them without
    // duplicating every historical article and version.
    defaultLocale: 'zh-CN',
    locales: ['zh-CN', 'en'],
    localeConfigs: {
      'zh-CN': {label: '简体中文', translate: true},
      en: {label: 'English', translate: false},
    },
  },

  headTags: [
    {
      tagName: 'link',
      attributes: {
        rel: 'preconnect',
        href: 'https://fonts.googleapis.com',
      },
    },
    {
      tagName: 'link',
      attributes: {
        rel: 'preconnect',
        href: 'https://fonts.gstatic.com',
        crossorigin: 'anonymous',
      },
    },
    {
      tagName: 'link',
      attributes: {
        rel: 'stylesheet',
        href: 'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&family=Space+Grotesk:wght@500;600;700&display=swap',
        media: 'print',
        onload: "this.media='all'",
      },
    },
  ],

  scripts: [
    ...(umamiUrl && umamiWebsiteId
      ? [
          {
            src: `${umamiUrl}/script.js`,
            async: true,
            defer: true,
            'data-website-id': umamiWebsiteId,
          },
        ]
      : []),
  ],

  presets: [
    [
      'classic',
      {
        docs: {
          sidebarPath: './sidebars.ts',
          routeBasePath: '/',
          // The sidebar already shows where a page sits, and every doc opens
          // with its own H1 — the trail only repeated both.
          // src/theme/DocBreadcrumbs still renders: the original component
          // returns null on this flag, and the wrapper carries the skill banner.
          breadcrumbs: false,
          // The current docs describe MemoraNexus 1.0.0. The numbered snapshots
          // were inherited from the upstream project and remain available as
          // historical references, not previous MemoraNexus releases.
          lastVersion: 'current',
          onlyIncludeVersions: (() => {
            let released: string[] = [];
            try {
              released = require('./versions.json') as string[];
            } catch {
              // The current version still works without historical snapshots.
            }
            return ['current', ...released];
          })(),
          // Label upstream snapshots clearly in the version selector.
          versions: (() => {
            const config: Record<string, {badge: boolean; label: string}> = {
              current: {badge: false, label: '1.0.0'},
            };
            try {
              const versions = require('./versions.json') as string[];
              versions.forEach((v: string) => {
                config[v] = {badge: false, label: `${v} (upstream archive)`};
              });
            } catch {
              // No versions yet
            }
            return config;
          })(),
        },
        blog: {
          showReadingTime: true,
          blogTitle: 'MemoraNexus Blog',
          blogDescription: 'Updates, insights, and deep dives into agent memory',
          postsPerPage: 'ALL',
          blogSidebarCount: 0,
        },
        theme: {
          customCss: './src/css/custom.css',
        },
      } satisfies Preset.Options,
    ],
    [
      'redocusaurus',
      {
        specs: [
          {
            id: 'memoranexus-api',
            spec: 'static/openapi.json',
            route: '/api-reference',
            url: '/openapi.json',
          },
        ],
        theme: {
          primaryColor: '#0074d9',
          sidebar: {
            backgroundColor: '#09090b',
          },
          rightPanel: {
            backgroundColor: '#18181b',
          },
          typography: {
            fontSize: '15px',
            fontFamily: "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif",
            headings: {
              fontFamily: "'Space Grotesk', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif",
            },
            code: {
              fontFamily: "'JetBrains Mono', 'Fira Code', 'SF Mono', Monaco, Consolas, monospace",
              fontSize: '13px',
            },
          },
        },
        config: {
          scrollYOffset: 60,
          nativeScrollbars: true,
          expandSingleSchemaField: true,
          expandResponses: '200,201',
        },
      },
    ],
  ],

  plugins: [
    // Local dev only: compile a page when it is first opened (start-docs.sh).
    ...(process.env.DOCS_LIGHT === 'true' ? ['./plugins/dev-light'] : []),
    // Fetches the repo's star count at build time for the navbar and the
    // homepage hero.
    './plugins/github-stars',
    // Indexes src/pages/changelog/integrations/*.md at build time so the
    // Integrations Hub knows which integrations have a changelog page.
    './plugins/integration-changelogs',
    // Redirects from the old URLs of renamed docs pages.
    './plugins/renamed-docs',
    [
      '@docusaurus/plugin-content-docs',
      {
        id: 'integrations',
        path: './docs-integrations',
        routeBasePath: 'sdks/integrations',
        breadcrumbs: false, // as above — its own docs plugin, its own flag
        // Unversioned plugin: gives the integration pages a sidebar generated
        // from src/data/integrations.json without versioning them.
        sidebarPath: './sidebars-integrations.ts',
      },
    ],
    [
      '@docusaurus/plugin-content-blog',
      {
        id: 'guides',
        routeBasePath: 'guides',
        path: './guides',
        showReadingTime: true,
        postsPerPage: 'ALL',
        blogSidebarCount: 0,
        blogTitle: 'Guides',
        blogDescription: 'In-depth guides for AI memory and agent development',
        feedOptions: {type: []},
        onUntruncatedBlogPosts: 'ignore',
      },
    ],
  ],

  themes: [
    '@docusaurus/theme-mermaid',
    [
      '@easyops-cn/docusaurus-search-local',
      {
        hashed: true,
        language: ['en', 'zh'],
        docsRouteBasePath: '/',
        indexBlog: true,
        blogRouteBasePath: '/blog',
        highlightSearchTermsOnTargetPage: false,
        // The search field lives in the docs sidebar (see
        // src/theme/DocSidebar/Desktop/Content), so its results panel opens to
        // the right of the field. Autodetection would infer "right" from the
        // navbar and push the panel off the left of the window.
        searchBarPosition: 'left',
      },
    ],
  ],

  themeConfig: {
    image: 'img/social-card-brand.png',
    // Fallback for pages with no description of their own; a page's own one wins.
    metadata: [
      {name: 'description', content: 'MemoraNexus is an enterprise unified memory engine for AI applications and agents.'},
    ],
    colorMode: {
      defaultMode: 'dark',
      respectPrefersColorScheme: true,
    },
    navbar: {
      logo: {
        alt: 'MemoraNexus Logo',
        src: 'img/memoranexus-logo.svg',
        style: { height: '32px' },
        // Under a prefix the logo is the main site's, so it goes to its home.
        ...(EMBEDDED ? {href: MAIN_SITE_URL, target: '_self'} : {}),
      },
      items: [
        {
          type: 'localeDropdown',
          position: 'right',
        },
        {
          type: 'doc',
          docId: 'developer/index',
          position: 'left',
          label: 'Docs',
          className: 'navbar-item-developer',
        },
        // Sits directly after "Docs": the version only ever qualifies the docs,
        // so it reads as part of that item rather than as a sixth destination.
        {
          type: 'docsVersionDropdown',
          position: 'left',
          className: 'navbar-item-version',
        },
        {
          to: '/integrations',
          position: 'left',
          label: 'Integrations',
          className: 'navbar-item-integrations',
        },
        {
          to: '/changelog',
          position: 'left',
          label: 'Changelog',
          className: 'navbar-item-changelog',
        },
        {
          type: 'dropdown',
          label: 'Resources',
          position: 'left',
          className: 'navbar-item-resources',
          items: [
            {
              to: '/templates',
              label: 'Bank Templates Hub',
              customProps: { icon: 'lu-layout-template' },
            },
            {
              to: '/best-practices',
              label: 'Best Practices',
              customProps: { icon: 'lu-star' },
            },
            {
              to: '/faq',
              label: 'FAQ',
              customProps: { icon: 'lu-circle-help' },
            },
            {
              to: '/cookbook',
              label: 'Cookbook',
              customProps: { icon: 'lu-book' },
            },
            {
              to: '/blog',
              label: 'Blog',
              customProps: { icon: 'lu-rss' },
            },
            {
              to: '/api-reference',
              label: 'API Reference',
              customProps: { icon: 'lu-book-open' },
            },
            {
              href: 'https://arxiv.org/abs/2512.12818',
              label: 'Paper',
              customProps: { icon: 'lu-file-text' },
            },
          ],
        },
        // Rendered last on the right (after the color-mode toggle) by
        // src/theme/Navbar/Content — the only call to action up there.
        ...(APP_URL ? [{
          href: APP_URL,
          position: 'right' as const,
          label: 'Open console',
          className: 'navbar-item-signup',
        }] : []),
      ],
    },
    footer: {
      // Not 'dark': that paints a slab in the theme's dark palette regardless
      // of the active theme, so on a light page the footer arrived as a black
      // block. It now continues the page and is separated by a rule alone
      // (custom.css).
      style: 'light',
      links: [
        {
          title: 'Documentation',
          items: [
            {
              label: 'Introduction',
              to: '/',
            },
            {
              label: 'Developer Guide',
              to: '/developer/installation',
            },
            {
              label: 'Clients & Integrations',
              to: '/sdks/python',
            },
            {
              label: 'API Reference',
              to: '/api-reference/',
            },
          ],
        },
        {
          title: 'Resources',
          items: [
            {
              label: 'Cookbook',
              to: '/cookbook',
            },
            {
              label: 'Changelog',
              to: '/changelog',
            },
            {
              label: 'Guides',
              to: '/guides',
            },
          ],
        },
      ],
      copyright: `Copyright © ${new Date().getFullYear()} MemoraNexus contributors`,
    },
    prism: {
      theme: prismThemes.github,
      darkTheme: prismThemes.dracula,
      additionalLanguages: ['bash', 'json', 'python', 'rust'],
    },
    mermaid: {
      theme: {
        light: 'base',
        dark: 'base',
      },
      options: {
        themeVariables: {
          // Gradient start (#0074d9 blue) for nodes
          primaryColor: '#0074d9',
          primaryTextColor: '#ffffff',
          primaryBorderColor: '#005db0',
          // Gradient end (#009296 teal) for edges/clusters
          secondaryColor: '#009296',
          secondaryTextColor: '#ffffff',
          secondaryBorderColor: '#007a7d',
          // Tertiary
          tertiaryColor: '#e6f7f8',
          tertiaryTextColor: '#1e293b',
          // Lines and edges - gradient end color
          lineColor: '#009296',
          // Text
          textColor: '#1e293b',
          // Node specific - gradient start
          nodeBkg: '#0074d9',
          nodeTextColor: '#ffffff',
          nodeBorder: '#005db0',
          // Main background
          mainBkg: '#0074d9',
          // Clusters/subgraphs - gradient end
          clusterBkg: 'rgba(0, 146, 150, 0.08)',
          clusterBorder: '#009296',
          // Labels
          edgeLabelBackground: 'transparent',
          labelBackground: 'transparent',
          // Font - Inter to match body text
          fontFamily: "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif",
        },
      },
    },
  } satisfies Preset.ThemeConfig,
};

export default config;
