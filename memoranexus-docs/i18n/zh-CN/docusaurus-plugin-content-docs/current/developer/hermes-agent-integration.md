---
title: 接入 Hermes Agent
description: 通过 MCP 或自动记忆插件，把 Hermes Agent 接入自建的 MemoraNexus。
---

# 接入 Hermes Agent

Hermes Agent 可以通过两种方式使用 MemoraNexus：

| 方式 | 能做什么 | 适合谁 |
|---|---|---|
| **MCP 接入** | 给智能体提供写入、召回、反思等工具，由智能体按需调用。 | 想先快速试用，或者希望明确控制每次工具调用。 |
| **记忆提供方插件** | 除了工具，还能自动保存对话、在对话中注入相关记忆。 | 希望日常对话自动积累和使用记忆。 |

两种方式各自独立：**仅添加 MCP 服务，不会自动启用对话保存和自动召回**。本页连接的是你自己运行的 MemoraNexus；目前没有配置托管云服务或 MemoraNexus 包仓库。

## 接入前准备

在 MemoraNexus 项目目录启动服务并检查状态：

```bash
./app.sh start
curl -fsS http://127.0.0.1:8888/health/ready
```

响应应显示服务和数据库健康。这个检查只说明服务可连接，**不代表大模型已经配置好**；事实提取和认知反思还需要可用的模型。若 Hermes 和 MemoraNexus 不在同一台机器，将 `127.0.0.1` 改为 Hermes 能访问到的服务地址，并由部署方配置网络访问与鉴权。

先在管理界面创建一个单独的测试记忆库，例如 `hermes-demo`。请确认库名未被使用，或另取唯一名称，并在下方命令和配置中一致替换；不要直接拿其他用户的库做试验。下面的命令假设 Hermes 和服务在同一台机器。

## 方法一：通过 MCP 连接

```bash
hermes mcp add memoranexus --url "http://127.0.0.1:8888/mcp/hermes-demo/"
hermes mcp test memoranexus
```

首次添加时，Hermes 会询问是否需要认证。服务没有启用认证时选择 **否**；服务需要令牌时选择 **是**，通过提示输入令牌，不要把令牌写进公开文档。随后选择允许智能体使用的工具。测试成功会显示 `Connected`，并列出 `retain`、`recall`、`reflect` 等工具；具体数量随服务启用的功能变化。

添加后开启新的 Hermes 会话，或在当前会话执行 `/reload-mcp`。例如，告诉智能体“请把星舟项目负责人是林岚、预算是 72 万元记下来”，再让它使用召回工具查找负责人；可以到 MemoraNexus 管理界面核对原文、记忆和任务状态。工具中也包含删除类操作，应根据智能体实际权限选择，不必默认全部开放。

这条 MCP 连接和 `hermes mcp test` 已在隔离的 Hermes 配置中连接真实服务验证。智能体是否会在某一次对话中正确选择工具，还取决于它使用的模型和提示词；遇到问题时查看 Hermes 的工具调用记录。

## 方法二：启用自动记忆插件

:::warning 发布和验证状态
截至 2026-12-05，公开 `main` 的 `f7045db` 版本尚不包含当前工作区的独立依赖来源修复。下面的命令从公开仓库下载代码，在包含该修复的版本发布前可能失败。本项目也尚未端到端验证原生插件安装及自动写入、召回；在插件发布并于你的 Hermes 环境完成验证前，请优先使用上面已验证的 MCP 接入。
:::

近期一次隔离本地测试中，Hermes 加载器加载了当前插件源码副本，测试时关闭技能注册。脚本显式调用 `sync_turn` 并使用同步 Retain，等待写入队列结束后，通过运行中的 API 和 PostgreSQL/pgvector 确认合成对话已持久化；随后创建新的提供方实例，显式调用同步 `prefetch`，成功召回虚构项目的负责人和预算。测试库使用文本分块模式、关闭整理、本地 ONNX 向量和 RRF，测试没有主动调用模型。测试复用了已有 Python 环境的依赖，未验证插件安装、真实 Hermes 对话中自动触发、模型选择工具、第三方网关或默认异步配置；请在自己的环境分别验证。

使用支持原生记忆提供方插件的 Hermes 版本，从本项目仓库安装。请使用包含本页更新的版本：

