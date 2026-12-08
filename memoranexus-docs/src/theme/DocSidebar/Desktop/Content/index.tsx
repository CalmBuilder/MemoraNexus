import React, {type ReactNode, useEffect, useRef} from 'react';
import Content from '@theme-original/DocSidebar/Desktop/Content';
import type ContentType from '@theme/DocSidebar/Desktop/Content';
import type {WrapperProps} from '@docusaurus/types';
import SearchBar from '@theme/SearchBar';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';

import styles from './styles.module.css';

type Props = WrapperProps<typeof ContentType>;

/**
 * Give the sidebar-specific search field a localized, more specific
 * placeholder than the generic search control.
 */
function useSearchPlaceholder(text: string) {
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const input = containerRef.current?.querySelector('input');
    if (input) {
      input.placeholder = text;
    }
  }, [text]);

  return containerRef;
}

/**
 * Puts search at the top of the docs sidebar instead of in the navbar: it
 * belongs with the navigation it searches, and it buys back the navbar space
 * the search field used to occupy.
 *
 * It stays mounted in the navbar for pages with no sidebar (blog, galleries) —
 * custom.css hides that copy wherever this one renders, so exactly one search
 * field is on screen at a time.
 */
export default function ContentWrapper(props: Props): ReactNode {
  const chinese = useDocusaurusContext().i18n.currentLocale === 'zh-CN';
  const searchRef = useSearchPlaceholder(chinese ? '搜索文档' : 'Search docs');

  return (
    <>
      <div className={styles.sidebarSearch} ref={searchRef}>
        <SearchBar />
      </div>
      <Content {...props} />
    </>
  );
}
