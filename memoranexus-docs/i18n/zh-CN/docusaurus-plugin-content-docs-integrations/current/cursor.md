---
sidebar_position: 6
title: "Cursor 持久内存与 MemoraNexus | 集成"
description: "通过 MemoraNexus 为 Cursor 添加长期记忆。利用 Cursor 的插件架构，在会话开始时自动回忆相关上下文，并在每次任务后保留对话记录。"
---

> **包可用性：** 目前尚未发布带有 MemoraNexus 品牌标识的软件包。本页面上的软件包管理器安装命令仅为历史示例，在配置了可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何由 MemoraNexus 管理的云环境、注册页面、公共软件包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布的说明均描述了一个未经核实的历史工作流程。请使用您自行操作的服务器和凭据。


# Cursor

基于 [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) 为 [Cursor](https://cursor.com) 提供的仿生长期记忆。在会话开始时自动回忆相关的项目上下文，并在每次任务后保留对话记录 —— 适配了 Cursor 基于钩子的插件架构以及用于按需工具的 MCP。

[查看更新日志 →](/changelog/integrations/cursor)

## 工作原理

MemoraNexus 插件使用两种互补机制：

| | 插件钩子（自动） | MCP 工具（按需） |
|--|--------------------------|----------------------|
| **安装** | `pip install memoranexus-cursor && memoranexus-cursor init` | 由 `init` 自动配置 |
| **Recall** | 会话开始 — 通过 `additionalContext` 注入记忆 | 代理在会话期间调用 `recall` 工具 |
| **Retain** | 任务停止时自动执行 | 代理显式调用 `retain` 工具 |
| **Reflect** | 无法通过钩子获取 | 作为工具可用 |
| **最佳用途** | 无需用户干预的环境项目记忆 | 定向查找和显式记忆操作 |

两者均由单个 `memoranexus-cursor init` 命令设置。如果您只需要钩子功能，请使用 `--no-mcp` 跳过 MCP 集成。

## 快速入门

```bash
# 1. Install the plugin
pip install memoranexus-cursor
cd /path/to/your-project

# 2a. Connect to a server you operate
memoranexus-cursor init --api-url http://localhost:8888 --api-token YOUR_MEMORANEXUS_API_TOKEN

# 2b. Or connect to a local MemoraNexus server
memoranexus-cursor init --api-url http://localhost:8888

# 3. Fully quit and reopen Cursor — plugins load at startup
```

使用您的服务器操作员提供的所有端点和所需令牌，或使用 Docker 本地启动 MemoraNexus：

```bash
export OPENAI_API_KEY=your-key
# Requires a locally built memoranexus:local image; no public image is configured.
docker run --rm -it --pull never -p 8888:8888 \
  -e MEMORANEXUS_API_LLM_API_KEY=$OPENAI_API_KEY \
  -e MEMORANEXUS_API_LLM_MODEL=gpt-4o-mini \
  -v $HOME/.memoranexus-docker:/home/memoranexus/.pg0 \
  memoranexus:local
```

### `init` 的作用

- 将插件文件复制到 `.cursor-plugin/memoranexus-memory/`
- 写入/合并项目 `.cursor/hooks.json`，以便 Cursor 注册钩子。Cursor 仅从 `.cursor/hooks.json`（工作区）或 `~/.cursor/hooks.json`（用户）加载钩子 —— 仅靠 `.cursor-plugin/` 下的文件是不够的。您已有的钩子将被保留，重新运行 `init` 仅替换 MemoraNexus 自己的条目。
- 如果文件尚不存在，则创建包含您连接设置的 `~/.memoranexus/cursor.json`
- 写入包含用于按需工具的 MemoraNexus MCP 端点的 `.cursor/mcp.json`
- 使用 `--force` 覆盖现有安装
- 使用 `--no-mcp` 跳过 MCP 配置

`memoranexus-cursor uninstall` 会撤销所有操作：插件目录、MemoraNexus 的 `.cursor/hooks.json` 条目、MCP 服务器条目、生成的会话规则文件及其 `.gitignore` 行。

:::caution
如果您将插件添加到已打开的工作区，请**完全退出 Cursor 并重新打开它**。插件在启动时加载 —— 简单的窗口重载是不够的。
:::

## 功能

- **会话 recall** — 在每个会话开始时，查询 MemoraNexus 以获取相关的项目记忆，并通过 `additionalContext` 将其作为上下文注入（对聊天不可见，对代理可见）
- **自动 retain** — 每次任务完成后，提取并保留对话内容到 MemoraNexus 进行长期存储
- **按需 MCP 工具** — `recall`、`retain` 和 `reflect` 工具，用于显式的会话期间记忆操作
- **按需 recall 技能** — 使用 `memoranexus-recall` 技能进行手动记忆查找
- **守护进程管理** — 可以自动在本地启动/停止 `memoranexus-embed` 或连接到外部 MemoraNexus 服务器
- **动态库 ID** — 支持按代理、按项目或按会话的记忆隔离
- **零运行时依赖项** — 插件脚本仅使用纯 Python 标准库

## 架构

该插件使用 Cursor 的钩子系统：

| 钩子 | 事件 | 目的 |
|------|-------|---------|
| `session_start.py` | `sessionStart` | **会话 recall** — 查询记忆，作为 `additionalContext` 注入 |
| `retain.py` | `stop` | **自动 retain** — 提取转录内容，POST 到 MemoraNexus |
| `retain.py` | `sessionEnd` | **最终刷新** — retain 轮次窗口未能处理的任何内容 |

`sessionStart` 钩子在新的 Cursor 会话开始时触发一次。它执行广泛的项目级 recall 并将相关记忆作为隐藏上下文注入。

`retain.py` 也在 `sessionEnd` 上运行。如果没有它，所有短于 `retainEveryNTurns` 的对话都会直接丢失：在默认为 10 的情况下，一个七轮次的聊天会触发 `stop` 七次，轮次门控拒绝所有七次，且会话永远不会被存储。`sessionEnd` 绕过了轮次窗口，因此会话的尾部始终会被保留。插件跟踪每个会话已保留的转录消息数量，因此这两个事件之间的重叠不会导致双重存储。

`init` 命令还配置了 Cursor 的 MCP 支持（`.cursor/mcp.json`），以连接到 MemoraNexus 的 MCP 端点，从而为代理提供明确的 `recall`、`retain` 和 `reflect` 工具以供会话期间使用。

此外，该插件还提供：
- **技能**（`memoranexus-recall`）— 按需记忆查询
- **规则**（`memoranexus-memory.mdc`）— 始终运行的规则，指示代理利用回忆起的记忆和 MCP 工具

## 连接模式

### 1. 外部 API（生产环境推荐）

连接到正在运行的 MemoraNexus 服务器（云端或自托管）。不需要本地 LLM —— 服务器负责事实提取。

```json
{
  "memoranexusApiUrl": "https://your-memoranexus-server.com",
  "memoranexusApiToken": "your-token"
}
```

### 2. 本地守护进程（自动管理）

插件通过 `uvx` 自动启动和停止 `memoranexus-embed`。需要 LLM 提供商 API 密钥用于本地事实提取。

设置 LLM 提供商：
```bash
export OPENAI_API_KEY="sk-your-key"
# or
export ANTHROPIC_API_KEY="your-key"
```

模型由 MemoraNexus API 自动选择。要覆盖，请设置 `MEMORANEXUS_LLM_MODEL`。

### 3. 现有本地服务器

如果您已经在运行 `memoranexus-embed`，请将 `memoranexusApiUrl` 留空，并将 `apiPort` 设置为与您的服务器端口匹配。插件将自动检测到它。

## 配置

所有设置都位于 `~/.memoranexus/cursor.json` 中。每个设置也可以通过环境变量进行覆盖。插件附带合理的默认值 —— 您只需配置想要更改的内容。

**加载顺序**（后面的条目优先）：
1. 内置默认值（硬编码在插件中）
2. 插件 `settings.json`（随插件一起分发，位于 `CURSOR_PLUGIN_ROOT/settings.json`）
3. 用户配置（`~/.memoranexus/cursor.json` — 推荐用于您的覆盖）
4. 环境变量

---

### 连接与守护进程

| 设置 | 环境变量 | 默认值 | 描述 |
|---------|---------|---------|-------------|
| `memoranexusApiUrl` | `MEMORANEXUS_API_URL` | `""`（空） | 外部 MemoraNexus API 服务器的 URL。当为空时，插件使用本地守护进程。 |
| `memoranexusApiToken` | `MEMORANEXUS_API_TOKEN` | `null` | 外部 API 的身份验证令牌。仅在设置 `memoranexusApiUrl` 时需要。 |
| `apiPort` | `MEMORANEXUS_API_PORT` | `9077` | 本地 `memoranexus-embed` 守护进程使用的端口。 |
| `embedVersion` | `MEMORANEXUS_EMBED_VERSION` | `"latest"` | 仅在明确启用软件包下载时使用的版本。 |
| `embedPackagePath` | `MEMORANEXUS_EMBED_PACKAGE_PATH` | `null` | 开发用的 `memoranexus-embed` 签出本地路径。 |
| `allowPackageDownload` | `MEMORANEXUS_EMBED_ALLOW_PACKAGE_DOWNLOAD` | `false` | 仅在配置了可信软件包源后才允许软件包下载。 |

---

### LLM 提供商（仅限本地守护进程）

这些设置配置本地守护进程用于事实提取的 LLM。当连接到外部 API 时，它们将被**忽略**。

| 设置 | 环境变量 | 默认值 | 描述 |
|---------|---------|---------|-------------|
| `llmProvider` | `MEMORANEXUS_LLM_PROVIDER` | 自动检测 | LLM 提供商：`openai`、`anthropic`、`gemini`、`groq`、`ollama`。通过检查 API 密钥环境变量来自动检测。 |
| `llmModel` | `MEMORANEXUS_LLM_MODEL` | 提供商默认 | 覆盖所选提供商的默认模型。 |
| `llmApiKeyEnv` | — | 提供商标准 | 保存 API 密钥的环境变量的名称，如果不是标准的话。 |

---

### 记忆库

**库**是一个隔离的记忆存储 —— 就像单独的“大脑”。

| 设置 | 环境变量 | 默认值 | 描述 |
|---------|---------|---------|-------------|
| `bankId` | `MEMORANEXUS_BANK_ID` | `"cursor"` | 当 `dynamicBankId` 为 `false` 时的库 ID。 |
| `bankMission` | `MEMORANEXUS_BANK_MISSION` | 通用助手提示 | 代理身份和目的的描述。 |
| `dynamicBankId` | `MEMORANEXUS_DYNAMIC_BANK_ID` | `false` | 当 `true` 时，从上下文字段派生唯一的库 ID（参见 `dynamicBankGranularity`）。 |
| `dynamicBankGranularity` | — | `["agent", "project"]` | 组合用于动态库 ID 的字段：`agent`、`project`、`session`、`channel`、`user`。 |
| `bankIdPrefix` | — | `""` | 预置到所有库 ID 的字符串，用于命名空间。 |
| `agentName` | `MEMORANEXUS_AGENT_NAME` | `"cursor"` | 在动态库 ID 派生中用于 `agent` 字段的名称。 |

---

### 会话 Recall

会话 recall 在每个会话开始时运行一次。它查询 MemoraNexus 以获取相关的项目记忆，并将其作为隐藏的 `additionalContext` 注入到代理的上下文中。

| 设置 | 环境变量 | 默认值 | 描述 |
|---------|---------|---------|-------------|
| `autoRecall` | `MEMORANEXUS_AUTO_RECALL` | `true` | 会话 recall 的主开关。 |
| `recallBudget` | `MEMORANEXUS_RECALL_BUDGET` | `"mid"` | 搜索彻底性：`"low"`、`"mid"`、`"high"`。 |
| `recallMaxTokens` | `MEMORANEXUS_RECALL_MAX_TOKENS` | `1024` | 回忆记忆块中的最大令牌数。 |
| `recallTypes` | — | `["world", "experience"]` | 要检索的记忆类型。 |
| `recallMaxQueryChars` | `MEMORANEXUS_RECALL_MAX_QUERY_CHARS` | `800` | 查询的最大字符长度。 |

---

### 自动 Retain

自动 retain 在代理完成任务后运行。它提取对话转录内容并将其发送到 MemoraNexus。

| 设置 | 环境变量 | 默认值 | 描述 |
|---------|---------|---------|-------------|
| `autoRetain` | `MEMORANEXUS_AUTO_RETAIN` | `true` | 自动 retain 的主开关。 |
| `retainMode` | `MEMORANEXUS_RETAIN_MODE` | `"full-session"` | 保留策略。`"full-session"` 或 `"chunked"`。 |
| `retainEveryNTurns` | `MEMORANEXUS_RETAIN_EVERY_N_TURNS` | `10` | retain 的频率。`1` = 每轮。 |
| `retainOverlapTurns` | — | `2` | 为了连续性而从前一个块中包含的额外轮次。 |
| `retainContext` | `MEMORANEXUS_RETAIN_CONTEXT` | `"cursor"` | 保留记忆的源标签。 |
| `retainToolCalls` | — | `false` | 当前 Cursor 的会话数据源不提供工具调用。此选项为兼容保留。 |

---

### 调试

| 设置 | 环境变量 | 默认值 | 描述 |
|---------|---------|---------|-------------|
| `debug` | `MEMORANEXUS_DEBUG` | `false` | 启用冗长日志记录到 stderr。前缀为 `[MemoraNexus]`。 |

## 验证插件钩子

插件在每次钩子调用时都会写入一个状态文件 —— 即使没有找到记忆或跳过了 retain。检查它们以确认钩子正在触发：

```bash
# Default location when CURSOR_PLUGIN_DATA is not set:
cat ~/.memoranexus/cursor-state/state/last_recall.json
cat ~/.memoranexus/cursor-state/state/last_retain.json
```

每个文件包含：
- `saved_at` — 上次调用的时间戳
- `status` — `success`、`empty`、`skipped` 或 `error` 之一
- `bank_id` — 使用的库（在 `success` 和 `empty` 上存在）
- `mode` — 始终为 `plugin`
- `hook` — `sessionStart` 用于 recall
- `result_count`（recall）或 `message_count`（retain）— 在 `success` 上存在

如果您在使用 Cursor 时 `saved_at` 更新了，则钩子正在触发。检查 `status` 以了解发生了什么。

## 故障排除

**插件未激活**：检查插件目录中是否存在 `.cursor-plugin/plugin.json`。在 `~/.memoranexus/cursor.json` 中启用 `"debug": true` 并检查 stderr 输出。

**在代理窗口中看到“在 memoranexus 中运行了 Recall”？** 那是 MCP，而不是插件。基于插件的 recall 是静默的 —— 它通过 `additionalContext` 注入上下文，没有可见的工具调用。如果您看到显式的 MemoraNexus 工具调用，则您在 `.cursor/mcp.json` 中配置了 MCP。两者可以同时工作。

**Recall 返回无记忆**：验证 MemoraNexus 服务器是否可达（`curl http://localhost:9077/health`）。记忆至少需要一个 retain 周期。

**守护进程未启动**：确保设置了 LLM API 密钥。查看 `~/.memoranexus/profiles/cursor.log` 处的守护进程日志。

**会话启动时延迟高**：会话 recall 钩子有 15 秒的超时时间。使用 `recallBudget: "low"` 或减少 `recallMaxTokens`。
