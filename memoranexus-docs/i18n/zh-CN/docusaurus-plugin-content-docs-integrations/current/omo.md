---
sidebar_position: 35
title: "OMO 与 MemoraNexus｜接入说明"
description: "了解 OMO 钩子源码、数据流和接入自托管 MemoraNexus 前需要完成的验证。"
---

# OMO (oh-my-openagent) {#omo-oh-my-openagent}

[oh-my-openagent](https://github.com/code-yeongyu/oh-my-openagent)（OMO）是独立项目。本仓库提供拟连接自托管 MemoraNexus API 的钩子脚本，但本项目尚未用真实 OMO 客户端验证安装、宿主事件兼容性和端到端运行。当前没有配置 MemoraNexus 托管云服务。[历史更新日志](/changelog/integrations/omo)不能证明当前兼容性。

## 快速开始 {#quick-start}

1. 启动自己管理的 MemoraNexus API，并从 OMO 将要运行的环境检查地址。本机执行 `curl -fsS http://127.0.0.1:8888/health/ready` 只能检查 API，不能证明 OMO 接入成功。远端进程或容器中的 `localhost` 指它们自己。
2. 查阅 `memoranexus-integrations/omo/hooks/hooks.json`，核对实际 OMO 版本支持的钩子格式、事件数据、环境变量和安装路径。清单要求 `PLUGIN_ROOT` 指向包含 `scripts/` 的目录；本项目未验证宿主会提供该变量。旧版复制命令可能产生 `scripts/scripts/` 嵌套目录，也不能证明安装成功，因此本页不再把它当作可运行方案。
3. 修改前备份并检查现有用户或宿主配置。下面只是**配置片段**，不是安装命令：当环境变量没有覆盖这些字段时，它关闭两种自动行为，并将 `bankMission` 清空，以避免钩子更新库使命。请选择唯一且已获授权的测试库，再有意识地合并到已有的 `~/.memoranexus/omo.json`；不要盲目覆盖工作中的配置：

```json
{
  "memoranexusApiUrl": "http://127.0.0.1:8888",
  "bankId": "omo-example-bank",
  "bankMission": "",
  "autoRecall": false,
  "autoRetain": false
}
```

4. 如果服务要求认证，请通过宿主和服务端支持的安全方式提供凭据，不要把真实令牌写进示例。确认宿主接线和权限后，可在隔离测试环境使用合成数据，明确开启 `autoRecall` 或 `autoRetain`。Retain 会产生持久数据，配置的模型可能产生费用。请检查实际钩子记录、异步操作状态和服务端结果；启动会话本身不能证明这些步骤已成功。

## 功能 {#features}

源码提供可选的召回和写入钩子、记忆库选择及额外库召回。宿主是否调用钩子、是否采纳输出，取决于实际版本。召回脚本会跳过少于五个字符的提示。默认情况下，写入钩子按符合条件的 `Stop`/`SubagentStop` 调用计数，每十次提交一次；符合条件的 `SessionEnd` 会尝试最终写入。异步请求被接受不代表存储已完成或召回结果有用。

## 架构 {#architecture}

| 清单事件 | 脚本 | 宿主实际调用时，源码会做什么 |
|---|---|---|
| `SessionStart` | `session_start.py` | 任一自动行为启用时尝试检查 API 健康状态 |
| `UserPromptSubmit` | `recall.py` | 可能查询记忆并输出 `hookSpecificOutput.additionalContext` |
| `Stop`、`SubagentStop` | `retain.py` | 可能读取传入的会话记录，并按计数提交异步写入 |
| `SessionEnd` | `session_end.py` | 仅在自动写入启用且传入会话文件路径时尝试强制最终写入 |

钩子处理传入会话文件中的文本，但不能保证某个 OMO 版本会提供该文件或采纳输出。错误可能写入日志，调试模式的异常可能返回非零状态；请核对宿主处理方式和服务端操作结果。

## 连接模式 {#connection-modes}

### 1. 托管服务（未配置） {#1-hosted-service-not-configured}

目前没有配置 MemoraNexus 托管端点、注册入口或托管 API 密钥。第三方托管服务需要由其运营者提供并自行评估；本地 URL 不是云服务。

### 2. 自托管 {#2-self-hosted}

将 `memoranexusApiUrl` 指向自己管理的 API。只有部署要求认证时才需要令牌。未配置认证的默认租户扩展允许开放访问；本机或内网本身并不等于授权。详见[服务端扩展与认证](/developer/extensions)。`app.sh` 初始 LLM 提供方为 `none`，会使 Retain 采用 chunks 模式；此时写入使命不会触发基于模型的事实提取。如需提取，请配置可用模型并考虑供应商费用。

## 配置 {#configuration}

当前源码依次合并内置默认值、插件根目录的 `settings.json`、用户配置 `~/.memoranexus/omo.json` 和可识别的 `MEMORANEXUS_*` 环境变量，后者优先。实际值取决于钩子进程能读取的文件和环境。下表描述仓库自带的 `settings.json`，不能证明宿主已经加载它。

### 连接 {#connection}

| 设置 | 环境变量 | 自带默认值 | 作用 |
|---|---|---|---|
| `memoranexusApiUrl` | `MEMORANEXUS_API_URL` | `http://localhost:8888` | API 地址 |
| `memoranexusApiToken` | `MEMORANEXUS_API_TOKEN` | 未设置 | 部署要求时使用的 bearer token |
| `requestTimeoutSeconds` | `MEMORANEXUS_REQUEST_TIMEOUT_SECONDS` | 未设置 | 覆盖召回、写入和使命更新请求的超时；SessionStart 健康检查不使用该值 |

### 记忆库 {#memory-bank}

| 设置 | 环境变量 | 自带默认值 | 作用 |
|---|---|---|---|
| `bankId` | `MEMORANEXUS_BANK_ID` | `omo` | 动态命名关闭时使用的静态库名 |
| `dynamicBankId` | `MEMORANEXUS_DYNAMIC_BANK_ID` | `false` | 启用后依据配置字段生成库名 |
| `dynamicBankGranularity` | — | `["agent", "project"]` | 动态库名的组成字段 |
| `bankMission`、`retainMission` | 前者可用 `MEMORANEXUS_BANK_MISSION` | 自带提示词 | 非空库使命可能触发库配置更新 |
| `bankIdPrefix`、`directoryBankMap` | — | `""`、`{}` | 可选前缀与精确目录映射 |

当 `bankMission` 非空时，钩子可能依据本地状态在首次使用时 PATCH 选定库的配置；它不会先确认服务端已有使命。缓存只按库 ID 区分，不包含服务器地址。如果不需要此更新，可将 `bankMission` 设为空字符串，同时仍须在服务端独立实施授权。

### 自动召回 {#auto-recall}

| 设置 | 环境变量 | 自带默认值 | 作用 |
|---|---|---|---|
| `autoRecall` | `MEMORANEXUS_AUTO_RECALL` | `true` | 对符合条件的提示尝试召回 |
| `recallBudget` | `MEMORANEXUS_RECALL_BUDGET` | `mid` | 选择搜索预算 |
| `recallMaxTokens` | `MEMORANEXUS_RECALL_MAX_TOKENS` | `1024` | 单次请求的 token 预算参数，并非响应大小的硬上限 |
| `recallTypes` | — | `["world", "experience"]` | 请求的记忆类型 |
| `recallRoles`、`recallPromptPreamble` | — | user/assistant、自带文本 | 多轮查询使用的角色和召回结果前的说明文本 |
| `recallContextTurns`、`recallMaxQueryChars` | `MEMORANEXUS_RECALL_CONTEXT_TURNS`、`MEMORANEXUS_RECALL_MAX_QUERY_CHARS` | `1`、`800` | 上下文轮数和查询长度设置 |
| `recallAdditionalBanks` | — | `[]` | 主库召回成功后继续查询的额外库 |

### 自动写入 {#auto-retain}

| 设置 | 环境变量 | 自带默认值 | 作用 |
|---|---|---|---|
| `autoRetain` | `MEMORANEXUS_AUTO_RETAIN` | `true` | 允许尝试写入 |
| `retainMode` | `MEMORANEXUS_RETAIN_MODE` | `full-session` | 完整会话或 `chunked` 分段窗口 |
| `retainEveryNTurns` | — | `10` | 每 N 次计数的钩子调用提交一次，强制最终写入除外 |
| `retainOverlapTurns` | — | `2` | 分段模式的重叠轮数 |
| `retainRoles`、`retainToolCalls` | — | `["user", "assistant"]`、`false` | 会话内容选择设置 |
| `retainTags`、`retainMetadata`、`retainContext` | — | 会话标签、`{}`、`omo` | 文档元数据和上下文 |

完整会话模式通常使用会话 ID 作为文档 ID，压缩后可能增加后缀；当 `retainEveryNTurns > 1` 时，分段模式可能生成带时间戳的 ID；设置为 `1` 时，源码走完整会话路径。这些行为不保证去重。客户端以 `async: true` 提交，请检查返回的操作和服务端结果。

### 调试 {#debug}

`debug` / `MEMORANEXUS_DEBUG` 默认为 `false`。调试日志和保存的状态可能包含操作细节。源码会把最近一次召回上下文写入 `PLUGIN_DATA/state/last_recall.json`；未提供 `PLUGIN_DATA` 时写入 `~/.memoranexus/omo/state/last_recall.json`，其中可能包含敏感记忆文本。请保护并管理实际状态目录。移除已知的注入记忆标签，并不等于能够清除所有敏感信息。

## 按项目组织记忆 {#per-project-memory}

`dynamicBankId` 默认关闭。按自带的 `agent`、`project` 字段启用后，源码依据智能体和项目目录名生成库名；Git worktree 可能解析为主仓库名。因此不同路径下的同名目录可能指向同一个库。显式目录映射按规范化后的目录精确匹配。库名和 URL 路径都不是权限控制，仍需在服务端落实租户、库和操作授权。

## 多库召回 {#multi-bank-recall}

主库召回成功后，`recallAdditionalBanks` 可以继续查询额外的库。这可能把提示发送给多个记忆库并合并结果；请确认调用者对每个库都有权限。源码不保证去重，也不保证每个额外库都能成功召回。

## 常见问题 {#troubleshooting}

- **没有召回记忆：**核对宿主是否调用钩子、提示长度、`autoRecall`、选中的库、实际 API 响应和获授权的数据。开始新会话不保证一定有结果。
- **没有保存记忆：**核对 `autoRetain`、会话文件路径、默认十次计数、最终事件、请求错误及异步操作状态。不要把真实对话发到尚未验证的服务。
- **连接或认证错误：**从钩子进程检查实际地址、服务端凭据和权限；不要把令牌写进共享文件或日志。
- **状态与隐私：**启用钩子前检查实际状态目录和保存配置，保护备份、会话记录和已保存的召回上下文。

## 原生 omo CLI

对于原生 oh-my-openagent CLI，从本项目的编码代理集成源码构建后，可在该集成目录运行 `node dist/installer.js install omo`。旧版 OpenCode 插件仍沿用本页的原有集成方式。
