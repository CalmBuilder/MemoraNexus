---
sidebar_position: 7
title: "GitHub Copilot CLI | MemoraNexus 接入"
description: "GitHub Copilot CLI 历史集成说明与当前 Coding Agents 源码。"
---

> **软件包说明：** [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 提供 Python 安装包和源代码压缩包。本项目尚未配置可信的公共 PyPI 或 npm 仓库。包管理器示例可能需要自行配置可信的软件源，或使用本地构建的制品及其依赖。在受支持的 Linux 系统上，可在源码目录运行 `./app.sh start` 启动服务。各个集成需要分别验证。

# GitHub Copilot CLI

:::warning 历史独立集成
历史文档中的独立 GitHub Copilot CLI 集成已退役。当前 [Coding Agents 插件](/sdks/integrations/coding-agents)源码包含 `copilot-cli` 适配器，相关代码位于 [`copilot-hook.ts`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/coding-agents/src/copilot-hook.ts)。

MemoraNexus 品牌的 npm 包尚未发布到已配置的公共仓库。请在隔离环境从源码构建，并先针对自己使用的客户端版本验证安装、权限和实际行为。源码中存在适配器，不代表自动写入和召回已经端到端验证。

不同范围的记忆库不会自动迁移。修改现有安装之前，请先备份其配置与数据，并核实支持的迁移方式。参见[迁移说明](/sdks/integrations/coding-agents#migrating-from-the-per-agent-plugins)。
:::

[查看更新日志 →](/changelog/integrations/copilot-cli)
