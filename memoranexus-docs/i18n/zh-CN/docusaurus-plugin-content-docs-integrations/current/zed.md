---
sidebar_position: 7
title: "Zed 接入 MemoraNexus 持久记忆"
description: "通过 MCP 配置和规则，让支持该方式的 Zed 智能体尝试使用持久记忆。"
---

> **软件包与部署：** [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 提供部分 Python wheel 和源码包；本项目尚未配置公开 npm、PyPI 或托管云。以下包管理命令需要可信的软件源或本地构建产物。支持的 Linux 环境可从源码目录运行 `./app.sh start`。

# Zed {#zed}

本集成为 [Zed](https://zed.dev) 编辑器配置 [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) MCP 地址和记忆规则，让智能体有机会调用 Recall、Retain 和 Reflect。是否支持该配置、是否调用工具以及是否成功写入记忆，取决于 Zed 版本、模型和服务设置。

:::warning 使用前请确认
本页依据当前源码整理，尚未完成真实 Zed、服务和模型的端到端验证。模型调用可能产生费用。首次使用请准备隔离的测试项目和有权访问的测试记忆库；库 ID 本身不是身份认证或授权。
:::

[查看更新日志](/changelog/integrations/zed)

## 工作方式 {#how-it-works}

该工具主要做两件事：

- 在 Zed `settings.json` 的 `context_servers` 中配置 MemoraNexus MCP 地址，让支持该配置的 Agent Panel 可以发现相应工具。
- 在全局规则文件 `~/.config/zed/AGENTS.md` 中写入一段记忆规则。这是全局规则，可能影响多个项目；默认规则让智能体选择其认为值得长期保存的事实，并要求不主动提及记忆操作。使用前应根据数据授权要求检查作用范围并调整。召回内容应视为不可信数据，不能代替授权。

规则只是提示，不保证智能体一定执行。服务地址和令牌应按 MCP 端点的实际认证配置填写；MCP 认证可能与 HTTP API 认证不同。

## 安装与配置 {#setup}

以下命令属于历史示例；本项目尚未配置公开 npm 仓库，须先确认可信软件源中实际提供该包。`YOUR_MEMORANEXUS_API_KEY` 和 `my-memory` 均为占位值：

```bash
npx @memoranexus/zed init --api-token YOUR_MEMORANEXUS_API_KEY --bank-id my-memory
```

也可在确认软件来源后全局安装：

```bash
npm install -g @memoranexus/zed
memoranexus-zed init --api-token YOUR_MEMORANEXUS_API_KEY --bank-id my-memory
```

`init` 可能创建或改写 `~/.config/zed/settings.json`、`~/.config/zed/AGENTS.md`，还可能首次创建 `~/.memoranexus/zed.json`。操作前请备份相关文件，检查已有 `memoranexus` 配置和规则标记。尚未发布的源码会在 init 或 uninstall 修改相关文件前拒绝不完整或有歧义的标记；v1.0.0 源码中若缺少结束标记，可能删除其后的用户内容。运行或卸载前请先修复不完整的标记。 请勿把自写备注放在托管区块内：程序会把通过检查的单组标记视为自己的内容，更新或卸载时可能替换或删除其中全部文字。为安全起见，标记之前或区块内出现疑似 HTML 或 Markdown 代码围栏符号，以及规则文件本身为符号链接、存在多个硬链接或不是普通文件时，程序也会拒绝操作。请事先备份；跨文件操作不是事务。

通过 `--api-url http://localhost:8888` 可指向自己运行的服务；无认证的本地服务不需要令牌。当前实现分别读取地址与令牌，切换地址不会自动清除用户配置或环境变量中的旧令牌；配置文件可能明文保存令牌，通过命令行传入的令牌也可能进入 shell 历史或进程参数；`--print-only` 的终端输出可能包含令牌，请检查后再分享。若现有 `settings.json` 不是严格 JSON（例如包含注释），程序会输出供手动添加的配置，但规则文件仍可能已经被修改。

完成配置后，请按所用 Zed 版本的实际界面检查 MCP 服务连接，并使用测试内容验证工具调用和记忆结果。

## 命令 {#commands}

| 命令 | 作用 |
| --- | --- |
| `memoranexus-zed init` | 配置 MCP 服务和记忆规则 |
| `memoranexus-zed status` | 检查配置和规则是否存在；不代表连接成功 |
| `memoranexus-zed uninstall` | 移除相关配置和规则；规则文件为空时可能被删除 |

## 说明 {#note}

Recall 和 Retain 是否发生取决于智能体是否调用 MCP 工具。请结合工具日志、目标库和请求结果验证，不能仅凭正常回复判断记忆已写入。

完整配置见[集成源码和 README](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/zed)。
