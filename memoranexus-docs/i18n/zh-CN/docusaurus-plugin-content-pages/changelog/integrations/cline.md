---
hide_table_of_contents: true
---

import PageHero from '@site/src/components/PageHero';

<PageHero title="Cline 更新日志" subtitle="Cline 记忆集成历史记录。" />

本页保留上游历史记录。其版本与提交号不代表 MemoraNexus 已发布对应版本，也不能证明当前兼容性或提供安全保证。本项目尚未配置可信的公开 PyPI 或 npm 软件包仓库。

当前工作树没有独立的 `memoranexus-integrations/cline` 目录。[Coding Agents 源码](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/coding-agents/src/cline.ts)包含 Cline CLI 原生插件；这与历史文件钩子不是同一实现。本次审核未验证安装及与真实 Cline CLI 客户端的端到端运行。

← [返回主更新日志](/changelog)

## 0.2.0 {#020}

**历史功能**

- 上游记录描述了一个可通过 pip 安装的集成包，其中包含安装和运行 Cline 集成的 CLI。这不代表 MemoraNexus 软件包已经发布。历史贡献者：[@benfrank241](https://github.com/benfrank241)。上游短提交号：`36e31c675`。

## 0.1.0 {#010}

**历史功能**

- 上游项目增加了带可安装钩子的集成，目的是捕获任务生命周期和提示事件，并将其保存为记忆。历史贡献者：[@benfrank241](https://github.com/benfrank241)。上游短提交号：`66e58a23`。

以上短提交号仅供追溯，不链接至本项目历史。
