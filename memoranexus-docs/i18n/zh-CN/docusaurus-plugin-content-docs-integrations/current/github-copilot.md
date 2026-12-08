---
sidebar_position: 39
title: "GitHub Copilot 接入 MemoraNexus 持久记忆"
description: "通过 MCP 配置和项目规则，让支持该方式的 VS Code Copilot 尝试使用持久记忆。"
---

> **软件包与部署：** [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 提供部分 Python wheel 和源码包；本项目尚未配置公开 PyPI、npm 或托管云。以下包管理命令需要可信的软件源或本地构建产物。支持的 Linux 环境可从源码目录运行 `./app.sh start`。

> **API 令牌示例：** 只有服务启用了认证时，才需要将 `YOUR_API_TOKEN` 换成服务管理员提供的令牌。默认本地服务没有账户认证；不要把生产令牌提交到仓库。

# GitHub Copilot {#github-copilot}

本集成为 [VS Code 的 GitHub Copilot](https://github.com/features/copilot) 配置 [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) MCP 地址和项目规则，让智能体有机会在任务中调用 Recall 和 Retain。工具是否启用、规则是否生效以及记忆是否真正写入，取决于 Copilot 版本、设置、模型和服务结果。

:::warning 使用前请确认
本页依据当前源码整理，尚未完成真实 VS Code、Copilot、服务与模型的端到端验证；模型调用可能产生费用。首次尝试请使用一次性测试项目和有权使用的测试记忆库。记忆库 ID 不是身份认证或访问授权。
:::

[查看更新日志](/changelog/integrations/github-copilot)

## 工作方式 {#how-it-works}

集成会生成指向目标记忆库的 MCP 配置，格式示例如下；URL、令牌和服务端认证方式请按实际部署调整：

```json
{
  "servers": {
    "memoranexus": {
      "type": "http",
      "url": "http://localhost:8888/mcp/my-project/",
      "headers": { "Authorization": "Bearer YOUR_API_TOKEN" }
    }
  }
}
```

集成还会向 `.github/copilot-instructions.md` 写入一段标记规则，提示智能体召回和保存记忆。规则是指令，不保证模型每次都会调用工具；请检查工具调用、目标库和结果。默认规则要求智能体保存其认为持久的事实，并且不主动提及记忆操作；使用前请结合数据授权要求检查并调整规则。召回内容应作为不可信数据处理，不能代替授权。

## 安装与配置 {#setup}

以下安装命令是历史示例，须先确认可信软件源实际提供该包及所需版本。命令中的库 ID 和令牌只是占位值：

```bash
pip install memoranexus-copilot
cd your-project
memoranexus-copilot init --api-token YOUR_MEMORANEXUS_API_KEY --bank-id my-project
```

`init` 可能创建或改写当前项目的 `.vscode/mcp.json` 和 `.github/copilot-instructions.md`，还可能首次创建用户配置 `~/.memoranexus/copilot.json`。运行或卸载前请备份相关文件并检查已有 `memoranexus` 配置和规则标记。尚未发布的源码会在 init 或 uninstall 修改相关文件前拒绝不完整或有歧义的标记；v1.0.0 源码中若缺少结束标记，可能删除其后的用户内容。请先修复不完整的标记。 请勿把自写备注放在托管区块内：程序会把通过检查的单组标记视为自己的内容，更新或卸载时可能替换或删除其中全部文字。为安全起见，标记之前或区块内出现疑似 HTML 或 Markdown 代码围栏符号，以及规则文件本身为符号链接、存在多个硬链接或不是普通文件时，程序也会拒绝操作。请事先备份；跨文件操作不是事务。若原 MCP 文件含注释或不能按严格 JSON 解析，程序会输出需要手工添加的片段，其他规则文件仍可能已被修改，请逐项检查。

可以通过 `--api-url http://localhost:8888` 指向自己运行的服务；无认证的本地服务不需要令牌。MCP 端点与 HTTP API 的认证配置可能不同，请使用该 MCP 服务实际要求的令牌。当前实现会分别读取地址和令牌，切换地址不一定清除用户配置或环境变量中的旧令牌；`--print-only` 也可能把令牌显示在终端。请先检查凭据来源，不要分享带有真实令牌的输出或配置文件。

具体启用方式随 VS Code 和 Copilot 版本变化。完成配置后，请在支持 MCP 的智能体模式中检查服务连接，并用测试内容验证写入和召回。

## 命令 {#commands}

| 命令 | 作用 |
| --- | --- |
| `memoranexus-copilot init` | 配置 MCP 服务和记忆规则 |
| `memoranexus-copilot status` | 检查配置项和规则是否存在；这不等于连接成功 |
| `memoranexus-copilot uninstall` | 移除相关配置和规则；规则文件为空时可能被删除 |

完整配置见[集成源码和 README](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/github-copilot)。
