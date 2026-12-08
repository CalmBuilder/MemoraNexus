---
sidebar_position: 20
title: "OpenCode 持久记忆 | MemoraNexus 集成"
description: "了解如何为 OpenCode 接入 MemoraNexus 项目记忆，以及旧插件的迁移限制。"
---

> **软件包状态：**[GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 包含 Python wheel 和源码包。本项目尚未配置可信的公开 PyPI 或 npm 仓库。使用包管理器安装示例可能需要自行配置可信软件源，或在本地构建产物并准备其依赖。在受支持的 Linux 系统上，可在源码仓库根目录运行 `./app.sh start` 启动服务。各集成的可用性仍需分别验证。

# OpenCode {#opencode}

:::warning 旧插件已停用，请使用 Coding Agents 插件
独立的 **opencode 插件**已由 [Coding Agents 插件](/sdks/integrations/coding-agents)取代。后者使用同一个包支持 Claude Code、Codex、opencode、Kilo、Cursor、Copilot、Grok、Antigravity、Devin、Cline 等命令行智能体，并让它们按代码仓库共享记忆库，而不是为每个智能体分别建立记忆库。

旧集成已停止维护，不再更新。上游提供的切换命令如下；由于本项目尚未配置可信的公开 npm 仓库，运行前需要先准备可用的软件源或本地构建产物：

```bash
cd /path/to/your/repo
npx @memoranexus/coding-agents install opencode
```

**记忆不会自动迁移。**新旧插件使用的记忆库范围不同，而旧智能体的历史记录保存在内部数据库中，无法直接导入。详情参见[从各智能体独立插件迁移](/sdks/integrations/coding-agents#migrating-from-the-per-agent-plugins)。
:::

[查看更新日志 →](/changelog/integrations/opencode)
