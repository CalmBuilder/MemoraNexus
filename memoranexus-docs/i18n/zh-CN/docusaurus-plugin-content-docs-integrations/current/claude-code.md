---
sidebar_position: 5
title: "Claude Code 持久记忆 | MemoraNexus 集成"
description: "了解 Claude Code 的项目记忆接入方式和旧插件迁移限制。"
---

> **软件包状态：**[GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 包含 Python wheel 和源码包。本项目尚未配置可信的公开 PyPI 或 npm 仓库。使用包管理器安装示例可能需要自行配置可信软件源，或在本地构建产物并准备其依赖。在受支持的 Linux 系统上，可在源码仓库根目录运行 `./app.sh start` 启动服务。各集成的可用性仍需分别验证。

> **部署说明：**本项目尚未配置托管云服务、注册页面、公开软件包仓库或托管模型端点。下文如果涉及云服务注册、价格、托管 API 密钥或插件目录发布，应视为尚未验证的历史流程。请使用自行管理的服务和凭证。

# Claude Code {#claude-code}

:::warning 旧插件已停用，请使用 Coding Agents 插件
独立的 **Claude Code 插件**已由 [Coding Agents 插件](/sdks/integrations/coding-agents)取代。后者使用同一个包支持 Claude Code、Codex、opencode、Kilo、Cursor、Copilot、Grok、Antigravity、Devin、Cline 等命令行智能体，并让它们按代码仓库共享记忆库，而不是为每个智能体分别建立记忆库。

旧集成已停止维护，不再更新。上游提供的切换命令如下；由于本项目尚未配置可信的公开 npm 仓库，运行前需要先准备可用的软件源或本地构建产物：

```bash
cd /path/to/your/repo
npx @memoranexus/coding-agents install claude-code --import-conversations
```

迁移涉及以下内容：

**服务器连接配置：**如果没有通过 `--server` 指定模式，而且新插件尚未配置服务器，安装器会尝试读取旧的 `~/.memoranexus/claude-code.json` 并继承其中的连接信息。新插件已有配置时会保留已有配置；也可通过 `--server` 明确选择连接方式。请在安装后检查实际地址和认证配置。

**对话记录：**`--import-conversations` 会从本地对话记录中重新导入当前仓库的会话，作为新文档，而不是从旧记忆库复制。旧库默认由多个项目共享，文档只记录会话 ID，因此需要借助本地记录判断哪些会话属于当前仓库。请在隔离环境验证导入结果，且注意可能产生模型费用。

**其他设置不会自动迁移：**旧的 `recall*`、`retain*`、任务说明和记忆库命名选项对应的是旧处理流程。新方案按代码仓库建库，供不同智能体共享。更多限制参见[从各智能体独立插件迁移](/sdks/integrations/coding-agents#migrating-from-the-per-agent-plugins)。
:::

[查看更新日志 →](/changelog/integrations/claude-code)
