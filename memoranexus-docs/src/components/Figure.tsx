import {useEffect, useRef, type Ref} from 'react';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import 'giotto/player';

declare module 'react' {
  namespace JSX {
    interface IntrinsicElements {
      'giotto-player': {doc?: string; src?: string; autoplay?: string; speed?: string; ref?: Ref<HTMLElement>};
    }
  }
}

const controlNames: Record<string, string> = {
  'Previous step': '上一步',
  'Next step': '下一步',
  Play: '播放',
  Pause: '暂停',
  Speed: '播放速度',
  'Full screen': '全屏',
  'Close (Esc)': '关闭全屏（Esc）',
};
const englishNames = Object.fromEntries(Object.entries(controlNames).map(([english, chinese]) => [chinese, english]));

/** An animated Giotto figure from memoranexus-docs/figures/*.json. */
export default function Figure({doc}: {doc: object}) {
  const player = useRef<HTMLElement>(null);
  const chinese = useDocusaurusContext().i18n.currentLocale === 'zh-CN';

  useEffect(() => {
    const root = player.current?.shadowRoot;
    const bar = root?.querySelector('.bar');
    if (!root || !bar) return;

    // Giotto recreates these buttons when the scene or play state changes.
    // Watch only the controls, not the frequently redrawn diagram SVG.
    const localize = () => {
      root.querySelectorAll<HTMLButtonElement>('button[title]').forEach((button) => {
        const english = englishNames[button.title] || button.title;
        const name = chinese ? controlNames[english] : english;
        if (name) {
          button.title = name;
          button.setAttribute('aria-label', name);
        }
      });
      bar.querySelectorAll<HTMLButtonElement>('button.tab').forEach((button) => {
        const label = button.firstChild;
        if (!label || label.nodeType !== Node.TEXT_NODE) return;
        const text = label.textContent || '';
        const match = chinese ? text.match(/^Scene (\d+)$/) : text.match(/^场景 (\d+)$/);
        if (match) label.textContent = chinese ? `场景 ${match[1]}` : `Scene ${match[1]}`;
      });
    };
    localize();
    const observer = new MutationObserver(localize);
    observer.observe(bar, {childList: true});
    return () => observer.disconnect();
  }, [chinese]);

  // A custom element gets React props as attributes, which are strings: the player parses this one.
  return <giotto-player ref={player} doc={JSON.stringify(doc)} />;
}
