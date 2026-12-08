---
sidebar_position: 5
---

# MCP 服务器

MemoraNexus 包含一个内置的 [模型上下文协议 (MCP)](https://modelcontextprotocol.io/) 服务器，允许 AI 助手直接存储和检索记忆。

## 访问

MCP 服务器**默认启用**，并挂载在 API 服务器的 `/mcp` 上。每个记忆库都有自己独立的 MCP 端点：

```
http://localhost:8888/mcp/{bank_id}/
```

例如，要连接到记忆库 `alice`：
```
http://localhost:8888/mcp/alice/
```

要禁用 MCP 服务器，请设置环境变量：

```bash
export MEMORANEXUS_API_MCP_ENABLED=false
```

## 身份验证

默认情况下，MCP 端点是**开放**的（无需身份验证）。

要启用身份验证，请配置 API 密钥租户扩展：

```bash
export MEMORANEXUS_API_TENANT_EXTENSION=memoranexus_api.extensions.builtin.tenant:ApiKeyTenantExtension
export MEMORANEXUS_API_TENANT_API_KEY=your-secret-key
```

当启用身份验证时，请在 `Authorization` 标头中包含你的 API 密钥：

### Claude Code

```bash
claude mcp add --transport http memoranexus http://localhost:8888/mcp \
  --header "Authorization: Bearer your-secret-key" \
  --header "X-Bank-Id: my-bank"
```

### Claude Desktop

添加到 `~/.claude_desktop_config.json`：

```json
{
  "mcpServers": {
    "memoranexus": {
      "url": "http://localhost:8888/mcp",
      "headers": {
        "Authorization": "Bearer your-secret-key",
        "X-Bank-Id": "my-bank"
      }
    }
  }
}
```

### 直接 HTTP 请求

```bash
curl -X POST http://localhost:8888/mcp \
  -H "Authorization: Bearer your-secret-key" \
  -H "X-Bank-Id: my-bank" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc": "2.0", "method": "tools/list", "id": 1}'
```

如果密钥缺失或无效，请求将收到 `401 Unauthorized` 响应。

## 记忆库选择

记忆库按以下优先级顺序解析：

1. **URL 路径**（最高优先级）：`http://localhost:8888/mcp/my-bank/`
2. **X-Bank-Id 标头**：`--header "X-Bank-Id: my-bank"`
3. **默认值**：使用 `MEMORANEXUS_MCP_BANK_ID` 环境变量（默认："default"）

## 独立端点

与传统的 MCP 服务器不同，后者需要显式标识符的工具，MemoraNexus 使用**独立于记忆库的端点**。`bank_id` 是 URL 路径的一部分，因此工具不需要指定使用哪个记忆库——它从连接中隐含确定。

这种设计：
- **简化了工具使用** — 无需在每个调用中传递 `bank_id`
- **强制执行隔离** — 每个 MCP 连接都限定于单个记忆库
- **支持多租户设置** — 将不同用户连接到不同的端点

## 两种模式

MCP 服务器根据 URL 以两种模式运行：

| 模式 | URL | 工具 | bank_id |
|------|-----|-------|---------|
| **单记忆库** | `/mcp/{bank_id}/` | 27 个工具（记忆、思维模型、指令、文档、操作、标签、记忆库管理） | 从 URL 隐式获取 |
| **多记忆库** | `/mcp/` | 所有 30 个工具，包括 `list_banks`、`create_bank`、`get_bank_stats` | 每个工具上的显式 `bank_id` 参数 |

**单记忆库模式**（推荐）将所有操作限定于 URL 中的记忆库。工具不暴露 `bank_id` 参数。

**多记忆库模式** 暴露所有带有可选 `bank_id` 参数的工具，以及记忆库管理工具（`list_banks`、`create_bank`、`get_bank_stats`）。

## 工具元数据和说明

MemoraNexus 可以将特定于部署的指导附加到 `retain` 和 `recall` MCP 工具描述中。当客户端应该看到本地规则（例如使用哪些标签或保留哪些记忆）时，在 API 服务器上设置 `MEMORANEXUS_API_MCP_INSTRUCTIONS`。

```bash
export MEMORANEXUS_API_MCP_INSTRUCTIONS="Use project:<name> tags for project-specific memories."
```

读取工具注释的 MCP 客户端还会从内置工具中接收安全提示：

- 只读操作如 `recall`、`reflect`、`list_*` 和 `get_*` 标记为 `readOnlyHint: true`。
- 删除、清除和使无效操作标记为 `destructiveHint: true`。
- `openWorldHint` 对于内置工具来说是 `false`，因为 MemoraNexus 在其配置的内存存储上运行，而不是开放的互联网。
- 写入操作如 `retain`、`create_*`、`update_*`、`refresh_mental_model` 和 `cancel_operation` 不标记为破坏性。

---

## 可用工具

### retain

将信息存储到长期记忆中。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `content` | string | Yes | 要存储的事实或记忆 |
| `context` | string | No | 记忆的类别（默认：`general`） |
| `timestamp` | string | No | 事件发生的 ISO 8601 时间戳 |
| `tags` | list[string] | No | 用于组织和过滤此记忆的标签 |
| `metadata` | object | No | 要附加的键值元数据（例如 `{"source": "slack"}`） |
| `document_id` | string | No | 将此记忆与现有文档关联 |

**示例：**
```json
{
  "name": "retain",
  "arguments": {
    "content": "User prefers Python over JavaScript for backend development",
    "context": "programming_preferences",
    "tags": ["user:alice", "preferences"]
  }
}
```

**何时使用：**
- 用户分享个人事实、偏好或兴趣
- 提到重要事件或里程碑
- 陈述决策、观点或目标
- 讨论工作背景或项目细节

---

### sync_retain

将信息存储到长期记忆中并等待完成。与 [`retain`](#retain)（它是异步的）不同，`sync_retain` 会阻塞直到记忆完全存储并立即可用于 recall — 适用于你在存储后立即查询的读后写流程。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `content` | string | Yes | 要存储的事实或记忆 |
| `context` | string | No | 记忆的类别（默认：`general`） |
| `timestamp` | string | No | 事件发生的 ISO 8601 时间戳 |
| `tags` | list[string] | No | 用于组织和过滤此记忆的标签 |
| `metadata` | object | No | 要附加的键值元数据（例如 `{"source": "slack"}`） |
| `document_id` | string | No | 将此记忆与现有文档关联 |

**示例：**
```json
{
  "name": "sync_retain",
  "arguments": {
    "content": "User prefers Python over JavaScript for backend development",
    "context": "programming_preferences",
    "tags": ["user:alice", "preferences"]
  }
}
```

**何时使用：**
- 你需要在存储后立即查询记忆（读后写）
- 工作流程步骤依赖于存储的记忆在继续之前可用
- 否则首选 `retain`（异步）以避免在存储上阻塞

---

### recall

搜索记忆以提供个性化响应。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `query` | string | Yes | 自然语言搜索查询 |
| `max_tokens` | integer | No | 事实文本的令牌预算（默认：4096）。每个结果的元数据（id、标签、分数、日期）不计入，因此响应要大几倍 |
| `budget` | string | No | 搜索彻底程度：`low`、`mid` 或 `high`（默认：`high`） |
| `types` | list[string] | No | 按事实类型过滤：`world`、`experience`、`observation`。默认为全部 |
| `tags` | list[string] | No | 按标签过滤记忆。省略表示无过滤 |
| `tags_match` | string | No | `any`（默认）、`all`、`any_strict`、`all_strict` 或 `exact`。使用 `exact` 时，传递 `tags: []` 以选择未标记/全局范围 |
| `tag_groups` | list[object] | No | 复合布尔标签过滤器。与 `tags` 互斥；每个叶节点都有自己的 `match` 值 |
| `query_timestamp` | string | No | ISO 8601 时间戳 — recall 就像在此时间点提问一样；锚定相对时间表达式和近期评分 |
| `min_scores` | object | No | 可选的每阶段分数下限，例如 `{"reranker": 0.5}`。键：`semantic`/`keyword`（检索级别截止），`reranker`/`final`（排名后）。全部包含且 AND 运算；省略表示无过滤。重排器分数在不同查询之间未校准 — 使用前请校准 |
| `temporal_window` | object | No | 显式的 `{"start": ISO, "end": ISO}` 时间段用于搜索，代替从查询文本中读取日期。对窗口内日期的记忆排名更高；它不会丢弃窗口外的记忆，因此不能将结果限制在某个时期 |
| `include_chunks` | boolean | No | 还返回事实来源的文本块。当你需要确切字符串（路径、ID、命令）而提取可能重新措辞时使用。默认：`false` |
| `max_chunk_tokens` | integer | No | 设置 `include_chunks` 时源块的最大令牌数（默认：8192） |
| `include_entities` | boolean | No | 还返回关于结果中实体的观察。默认：`false` |
| `max_entity_tokens` | integer | No | 设置 `include_entities` 时实体观察的最大令牌数（默认：500） |
| `include_source_facts` | boolean | No | 对于观察结果，还返回它们所基于的事实。默认：`false` |
| `max_source_facts_tokens` | integer | No | 设置 `include_source_facts` 时源事实的最大令牌数（默认：4096） |

**示例：**
```json
{
  "name": "recall",
  "arguments": {
    "query": "What are the user's programming language preferences?",
    "tags": ["preferences"],
    "budget": "high"
  }
}
```

**何时使用：**
- 对话开始时 recall 相关上下文
- 在做出建议之前
- 当用户询问他们之前可能提到的内容时
- 为了跨对话提供连续性

---

### reflect

通过将存储的记忆与记忆库的人格相结合，生成深思熟虑的分析。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `query` | string | Yes | 要 reflect 的问题或主题 |
| `context` | string | No | 关于为何需要此反思的可选上下文 |
| `budget` | string | No | 搜索预算：`low`、`mid` 或 `high`（默认：`low`） |
| `max_tokens` | integer | No | 响应中的最大令牌数（默认：4096） |
| `response_schema` | object | No | 结构化输出的 JSON Schema。提供时，响应包含一个 `structured_output` 字段 |
| `tags` | list[string] | No | 限定记忆、观察、思维模型和已标记指令的范围。省略的标签使记忆检索不受过滤，但仅加载未标记的指令 |
| `tags_match` | string | No | `any`（默认）、`all`、`any_strict`、`all_strict` 或 `exact`。未标记的指令在所有模式下保持全局 |
| `include_trace` | boolean | No | 包含 `tool_trace` 和 `llm_trace` 调试输出。默认为 `false` 以保持响应较小 |

当存在 `tags` 时，MCP 工具转发 `tags_match`。传递
`tags: []` 与 `tags_match: "exact"` 以选择原始
事实、观察和思维模型的空白/全局范围；指令加载也仅选择
未标记的指令。

**示例：**
```json
{
  "name": "reflect",
  "arguments": {
    "query": "Based on my past decisions, what architectural style do I prefer?",
    "budget": "mid",
    "tags": ["architecture"]
  }
}
```

**何时使用：**
- 当需要推理分析，而不仅仅是事实检索时
- 像“我应该做什么？”这样的问题，而不是“我说了什么？”
- 综合多个记忆中的模式

---

### create_mental_model

创建思维模型 — 一份与你记忆保持同步的活文档。思维模型是预计算的反思，随着新记忆的存储会自动刷新。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `name` | string | Yes | 思维模型的人类可读名称 |
| `source_query` | string | Yes | 用于生成和刷新模型的查询 |
| `mental_model_id` | string | No | 自定义 ID（字母数字小写带连字符）。如果未提供则自动生成 |
| `tags` | list[string] | No | 用于组织和过滤模型的标签 |
| `tags_match` | string | No | 模型标签在刷新时如何与记忆匹配：`any`、`all`、`any_strict`、`all_strict` 或 `exact`。有关默认值的说明见下文 |
| `trigger` | object | No | 刷新策略 — 参见 [触发设置](/) |
| `max_tokens` | integer | No | 模型内容的最大令牌数（默认：2048） |
| `trigger_refresh_after_consolidation` | boolean | No | `trigger.refresh_after_consolidation` 的遗留简写 |

`trigger` 是刷新设置的优选形式；`tags_match` 和
`trigger_refresh_after_consolidation` 作为现有集成的简写保留。以两种方式设置相同的字段是一个错误，而不是一个无声获胜。

:::warning 已标记的模型默认为 `all_strict`
当思维模型具有 `tags` 但没有明确的 `tags_match` 时，其刷新与携带 **`all_strict`** 的记忆匹配 — 记忆必须携带模型的**每一个**标签才能被包含。如果你的记忆使用狭窄的单主题标签（例如 `["project:status"]`），而模型标记广泛（例如 `["projects", "mental-model"]`），刷新会过滤掉所有内容，内容返回为空。

传递 `tags_match: "any"`（`recall` 和 `reflect` 使用的相同默认值）以匹配携带模型*任何*标签的记忆：

```json
{
  "name": "create_mental_model",
  "arguments": {
    "name": "Current projects",
    "source_query": "Which projects is the user currently working on?",
    "tags": ["projects", "mental-model"],
    "tags_match": "any"
  }
}
```
:::

**示例：**
```json
{
  "name": "create_mental_model",
  "arguments": {
    "name": "Team Directory",
    "source_query": "Who works here and what do they do?",
    "tags": ["team", "people"],
    "tags_match": "any"
  }
}
```

内容生成是异步运行的。响应包含一个 `operation_id` 用于跟踪进度。

---

### list_mental_models

列出记忆库中的所有思维模型，可按标签可选过滤。

仅返回元数据 — `id`、`name`、`tags`、`is_stale` 和时间戳。要阅读
模型的合成内容，请从此列表中调用 `get_mental_model` 并传入 id。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `tags` | list[string] | No | 按标签过滤模型 |

---

### get_mental_model

通过 ID 检索特定的思维模型，包括其完整内容。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `mental_model_id` | string | Yes | 要检索的思维模型的 ID |

---

### update_mental_model

更新思维模型的元数据或设置。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `mental_model_id` | string | Yes | 要更新的思维模型的 ID |
| `name` | string | No | 新名称 |
| `source_query` | string | No | 新源查询 |
| `tags` | list[string] | No | 新标签 |
| `max_tokens` | integer | No | 新最大令牌数 |
| `trigger` | object | No | 要更改的刷新策略字段 — 参见 [触发设置](/)。这是一个补丁：省略的字段保持其当前值 |
| `tags_match` | string | No | `trigger.tags_match` 的遗留简写 |
| `trigger_refresh_after_consolidation` | boolean | No | 合并后自动刷新。仅在你想更改此设置时设置 |

---

### 触发设置

`trigger` 承载思维模型（或知识页面）的刷新策略：**何时**
它重新构建自身以及**从什么**重建。它接受 HTTP
API 接受的每个字段，因此你可以通过 `PATCH /mental_models/{id}`
配置的任何内容也可以通过代理在 MCP 上配置。

| 字段 | 类型 | 描述 |
|-------|------|-------------|
| `mode` | string | `full` 在每次刷新时从头重新生成内容；`delta` 进行外科手术式编辑，逐字节保留未更改的部分。当没有现有内容或源查询更改时，Delta 回退到完整模式 |
| `refresh_after_consolidation` | boolean | 每次记忆合并后重建 |
| `refresh_cron` | string | UTC 五字段 cron，例如 `0 3 * * *` 表示每天 UTC 03:00。仅在模型过时运行时，因此未更改的范围不消耗 LLM 调用 |
| `full_refresh_cron` | string | 用于 Delta 模型的计划**完整**刷新的 UTC 五字段 cron，例如 `0 3 * * 0`。独立于上述两个触发器；自上次完整刷新以来没有运行刷新时跳过 |
| `min_refresh_interval_seconds` | integer | 两次*自动*刷新之间的地板。更早到达的触发器折叠为一个排队刷新，因此一批保留成本为一个重建。显式刷新忽略它 |
| `fact_types` | list[string] | 刷新检索 `world`、`experience`、`observation` 中的哪些。省略表示全部三种 |
| `exclude_mental_models` | boolean | 从刷新中排除**所有**思维模型，因此模型永远不会反映其兄弟节点 |
| `exclude_mental_model_ids` | list[string] | 通过 ID 排除特定的思维模型 |
| `tags_match` | string | 模型标签如何选择记忆：`any`、`all`、`any_strict`、`all_strict`、`exact` |
| `tag_groups` | list[object] | 用作*替代*模型扁平标签的复合布尔标签表达式 |
| `include_chunks` | boolean | 刷新内部 recall 是否返回原始块文本 |
| `recall_max_tokens` | integer | 刷新内部 recall 的事实令牌预算 |
| `recall_chunks_max_tokens` | integer | 刷新内部 recall 的原始块令牌预算 |
| `budget` | string | 刷新可以花费多少代理步骤，作为服务器 reflect 迭代限制的倍数：`low` 减半，`mid` 保持不变，`high` 加倍。省略表示 `mid` |
| `response_schema` | object | 结构化输出的 JSON Schema，存储在 markdown 下方的 `reflect_response.structured_output` 旁边 |
| `keep_trace` | boolean | 在 `reflect_response.trace` 下记录每次刷新如何达到其结果。这是在事后诊断由 cron 或合并驱动的刷新的唯一方法 |

`refresh_after_consolidation` 和 `refresh_cron` 是**互斥**的 — 模型
要么在合并后刷新，要么按计划刷新，绝不会两者兼有。设置
其中一个会清除另一个。

**在创建时**，省略的字段采用引擎默认值（`mode: full`，无
计划，所有事实类型）；对于知识页面，它们采用页面默认值
（`mode: delta`，仅观察，自动刷新，排除兄弟节点）。

**在更新时，`trigger` 是一个补丁**：只有你发送的字段会更改，因此将
模型置于 cron 计划会保留其 `fact_types` 和 `mode`。发送显式
`null` 以清除可空设置。使用
`get_mental_model`（详细 `content` 或 `full`）读回当前策略，如果你想在
更改之前进行检查。

```json
{
  "name": "update_mental_model",
  "arguments": {
    "mental_model_id": "team-conventions",
    "trigger": { "refresh_cron": "0 3 * * *", "fact_types": ["observation"] }
  }
}
```

---

### delete_mental_model

永久删除思维模型。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `mental_model_id` | string | Yes | 要删除的思维模型的 ID |

---

### refresh_mental_model

从最新记忆重新生成思维模型的内容。异步运行。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `mental_model_id` | string | Yes | 要刷新的思维模型的 ID |

---

### clear_mental_model

清除思维模型的内容，同时保留其定义。清除后，调用 `refresh_mental_model` 从最新记忆重建它。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `mental_model_id` | string | Yes | 要清除的思维模型的 ID |

---

### list_banks（仅限多记忆库模式）

列出可用的记忆库，最近写入的排在前面。响应携带
匹配的总数以及页面，因此大型部署可以使用 `offset` 进行遍历。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `query` | string | No | 大小写不敏感的子字符串，与记忆库 ID 和名称匹配 |
| `limit` | integer | No | 返回的最大记忆库数量（默认：100） |
| `offset` | integer | No | 跳过的记忆库数量（默认：0） |

---

### create_bank（仅限多记忆库模式）

创建新的记忆库或检索现有的记忆库。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `bank_id` | string | Yes | 新记忆库的 ID |
| `name` | string | No | 记忆库的人类友好名称 |
| `mission` | string | No | 描述代理是谁以及他们试图完成什么的使命 |

---

### list_directives

列出记忆库中的指令。此管理工具不使用 reflect 的
指令隔离行为：省略 `tags` 会列出每条指令，包括
已标记的指令。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `tags` | list[string] | No | 使用 `any` 匹配进行过滤。当存在时，返回未标记/全局指令以及共享至少一个标签的指令。当省略或为空时，返回所有指令 |
| `active_only` | boolean | No | 仅返回活动指令（默认：`true`） |

---

### create_directive

在记忆库中创建新指令。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `name` | string | Yes | 指令的人类可读名称 |
| `content` | string | Yes | 指令内容/说明 |
| `priority` | integer | No | 优先级级别（越高越重要） |
| `is_active` | boolean | No | 指令是否处于活动状态（默认：`true`） |
| `tags` | list[string] | No | 指令的执行范围。空/省略（默认）表示全局；非空表示 reflect 必须使用匹配的标签范围 |

---

### delete_directive

通过 ID 删除指令。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `directive_id` | string | Yes | 要删除的指令的 ID |

---

### list_memories

浏览存储的记忆，可选择过滤和分页。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `type` | string | No | 按事实类型过滤：`world`、`experience` 或 `observation` |
| `q` | string | No | 用于过滤记忆的搜索查询 |
| `limit` | integer | No | 最大结果数（默认：100） |
| `offset` | integer | No | 用于分页的结果跳过数（默认：0） |

---

### get_memory

通过 ID 检索特定的记忆。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `memory_id` | string | Yes | 要检索的记忆的 ID |

---

### list_documents

列出已摄入到记忆库中的文档。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `q` | string | No | 用于过滤文档的搜索查询 |
| `limit` | integer | No | 最大结果数（默认：100） |
| `offset` | integer | No | 用于分页的结果跳过数（默认：0） |

---

### get_document

通过 ID 检索特定的文档，包括其元数据。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `document_id` | string | Yes | 要检索的文档的 ID |

---

### delete_document

删除文档及其链接的所有记忆。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `document_id` | string | Yes | 要删除的文档的 ID |

---

### list_operations

列出异步操作（retain 处理、思维模型刷新等），可选择按状态和类型过滤。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `status` | string | No | 按状态过滤：`pending`、`running`、`completed`、`failed`、`cancelled` |
| `type` | string | No | 按类型过滤：`retain`、`consolidation`、`refresh_mental_model`、`file_convert_retain`、`webhook_delivery` |
| `limit` | integer | No | 最大结果数，1–100（默认：20） |
| `offset` | integer | No | 用于分页的结果跳过数（默认：0） |
| `exclude_parents` | boolean | No | 排除父批处理操作（默认：false） |

---

### get_operation

获取异步操作的状态和详细信息。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `operation_id` | string | Yes | 要检查的操作的 ID |

---

### cancel_operation

取消待处理或正在运行的异步操作。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `operation_id` | string | Yes | 要取消的操作的 ID |

---

### list_tags

列出记忆库中使用的所有唯一标签，可选择按模式过滤。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `q` | string | No | 用于过滤标签的通配符模式（例如 `project:*`） |
| `limit` | integer | No | 最大结果数（默认：100） |
| `offset` | integer | No | 用于分页的结果跳过数（默认：0） |

---

### get_bank

获取有关记忆库的信息，包括其名称、使命和处置方式。

---

### get_bank_stats（仅限多记忆库模式）

获取记忆库的统计信息（节点/链接计数）。

---

### update_bank

更新记忆库的配置。更新记忆库的名称和/或任何记忆库级别的配置字段 — 仅更新提供的字段；省略的字段保持不变。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `name` | string | No | 记忆库的人类友好显示名称 |
| `mission` | string | No | **已弃用** — `config_updates.reflect_mission` 的别名 |
| `config_updates` | object | No | 要更新的配置字段字典。支持所有记忆库可配置字段（见下文）。不可配置或凭据字段将被拒绝 |

`config_updates` 对象按其 Python 字段名接受任何记忆库可配置字段，包括：

- `reflect_mission` — Reflect 操作的使命/上下文
- `retain_mission` — 指导在 `retain()` 期间提取什么
- `retain_extraction_mode` — `concise`（默认）、`verbose`、`custom`、`verbatim` 或 `chunks`
- `retain_custom_instructions` — 自定义提取提示（当模式为 `custom` 时激活）
- `retain_chunk_size` — 每个内容块的目标最大字符数
- `retain_structured_chunk_size` — 单个 JSONL 行或对话轮次的最大字符数以保持完整
- `retain_chunk_batch_size` — 并行处理的块数
- `enable_observations` — 在 `retain()` 后切换观察合并
- `observations_mission` — 控制观察合成规则
- `disposition_skepticism` — 批判性评估级别（1–5）
- `disposition_literalism` — 字面 vs 抽象解释（1–5）
- `disposition_empathy` — 情感上下文考虑（1–5）
- `entity_labels` — 实体分类的控制词汇表
- `entities_allow_free_form` — 允许 `entity_labels` 之外的标签
- `recall_include_chunks` — 在 recall 结果中包含原始块
- `recall_prefer_observations` — recall 调用中省略时的默认 `prefer_observations`
- `recall_max_tokens` — recall 结果的最大令牌数
- `mcp_enabled_tools` — 此记忆库的工具白名单

---

### delete_bank

永久删除记忆库及其所有数据（记忆、文档、实体、思维模型）。

---

### clear_memories

清除记忆库中的所有记忆，而不删除记忆库本身。可选择按事实类型过滤，仅清除特定类型的记忆。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `type` | string | No | 要清除的事实类型：`world`、`experience` 或 `observation`。如果未指定，则清除全部 |

---

### get_knowledge_base_tree

浏览知识库作为文件夹和页面的嵌套树。每个页面报告 `is_stale`：`false` 表示它已被证明是最新的，`true` 表示自页面上次刷新以来记忆库已被写入。

---

### search_knowledge_base

通过相关性查找知识页面（页面名称和内容上的混合 BM25 + 向量搜索）。返回带有每个片段排名的页面。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `query` | string | Yes | 要搜索的内容 |
| `limit` | integer | No | 返回的最大页面数，1–50（默认：10） |

---

### get_knowledge_page

将知识页面作为 markdown 文档读取（YAML frontmatter + 合成正文）。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `page_id` | string | Yes | 要阅读的页面的 ID（一个 `kp-...` 节点 id） |

---

### create_knowledge_folder

在知识库中创建文件夹。文件夹对页面进行分组且不包含自己的内容。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `name` | string | Yes | 文件夹名称 |
| `parent_id` | string | No | 父文件夹 id（一个 `kf-...` 节点 id）。省略表示在顶层创建 |

---

### create_knowledge_page

创建页面 — 一份活文档，其内容是通过运行 `source_query` 从记忆库的记忆中合成的。内容是异步生成的；使用返回的 `operation_id` 跟踪完成。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `name` | string | Yes | 页面名称（在其文件夹内唯一） |
| `source_query` | string | Yes | 此页面回答并从其重建自身的问题 |
| `parent_id` | string | No | 父文件夹 id（一个 `kf-...` 节点 id）。省略表示在顶层创建 |
| `tags` | array | No | 限定页面所基于的记忆的标签 |
| `max_tokens` | integer | No | 生成内容的最大令牌数（默认：4096） |
| `trigger` | object | No | 刷新策略 — 参见 [触发设置](/)。省略的字段保持知识页面默认值：`delta` 在每次合并后从合并的观察中重建，忽略兄弟页面 |
| `refresh_after_consolidation` | boolean | No | `trigger.refresh_after_consolidation` 的遗留简写 |

设置 `trigger.refresh_cron` 将页面移出合并驱动的重组并
置于固定的 UTC 时间表上 — 这两者是互斥的，因此 cron 清除
自动刷新，同时保留页面的 `mode` 和 `fact_types`。

---

### update_knowledge_node

重命名或移动文件夹/页面，和/或更新页面的选项。仅更改你传递的参数。更改 `source_query` 会安排异步刷新，以便页面针对新问题重建。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `node_id` | string | Yes | 要更新的文件夹（`kf-...`）或页面（`kp-...`） |
| `name` | string | No | 节点的新名称 |
| `parent_id` | string | No | 将节点移入的文件夹 id，或 `"root"` 将其移至顶层 |
| `source_query` | string | No | 仅限页面 — 页面回答的新问题 |
| `tags` | array | No | 仅限页面 — 替换标签列表（传递 `[]` 以清除） |
| `max_tokens` | integer | No | 仅限页面 — 生成内容的新的最大令牌数 |
| `trigger` | object | No | 仅限页面 — 要更改的刷新策略字段；参见 [触发设置](/)。这是一个补丁：省略的字段保持其当前值 |
| `refresh_after_consolidation` | boolean | No | 仅限页面 — `trigger.refresh_after_consolidation` 的遗留简写 |

---

### delete_knowledge_node

删除文件夹或页面及其整个子树。每个删除的页面都会带走其支持的思维模型。

| 参数 | 类型 | 必填 | 描述 |
|-----------|------|----------|-------------|
| `node_id` | string | Yes | 要删除的文件夹（`kf-...`）或页面（`kp-...`） |

:::note
导出知识库故意不是 MCP 工具 — 它将整个
银行作为单个 markdown 包返回。改用 HTTP 端点
`GET /v1/default/banks/{bank_id}/knowledge-base/export`。
:::

---

## 与 AI 助手的集成

MCP 服务器可与任何 MCP 兼容的 AI 助手一起使用。请参阅上面的 [身份验证](/) 部分，了解 Claude Code 和 Claude Desktop 的配置示例。

每个用户都可以拥有指向其个人记忆库的独立配置，使用以下任一方法：
- 特定记忆库的 URL 路径，如 `/mcp/alice/`（推荐）
- `X-Bank-Id` 标头
