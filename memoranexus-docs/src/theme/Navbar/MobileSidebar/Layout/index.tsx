import React, {version, type ReactNode, useEffect, useRef} from 'react';
import clsx from 'clsx';
import {useLocation} from '@docusaurus/router';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import {useNavbarMobileSidebar, useNavbarSecondaryMenu} from '@docusaurus/theme-common/internal';
import {ThemeClassNames} from '@docusaurus/theme-common';
import SearchBar from '@theme/SearchBar';
import type {Props} from '@theme/Navbar/MobileSidebar/Layout';
import searchStyles from '@site/src/theme/DocSidebar/Desktop/Content/styles.module.css';

// TODO Docusaurus v4: remove temporary inert workaround
//  See https://github.com/facebook/react/issues/17157
//  See https://github.com/radix-ui/themes/pull/509
function inertProps(inert: boolean) {
  const isBeforeReact19 = parseInt(version!.split('.')[0]!, 10) < 19;
  if (isBeforeReact19) {
    // React <19 requires the empty-string DOM attribute, while React 19's
    // TypeScript definitions describe the same property as a boolean.
    return {inert: (inert ? '' : undefined) as unknown as boolean | undefined};
  }
  return {inert};
}

function NavbarMobileSidebarPanel({
  children,
  inert,
}: {
  children: ReactNode;
  inert: boolean;
}) {
  return (
    <div
      className={clsx(
        ThemeClassNames.layout.navbar.mobileSidebar.panel,
        'navbar-sidebar__item menu',
      )}
      {...inertProps(inert)}>
      {children}
    </div>
  );
}

export default function NavbarMobileSidebarLayout({
  header,
  primaryMenu,
  secondaryMenu,
}: Props): ReactNode {
  const {shown: secondaryMenuShown} = useNavbarSecondaryMenu();
  const mobileSidebar = useNavbarMobileSidebar();
  const location = useLocation();
  const currentLocation = `${location.pathname}${location.search}${location.hash}`;
  const previousLocation = useRef(currentLocation);
  const chinese = useDocusaurusContext().i18n.currentLocale === 'zh-CN';
  const searchRef = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const input = searchRef.current?.querySelector('input');
    if (input) input.placeholder = chinese ? '搜索文档' : 'Search docs';
  }, [chinese]);
  useEffect(() => {
    if (previousLocation.current !== currentLocation && mobileSidebar.shown) {
      mobileSidebar.toggle();
    }
    previousLocation.current = currentLocation;
  }, [currentLocation, mobileSidebar]);
  return (
    <div
      className={clsx(
        ThemeClassNames.layout.navbar.mobileSidebar.container,
        'navbar-sidebar',
      )}>
      {header}
      <div className={searchStyles.sidebarSearch} ref={searchRef}>
        <SearchBar />
      </div>
      <div
        className={clsx('navbar-sidebar__items', {
          'navbar-sidebar__items--show-secondary': secondaryMenuShown,
        })}>
        <NavbarMobileSidebarPanel inert={secondaryMenuShown}>
          {primaryMenu}
        </NavbarMobileSidebarPanel>
        <NavbarMobileSidebarPanel inert={!secondaryMenuShown}>
          {secondaryMenu}
        </NavbarMobileSidebarPanel>
      </div>
    </div>
  );
}
