import React, {type ReactNode} from 'react';
import DocItemContent from '@theme-original/DocItem/Content';
import type DocItemContentType from '@theme/DocItem/Content';
import type { WrapperProps } from '@docusaurus/types';
import {useDoc} from '@docusaurus/plugin-content-docs/client';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';

type Props = WrapperProps<typeof DocItemContentType>;

export default function DocItemContentWrapper(props: Props): ReactNode {
  const {metadata} = useDoc();
  const chinese = useDocusaurusContext().i18n.currentLocale === 'zh-CN';
  const englishFallback = chinese && !metadata.source.includes('/i18n/zh-CN/');
  const content = <DocItemContent {...props} />;
  // Tell screen readers which language to use when an untranslated page falls
  // back to the English source inside the Chinese site.
  return englishFallback ? <div lang="en">{content}</div> : content;
}
