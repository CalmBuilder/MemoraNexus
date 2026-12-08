---
sidebar_position: 6
title: "Codex CLI 与 MemoraNexus｜MCP 接入和迁移说明"
description: "了解 Codex CLI 如何连接自托管 MemoraNexus MCP 服务，以及可选编码智能体迁移的实际边界。"
---

> **软件包与验证：**[GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 提供 Python wheel、源码包和 CLI 二进制文件。本项目尚未为 `@memoranexus/coding-agents` 配置可信的公开 npm 仓库。源码包含 Codex 支持，但本次审核未完成该插件的安装及自动记忆端到端验证。本项目尚未配置 MemoraNexus 托管云服务。

# Codex {#codex}

Codex CLI 可以配置为连接自己管理的 MemoraNexus MCP 服务。这会提供获授权的工具，但不能保证 Codex 自动保存每段对话或在每次提示前召回。请核对实际客户端版本、工具调用、结果和权限。

## 通过 MCP 连接 {#connect-through-mcp}

启动自己管理的 MemoraNexus 服务并启用 MCP。下面是本机检查过的 Codex CLI 命令语法，假设使用隔离的本地服务且 MCP 无需认证；请根据实际部署改用正确地址和获授权的测试库。**添加命令会修改当前用户的 Codex 配置。**运行前先查看已有 MCP 条目和配置，选择尚未使用的名称，并按需修改示例：

```bash
codex mcp list
codex mcp add memoranexus-demo --url http://127.0.0.1:8888/mcp/memoranexus-demo/
```

如果服务需要认证，请使用客户端支持的安全方式配置 bearer token；支持该功能的版本可通过 `codex mcp add --help` 查看令牌环境变量选项。不要把真实令牌写进文档或共享配置。指定库的 URL 只用于选择库，不能认证调用者或落实租户授权。默认租户扩展且没有静态 MCP 令牌时，后端 MCP 操作请求无需认证；共享端点前请先配置并测试权限。详见 [MCP 认证](/developer/mcp-server#authentication)。

`codex mcp list` 只能检查本地注册信息，不能证明工具调用成功。请根据客户端版本重启或重新连接，检查 MCP 工具列表，并在独立测试库使用合成数据执行获授权操作。写入会持久保存数据，配置的模型可能产生费用。本次审核只检查了本机 CLI 帮助，尚未实测 Codex 与 MemoraNexus 的连接。

## 可选的 Coding Agents 插件 {#optional-coding-agents-plugin}

仓库在 `memoranexus-integrations/coding-agents` 中提供 Codex 钩子。安装器会修改 Codex 钩子和 MCP 设置，也可能配置共享记忆行为；安装前请核对源码、目标文件和配置。[Coding Agents 页面](/sdks/integrations/coding-agents)中使用 `npx @memoranexus/coding-agents` 的命令，需要可信 npm 来源或自行构建的软件包及其依赖，不会自动使用 GitHub Release 工件；本项目尚未配置 npm 仓库。

插件配置可能开启会话保存、Git 历史写入、记忆库配置变更和模型调用。请事先确认目标服务与库、数据范围、认证和费用，不要假定全部历史一定导入或每次自动操作都成功。有效 LLM 提供方为 `none` 时，Retain 采用 chunks 模式，Reflect 不可用；详见[配置](/developer/configuration)。

## 迁移旧配置 {#migrating-an-older-configuration}

当前源码在安装 Codex 时会尝试读取 `~/.memoranexus/codex.json`，不可用时可能回退到对应的 Claude Code 配置。只有未显式选择服务模式，且新配置既没有 `serverMode` 也没有 `apiUrl` 时，才会迁移可识别的服务地址和令牌字段。旧文件缺失或无效时会跳过；旧文件存在但没有 URL 时会被解释为 daemon 模式。其他旧项目的不同数据目录不会被自动读取。请在不泄露凭据的前提下核对选中的服务，并在修改前备份已有配置；其他旧行为设置和旧记忆库不会自动迁移。

## 可选的会话导入 {#optional-conversation-import}

`--import-conversations` 是源码安装器的显式选项，不会从旧记忆库自动转移数据。当前 Codex 读取器扫描 `~/.codex/sessions`，按照会话记录中的工作目录和配置的来源排除条件筛选，并依据当前工作目录及配置决定目标库。缺失、格式错误、无法读取或不匹配的会话可能被跳过；安装成功不代表导入完整。该历史扫描没有使用自定义 `CODEX_HOME` 路径；当前子目录比较只使用 `/`，因此原生 Windows 的 `\` 分隔路径可能漏掉子目录会话。请核对所选仓库、目标库和实际保存的记录。

找到匹配会话时，导入会在操作系统临时目录生成 `memoranexus-import-*/conversations.json` 会话副本；当前源码在成功和失败时都不会删除该副本，其中可能包含敏感对话。即使设置 `retainSessions=false`，也可能先生成本地副本，然后 deepen 才跳过会话入库。导入还会调用 deepen 流程，可能按现有配置修改记忆库配置、导入 Git 历史以及调用模型，从而产生持久数据和费用。执行前请审查数据、目标服务、权限、写入与初始化配置、临时文件处理和费用。请检查日志与实际保存结果；导入失败会单独记录，安装器仍可能报告成功。

[查看 Codex 历史更新日志](/changelog/integrations/codex)
