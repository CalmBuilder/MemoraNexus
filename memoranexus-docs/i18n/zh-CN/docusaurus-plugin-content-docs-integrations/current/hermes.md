---
sidebar_position: 10
title: "Hermes Agent 持久记忆与 MemoraNexus | 集成"
description: "将 Hermes 记忆提供方插件连接至自托管 MemoraNexus，并在自己的环境验证安装与自动记忆。"
---

{/* GENERATED from memoranexus-integrations/hermes/README.md — edit that file, then run
    node memoranexus-docs/scripts/sync-hermes-doc.mjs */}

:::tip
历史 **Hermes 桌面应用**集成说明见 [Hermes Desktop](/sdks/integrations/hermes-desktop)。本项目尚未验证当前桌面端安装或端到端效果。
:::

:::warning 已弃用的独立 `memoranexus-hermes` 插件
历史独立 pip 插件 **`memoranexus-hermes`** 曾因出现 `{"error": "Timeout context manager should be used inside a task"}` 等问题而弃用。历史[从 memoranexus-hermes 迁移到原生 Hermes 记忆](/guides/2026/04/14/guide-migrate-memoranexus-hermes-to-native-hermes-memory)介绍了迁移步骤；改动现有环境前请核对版本并备份数据。
:::

> **软件包可用性：**[GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 提供 Python wheel 和源码包。本项目尚未配置可信的公开 PyPI 或 npm 仓库；包管理器示例可能需要自行配置可信来源，或本地构建软件包及依赖。在支持的 Linux 系统上可从源码目录运行 `./app.sh start`。各项集成需要分别验证。

> **部署说明：**本项目尚未配置 MemoraNexus 托管云、注册页面、公开包仓库或托管推理端点。下文涉及云注册、价格、托管 API 密钥或插件目录发布的内容属于未经验证的历史流程；请使用自己运营的服务与凭据。

通过知识图谱、实体消解和多策略检索提供长期记忆；配置中支持 `cloud`、`local_embedded` 和 `local_external` 三种模式。

本仓库在 [CalmBuilder/MemoraNexus](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/hermes) 包含一个 [Hermes Agent](https://github.com/NousResearch/hermes-agent) 记忆提供方插件。本项目尚未端到端验证目录发布、插件安装及自动 Retain/Recall。独立的自托管 MCP 路径和 `hermes mcp test` 已对运行中的服务验证，详见[连接 Hermes Agent](/developer/hermes-agent-integration)。

截至 2026-12-05，公开 `main` 的 `f7045db` 尚不包含当前工作区的独立依赖来源修复；包含修复的版本发布前，从公开仓库安装可能失败。在原生插件安装和自动记忆流程于你的环境验证通过前，请优先使用已验证的 MCP 接入。

近期一次隔离本地测试中，Hermes 加载器加载了当前插件源码副本，测试时关闭技能注册。脚本显式调用 `sync_turn` 并使用同步 Retain，等待写入队列结束后，通过运行中的 API 和 PostgreSQL/pgvector 确认合成对话已持久化；随后创建新的提供方实例，显式调用同步 `prefetch`，成功召回虚构项目的负责人和预算。测试库使用文本分块模式、关闭整理、本地 ONNX 向量和 RRF，测试没有主动调用模型。测试复用了已有 Python 环境的依赖，未验证插件安装、真实 Hermes 对话中自动触发、模型选择工具、第三方网关或默认异步配置；请在自己的环境分别验证。

[查看更新记录 →](/changelog/integrations/hermes)

## 安装 {#install}

以下是历史插件目录安装示例；当前目录是否收录以及这些命令是否适用于本项目均未验证。接入指南中的源码路径安装步骤也需要在自己的 Hermes 版本中验证：

```bash
hermes plugins install memoranexus
hermes memory setup           # select "memoranexus"
```

历史 Hermes 版本安装插件或依赖时可能要求确认。参数和依赖行为取决于实际 Hermes 版本；请查看其帮助，并单独验证无人值守安装。插件在 `pyproject.toml` 中声明 SDK 与 embed wheel 依赖，并指向本项目 GitHub Release 工件。

历史集成将记忆提供方描述为互斥，并通过 `config.yaml` 中的 `memory.provider` 选择；请核对所用 Hermes 版本的实际启用方式。MCP 连接成功不会自动启用此插件或自动记忆。

### `local_embedded` 如何运行 {#how-local_embedded-runs}

MemoraNexus 服务端**不是** Hermes 虚拟环境的依赖。`local_embedded` 将其作为独立进程启动，并通过 HTTP 通信。嵌入式管理器优先使用本地源码或已安装的 `memoranexus-api`；默认不会下载项目包。显式设置 `MEMORANEXUS_EMBED_ALLOW_PACKAGE_DOWNLOAD=1` 才允许下载回退。管理器不会验证软件源，`uvx` 可能使用其已配置或默认的软件源，请自行核验。插件和依赖也需要从可用来源安装并验证。

历史依赖分析曾报告 Hermes 环境版本冲突和不同平台上较大的本地机器学习依赖；这些数字和版本约束并非当前部署实测。实际依赖与磁盘占用取决于 Hermes 版本和平台。

`_new_embedded_client` 组合使用 `memoranexus_embed.get_embed_manager()` 和 `memoranexus_client.MemoraNexus`。兼容时会尝试复用已有配置路径；切换版本前请保存并备份实际使用的数据库、配置和环境。本项目尚未端到端验证自动迁移或数据兼容性。

如果希望守护进程使用现有数据库而非自己的 pg0，可在 `$HERMES_HOME/.env` 或对应配置环境文件中设置 `MEMORANEXUS_API_DATABASE_URL`（或 `MEMORANEXUS_EMBED_API_DATABASE_URL`）。插件会将其写入配置环境；请先核实连接目标并备份数据。

当前插件不调用 `tools.lazy_deps.install_specs`。Hermes 的包管理和更新行为取决于安装版本，请在本地验证依赖与网关行为。

## 从内置提供方迁移 {#coming-from-the-built-in-provider}

以下内容描述历史内置提供方迁移。本项目尚未验证当前目录可用性、自动安装或已有配置兼容性；更改前请备份数据并检查 Hermes 安装状态。

部分历史 Hermes 版本曾报告将已配置的记忆提供方迁移为目录插件。下面的日志只是历史示例，不能证明本项目当前已发布或会自动安装：

```
✓ Memory provider 'memoranexus' moved out of core — installed its plugin from the catalog
  (your memory.memoranexus settings and data are unchanged).
```

记忆数据属于实际配置的服务器或嵌入式配置。切换提供方前，请确认使用的是哪个数据库和配置，保存其设置，并验证目标版本能够读取数据。

旧指南曾建议迁移失败时运行下面的目录安装命令；目录可用性及该命令尚未验证：

```bash
hermes plugins install memoranexus
```

## 更新 {#updating}

插件更新和依赖重建行为随 Hermes 版本及安装来源而变化。下面的目录与源码更新命令均是历史流程，本项目尚未端到端验证。

历史文档曾提到目录刷新间隔；请先检查所用 Hermes 版本，不要假定当前目录、缓存间隔或固定版本存在。

### 跟随目录固定版本（历史默认） {#follow-the-official-pin-default}

历史上，此命令用于选择目录中的固定版本；当前目录是否存在及其来源尚未验证：

```bash
hermes plugins update memoranexus    # move to the catalog's current pin
```

`hermes plugins list`、更新提示和更新命令的行为取决于 Hermes 版本。无人值守更新前请先验证。

### 固定具体版本 {#pin-a-specific-release}

下面是选择特定版本的历史源码路径示例；请在自己的环境验证安装器和具体提交：

```bash
hermes plugins install CalmBuilder/MemoraNexus/memoranexus-integrations/hermes \
  --force --ref <40-character-commit-sha>
```

运行前请替换整个占位符，包括尖括号：大多数 shell 把 `<` 和 `>` 当作重定向符号，保留它们会导致解析失败。如果复制两行命令，第一行末尾的 `\` 必须紧接换行，或将命令合并为一行。

历史安装器要求 `--ref` 使用完整的 40 位提交 SHA；请核对所用 Hermes 版本。选择版本前可查看 [Release](https://github.com/CalmBuilder/MemoraNexus/releases) 和[插件提交历史](https://github.com/CalmBuilder/MemoraNexus/commits/main/memoranexus-integrations/hermes)。

固定版本与更新行为取决于安装器版本；更改后请检查实际安装的提交和依赖来源。

### 跟随最新开发代码 {#track-the-latest-development-code}

下面的历史源码路径示例会跟随开发代码，其安装和具体行为尚未端到端验证：

```bash
hermes plugins install CalmBuilder/MemoraNexus/memoranexus-integrations/hermes
hermes plugins update memoranexus    # now a git pull of our main branch
```

开发代码可能变化；需要可复现时，请审核并固定已知提交。

历史文档曾引用 [`plugin-catalog/memoranexus.yaml`](https://github.com/NousResearch/hermes-agent/blob/main/plugin-catalog/memoranexus.yaml)，但不能据此认定本项目当前已有经验证的目录条目。

## 前提条件 {#requirements}

- **Cloud：**必须显式配置 HTTP(S) 服务地址和 API 密钥。本项目未配置托管云。
- **Local Embedded：**需要本地可用的 API/守护进程、数据库，以及用于提取或综合的兼容 LLM。只有所选模型提供方要求时才需要 API 密钥；本地模型依赖和文件也必须可用。
- **Local External：**需要一个可通过 HTTP 访问、已经运行的 MemoraNexus 实例，例如自托管或 Docker 部署。

## 配置向导 {#setup}

```bash
hermes memory setup    # select "memoranexus"
```

配置向导配置插件时可能提供可选的初始模板；如不需要额外配置或刷新，可跳过。记忆提取、Reflect、整理和定时刷新可能因部署配置产生模型费用；本项目尚未端到端验证该插件流程。

以下是历史 local-external 配置示例；请设置可访问的服务器地址，并验证所用 Hermes 版本的配置行为。已有配置文件时，仅靠环境变量设置模式会被忽略：
```bash
export MEMORANEXUS_MODE=local_external
export MEMORANEXUS_API_URL=http://localhost:8888
# Set MEMORANEXUS_API_KEY only if your server requires a bearer token.
hermes config set memory.provider memoranexus
```

### Cloud {#cloud}

本项目未配置托管云。保留的 `cloud` 模式要求显式提供 HTTP(S) 地址和 API 密钥，可使用 `MEMORANEXUS_API_URL` 和 `MEMORANEXUS_API_KEY`。也可以用 Local External 连接自行运营的服务。

### Local Embedded {#local-embedded}

`local_embedded` 会启动独立守护进程，可使用内嵌 PostgreSQL 或明确配置的数据库。提取与综合需要可用 LLM，只有提供方要求时才需要密钥。空闲超时默认为 300 秒。守护进程优先从本地源码或已安装组件选择；默认禁止下载，只有显式设置 `MEMORANEXUS_EMBED_ALLOW_PACKAGE_DOWNLOAD=1` 才允许下载回退。管理器不会验证软件源；请自行核验 `uvx` 使用的已配置或默认源。本项目尚未端到端验证此路径。

可用 `openai_compatible` 配置 OpenAI 兼容端点；请自行验证端点和模型。

守护进程启动日志：`~/.hermes/logs/memoranexus-embed.log`
守护进程运行日志：`~/.memoranexus/profiles/<profile>.log`

打开 MemoraNexus 管理界面的历史示例（仅 local embedded 模式；请先准备并验证所需组件）：
```bash
memoranexus-embed -p hermes ui start
```

### Local External {#local-external}

连接已经运行的 MemoraNexus 实例，例如 Docker 或自托管服务。插件不管理守护进程；需填写 Hermes 可访问的地址，并在服务器要求时提供 API 密钥。

## 配置 {#config}

每个 Hermes 配置使用自己的配置文件：`$HERMES_HOME/memoranexus/config.json`；默认配置通常是 `~/.hermes/memoranexus/config.json`。`hermes memory setup` 会写入配置。插件按顺序使用第一个存在且非空的配置：

1. `$HERMES_HOME/memoranexus/config.json`：仅当前配置使用。
2. `~/.memoranexus/config.json`：所有配置共享。
3. [环境变量](#environment-variables)。

一个配置只使用一个配置文件。要为某个平台、会话或线程选择其他记忆库、关闭自动 Recall 或使用不同标签，可添加 [`chats`](#per-chat-settings--chats) 条目。要从仓库、工作区、平台、用户或会话派生记忆库，可使用 `bank_id_template` 或下方[多库设置](#multiple-banks)。需要完全分离时使用不同 Hermes 配置。

部分字段仍接受旧名称：`apiKey` 对应 `api_key`，`budget` 对应 `recall_budget`，`prefetch_method` 对应 `recall_prefetch_method`，`llmApiKey` 对应 `llm_api_key`。

### 连接 {#connection}

| 配置项 | 默认值 | 说明 |
|-----|---------|-------------|
| `mode` | 向导默认为 `local_external` | 可选 `cloud`、`local_embedded`、`local_external`。没有配置时插件不会自行启用。 |
| `api_url` | local external：`http://localhost:8888`；cloud：无 | Hermes 可访问的服务地址。Cloud 要求明确的 HTTP(S) 地址，也可使用 `MEMORANEXUS_API_URL`。 |
| `api_key` | — | MemoraNexus API 密钥。Cloud 必填，local_external 按服务端要求设置；未设置时回退到 `MEMORANEXUS_API_KEY`，向导会将其保存到该环境变量。 |
| `timeout` | `120` | 每次 MemoraNexus API 请求等待的秒数；未设置时回退到 `MEMORANEXUS_TIMEOUT`。 |

### 记忆库 {#memory-bank}

| 配置项 | 默认值 | 说明 |
|-----|---------|-------------|
| `bank_id` | `hermes` | 记忆库名称；未设置 `bank_id_template` 或模板结果为空时使用。 |
| `bank_id_template` | — | 可选的动态记忆库名称模板。支持 `{profile}`、`{workspace}`、`{project}`、`{platform}`、`{user}`、`{session}`、`{chat}`（会话 ID）、`{thread}`（线程或主题 ID）。`{project}` 为 Hermes 所在 Git 仓库名，同一仓库的工作树使用同一名称；仓库外或根目录为用户主目录时为空。例如 `hermes-{profile}` 按配置区分，`{project}` 按仓库区分。空占位符会折叠，如无用户时 `hermes-{user}` 变为 `hermes`。 |
| `mirror_to_own_bank` | `false` | 模板解析到其他库时，也写入 `bank_id`，以便当前配置保留自己的记忆。 |
| `additional_banks` | — | 按优先级排列的额外读写记忆库。 |
| `recall_additional_banks` | — | 只用于 Recall、不写入的额外记忆库，在可写库之后搜索。兼容别名 `recallAdditionalBanks`；同一个库若也在 `additional_banks` 中，仍可写入。 |
| `trusted_project_dirs` | — | 允许仓库通过 `.memoranexus/config.toml` 选择记忆库的可信绝对目录。默认为空，避免克隆的仓库自行重定向记忆。 |

记忆库的任务、倾向、心智模型和指令来自[记忆库模板](/templates)或记忆库配置（管理台或 `PATCH /v1/default/banks/{bank_id}/config`）；配置向导可能提供模板。旧字段 `bank_mission` 和 `bank_retain_mission` 不再读取。选择记忆库或使用标签筛选不提供身份认证或权限隔离，需由服务端配置。

#### 多个记忆库 {#multiple-banks}

主库依次选择：[`chats`](#per-chat-settings--chats) 条目的 `bank_id`、可信仓库中的 `.memoranexus/config.toml`、`bank_id_template`、`MEMORANEXUS_BANK_ID` 或 `bank_id`。写入先到主库；启用 `mirror_to_own_bank` 时再写 `bank_id`，随后写各个 `additional_banks`。Recall 并发搜索这些库及 `recall_additional_banks`，每库使用配置的预算和 `recall_max_tokens`；`recall_max_tokens_mode=split` 时分配份额。结果按库顺序合并并按文本去重。Reflect 只使用主库。

三个列表设置可使用 JSON 列表或逗号分隔文本；如果值本身含逗号，请使用 JSON。

额外库失败后会跳过五分钟，失败时记录警告、恢复时记录信息。Recall 和写入分别冷却；写入冷却期间该库会错过相应写入。额外库超过 `timeout` 的 80% 未响应时视为失败。主库失败会像单库一样使调用失败；写入在访问额外库前停止。

仓库位于 `trusted_project_dirs` 指定目录内时，可在仓库根目录或其下目录的 `.memoranexus/config.toml` 中指定记忆库；链接工作树按工作树自身的位置判断：

```toml
bank_id = "acme-billing"
```

查找在仓库根目录停止，只读取 `bank_id`。

### 按会话设置 `chats` {#per-chat-settings--chats}

一个配置可能同时服务 Telegram 主题、Discord 私信、采集通道或 CLI。`chats` 可为其中某些位置设置不同值：每个键表示一个位置，值包含设置；本页的配置项均可按相同名称和含义放入条目：

```json
{
  "bank_id": "hermes",
  "auto_recall": true,
  "chats": {
    "pocket": { "auto_recall": false },
    "telegram/-1009999999999": { "recall_additional_banks": ["peptides"] },
    "telegram/-1001234567890": { "bank_id_template": "project-a-{thread}" },
    "telegram/-1001234567890/42": { "bank_id": "home-automation" },
    "discord": { "retain_tags": ["chat:{chat}"], "recall_indicator": false }
  }
}
```

- `pocket` 仅指定平台，适用于该平台的所有会话；此处关闭采集通道的自动 Recall。
- `telegram/-1009999999999` 指定平台和会话；此处额外读取 `peptides` 库，不影响其他会话。
- `telegram/-1001234567890` 配合模板可为每个主题选择不同记忆库，如 `project-a-17`、`project-a-42`；主题外使用 `project-a`。
- `telegram/-1001234567890/42` 指定平台、会话和线程；此处为该主题单独指定记忆库。

**如何查找键。**Hermes 将对话位置传给插件，键由 `/` 连接的 `platform`、`chat_id` 和可选 `thread_id` 组成。在会话中发送一条消息，然后查看 Hermes 日志 `~/.hermes/logs/agent.log` 中类似下面的行：

```
MemoraNexus initialized: chat=telegram/-1001234567890/42 (no chats entry), mode=cloud, …, bank=hermes (from bank_id), …
```

将 `chat=` 的值填入 `chats`。下一条消息的日志会显示匹配条目（如 `chats['telegram/-1001234567890/42']`）和选择的记忆库。插件保存的记忆元数据也包含 `platform`、`chat_id`、`thread_id`，可在管理台查看。使用 ID 而非会话名称；`platform` 是 Hermes 的平台名，如 `telegram`、`discord`、`slack`、`whatsapp`、`cli` 或平台插件名。

**哪个条目生效。**按最具体的键选择：`platform/chat/thread`、`platform/chat`、`platform`。只应用一个条目，不会叠加；主题条目不会继承群组条目，两者都需要的设置须分别填写。没有匹配项时使用顶层设置。

**条目如何合并。**条目中的值替换顶层值，列表也整体替换而非追加：`"recall_additional_banks": ["shared", "peptides"]` 只读取这两个库，`[]` 不读取额外库。条目的 `bank_id` 通常优先于 `MEMORANEXUS_BANK_ID`、仓库 `.memoranexus/config.toml` 和顶层 `bank_id_template`；同一条目另设 `bank_id_template` 时按模板解析。插件读取的其他配置项也可放入条目。

**注意：**

- Hermes 为会话设置智能体时选择条目。修改 `chats` 后，按所用版本的方式重启网关（如 `hermes gateway restart`），让会话重新读取。
- 将会话指向其他库不会迁移旧记忆；旧记忆仍在原库，可将原库加入该条目的 `recall_additional_banks` 继续读取。
- 在知道会话位置前，插件先检查顶层 `mode` 和 cloud API 密钥。条目仍可使用 `mode`、`api_url`、`api_key` 为某个会话指定其他服务器。
- `local_embedded` 的 [LLM 等守护进程设置](#local-embedded-llm)属于其 `profile`。需要为某个会话使用不同设置时，可在该条目使用不同 `profile`，避免频繁重启共享守护进程。
- Discord 线程有自己的 `chat_id`，Hermes 不向插件提供其父频道；可分别设置线程条目，或设置 `discord` 平台条目。
- `chats` 仅从 `config.json` 读取，没有对应环境变量；条目不能嵌套。

#### 标签占位符 {#tag-placeholders}

`retain_tags`、`recall_tags`、`recall_exclude_tags` 和 `reflect_tags` 支持 `{platform}`、`{chat}`、`{thread}`、`{user}`、`{profile}`、`{workspace}` 和 `{project}`，可在一个库内按会话或主题做筛选：

```json
{ "retain_tags": ["topic:{thread}"], "recall_tags": ["topic:{thread}"], "recall_tags_match": "any_strict" }
```

占位符为空时会省略该标签，例如非线程会话不会添加 `topic:{thread}`，所以上述示例不会按主题限制该会话。标签值不像库名那样被规范化。标签只用于筛选，并非权限边界；非严格匹配还可能包含无标签记忆。

### Recall {#recall}

| 配置项 | 默认值 | 说明 |
|-----|---------|-------------|
| `recall_budget` | `mid` | Recall 搜索预算：`low`、`mid` 或 `high`。 |
| `reflect_budget` | 同 `recall_budget` | `memoranexus_reflect` 和 `recall_prefetch_method: reflect` 的预算：`low`、`mid` 或 `high`。大库中如 `mid` 超时，可单独降低 Reflect 预算。 |
| `recall_prefetch_method` | `recall` | 自动检索方式：`recall` 返回事实，`reflect` 使用 LLM 综合。 |
| `recall_max_tokens` | `4096` | Recall 事实文本的目标 token 预算，不是完整响应的硬上限。如果没有事实能放入预算，服务端可能完整返回最高排名事实，即使它超出预算。 |
| `recall_max_tokens_mode` | `per_bank` | 多库检索时，`per_bank` 为每库请求完整预算；`split` 将预算分给各库，每库至少 1 token。单库结果可能超过份额，因此合并结果没有硬性总量上限。 |
| `recall_max_input_chars` | `800` | 自动 Recall 输入查询的最大字符数。 |
| `recall_prompt_preamble` | — | 注入上下文的记忆前言。 |
| `recall_query_strip_patterns` | — | 每行一个正则表达式或使用 JSON 列表。应用 `recall_max_input_chars` 前，从自动 Recall 查询中去除匹配行；可去除每条消息重复的来源说明等文本。如果全部行都匹配，则使用完整消息。模型收到的消息和 `memoranexus_recall` 工具不受影响。 |
| `session_context` | — | 会话开始时按顺序加入系统提示词的心智模型或页面：JSON 列表或逗号分隔的 `mental_model:<id>`、`page:<id>`；裸 ID 表示心智模型。每项每会话读取一次（不调用 LLM，限时 5 秒），本次会话保持不变；更新在下次会话生效。读取失败会记录警告并跳过；`local_embedded` 的守护进程尚未运行时也会跳过。 |
| `recall_tags` | — | Recall 的标签筛选，可用 JSON 列表（如 `["project-x", "team"]`）或逗号分隔文本（`"project-x, team"`），支持[标签占位符](#tag-placeholders)。 |
| `recall_tags_match` | `any` | 标签匹配方式：`any`、`all`、`any_strict`、`all_strict`。非严格模式可能包含无标签记忆；标签不能代替权限控制。 |
| `recall_exclude_tags` | — | 从自动 Recall 和 `memoranexus_recall` 结果排除的标签，可用 JSON 列表或逗号分隔文本（如 `"draft, scratch"`）。匹配记忆仍留在库中；无标签和其他标签不受影响。可与 `recall_tags` 组合，不影响 Reflect；支持[标签占位符](#tag-placeholders)。 |
| `reflect_tags` | — | 限定 `memoranexus_reflect` 工具及 `recall_prefetch_method: reflect` 的标签，支持 JSON 列表、逗号分隔文本和[标签占位符](#tag-placeholders)。未设置时 Reflect 使用整个库；`recall_tags` 不作用于 Reflect。 |
| `reflect_tags_match` | `any` | `reflect_tags` 的匹配方式。 |
| `recall_types` | `observation` | 自动 Recall 与 `memoranexus_recall` 使用的事实类型，接受逗号分隔文本或 JSON 列表。**默认仅 `observation`**；设为 `observation,world,experience` 可包括原始事实。 |
| `recall_min_scores` | — | 每个分数字段的最低相关性，使用 JSON 对象，如 `{"reranker": 0.25}` 或 `{"semantic": 0.5}`；作用于自动 Recall 和 `memoranexus_recall`，参见下方说明。 |
| `auto_recall` | `true` | 为每轮对话自动检索记忆。 |
| `recall_cron` | `false` | 在定时任务中也启用自动 Recall。默认关闭，因为 Hermes 固定通知可能占满 `recall_max_input_chars` 并影响查询；定时任务仍可使用 `memoranexus_recall` 和 `memoranexus_reflect` 工具。 |
| `recall_sync` | `false` | 对当前消息同步 Recall，增加检索延迟。默认后台执行并可能在下一轮注入；会话首条消息最多等待 3 秒，较慢时首轮可能没有记忆，结果在后续轮次注入。 |
| `recall_indicator` | `true` | 自动 Recall 注入记忆时显示 `💭 MemoraNexus — recalled N memories` 状态。面向客户的智能体可关闭。 |

自动 Recall 与 `memoranexus_recall` 返回的记忆会携带可用日期，例如 `- <text> (mentioned: 2026-10-18) [occurred: 2026-09-01 → 2026-09-03]`。`mentioned` 是陈述时间，`occurred` 是事件发生时间；按 Hermes 配置的时区显示，没有日期则不显示。

> **行为变化：`recall_types` 默认仅为 `observation`。**
>
> 早期默认返回三种事实类型；现在默认只返回观察结果。
>
> 根据 [MemoraNexus 文档](/developer/observations)，观察结果是原始事实之上的整理知识层，会结合证据、去重并随新事实更新；`world` 和 `experience` 是可作为依据的原始事实。每轮注入时，观察结果可减少重复上下文。
>
> 如需扩大范围，可在 `~/.hermes/memoranexus/config.json` 中设置 `"recall_types": "observation,world,experience"`，也可使用 JSON 列表。自动 Recall 与 `memoranexus_recall` 工具都读取该设置；工具本身没有逐次指定 `types` 的参数。

> **提示：使用 `recall_min_scores` 控制偏题结果。**`{"reranker": 0.25}` 和 `{"semantic": 0.5}` 是示例，不代表保证。`final` 对合并结果生效；`reranker` 取决于所配置的重排器，回退到基于排名的方式时可能跳过，部分重排器也会拒绝该阈值。结果带有 `scores` 对象时，插件会过滤缺少指定字段或低于阈值的结果；如果整个 `scores` 缺失，则保留该结果。请使用自己的数据评估，不能把它作为严格访问控制。默认不设置此项。

### 页面 {#pages}

页面是 MemoraNexus 根据记忆库内容生成并更新的文档，每个页面回答一个问题。智能体通过工具访问页面，默认不会自动注入；要在每次会话的系统提示词中加入页面，可使用 `session_context`。

| 配置项 | 默认值 | 说明 |
|-----|---------|-------------|
| `page_tools` | `true` | 为智能体提供 `memoranexus_search_pages`（按主题查找页面名称、ID 和开头文本）、`memoranexus_read_page`（读取完整页面）和 `memoranexus_list_pages`（列出页面及目录）。 |
| `page_create_tool` | `false` | 额外提供 `memoranexus_create_page`，通过名称和要回答的问题创建页面。默认关闭；刷新可能调用模型并产生费用。工具提示仅在用户要求时创建；不能写入的看板工作进程不获得该工具。 |

重命名、移动和删除页面由 MemoraNexus 管理界面处理。

### Retain {#retain}

| 配置项 | 默认值 | 说明 |
|-----|---------|-------------|
| `auto_retain` | `true` | 自动保存对话轮次。子智能体 `delegate_task` 不自动保存；看板工作进程仅在启用 `retain_kanban` 时保存。父会话保留自己的轮次。 |
| `retain_cron` | `false` | 也自动保存定时任务轮次。默认关闭；定时任务仍可使用 `memoranexus_retain` 工具。 |
| `retain_kanban` | `false` | 允许看板工作进程自动保存轮次、使用 `memoranexus_retain` 并镜像内置记忆写入。默认关闭；此时工作进程可检索和 Reflect，但不写入。 |
| `mirror_builtin_memory` | `true` | 将内置 `MEMORY.md` 和 `USER.md` 的新增、替换写入记忆库，标记 `builtin-memory`。关闭后不影响 `memoranexus_retain` 和自动 Retain。 |
| `retain_async` | `true` | 在 MemoraNexus 服务端异步处理 Retain；请求接受不代表处理完成。 |
| `retain_every_n_turns` | `1` | 每 N 轮保存一次；`1` 表示每轮。 |
| `retain_context` | `conversation between Hermes Agent and the User` | 所存记忆的上下文标签。插件还会补充一句说明：工具获取的内容属于来源，并非用户或智能体自身经历。 |
| `retain_tags` | — | 写入记忆的默认标签，与单次工具调用标签合并；接受 JSON 列表、逗号分隔文本及[标签占位符](#tag-placeholders)。 |
| `observation_scopes` | `shared` | 整理时按标签划分观察范围：`shared` 为整个库一个范围（事实保留 `session:`/`parent:` 标签）；`combined` 按完整标签组合；`per_tag` 按每个标签；`all_combinations` 按所有标签子集，费用较高。也可用标签列表的 JSON 列表指定范围，例如 `[["user:alice"], ["project-x"]]`。 |
| `retain_source` | — | 可选的 `metadata.source`，用于标识写入客户端，如 `hermes`；默认不设置。 |
| `retain_strategy` | — | 每条写入发送的 Retain 策略（`MEMORANEXUS_RETAIN_STRATEGY`）。记忆库需在 `retain_strategies` 中定义；服务端忽略未知名称。留空由记忆库决定。 |
| `retain_indicator` | `true` | 保存时显示 `💭 MemoraNexus — saving to memory…`，之前的保存失败也会提示；面向客户的智能体可关闭。 |
| `retain_user_prefix` | `User` | 自动保存的用户轮次前缀。Hermes 标为其他智能体写入的轮次使用该智能体名称；无名称时使用 `Bot`。 |
| `retain_assistant_prefix` | `Assistant` | 自动保存的助手轮次前缀。该轮工具调用列在助手回复前，格式为 `Tool call: name(args)`；参数会截短，不发送工具输出，以减少把外部内容误记成自身经历。 |
| `prefetch_waits_for_retain` | `true` | 后台为下一轮 Recall 做准备时，等待刚保存的轮次可被检索，再执行查询；该等待位于回复路径之外。 |
| `prefetch_retain_drain_timeout` | `10` | 上述后台 Recall 等待保存的最长秒数，超时后仍会查询。 |

**保存失败时。**自动保存首次出错后不会立即全部丢弃：

- 服务器不可达、超时或返回 5xx 时，插件会在后续保存前重试，并在退出时再试一次，最多 5 次。异步重试复用操作 ID，可被服务端视为重放；同步保存若响应丢失，重试可能产生重复。积压队列有上限，超出后可能丢弃条目。
- 服务端已接受但之后处理失败时，插件最多请求服务端重试 3 次，并在每次新保存前检查。进程退出后才出现的失败不会由插件重试，需要在管理台处理。
- 关闭 `store_document_text` 时，无法追加会话文档；插件改为按进程使用单独文档保存轮次。
- 其他不可恢复的 4xx 会记录日志并丢弃该次保存。
- Hermes 退出时仍未发送的保存（排队、失败或 10 秒内未完成）会写入 `~/.hermes/memoranexus/unsent-retains/` 并提示数量；下次会话优先发送到原定记忆库。退出时正在发送的请求可能再次发送；启用 `retain_async` 时服务端可按重放处理。`kill -9` 或断电等硬崩溃仍可能丢失仅在队列中的内容。

**上下文压缩。**自动保存可能被关闭、仍在排队或失败，普通压缩不能保证每一轮都已保存。启用 Hermes `compression.checkpoint_required: true` 后，插件会在压缩前尝试同步保存 `checkpoint:pre-compress`，最多等待 `timeout` 秒。保存失败或超时时，兼容该接口的 Hermes 应保留完整对话而不压缩。未启用 `retain_kanban` 的工作进程不能写入所需检查点；请在实际 Hermes 版本验证。

### 集成方式 {#integration}

| 配置项 | 默认值 | 说明 |
|-----|---------|-------------|
| `memory_mode` | `hybrid` | 将记忆接入智能体的方式。 |

**`memory_mode`：**
- `hybrid`：自动注入上下文，并向 LLM 提供工具。
- `context`：仅自动注入，不提供工具。
- `tools`：仅提供工具，不自动注入。

`tools` 只关闭自动召回注入，不会关闭自动保存对话轮次；如不希望自动保存对话，可设置 `auto_retain: false`。内置记忆镜像是独立开关，可设置 `mirror_builtin_memory: false` 关闭；Retain 工具仍可能写入，应为 API 配置认证和操作权限；MCP 工具允许列表不控制原生插件调用。

### Local Embedded 的 LLM {#local-embedded-llm}

| 配置项 | 默认值 | 说明 |
|-----|---------|-------------|
| `llm_provider` | — | 可选 `openai`、`anthropic`、`gemini`、`groq`、`openrouter`、`minimax`、`ollama`、`lmstudio`、`openai_compatible`；向导建议 `openai`。 |
| `llm_model` | — | 模型名称，如 `gpt-4o-mini`、`qwen/qwen3.5-9b`；向导按提供方建议。 |
| `llm_base_url` | — | `openai_compatible` 的端点地址，例如 `http://192.168.1.10:8080/v1`；回退到 `MEMORANEXUS_API_LLM_BASE_URL`。 |
| `llm_api_key` | — | LLM API 密钥；向导通常将其作为 `MEMORANEXUS_LLM_API_KEY` 保存在 `$HERMES_HOME/.env`，而非配置文件。 |
| `profile` | `hermes` | 本地守护进程配置名称；`~/.memoranexus/profiles/` 下的数据、日志和环境文件以此命名。需要区分本地记忆时，为不同 Hermes 配置指定不同值。 |
| `idle_timeout` | `300` | 守护进程空闲后停止的秒数，`0` 表示持续运行；回退到 `MEMORANEXUS_IDLE_TIMEOUT`。 |
| `port_health_grace_timeout` | `30` | 因健康检查较慢而重启前等待的秒数。繁忙或资源不足时可提高；设置了 `MEMORANEXUS_EMBED_PORT_HEALTH_GRACE_TIMEOUT` 时以其为准。 |

嵌入式守护进程是子进程，无法读取每轮的秘密作用域，因此从 `~/.memoranexus/profiles/<profile>.env` 读取密钥；配置创建或变更时，该文件以仅所有者可访问的方式写入。密钥选择顺序为显式配置、秘密作用域、磁盘上的配置环境文件；新配置没有密钥时不会覆盖已有密钥。

插件只管理该文件中的 LLM、日志级别和空闲超时字段；其他内容（如 memoranexus-embed 记录的端口、租户扩展及 `MEMORANEXUS_API_TENANT_API_KEY`）会保留，不作为配置变更。插件客户端会将该租户密钥发送给守护进程。

## 工具 {#tools}

在 `hybrid` 和 `tools` 记忆模式下可用：

| 工具 | 说明 |
|------|-------------|
| `memoranexus_retain` | 保存信息并提取实体；支持单次调用的可选 `tags`。 |
| `memoranexus_recall` | 多策略搜索，包括语义和实体图。 |
| `memoranexus_reflect` | 使用 LLM 跨记忆综合。 |
| `memoranexus_search_pages` | 按主题查找页面，返回名称、ID 和开头文本（`page_tools`）。 |
| `memoranexus_read_page` | 完整读取一个页面（`page_tools`）。 |
| `memoranexus_list_pages` | 按名称和 ID 列出页面与目录（`page_tools`）。 |
| `memoranexus_create_page` | 仅在用户要求时根据名称和问题创建页面（`page_create_tool`，默认关闭）。 |

插件会提示模型在发现记忆错误或过时时用 `memoranexus_retain` 保存更正。整理过程可能协调新旧事实，但不能保证模型输出或自动替换成功；请在管理台核实保存的事实与观察结果。

## 环境变量 {#environment-variables}

可在当前配置的 `$HERMES_HOME/.env` 中设置。除特别说明外，`config.json` 中的值优先于对应环境变量。

下列变量在对应配置项未设置时使用：

| 变量 | 说明 |
|----------|-------------|
| `MEMORANEXUS_API_KEY` | MemoraNexus API 密钥（`api_key`）。 |
| `MEMORANEXUS_API_URL` | API 地址（`api_url`）。 |
| `MEMORANEXUS_BANK_ID` | 记忆库名；设置后优先于 `config.json` 的 `bank_id`，但 `bank_id_template` 和 `chats` 条目的 `bank_id` 仍优先。 |
| `MEMORANEXUS_TIMEOUT` | API 请求超时秒数（`timeout`）。 |
| `MEMORANEXUS_LLM_API_KEY` | local_embedded 的 LLM 密钥（`llm_api_key`）；也支持 `MEMORANEXUS_API_LLM_API_KEY`。 |
| `MEMORANEXUS_API_LLM_BASE_URL` | local_embedded 的 LLM 端点（`llm_base_url`）。 |
| `MEMORANEXUS_IDLE_TIMEOUT` | 守护进程空闲超时（`idle_timeout`）。 |
| `MEMORANEXUS_EMBED_PORT_HEALTH_GRACE_TIMEOUT` | 守护进程健康检查宽限秒数；优先于 `port_health_grace_timeout`。 |
| `MEMORANEXUS_RETAIN_TAGS` | 写入记忆的默认标签（`retain_tags`）。 |
| `MEMORANEXUS_RETAIN_OBSERVATION_SCOPES` | 观察范围（`observation_scopes`）。 |
| `MEMORANEXUS_RETAIN_SOURCE` | 写入记忆的 `metadata.source`（`retain_source`）。 |
| `MEMORANEXUS_RETAIN_STRATEGY` | 命名 Retain 策略（`retain_strategy`）。 |
| `MEMORANEXUS_RETAIN_USER_PREFIX` | 用户轮次前缀（`retain_user_prefix`）。 |
| `MEMORANEXUS_RETAIN_ASSISTANT_PREFIX` | 助手轮次前缀（`retain_assistant_prefix`）。 |

以下变量**仅在完全没有配置文件时**使用。一旦 `hermes memory setup` 写入 `config.json`，这些变量会被忽略，应改用对应配置项：

| 变量 | 说明 |
|----------|-------------|
| `MEMORANEXUS_MODE` | 模式：`cloud`、`local_embedded` 或 `local_external`（`mode`）。 |
| `MEMORANEXUS_BUDGET` | Recall 预算（`recall_budget`）。 |
| `MEMORANEXUS_REFLECT_BUDGET` | Reflect 预算（`reflect_budget`）。 |
| `MEMORANEXUS_RETAIN_CONTEXT` | 每次保存对话的上下文标签（`retain_context`）。 |
| `MEMORANEXUS_RETAIN_INDICATOR` | `false` 隐藏保存状态（`retain_indicator`）。 |
| `MEMORANEXUS_RECALL_INDICATOR` | `false` 隐藏 Recall 状态（`recall_indicator`）。 |
| `MEMORANEXUS_RECALL_SYNC` | `true` 在回答前同步检索当前消息（`recall_sync`）。 |

## 客户端版本 {#client-version}

当前插件的 `pyproject.toml` 声明 `memoranexus-sdk>=0.10.1,<2` 和 `memoranexus-embed>=0.10.3,<2`，依赖来源指向本项目 Release 的 wheel；请检查实际安装版本是否满足要求。历史 `memoranexus-embed` 0.10.0 曾出现 `Timeout context manager should be used inside a task`；旧更新建议和当前安装器均未端到端验证，修改现有环境前请检查版本与依赖来源。

## Hermes 网关（Telegram、Discord、Slack） {#hermes-gateway-telegram-discord-slack}

插件设计用于 Telegram、Discord 和 Slack 等 Hermes 网关场景；平台可用性、提供方初始化和自动 Recall 需在所用 Hermes 版本测试。本项目尚未端到端验证第三方网关。

面向客户的机器人可考虑关闭 `recall_indicator` 和 `retain_indicator`，以免在用户通道显示 `💭 MemoraNexus` 状态。

要为不同会话、主题或平台设置不同值，请参见[按会话设置](#per-chat-settings--chats)。

## 关闭 Hermes 内置记忆 {#disabling-hermes-built-in-memory}

Hermes 自带基于本地 Markdown 的记忆存储，包括 `MEMORY.md` 和较简短的 `USER.md`。若两个存储同时启用，请先检查实际行为并备份设置，再决定是否关闭。以下命令会修改 Hermes 配置：

```bash
hermes config set memory.memory_enabled false
hermes config set memory.user_profile_enabled false   # optional: the USER.md profile
```

两个选项都设为 `false` 后，内置 `memory` 工具将从智能体中移除；将相同选项设回 `true` 可重新启用。

启用内置存储时，插件设计为将新增和替换写入配置的记忆库，附加 `builtin-memory`、`builtin-target:<memory|user>` 和 `builtin-action:<add|replace>` 标签；删除不会镜像。请核实写入是否成功，不要假定所有条目都已保存。

## 故障排查 {#troubleshooting}

**`/tools` 中没有工具：**插件未配置时不会注册工具。可用 `hermes memory status` 检查活动提供方是否为 `memoranexus`、状态是否为 `Status: available`；`memory_mode: context` 则会主动隐藏工具。

**`Status: not available` 或 `No module named 'memoranexus_client'`：**Hermes 运行环境中可能缺少插件依赖（`memoranexus-sdk`；local_embedded 还需要 `memoranexus-embed`），例如虚拟环境重建或网关在插件安装前启动。运行中的网关使用其启动时的环境。
历史排查建议运行 `hermes pm repair` 和 `hermes gateway restart`；请先核对所用 Hermes 版本的命令和依赖来源。MemoraNexus 服务端作为独立进程运行。嵌入式管理器优先使用可用本地源码或已安装组件，默认不下载缺失的项目包；下载回退需要显式设置 `MEMORANEXUS_EMBED_ALLOW_PACKAGE_DOWNLOAD=1`；管理器不会验证软件源，请自行核验 `uvx` 使用的已配置或默认源。

**`Timeout context manager should be used inside a task`：**历史 `memoranexus-embed` 0.10.0 曾报告此问题。当前插件要求 `memoranexus-embed>=0.10.3,<2`；更新前请检查实际版本和可信依赖来源。安装与升级路径尚未端到端验证。

**本地守护进程无法启动：**检查日志。以下路径使用默认 Hermes 目录和默认 `hermes` 配置；如果自定义了目录或配置名称，请先调整路径。日志可能包含敏感信息。

```bash
cat ~/.hermes/logs/memoranexus-embed.log     # 启动日志
cat ~/.memoranexus/profiles/hermes.log       # 默认 Hermes 配置；自定义时请调整
```

**Recall 没有结果：**检查记忆库、标签、模型和 Retain 操作是否完成；异步请求被接受不代表事实已可检索。仅搜索观察结果时，原始事实可能要等整理后才出现。可用少量虚构事实测试，并检查操作状态和结果；模型调用可能产生费用。
