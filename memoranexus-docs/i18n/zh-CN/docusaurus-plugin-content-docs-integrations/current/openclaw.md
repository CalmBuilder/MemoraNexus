---
sidebar_position: 4
title: "OpenClaw 持久内存与 MemoraNexus | 插件集成"
description: "通过 MemoraNexus 为你的 OpenClaw 代理添加持久化、自动化的记忆功能。本地优先，开源——只需安装一个插件，即可用结构化知识提取和自动 recall 替换内置记忆。"
---

> **包可用性：** MemoraNexus 品牌的软件包目前尚未发布。本页上的包管理器安装命令仅为历史示例，在配置了可信版本之前请勿运行。请使用本仓库中的源代码；在受支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

# OpenClaw

为 [OpenClaw](https://openclaw.ai) 代理提供本地、长期的记忆支持，基于 [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus)。

此插件集成了 [memoranexus-embed](/sdks/cli)，这是一个独立的守护进程，将 MemoraNexus 的记忆引擎（API + PostgreSQL）打包为一个单一命令。所有内容均在你的机器上本地运行，复用你已付费使用的 LLM，且无需额外费用。

[查看更新日志 →](/changelog/integrations/openclaw)

## 快速开始

**步骤 1：安装插件**

```bash
openclaw plugins install npm:@memoranexus/openclaw --force
```

在 OpenClaw 2026.11+ 版本中，`npm:` 前缀很重要，因为裸名称会在 ClawHub 上查找：官方插件不在那里，而 ClawHub 列出的 `memoranexus` 软件包是第三方的。OpenClaw 请求使用 `--force`，因为 npm 软件包会跳过 ClawHub 的审核。对于旧版 OpenClaw，请使用 `openclaw plugins install @memoranexus/openclaw`。

**步骤 2：运行设置向导**

`openclaw plugins install` 将插件解压到 `~/.openclaw/extensions/`，但不会将其二进制文件放入 `PATH`。请通过 `npx` 运行向导——它会从发布的软件包中解析二进制文件：

```bash
npx --package @memoranexus/openclaw memoranexus-openclaw-setup
```

向导会引导你选择三种安装模式之一：

- **Cloud（云）** — 保留兼容性模式。你必须提供明确的 HTTP(S) 服务器 URL 和令牌；未配置托管服务。
- **External API（外部 API）** — 向导默认选择；连接到你自己的 MemoraNexus 部署实例，并提供 URL 和可选令牌（已掩码）。
- **Embedded daemon（嵌入式守护进程）** — 在此机器上启动本地 `memoranexus-embed` 守护进程。提示输入 LLM 提供商（OpenAI / Anthropic / Gemini / Groq / Claude Code / OpenAI Codex / Ollama）和 API 密钥（已掩码）。

向导还会分配 MemoraNexus OpenClaw 的记忆槽位（`plugins.slots.memory`）。OpenClaw 会保持记忆插件禁用状态，直到它拥有该槽位，因此如果你手动配置插件，也请设置此项：`openclaw config set plugins.slots.memory memoranexus-openclaw`。

出于简单起见，交互式向导将凭据以**内联**方式存储在 `openclaw.json` 中。对于 CI/生产环境，你可以将凭据存储为 [`SecretRef`](/)（在启动时从环境变量、文件或执行源解析，永不保存在磁盘上），方法是向非交互式向导传递 `--token-env` / `--api-key-env`，或通过 `openclaw config set ... --ref-source env|file|exec` 切换现有字段。

对于 CI 和脚本化设置，向导也可以非交互方式运行——要么使用内联值，要么使用环境变量引用：

```bash
# Compatibility cloud mode — replace the example URL and provide your own token
npx --package @memoranexus/openclaw memoranexus-openclaw-setup \
    --mode cloud --api-url https://memory.example.com --token-env MEMORANEXUS_CLOUD_TOKEN

# External API (no auth)
npx --package @memoranexus/openclaw memoranexus-openclaw-setup \
    --mode api --api-url https://mcp.memoranexus.example.com --no-token

# Embedded daemon with OpenAI — inline API key
npx --package @memoranexus/openclaw memoranexus-openclaw-setup \
    --mode embedded --provider openai --api-key sk-...

# Embedded daemon with OpenAI — SecretRef
npx --package @memoranexus/openclaw memoranexus-openclaw-setup \
    --mode embedded --provider openai --api-key-env OPENAI_API_KEY

# Embedded daemon with Claude Code (no API key needed)
npx --package @memoranexus/openclaw memoranexus-openclaw-setup \
    --mode embedded --provider claude-code
```

运行 `npx --package @memoranexus/openclaw memoranexus-openclaw-setup --help` 获取完整的标志列表。

**步骤 3：启动 OpenClaw**

```bash
openclaw gateway
```

插件将在每轮对话后自动捕获对话，并在代理响应之前注入相关记忆。

**重要提示：** 上述配置的 LLM **仅用于记忆提取**（后台处理）。你的主 OpenClaw 代理可以使用你单独配置的任何模型。

**正在从 0.5.x 迁移？** 请参阅下面的 [从 0.5.x 迁移](/) 部分，了解 env-var 到 SecretRef 的映射。

## 工作原理

**自动捕获：** 每轮对话后，所有对话内容都会自动存储。事实、实体和关系会在后台提取。

**自动 Recall：** 在每次代理响应之前，相关的记忆会自动注入到上下文中（默认最多 1024 个 token）。代理利用过去的上下文，无需调用工具。

**防止反馈循环：** 插件在存储对话之前会自动剥离注入的记忆标签（`<memoranexus_memories>`）。这可以防止被召回的记忆被重新提取为新的事实，从而导致记忆呈指数级增长和重复条目。

插件会从自动召回查询中移除 OpenClaw 添加的附件和会话包装。写入时会跳过工具发现结果、MemoraNexus 自己的工具调用，以及其他插件注入且并非用户发送的提示。

传统的记忆系统给代理提供了一个 `search_memory` 工具——但模型并不总是一致地使用它。自动 recall 通过在每轮之前自动注入记忆来解决这个问题。

## 配置

### 插件设置

`~/.openclaw/openclaw.json` 中的可选设置：

```json
{
  "plugins": {
    "entries": {
      "memoranexus-openclaw": {
        "enabled": true,
        "config": {
          "apiPort": 9077,
          "embedVersion": "latest"
        }
      }
    }
  }
}
```

**选项：**

- `apiPort` - openclaw 配置守护进程的端口（默认值：`9077`）
- `embedVersion` - memoranexus-embed 版本（默认值：`"latest"`）
- `llmProvider` - 用于记忆提取的 LLM 提供商（`openai`, `anthropic`, `gemini`, `groq`, `ollama`, `openai-codex`, `claude-code`）。除非设置了 `memoranexusApiUrl`，否则必填。
- `llmModel` - 与 `llmProvider` 一起使用的 LLM 模型（如果省略，则使用提供商默认值）
- `llmApiKey` - LLM 提供商的 API 密钥。**敏感信息** — 通过 `openclaw config set ... --ref-source env --ref-id OPENAI_API_KEY` 设置为引用环境变量。
- `llmBaseUrl` - 用于 OpenAI 兼容提供商的可选基础 URL 覆盖（例如 `https://openrouter.ai/api/v1`）
- `bankMission` - 存储在记忆库 `reflect_mission` 上的代理身份/目的。**仅影响 `reflect`** — 不会引导 retain 或 recall。在每个库首次使用时设置一次。
- `retainMission` - 首次使用时盖印到库的 `retain_mission`。引导在 retain 期间提取哪些内容作为事实。
- `observationsMission` - 首次使用时盖印到库的 `observations_mission`。控制整合过程中合成哪些观察结果。
- `retainExtractionMode` - 首次使用库时盖印的事实提取模式：`concise`, `verbose`, `custom`, `verbatim`, 或 `chunks`。留空以保持服务器默认值。
- `enableObservations` - 首次使用库时盖印的 retain 后的观察整合开关。
- `enableAutoConsolidation` - 首次使用库时盖印的自动整合调度开关（通过库配置 API）。
- `dispositionSkepticism` / `dispositionLiteralism` / `dispositionEmpathy` - Reflect 处置特质（`1`–`5`）首次使用时盖印。
- `entityLabels` - 实体的受控词汇表。可以是属性定义列表（例如 `[{ "name": "person", "description": "Human user" }]`）或 `{ "attributes": [...] }` 对象；其他形状将被忽略。首次使用时盖印。
- `dynamicBankId` - 启用按上下文划分的记忆库（默认值：`true`）
- `bankId` - 当 `dynamicBankId` 为 `false` 时使用的静态库 ID。
- `bankIdPrefix` - 库 ID 的可选前缀（例如 `"prod"` → `"prod-slack-C123"` 或 `"prod-shared-bank"`）
- `agentBankMap` - 显式的 `agentId` → `bankId` 路由，在静态/动态派生之前检查。允许一组代理共享一个命名库，而其他代理保留其派生的库。映射的名称按原样使用（不应用 `bankIdPrefix`）。
- `dynamicBankGranularity` - 用于派生库 ID 的字段：`agent`, `channel`, `user`, `provider`（默认值：`["agent", "channel", "user"]`）
- `excludeProviders` - 跳过 recall/retain 的消息提供商（例如 `["slack"]`, `["telegram"]`, `["discord"]`）
- `autoRecall` - 每轮之前自动注入记忆（默认值：`true`）。当代理拥有自己的 recall 工具时，设置为 `false`。
- `memoryMode` - `hybrid`（默认）：自动 recall 加上 `memoranexus_retain` / `memoranexus_recall` / `memoranexus_reflect` 工具。`context`：仅自动 recall。`tools`：仅工具，无自动 recall。参见 [代理工具](/)。
- `allowPageDelete` - 提供 `memoranexus_delete_page_node`，删除文件夹或页面及其下的所有内容。无法撤销。默认值为 `false`。旧名称 `allowKnowledgeDelete` 仍然有效。参见 [代理工具](/)。
- `autoRetain` - 每轮之后自动 retain 对话（默认值：`true`）
- `retainRoles` - 要 retain 的消息角色（默认值：`["user", "assistant"]`）。选项：`user`, `assistant`, `system`, `tool`
- `recallBudget` - Recall 努力程度：`"low"`, `"mid"`, 或 `"high"`（默认值：`"mid"`）。更高的预算使用更多的检索策略以获得更好的结果。
- `recallMaxTokens` - recall 响应的最大 token 数（默认值：`1024`）。控制每轮注入多少记忆上下文。Recall 会用它能找到的最佳匹配项填满这个预算，因此在小型库上，一个狭窄的问题可能会返回大部分内容；降低此值，或使用 `recallMinScores` 切断弱匹配项。
- `recallTopK` - 每轮注入的最大记忆数量（默认值：无限）。
- `recallTypes` - 要 recall 的记忆类型（默认值：`["observation"]`）。选项：`world`, `experience`, `observation`。默认为观察结果——即整合后的去重视图——以避免当许多原始记忆说同样的事情时多次显示相同的答案。尚未整合的事实（新导入或回填，或具有 `enableObservations: false` 的库）在添加 `world` 和 `experience` 之前保持不可见。
- `preferObservations` - 当 `true` 时，recall 丢弃已整合到观察结果中的原始事实，同时保留未整合的事实（默认值：`false`）。将其与包含原始类型的 `recallTypes` 配对（例如 `["observation", "world", "experience"]`），以便在整合赶上之前展示刚刚保留的事实——例如在 `/reset` 之后问“我刚才说了什么？”——而不会重复已经整合的内容。
- `recallIncludeChunks` - 当 `true` 时，`memoranexus_recall` 还返回提取每个记忆的原始文本及其文档 ID，以便代理可以根据其来源检查记忆（默认值：`false`）。自动 recall 不受影响。
- `recallMinScores` - 用于自动 recall 的可选分数下限，按阶段键控（例如 `{"reranker": 0.3}`）。缺失的字段不施加下限；具有缺失或 `null` 分数的记忆通过。重排器分数是查询本地的，因此请将其用作垃圾门而非校准的相关性旋钮。
- `recallContextTurns` - 包含在 recall 查询中的先前用户轮次数量（默认值：`1`）。
- `recallMaxQueryChars` - 组合的 recall 查询的最大字符数（默认值：`800`）。
- `recallPromptPreamble` - 放置在召回记忆上方的自定义前言文本。覆盖内置的指导文本。
- `recallInjectionPosition` - 注入召回记忆的位置：`"user"`（默认值）、`"prepend"` 或 `"append"`。默认值在用户消息之前注入并保留系统提示缓存。当记忆需要系统级上下文时，使用 `"prepend"` 或 `"append"`。
- `recallRoles` - 在组合上下文 recall 查询时包含哪些消息角色（默认值：`["user", "assistant"]`）。
- `retainEveryNTurns` - 每 N 轮 Retain（默认值：`1` = 每轮）。大于 1 的值启用分块保留。当会话结束时（`/new`、`/reset`、网关停止），自上次 retain 以来的轮次会被刷新；在基于 SQLite 的 OpenClaw 上，这需要 2026.10.1 或更高版本。
- `senderPrefixPattern` - 正则表达式，匹配某些频道添加到用户文本前面的人类显示名称前缀（例如 `Alice: today weather?`）。仅提供名称部分——`Alice|Bob` 或 `[A-Za-z ]{1,20}`——`:` 分隔符和锚点由插件添加。设置后，前缀将从 recall 查询和保留的转录中剥离，因此发送者的姓名不再污染向量搜索或被提取为事实。未设置（默认值）不剥离任何内容；无效的正则表达式将被忽略。
- `retainOverlapTurns` - 分块保留触发时包含的额外先前轮次（默认值：`0`）。
- `debug` - 启用调试日志记录（默认值：`false`）。

### 记忆隔离

插件根据对话上下文创建独立的记忆库。默认情况下，库是从 `agent`、`channel` 和 `user` 字段派生的——因此每个唯一的组合都会获得其自己的独立记忆存储。

你可以使用 `dynamicBankGranularity` 自定义用于库分割的字段：

```json
{
  "plugins": {
    "entries": {
      "memoranexus-openclaw": {
        "enabled": true,
        "config": {
          "dynamicBankGranularity": ["provider", "user"]
        }
      }
    }
  }
}
```

在此示例中，记忆按提供商+用户隔离，意味着同一用户在提供商内的所有频道之间共享记忆。

可用的隔离字段：

- `agent` - 代理/机器人身份
- `channel` - 频道或对话 ID。所有 Control UI（仪表板）标签页共享一个频道，`dashboard`；在插件 1.2.2 之前，每个标签页都有自己的库。
- `user` - 与代理交互的用户
- `provider` - 消息提供商（例如 Slack、Discord）

使用 `bankIdPrefix` 跨环境命名空间化库 ID（例如 `"prod"`、`"staging"`）。将 `dynamicBankId` 设置为 `false` 以对所有对话使用单个共享库。在静态模式下，如果设置了 `bankId`，插件会使用它，否则使用默认的 `openclaw` 库名称。

#### 混合共享和隔离库

这两种模式是全有或全无的。当你在一个网关中运行多个代理，并希望其中一些共享知识而其他保持隔离时，使用 `agentBankMap`：

```json
{
  "plugins": {
    "entries": {
      "memoranexus-openclaw": {
        "enabled": true,
        "config": {
          "dynamicBankId": true,
          "dynamicBankGranularity": ["agent", "channel", "user"],
          "agentBankMap": {
            "inbound": "ps-technology",
            "outbound": "ps-technology",
            "limpieza": "ps-limpieza"
          }
        }
      }
    }
  }
}
```

`inbound` 和 `outbound` 代理共享 `ps-technology` 库，`limpieza` 写入 `ps-limpieza`，任何未列出的代理保留其原本会派生的库。映射在静态和动态派生之前进行检查，因此它也优先于配置的 `bankId`。

代理 ID 完全匹配（区分大小写），映射的库名称按原样使用——不应用 `bankIdPrefix`。映射的库在首次使用时仍会接收你配置的库默认值，并且自动 recall、自动 retain 和页面工具都解析相同的映射库。

### 按用户划分的库默认值

启用 `dynamicBankId`（默认值）后，每个派生的库默认只继承 MemoraNexus **服务器** 默认值（`concise` 提取、无实体标签等）。要使每个按用户划分的库与你的预期基础/共享库匹配，请设置以下库默认选项——它们在首次使用前盖印到每个库上，在其第一次 retain 或 recall 之前：

```json
{
  "plugins": {
    "entries": {
      "memoranexus-openclaw": {
        "enabled": true,
        "config": {
          "dynamicBankId": true,
          "dynamicBankGranularity": ["agent", "channel", "user"],
          "retainExtractionMode": "verbose",
          "enableObservations": true,
          "enableAutoConsolidation": true,
          "dispositionSkepticism": 3,
          "dispositionLiteralism": 3,
          "dispositionEmpathy": 4,
          "entityLabels": [
            { "name": "person", "description": "A human user or contact" },
            { "name": "project", "description": "A software project or product" }
          ],
          "retainMission": "Extract durable preferences, decisions, and project context.",
          "observationsMission": "Synthesise stable user preferences and active projects.",
          "bankMission": "You are a helpful assistant with long-term memory across channels."
        }
      }
    }
  }
}
```

未设置的选项不会发送，因此当你仅配置任务时，现有行为保持不变。每个库在每个网关进程中最多配置一次。

### 保留控制

默认情况下，插件在每轮之后保留 `user` 和 `assistant` 消息。你可以自定义此行为：

```json
{
  "plugins": {
    "entries": {
      "memoranexus-openclaw": {
        "enabled": true,
        "config": {
          "autoRetain": true,
          "retainRoles": ["user", "assistant", "system"]
        }
      }
    }
  }
}
```

- `autoRetain` - 设置为 `false` 以完全禁用自动保留（如果你自己处理保留，这很有用）
- `retainRoles` - 控制包含在保留转录中的消息角色。每轮仅保留来自最后一条用户消息的消息，防止重复存储。

- `retainFormat` 默认使用 `json` 保存结构化消息，也可设置为 `text` 使用旧格式。
- `retainToolCalls` 在 JSON 模式下控制是否保存工具调用及结果，默认为 `true`。工具结果最多保留 2,000 字符。

### LLM 配置

> 如果你在快速开始中使用了 `memoranexus-openclaw-setup`，本节
> 已经为你处理完毕——如果你想直接编辑 `openclaw.json`
> 或切换到文件/执行秘密源，请继续阅读。

通过 OpenClaw 的插件配置配置用于记忆提取的 LLM。API 密钥
应存储为 `SecretRef` 值，以便在运行时从环境变量、
挂载文件或 `exec` 风格的秘密管理器（Vault 等）解析，
而不是明文保存在磁盘上。

| 提供商     | `llmProvider`  | API 密钥                             |
| ------------ | -------------- | ----------------------------------- |
| OpenAI       | `openai`       | 必需                            |
| Anthropic    | `anthropic`    | 必需                            |
| Gemini       | `gemini`       | 必需                            |
| Groq         | `groq`         | 必需                            |
| Ollama       | `ollama`       | 非必需（本地）                |
| Claude Code  | `claude-code`  | 非必需（使用 Claude Code CLI） |
| OpenAI Codex | `openai-codex` | 非必需（使用 Codex CLI 认证）  |

**设置提供商 + API 密钥：**

```bash
openclaw config set plugins.entries.memoranexus-openclaw.config.llmProvider openai
openclaw config set plugins.entries.memoranexus-openclaw.config.llmApiKey \
    --ref-source env --ref-provider default --ref-id OPENAI_API_KEY
```

**覆盖模型（可选——MemoraNexus 会为每个提供商选择一个合理的默认值）：**

```bash
openclaw config set plugins.entries.memoranexus-openclaw.config.llmModel gpt-4o-mini
```

**OpenAI 兼容提供商（OpenRouter、Azure OpenAI、vLLM 等）：**

```bash
openclaw config set plugins.entries.memoranexus-openclaw.config.llmProvider openai
openclaw config set plugins.entries.memoranexus-openclaw.config.llmBaseUrl https://openrouter.ai/api/v1
openclaw config set plugins.entries.memoranexus-openclaw.config.llmApiKey \
    --ref-source env --ref-provider default --ref-id OPENROUTER_API_KEY
openclaw config set plugins.entries.memoranexus-openclaw.config.llmModel xiaomi/mimo-v2-flash
```

**使用文件或执行源代替环境变量（适用于 K8s 秘密、Vault 等）：**

```bash
# File source (e.g. mounted Docker/K8s secret)
openclaw config set plugins.entries.memoranexus-openclaw.config.llmApiKey \
    --ref-source file --ref-provider mounted-json --ref-id /providers/openai/apiKey

# Exec source (e.g. HashiCorp Vault)
openclaw config set plugins.entries.memoranexus-openclaw.config.llmApiKey \
    --ref-source exec --ref-provider vault --ref-id openai/api-key
```

相应的秘密提供商需要在你的 OpenClaw 配置下的 `secrets.providers` 中进行配置——参见 `openclaw config set --help` 中的
`--provider-source`/`--provider-path`/`--provider-command` 构建器标志。

### 外部 API（高级）

> `memoranexus-openclaw-setup --mode api --api-url <url>` 涵盖此路径
> 交互式——本节记录底层配置字段。

连接到远程 MemoraNexus API 服务器，而不是运行本地守护进程。这适用于：

- 多个 OpenClaw 实例之间的**共享记忆**
- 具有集中式记忆存储的**生产部署**
- 代理共享知识的**团队环境**

#### 插件配置

在 `~/.openclaw/openclaw.json` 中配置：

```json
{
  "plugins": {
    "entries": {
      "memoranexus-openclaw": {
        "enabled": true,
        "config": {
          "memoranexusApiUrl": "https://your-memoranexus-server.com",
          "memoranexusApiToken": "your-api-token"
        }
      }
    }
  }
}
```

**选项：**

- `memoranexusApiUrl` - 外部 MemoraNexus API 的完整 URL（例如，`https://mcp.memoranexus.example.com`）
- `memoranexusApiToken` - API 认证令牌（可选）。**敏感信息** — 设置为 SecretRef：

  ```bash
  openclaw config set plugins.entries.memoranexus-openclaw.config.memoranexusApiToken \
      --ref-source env --ref-provider default --ref-id MEMORANEXUS_API_TOKEN
  ```

#### 行为

当启用外部 API 模式时：

- **不启动本地守护进程**（没有 memoranexus-embed 进程）
- **健康检查** 在启动时运行以验证 API 连接性
- **所有记忆操作**（retain、recall、reflect）都发送到外部 API
- **启动更快**，因为不需要本地 PostgreSQL 或嵌入模型

#### 验证

检查 OpenClaw 日志以获取外部 API 模式：

```bash
tail -f /tmp/openclaw/openclaw-*.log | grep MemoraNexus

# Should see on startup:
# [MemoraNexus] External API mode enabled: https://your-memoranexus-server.com
# [MemoraNexus] External API health check passed
```

如果你看到守护进程启动消息，请验证你的配置是否正确。

## 回填历史会话

从源码构建 OpenClaw 插件后，可在集成目录运行 `node dist/backfill.js --openclaw-root ~/.openclaw --dry-run` 查看将要导入哪些会话。工具优先读运行中的 Gateway，无法连接时再读本地旧版 JSONL。默认沿用实时写入的库路由和会话筛选规则，无法确认归属的会话会列为跳过。确认目标记忆库和输出后再进行实际写入。

## 检查记忆

### 检查配置

查看插件写入的守护进程配置：

```bash
cat ~/.memoranexus/profiles/openclaw.env
```

这将显示守护进程使用的 LLM 提供商、模型、端口和其他设置。

### 检查守护进程状态

```bash
# Check if daemon is running
uvx memoranexus-embed@latest -p openclaw daemon status

# View daemon logs
tail -f ~/.memoranexus/profiles/openclaw.log
```

### 查询记忆

```bash
# Search memories
uvx memoranexus-embed@latest -p openclaw memory recall openclaw "user preferences"

# View recent memories
uvx memoranexus-embed@latest -p openclaw memory list openclaw --limit 10

# Open web UI (uses openclaw profile's daemon)
uvx memoranexus-embed@latest -p openclaw ui
```

## OpenClaw 兼容性

该插件针对当前 OpenClaw 版本及旧版本进行了测试。
0.12.0 及更高版本适用于 **OpenClaw 2026.7.x 至 2026.11.x**。

**如果你使用的是 OpenClaw 2026.8.1 或更高版本，请升级到插件 0.12.0。** OpenClaw
2026.8.1 改变了它附加到每条消息的对话元数据的标记方式。早期版本的插件不再识别这些标记，导致受影响的设置出现三个问题：

- 轮次被跳过而不是被记住，网关日志中出现 `missing stable sender identity`。
- OpenClaw 的内部路由细节（发送者和频道 ID）被存储为对话的一部分，因此它们可能会在后续的回忆中出现。
- 自动 recall 有时使用该元数据进行搜索，而不是你实际说的话，返回不相关的记忆。

0.12.0 读取旧的和新的标记，因此它在任何受支持的 OpenClaw 版本上都是安全的——你不需要匹配插件和 OpenClaw 版本。

在 OpenClaw 2026.8.1 或更高版本上安装后，预计会出现两件事：

- 安装打印
  `Exclusive slot "memory" switched from "memory-core" to "memoranexus-openclaw"`。
  这是正确的：MemoraNexus 替换了 OpenClaw 的内置记忆。
- `openclaw plugins doctor` 然后报告 `memory-core` 未被选中用于
  记忆槽。这是预期的，不是错误——它是 OpenClaw 指出
  其内置记忆退出了。

:::note 从 0.11.1 或更早版本升级
安装 0.11.x 可能会失败并出现
`npm error Cannot read properties of null (reading 'edgesOut')`。那是
插件中的打包问题，由 npm 注册表的更改触发，
已在 0.12.0 中修复——使用新版本重试安装。
:::

## 故障排除

### 插件未加载

```bash
openclaw plugins list | grep memoranexus
# Should show: ✓ enabled │ MemoraNexus Memory │ ...

# MemoraNexus must hold the memory slot, or OpenClaw keeps it disabled
# ("plugin disabled (memory slot set to "memory-core")"). The setup wizard sets it.
openclaw config set plugins.slots.memory memoranexus-openclaw

# Reinstall if needed
openclaw plugins install npm:@memoranexus/openclaw --force
```

### 守护进程未启动

```bash
# Check daemon status (note: -p openclaw uses the openclaw profile)
uvx memoranexus-embed@latest -p openclaw daemon status

# View logs for errors
tail -f ~/.memoranexus/profiles/openclaw.log

# Check configuration
cat ~/.memoranexus/profiles/openclaw.env

# List all profiles
uvx memoranexus-embed@latest profile list
```

### 缺少 API 密钥错误

确保你已通过 `openclaw config set` 配置了 LLM 提供商
（或使用不需要密钥的提供商）：

```bash
# Option 1 — OpenAI (requires OPENAI_API_KEY in your env)
openclaw config set plugins.entries.memoranexus-openclaw.config.llmProvider openai
openclaw config set plugins.entries.memoranexus-openclaw.config.llmApiKey \
    --ref-source env --ref-provider default --ref-id OPENAI_API_KEY

# Option 2 — Anthropic
openclaw config set plugins.entries.memoranexus-openclaw.config.llmProvider anthropic
openclaw config set plugins.entries.memoranexus-openclaw.config.llmApiKey \
    --ref-source env --ref-provider default --ref-id ANTHROPIC_API_KEY

# Option 3 — Claude Code (no API key needed)
openclaw config set plugins.entries.memoranexus-openclaw.config.llmProvider claude-code

# Option 4 — OpenAI Codex (no API key needed)
openclaw config set plugins.entries.memoranexus-openclaw.config.llmProvider openai-codex

# Verify the config is valid
openclaw config validate

# Inspect the current value
openclaw config get plugins.entries.memoranexus-openclaw.config.llmProvider
```

如果你使用了 `--ref-source env`，请仔细检查引用的环境变量
（例如 `OPENAI_API_KEY`）是否在运行 `openclaw gateway` 的 shell 中导出。

## 代理工具

该插件赋予代理与 Hermes 集成相同的三个记忆工具：

- `memoranexus_retain` 存储代理想要记住的内容（`content`，以及可选的 `context`、`tags` 和 `occurred_at`）。配置的 `retainTags` 会添加到其标签中。
- `memoranexus_recall` 使用与自动 recall 相同的设置搜索记忆（`recallBudget`、`recallMaxTokens`、`recallTypes`、`preferObservations`、`recallMinScores`）。启用 `recallIncludeChunks` 时，每个记忆后面都会跟随其来源文本。
- `memoranexus_reflect` 通过对记忆进行推理来回答问题。

它还赋予代理 MemoraNexus 的页面工具，与 MemoraNexus 的 MCP 服务器提供的相同：

- `memoranexus_get_page_tree`、`memoranexus_search_pages` 和 `memoranexus_get_page` 浏览、搜索和阅读库的页面。
- `memoranexus_create_page_folder`、`memoranexus_create_page` 和 `memoranexus_update_page_node` 组织它们并创建新页面，MemoraNexus 从记忆中写入并保持更新。
- `memoranexus_delete_page_node` 删除文件夹或页面及其下的所有内容。无法撤销，因此仅在启用 `allowPageDelete: true` 时才提供。

重命名之前，它们是 `memoranexus_get_knowledge_base_tree`、`memoranexus_search_knowledge_base`、`memoranexus_get_knowledge_page`、`memoranexus_create_knowledge_folder`、`memoranexus_create_knowledge_page`、`memoranexus_update_knowledge_node` 和 `memoranexus_delete_knowledge_node`。你的 OpenClaw 配置中的工具允许列表如果命名了旧工具，则需要使用新名称；插件在启动时为在那里找到的每个旧名称记录警告。

没有工具接受库参数。每次调用都使用此会话的自动 recall 和自动 retain 使用的库，因此 `agentBankMap` 以及按代理、按频道和按用户的库都适用，代理无法访问另一个代理或用户的记忆。自动 recall 会跳过的会话（例如，当库按用户键控但没有稳定发送者时）会收到错误而不是猜测的库。

会话过滤器也适用：匹配 `ignoreSessionPatterns` 的会话没有工具，匹配 `statelessSessionPatterns` 的会话在 `skipStatelessSessions` 开启时没有工具，而在关闭时只有读取工具（`memoranexus_recall`、`memoranexus_reflect` 和页面读取）。

`memoryMode` 决定代理获得什么，类似于 Hermes 的 `memory_mode`：

- `hybrid`（默认）：自动 recall 和工具。
- `context`：仅自动 recall，无工具。
- `tools`：仅工具，无自动 recall。

```bash
openclaw config set plugins.entries.memoranexus-openclaw.config.memoryMode tools
```

**Active Memory**（OpenClaw 2026.11+）使用 `memoranexus_recall` 运行其深度 recall 轮次；插件为其命名 Active Memory，因此不需要 `toolsAllow` 列表。该轮次没有自动 recall 且不被保存，因为它是内部搜索，不属于对话的一部分。

**`memory_search` 和 `memory_get` 是 memory-core 的工具，而不是 MemoraNexus 的。** 一旦 MemoraNexus 持有记忆槽，OpenClaw 就不再提供它们，允许列表将它们会使模型一无所获。改为允许 `memoranexus_recall`（和 `memoranexus_reflect`）；它们搜索自动 recall 使用的相同库。

## OpenClaw 的记忆页面、状态和搜索

在 OpenClaw 2026.10 或更高版本上，插件注册为 OpenClaw 的原生记忆提供商。OpenClaw 自身的记忆随后从 MemoraNexus 读取，而不是报告“记忆插件不可用”：

- `memory.status` 和记忆页面报告 MemoraNexus 的健康状况。
- 网关 `memory.search`（带有 `version: 2`）和 `memory.get` 返回 MemoraNexus 记忆。

搜索是只读的，并且仅回答有权查看整个库的调用者：操作员，或代理所有者的私有会话。当代理的库仅依赖于代理时，它可以工作：`dynamicBankGranularity: ["agent"]`、静态 `bankId` 或 `agentBankMap` 条目。当库按用户或频道键控（默认粒度）时，OpenClaw 无法确定要搜索哪个用户的库，因此搜索被拒绝，状态仍报告就绪。提示侧 recall 仍保留在 `autoRecall`，因此开启此功能永远不会双重注入记忆。较旧的 OpenClaw 版本会忽略它。

## 限制

### 不支持 `memory-wiki` 桥接模式

`memoranexus-openclaw` 不导出 OpenClaw `publicArtifacts`，因此 OpenClaw 的
`memory-wiki` **桥接模式**（`vaultMode: "bridge"`）不受支持。启用
MemoraNexus 插件后，`openclaw wiki bridge import` 导入 `0` 工件并
`openclaw wiki status` 警告活动记忆插件未导出任何
公共记忆工件。

这仅适用于 wiki 桥接。MemoraNexus 自身的记忆正常工作——
retain / recall / reflect、共享库和上面的外部-API 设置均不受影响。

### 验证是否正常工作

检查网关日志中的记忆操作：

```bash
tail -f /tmp/openclaw/openclaw-*.log | grep MemoraNexus

# Should see on startup:
# [MemoraNexus] ✓ Using provider: openai, model: gpt-4o-mini
# or
# [MemoraNexus] ✓ Using provider: claude-code, model: claude-sonnet-4-20250514

# Should see after conversations:
# [MemoraNexus] Retained X messages for session ...
# [MemoraNexus] Auto-recall: Injecting X memories
```

## 从 0.5.x 迁移

0.6.0 从插件中移除了所有进程环境读取。以前来自 shell 环境变量的配置现在必须通过 OpenClaw 的插件配置进行（使用 `SecretRef` 处理凭据）。插件不再从 `OPENAI_API_KEY` / `ANTHROPIC_API_KEY` 等自动检测提供商——你必须显式设置
`llmProvider`。

| 旧版 (0.5.x)                              | 新版 (0.6.0)                                                                                                                                                                                                 |
| ---------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `OPENAI_API_KEY=…`（自动检测）       | `openclaw config set plugins.entries.memoranexus-openclaw.config.llmProvider openai` <br/> `openclaw config set plugins.entries.memoranexus-openclaw.config.llmApiKey --ref-source env --ref-id OPENAI_API_KEY` |
| `MEMORANEXUS_API_LLM_PROVIDER=…`           | `openclaw config set plugins.entries.memoranexus-openclaw.config.llmProvider …`                                                                                                                               |
| `MEMORANEXUS_API_LLM_MODEL=…`              | `openclaw config set plugins.entries.memoranexus-openclaw.config.llmModel …`                                                                                                                                  |
| `MEMORANEXUS_API_LLM_API_KEY=…`            | `openclaw config set plugins.entries.memoranexus-openclaw.config.llmApiKey --ref-source env --ref-id …`                                                                                                       |
| `MEMORANEXUS_API_LLM_BASE_URL=…`           | `openclaw config set plugins.entries.memoranexus-openclaw.config.llmBaseUrl …`                                                                                                                                |
| `MEMORANEXUS_EMBED_API_URL=…`              | `openclaw config set plugins.entries.memoranexus-openclaw.config.memoranexusApiUrl …`                                                                                                                           |
| `MEMORANEXUS_EMBED_API_TOKEN=…`            | `openclaw config set plugins.entries.memoranexus-openclaw.config.memoranexusApiToken --ref-source env --ref-id …`                                                                                               |
| `MEMORANEXUS_BANK_ID=…`                    | `openclaw config set plugins.entries.memoranexus-openclaw.config.bankId …`                                                                                                                                    |
| `llmApiKeyEnv: "MY_KEY"`（插件配置） | `llmApiKey` 配置为使用 `--ref-id MY_KEY` 的 SecretRef                                                                                                                                                |

如果你的 shell 已经导出了 `OPENAI_API_KEY`，上述 SecretRef 配置
在启动时解析为相同的值——你不需要更改 shell 设置，只需让插件显式指向该变量即可。迁移后运行
`openclaw config validate` 以确认新结构解析正确。