```bash
hermes plugins install CalmBuilder/MemoraNexus/memoranexus-integrations/hermes --yes-deps --enable
hermes memory setup memoranexus
hermes memory status
```

插件会从本项目的 GitHub Release 获取 Python SDK 和 Embed wheel，**不依赖尚未配置的 MemoraNexus 包仓库**；其他第三方 Python 依赖仍可能从你配置的 Python 索引下载。如果企业镜像缺少依赖或上传时间元数据，请使用可信的完整索引或联系镜像管理员。保留插件和对应 Release 文件，供 Hermes 以后重建环境时使用。

例如，在可以使用官方 Python 索引的环境中，安装失败后可用以下命令强制重试；这只指定第三方依赖的索引，MemoraNexus 自身的 wheel 仍来自项目 Release：

```bash
UV_DEFAULT_INDEX=https://pypi.org/simple hermes plugins install CalmBuilder/MemoraNexus/memoranexus-integrations/hermes --force --yes-deps --enable
```

在向导中：

1. 选择 **local_external**，连接已经运行的 MemoraNexus。
2. 填写 `http://127.0.0.1:8888`；跨机器时填写 Hermes 可访问的地址。
3. 仅当服务要求时输入 API key。向导可能提供可选的初始化模板；不需要时跳过，避免额外配置和刷新调用。
4. 向导默认使用名为 `hermes` 的记忆库，**不会在此步骤询问库名**。如需换成 `hermes-demo`，编辑当前 profile 的配置文件。

默认配置文件是 `~/.hermes/memoranexus/config.json`；使用独立 Hermes profile 时，请编辑该 profile 的 `HERMES_HOME/memoranexus/config.json`。可以参考以下配置，将这些字段合并进已有文件，不要覆盖其他已有设置：

```json
{
  "mode": "local_external",
  "api_url": "http://127.0.0.1:8888",
  "bank_id": "hermes-demo",
  "memory_mode": "hybrid",
  "auto_retain": true,
  "auto_recall": true,
  "recall_types": ["observation", "world", "experience"]
}
```

插件默认只从整理后的 `observation` 中召回。上面的 `recall_types` 同时包含原始事实：当新库还没有整理出观察结果时，也能召回已抽取的事实。一个 Hermes profile 同时只能选择一个记忆提供方；修改配置后，启动新的 CLI 会话，或在合适的时候重启对应 gateway。

默认情况下，插件会尝试异步提交普通会话的每轮内容；提交或处理可能失败，子智能体、定时任务和看板轮次另有规则。自动召回通常在后台进行，结果可能在下一轮注入，首轮只等待较短时间。若必须在当前轮等待召回，可设置 `"recall_sync": true`，代价是每轮响应会更慢。`memory_mode` 可设为 `hybrid`、`context` 或 `tools`。`tools` 只关闭自动召回注入，不会关闭自动保存：如不希望自动保存对话轮次，还需设置 `auto_retain: false`。内置记忆镜像是独立开关，可设置 `mirror_builtin_memory: false` 关闭；Retain 工具仍可能写入，应为 API 配置认证和操作权限；MCP 工具允许列表不控制原生插件调用。

验证时，在对话中保存一条合成事实，等待处理完成，再在后续一轮提问，并到管理界面查看对应文档和操作状态。`hermes memory status` 显示可用，只能说明插件能够加载；它本身不能证明某一条事实已经保存或召回。

## 常见问题

- **看不到 MCP 工具：**先运行 `hermes mcp test memoranexus`，核对地址、库名和认证，再开启新会话或执行 `/reload-mcp`。
- **插件不可用：**运行 `hermes memory status` 和 `hermes plugins doctor memoranexus --ci`，检查插件及 Release 依赖是否安装成功；已运行的 gateway 需要重新加载环境。
- **召回为空：**核对记忆库和标签，确认写入任务完成；尚无观察结果时，把 `world` 和 `experience` 加进 `recall_types`。
- **费用超出预期：**自动保存可能每轮都触发事实提取；反思、整理以及页面或心智模型刷新也可能调用模型。先使用小型测试库，并在管理界面检查模型调用记录。

有关 API 的请求格式，请看 [API 快速开始](/developer/api/quickstart)；有关项目决策、知识库和多用户等完整示例，请看[业务场景与使用示例](/developer/business-scenarios)。
