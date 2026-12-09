---
sidebar_position: 5
---

# MCP 服务 {#mcp-server}

MemoraNexus 内置 [Model Context Protocol（MCP）](https://modelcontextprotocol.io/)服务，AI 助手可以直接使用它写入和召回记忆。

## 访问 {#access}

MCP 服务**默认启用**，挂载在 API 服务的 `/mcp` 下。每个记忆库都有自己的 MCP 地址：

```
http://localhost:8888/mcp/{bank_id}/
```

例如，连接到 `alice` 记忆库：

```
http://localhost:8888/mcp/alice/
```

如需关闭 MCP 服务，可设置环境变量：

```bash
export MEMORANEXUS_API_MCP_ENABLED=false
```

## 身份验证 {#authentication}

使用默认租户扩展且未设置静态 MCP 令牌时，MCP 操作请求**开放访问**，不要求身份验证。

未设置 `MEMORANEXUS_API_MCP_AUTH_TOKEN` 时，MCP 将操作请求认证交给 `TenantExtension.authenticate_mcp()`。例如，可以配置内置 API key 租户扩展：

```bash
export MEMORANEXUS_API_TENANT_EXTENSION=memoranexus_api.extensions.builtin.tenant:ApiKeyTenantExtension
export MEMORANEXUS_API_TENANT_API_KEY=your-secret-key
```

除非已显式关闭该扩展的 MCP 认证，否则需要在 `Authorization` 请求头中携带其 API key：

如果设置了 `MEMORANEXUS_API_MCP_AUTH_TOKEN`，MCP 改为检查这个旧版静态令牌并将请求标记为已认证；它不会再调用 `TenantExtension.authenticate_mcp()` 或重新验证租户。不要假设自定义租户认证会叠加执行。不带 `Mcp-Session-Id` 的 MCP `GET` 是客户端探测，会在认证前返回 200；这不能证明后续操作已获授权。

### Claude Code {#claude-code}

```bash
claude mcp add --transport http memoranexus http://localhost:8888/mcp \
  --header "Authorization: Bearer your-secret-key" \
  --header "X-Bank-Id: my-bank"
```

### Claude Desktop {#claude-desktop}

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

### 直接发送 HTTP 请求 {#direct-http-request}

```bash
curl -X POST http://localhost:8888/mcp \
  -H "Authorization: Bearer your-secret-key" \
  -H "X-Bank-Id: my-bank" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc": "2.0", "method": "tools/list", "id": 1}'
```

在上述内置 API key 扩展模式下，操作请求的密钥缺失或无效时返回 `401 Unauthorized`。请在自己的部署环境中验证实际认证模式和访问控制。

## 选择记忆库 {#bank-selection}

记忆库按以下优先级确定：

1. **URL 路径**，优先级最高：`http://localhost:8888/mcp/my-bank/`。
2. **X-Bank-Id 请求头**：`--header "X-Bank-Id: my-bank"`。
3. **默认值**：使用 `MEMORANEXUS_MCP_BANK_ID` 环境变量，默认为 `"default"`。

## 记忆库专属端点 {#per-bank-endpoints}

在 MemoraNexus 的**单库端点**中，`bank_id` 包含在 URL 路径里，工具无需重复指定连接使用的库。

这样可以简化工具调用，并让连接使用 URL 中的记忆库；是否有权访问仍需通过服务端认证与授权配置控制。不同用户可以连接不同端点，结合授权实现多租户访问。

## 两种模式 {#two-modes}

MCP 服务根据 URL 使用不同模式：

| 模式 | URL | 工具 | bank_id |
|------|-----|-------|---------|
| **单库** | `/mcp/{bank_id}/` | 记忆、心智模型、指令、文档、操作、标签和页面等记忆库工具 | 由 URL 指定。 |
| **多库** | `/mcp/` | 记忆库和知识库工具，包括库管理工具。 | 适用工具可传可选的 `bank_id`。 |

**单库模式**建议用于单个库，工具不暴露 `bank_id` 参数。**多库模式**的工具可以接受可选 `bank_id`，并提供 `list_banks`、`create_bank`、`get_bank_stats` 等管理工具。

**知识库**使用独立端点 `/mcp/kb/{bank_id}/`，只列出[知识库工具](#knowledge-bank-tools)；记忆库端点 `/mcp/{bank_id}/` 不会列出这些工具。`/mcp/` 则同时提供两类工具，以及 `list_knowledge_banks` 和 `create_knowledge_bank`。

## 工具元数据和使用说明 {#tool-metadata-and-instructions}

可以让 MemoraNexus 在 `retain` 和 `recall` 工具描述中附加部署相关说明。在 API 服务上设置 `MEMORANEXUS_API_MCP_INSTRUCTIONS`，例如提示客户端使用哪些标签、保存哪些内容：

```bash
export MEMORANEXUS_API_MCP_INSTRUCTIONS="Use project:<name> tags for project-specific memories."
```

### 记忆库级服务端说明 {#per-bank-server-instructions}

记忆库可以在 `mcp_server_instructions` 配置中保存自己的 MCP 服务说明。客户端连接该库的单库端点 `/mcp/{bank_id}/` 时，这段文字会放在 `initialize` 响应中，例如告知智能体先读取哪个文档、写入事实使用哪些标签。可通过[记忆库配置 API](./configuration#mcp-server)或管理界面配置。

- 客户端连接时读取，因此修改会在下一次连接时生效。
- 最多 4,000 字符，设为 `null` 可移除。
- 多库端点 `/mcp/` 不发送某个库的专属说明，因为该连接可以访问多个库。
- 是否使用该文字取决于客户端；支持 MCP 服务说明的客户端会将其加入模型上下文，其他客户端可能忽略。
- 能修改库配置的调用方（包括拥有 `update_bank` 工具的智能体）也能修改这些说明。如果不希望智能体编辑，可通过 [`mcp_enabled_tools`](./api/memory-banks#mcp_enabled_tools) 限制该工具。

支持 MCP 工具注解的客户端还会收到提示：

- `recall`、`reflect`、`list_*`、`get_*` 等只读操作标记为 `readOnlyHint: true`。
- 删除、清空和使内容失效的操作标记为 `destructiveHint: true`。
- 内置工具的 `openWorldHint` 为 `false`，因为 MemoraNexus 访问的是配置的记忆存储。
- `retain`、`create_*`、`update_*`、`refresh_mental_model`、`cancel_operation` 等写入操作不标记为 destructive。

这些标记是给客户端的提示，不能代替授权。

---

## 可用工具 {#available-tools}

当会话记忆库已确定时，其 `mcp_enabled_tools` 会过滤 `tools/list`。对于指定目标库的调用，服务端会解析实际目标，包括显式传入的 `bank_id`，并检查该目标库的工具过滤设置。多库连接中，列出工具所用的会话库可能与调用目标不同，因此目标库允许的工具也可能没有出现在列表中。

此过滤不能代替认证和授权。读取库级配置时发生数据库错误，可能回退到默认配置；`filter_mcp_tools` 抛出异常时会回退到扩展处理前的候选集合。不要假设过滤在故障时一定关闭访问，应配置并验证部署中的服务端访问控制。

### retain {#retain}

将信息写入长期记忆。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `content` | string | 是 | 要保存的事实或记忆。 |
| `context` | string | 否 | 记忆类别，默认 `general`。 |
| `timestamp` | string | 否 | 事件发生时间的 ISO 8601 时间戳。 |
| `tags` | list[string] | 否 | 整理和过滤记忆的标签。 |
| `metadata` | object | 否 | 附加键值元数据，例如 `{"source": "slack"}`。 |
| `document_id` | string | 否 | 将记忆关联到指定文档。 |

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

**适用情况：**用户分享个人事实、偏好或兴趣；提及重要事件、里程碑、决定、观点、目标、工作背景或项目细节。

---

### sync_retain {#sync_retain}

将信息写入长期记忆并等待处理完成。与异步的 [`retain`](#retain) 不同，成功时 `sync_retain` 会等记忆保存完毕、可以立即 Recall，适合写入后马上读取的流程。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `content` | string | 是 | 要保存的事实或记忆。 |
| `context` | string | 否 | 记忆类别，默认 `general`。 |
| `timestamp` | string | 否 | 事件发生时间的 ISO 8601 时间戳。 |
| `tags` | list[string] | 否 | 整理和过滤记忆的标签。 |
| `metadata` | object | 否 | 附加键值元数据，例如 `{"source": "slack"}`。 |
| `document_id` | string | 否 | 将记忆关联到指定文档。 |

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

**适用情况：**写入后立即查询，或下一步依赖这条记忆已可查询。其他情况可优先使用异步 `retain`，避免等待写入。

---

### recall {#recall}

搜索记忆，为回答提供相关信息。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `query` | string | 是 | 自然语言搜索内容。 |
| `max_tokens` | integer | 否 | 事实文本的 token 预算，默认 4096；结果的 ID、标签、分数和日期等元数据不计入，因此完整响应可能大数倍。 |
| `budget` | string | 否 | 搜索深度：`low`、`mid`、`high`，默认 `high`。 |
| `types` | list[string] | 否 | 事实类型：`world`、`experience`、`observation`；默认包含全部类型。 |
| `prefer_observations` | boolean | 否 | 同时返回观察结果和原始事实时，省略已被返回的观察结果覆盖的来源事实；默认使用记忆库设置。 |
| `tags` | list[string] | 否 | 按标签过滤记忆；省略时不按标签过滤。 |
| `tags_match` | string | 否 | `any`（默认）、`all`、`any_strict`、`all_strict` 或 `exact`。使用 `exact` 和 `tags: []` 可选择无标签／全局范围。 |
| `tag_groups` | list[object] | 否 | 组合布尔标签过滤，与 `tags` 互斥；每个叶节点有自己的 `match`。 |
| `query_timestamp` | string | 否 | ISO 8601 时间戳，表示按某个时间点提问，用于解析相对时间和近期程度评分。 |
| `min_scores` | object | 否 | 可选分阶段分数下限，例如 `{"reranker": 0.5}`。`semantic` / `keyword` 作用于各自检索分支，省略时使用服务端默认值；`reranker` / `final` 作用于后续排序结果，下限包含等值。重排分数跨查询未校准，使用前应按自己的数据校准。RRF 和回退限制见 [Recall](./api/recall)。 |
| `temporal_window` | object | 否 | 显式时间段 `{"start": ISO, "end": ISO}`，代替从问题文本中提取时间。它提高窗口内记忆的排名，不排除窗口外结果，因此不能用于严格限制时间范围。 |
| `rerank` | object | 否 | 决策模型重排选项 `prune` 和 `dedup`；未指定字段使用记忆库配置。未配置 Recall 决策模型时无效。 |
| `include_chunks` | boolean | 否 | 同时返回事实来源文本分块。需要精确路径、ID 或命令等原始字符串时可使用；默认 `false`。 |
| `max_chunk_tokens` | integer | 否 | 启用 `include_chunks` 时的分块 token 上限，默认 8192。 |
| `include_entities` | boolean | 否 | 同时返回结果中实体的观察信息，默认 `false`。 |
| `max_entity_tokens` | integer | 否 | 启用 `include_entities` 时的实体观察 token 上限，默认 500。 |
| `include_source_facts` | boolean | 否 | 对观察结果同时返回其来源事实，默认 `false`。 |
| `max_source_facts_tokens` | integer | 否 | 启用 `include_source_facts` 时来源事实 token 上限，默认 4096。 |
| `compact_context` | boolean | 否 | 合并相同上下文；默认 `false`，保持每条结果原有的 `context` 字段。 |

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

设置 `compact_context: true` 后，相同上下文只在顶层 `contexts` 中发送一次，每条结果通过 `context_ref` 引用；上下文文字本身不变。HTTP 召回接口仍在每条结果中返回 `context`。

**适用情况：**对话开始时找回背景、推荐前检索偏好、回答用户以前可能提到过的内容，以及跨对话保持连续性。

---

### reflect {#reflect}

结合保存的记忆和记忆库倾向，生成综合分析。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `query` | string | 是 | 要分析的问题或主题。 |
| `context` | string | 否 | 为什么需要本次分析的补充背景。 |
| `budget` | string | 否 | 搜索预算：`low`、`mid`、`high`，默认 `low`。 |
| `max_tokens` | integer | 否 | 回复最大 token 数，默认 4096。 |
| `response_schema` | object | 否 | 结构化输出的 JSON Schema；提供后响应包含 `structured_output`。 |
| `tags` | list[string] | 否 | 限定记忆、观察结果、心智模型和带标签指令的范围。省略时记忆检索不按标签过滤，但只加载无标签指令。 |
| `tags_match` | string | 否 | `any`（默认）、`all`、`any_strict`、`all_strict` 或 `exact`；无标签指令在所有模式下均为全局指令。 |
| `apply_all_directives` | boolean | 否 | 忽略标签并应用所有启用的指令，默认 `false`。 |
| `include_based_on` | boolean | 否 | 是否包含用于生成回答的来源事实，默认 `false`。 |
| `include_trace` | boolean | 否 | 是否包含 `tool_trace` 和 `llm_trace` 调试信息，默认 `false`。 |

MCP 工具只有在提供 `tags` 时才转发 `tags_match`。使用 `tags: []` 和 `tags_match: "exact"` 可以选择原始事实、观察结果和心智模型的空／全局范围，指令加载也只选择无标签指令。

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

**适用情况：**需要推理分析而非只检索事实，例如询问“我该怎么做”，或综合多条记忆中的规律。

---

### create_mental_model {#create_mental_model}

创建心智模型，即可根据记忆刷新的一份已保存 Reflect 结果。自动刷新需要显式配置，默认不启用。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `name` | string | 是 | 心智模型名称。 |
| `source_query` | string | 是 | 用于生成和刷新模型的问题。 |
| `mental_model_id` | string | 否 | 自定义 ID，与记忆库 ID 规则相同：UTF-8 最多 192 字节，不含 `/` 和控制字符；省略时自动生成。 |
| `tags` | list[string] | 否 | 用于整理和过滤模型的标签。 |
| `tags_match` | string | 否 | 模型刷新时如何用标签匹配来源记忆：`any`、`all`、`any_strict`、`all_strict`、`exact`；默认值见下方说明。 |
| `trigger` | object | 否 | 刷新策略，见[触发器设置](/)。 |
| `max_tokens` | integer | 否 | 模型内容最大 token 数，默认 2048。 |
| `trigger_refresh_after_consolidation` | boolean | 否 | 兼容旧版本的 `trigger.refresh_after_consolidation` 简写。 |

刷新设置优先使用 `trigger`；`tags_match` 和 `trigger_refresh_after_consolidation` 作为旧集成简写保留。如果同一字段通过两种方式同时设置，会报错，而不是静默选择其中一个。

:::warning 带标签的模型默认使用 `all_strict`
模型有 `tags` 但没有明确指定 `tags_match` 时，刷新使用 **`all_strict`**：来源记忆必须包含模型的**全部**标签。如果记忆只使用单主题标签（例如 `["project:status"]`），而模型使用 `["projects", "mental-model"]` 等宽泛标签，可能过滤掉全部内容，模型正文保持为空。

传 `tags_match: "any"` 可以匹配模型任一标签，这也是 `recall` 和 `reflect` 使用的默认方式：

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

正文在后台异步生成；响应包含可用于跟踪进度的 `operation_id`。

---

### list_mental_models {#list_mental_models}

列出记忆库中的心智模型，可按标签过滤。只返回元数据：`id`、`name`、`tags`、`is_stale` 和时间戳；要读取生成内容，请使用列表中的 ID 调用 `get_mental_model`。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `tags` | list[string] | 否 | 按标签过滤模型。 |

---

### search_mental_models {#search_mental_models}

通过 BM25 和向量混合搜索心智模型，包括页面所使用的模型。`query` 必填；`limit` 默认 10，范围 1–50。结果包含相关性排序和内容片段。

---

### get_mental_model {#get_mental_model}

按 ID 获取指定心智模型，包括完整内容。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `mental_model_id` | string | 是 | 要读取的心智模型 ID。 |

---

### update_mental_model {#update_mental_model}

更新心智模型的元数据或设置。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `mental_model_id` | string | 是 | 要更新的心智模型 ID。 |
| `name` | string | 否 | 新名称。 |
| `source_query` | string | 否 | 新来源问题。 |
| `tags` | list[string] | 否 | 新标签。 |
| `max_tokens` | integer | 否 | 新的 token 上限。 |
| `trigger` | object | 否 | 要修改的刷新策略字段，见[触发器设置](/)；按局部更新处理，省略字段保持原值。 |
| `tags_match` | string | 否 | 旧版 `trigger.tags_match` 简写。 |
| `trigger_refresh_after_consolidation` | boolean | 否 | 是否在整理后自动刷新；只在需要修改时设置。 |

---

### 触发器设置 {#trigger-settings}

`trigger` 定义心智模型或页面的刷新策略：**何时**重建、**根据什么**重建。它接受 HTTP API 的全部字段，因此可以从 MCP 智能体配置 `PATCH /mental_models/{id}` 支持的内容。

| 字段 | 类型 | 说明 |
|-------|------|-------------|
| `mode` | string | `full` 每次从头生成；`delta` 增量编辑并逐字节保留未修改章节。没有已有内容或来源问题变化时，增量回退到全量。 |
| `refresh_after_consolidation` | boolean | 记忆整理后刷新。 |
| `refresh_cron` | string | UTC 五字段 cron，例如 `0 3 * * *` 表示每天 UTC 03:00。仅模型过时时执行，范围不变的检查不会调用模型。 |
| `full_refresh_cron` | string | 为增量模型安排**全量**刷新的 UTC 五字段 cron，例如 `0 3 * * 0`。它独立于上面两个触发器；上次全量刷新后没有执行过刷新时会跳过。 |
| `min_refresh_interval_seconds` | integer | 两次*自动*刷新的最短间隔。间隔内触发合并为一个等待任务；显式刷新不受限制。 |
| `fact_types` | list[string] | 从 `world`、`experience`、`observation` 中选择刷新读取的事实类型；省略表示三种都读取。 |
| `exclude_mental_models` | boolean | 排除**所有**其他心智模型，避免从同级模型生成内容。 |
| `exclude_mental_model_ids` | list[string] | 按 ID 排除指定心智模型。 |
| `tags_match` | string | 模型标签选择来源记忆的方式：`any`、`all`、`any_strict`、`all_strict`、`exact`。 |
| `tag_groups` | list[object] | 组合布尔标签表达式，*代替*模型的普通标签过滤。 |
| `include_chunks` | boolean | 刷新内部 Recall 是否返回原始分块文本。 |
| `recall_max_tokens` | integer | 刷新内部 Recall 的事实 token 预算。 |
| `recall_chunks_max_tokens` | integer | 刷新内部 Recall 的原始分块 token 预算。 |
| `budget` | string | 相对于服务端 Reflect 迭代上限的智能体步骤预算：`low` 减半、`mid` 不变、`high` 加倍；省略时为 `mid`。 |
| `response_schema` | object | 结构化输出的 JSON Schema，结果与 Markdown 一起保存在 `reflect_response.structured_output`。 |
| `keep_trace` | boolean | 在 `reflect_response.trace` 中记录每次刷新的过程，便于事后排查 cron 或整理触发的刷新。 |

`refresh_after_consolidation` 与 `refresh_cron` **互斥**：模型要么在整理后刷新，要么按时间表刷新；设置其中一个会清除另一个。

**创建时**，普通心智模型省略的字段使用引擎默认值（`mode: full`、无时间表、全部事实类型）。页面以内置默认值开始（`mode: delta`、只读观察结果、自动刷新、排除同级模型），再叠加服务端／租户／记忆库解析后的 `page_default_trigger` 覆盖项。

**更新时，`trigger` 是局部更新**：只修改实际发送的字段，因此设置 cron 不会清除现有 `fact_types` 和 `mode`。显式传 `null` 可清除允许为空的设置。修改前如需检查当前策略，可调用 `get_mental_model` 并使用 `content` 或 `full` 详情级别。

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

### delete_mental_model {#delete_mental_model}

永久删除心智模型。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `mental_model_id` | string | 是 | 要删除的模型 ID。 |

---

### refresh_mental_model {#refresh_mental_model}

根据当前记忆重新生成心智模型内容，异步运行。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `mental_model_id` | string | 是 | 要刷新的模型 ID。 |

---

### clear_mental_model {#clear_mental_model}

清空心智模型内容，但保留其定义。清空后可调用 `refresh_mental_model` 根据当前记忆重建。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `mental_model_id` | string | 是 | 要清空的模型 ID。 |

---

### list_banks（仅多库模式） {#list_banks-multi-bank-mode-only}

列出可用记忆库，最近写入的排在前面。响应除当前页外还包含匹配库的总数，可通过 `offset` 遍历大型部署。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `query` | string | 否 | 不区分大小写地匹配库 ID 或名称中的子串。 |
| `limit` | integer | 否 | 最多返回的库数，默认 100。 |
| `offset` | integer | 否 | 跳过的库数，默认 0。 |

---

### create_bank（仅多库模式） {#create_bank-multi-bank-mode-only}

创建新记忆库或返回已有记忆库。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `bank_id` | string | 是 | 新记忆库 ID。 |
| `name` | string | 否 | 便于人阅读的库名称。 |
| `mission` | string | 否 | 描述智能体身份和目标的任务说明。 |

---

### list_directives {#list_directives}

列出记忆库中的指令。此管理工具不使用 Reflect 的指令隔离规则：省略 `tags` 时列出全部指令，包括带标签的指令。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `tags` | list[string] | 否 | 使用 `any` 过滤。提供时返回无标签／全局指令，以及至少有一个共同标签的指令；省略或为空时返回全部。 |
| `active_only` | boolean | 否 | 是否只返回启用的指令，默认 `true`。 |

---

### create_directive {#create_directive}

在记忆库中创建指令。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `name` | string | 是 | 指令名称。 |
| `content` | string | 是 | 指令文本。 |
| `priority` | integer | 否 | 优先级，数值越大越重要。 |
| `is_active` | boolean | 否 | 是否启用，默认 `true`。 |
| `tags` | list[string] | 否 | 指令适用范围。省略或为空（默认）表示全局；非空时 Reflect 需要匹配的标签范围。 |

---

### delete_directive {#delete_directive}

按 ID 删除指令。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `directive_id` | string | 是 | 要删除的指令 ID。 |

---

### list_memories {#list_memories}

浏览已保存的记忆，支持过滤和分页。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `type` | string | 否 | 按事实类型过滤：`world`、`experience` 或 `observation`。 |
| `q` | string | 否 | 用于过滤记忆的搜索内容。 |
| `limit` | integer | 否 | 结果上限，默认 100。 |
| `offset` | integer | 否 | 分页时跳过的结果数，默认 0。 |

---

### get_memory {#get_memory}

按 ID 获取指定记忆。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `memory_id` | string | 是 | 要读取的记忆 ID。 |

---

### list_documents {#list_documents}

列出已导入记忆库的文档。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `q` | string | 否 | 用于过滤文档的搜索内容。 |
| `limit` | integer | 否 | 结果上限，默认 100。 |
| `offset` | integer | 否 | 分页时跳过的结果数，默认 0。 |

---

### get_document {#get_document}

按 ID 获取指定文档及其元数据。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `document_id` | string | 是 | 要读取的文档 ID。 |

---

### delete_document {#delete_document}

删除文档及关联的全部记忆。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `document_id` | string | 是 | 要删除的文档 ID。 |

---

### list_operations {#list_operations}

列出异步操作，如 Retain 处理或心智模型刷新，可按状态和类型过滤。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `status` | string | 否 | 状态：`pending`、`running`、`completed`、`failed`、`cancelled`。 |
| `type` | string | 否 | 类型：`retain`、`consolidation`、`refresh_mental_model`、`file_convert_retain`、`webhook_delivery`。 |
| `limit` | integer | 否 | 结果上限 1–100，默认 20。 |
| `offset` | integer | 否 | 分页跳过的结果数，默认 0。 |
| `exclude_parents` | boolean | 否 | 是否排除批处理父操作，默认 false。 |

---

### get_operation {#get_operation}

获取异步操作的状态和详情。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `operation_id` | string | 是 | 要查看的操作 ID。 |

---

### cancel_operation {#cancel_operation}

取消等待中或运行中的异步操作。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `operation_id` | string | 是 | 要取消的操作 ID。 |

---

### list_tags {#list_tags}

列出记忆库中使用的唯一标签，可按模式过滤。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `q` | string | 否 | 标签 glob 过滤模式，例如 `project:*`。 |
| `limit` | integer | 否 | 结果上限，默认 100。 |
| `offset` | integer | 否 | 分页跳过的结果数，默认 0。 |

---

### get_bank {#get_bank}

获取记忆库信息，包括名称、任务说明和倾向设置。

---

### get_bank_stats（仅多库模式） {#get_bank_stats-multi-bank-mode-only}

获取记忆库统计信息，例如节点数和关联数。

---

### update_bank {#update_bank}

更新记忆库名称和／或库级配置；只修改提供的字段，省略字段保持不变。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `name` | string | 否 | 便于人阅读的显示名称。 |
| `mission` | string | 否 | **已弃用**，是 `config_updates.reflect_mission` 的别名。 |
| `config_updates` | object | 否 | 要更新的配置字段字典，支持所有允许库级配置的字段，见下方；不允许配置的字段和凭据字段会被拒绝。 |

`config_updates` 使用 Python 字段名，例如：

- `reflect_mission`：Reflect 的任务说明和上下文。
- `retain_mission`：指导 `retain()` 提取哪些内容。
- `retain_extraction_mode`：`concise`（默认）、`verbose`、`custom`、`verbatim`、`chunks`。
- `retain_custom_instructions`：自定义提取提示词，模式为 `custom` 时生效。
- `retain_chunk_size`：每个内容分块的目标最大字符数。
- `retain_structured_chunk_size`：保持单行 JSONL 或单轮对话完整时的最大字符数。
- `retain_chunk_batch_size`：并行处理的分块数。
- `enable_observations`：是否启用 `retain()` 后的观察结果整理。
- `observations_mission`：观察结果整理规则。
- `disposition_skepticism`：怀疑程度，1–5。
- `disposition_literalism`：字面解释程度，1–5。
- `disposition_empathy`：考虑情绪背景的程度，1–5。
- `entity_labels`：实体分类的受控词表。
- `entities_allow_free_form`：是否允许 `entity_labels` 之外的实体。
- `recall_include_chunks`：是否在 Recall 结果中包含原始分块。
- `recall_prefer_observations`：Recall 未指定 `prefer_observations` 时使用的默认值。
- `recall_max_tokens`：Recall 结果的最大 token 数。
- `mcp_enabled_tools`：该记忆库的工具允许列表。

---

### delete_bank {#delete_bank}

永久删除记忆库及其全部数据，包括记忆、文档、实体和心智模型。

---

### clear_memories {#clear_memories}

清空库中的记忆，但保留记忆库本身；可按事实类型只清除部分记忆。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `type` | string | 否 | 要清除的类型：`world`、`experience` 或 `observation`；不指定时清空全部。 |

---

### get_page_tree {#get_page_tree}

以文件夹和页面嵌套树的形式浏览记忆库页面。每个页面包含 `is_stale`：`true` 表示检测到其范围内有更新的记忆写入；单独删除事实不会设置此标志，因此 `false` 不能保证页面已经反映删除的证据。

---

### search_pages {#search_pages}

按相关性搜索页面，对页面名称和内容结合 BM25 与向量搜索，返回排序后的页面及各自摘要。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `query` | string | 是 | 搜索内容。 |
| `limit` | integer | 否 | 页面结果上限，范围 1–50，默认 10。 |

---

### get_page {#get_page}

将页面作为 Markdown 文档读取，包含 YAML frontmatter 和生成的正文。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `page_id` | string | 是 | 页面 ID，即 `kp-...` 节点 ID。 |

---

### create_page_folder {#create_page_folder}

创建页面文件夹。文件夹用于组织页面，自身不保存正文。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `name` | string | 是 | 文件夹名称。 |
| `parent_id` | string | 否 | 父文件夹 ID，即 `kf-...` 节点 ID；省略时创建在顶层。 |

---

### create_page {#create_page}

创建页面：通过 `source_query` 根据记忆库内容生成文档。内容异步生成，可使用返回的 `operation_id` 跟踪进度。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `name` | string | 是 | 页面名称，在所属文件夹内唯一。 |
| `source_query` | string | 是 | 页面要回答并用于重建的问题。 |
| `parent_id` | string | 否 | 父文件夹 ID，即 `kf-...` 节点 ID；省略时创建在顶层。 |
| `tags` | array | 否 | 限定页面从哪些记忆生成的标签。 |
| `max_tokens` | integer | 否 | 生成内容的最大 token 数，默认 4096。 |
| `trigger` | object | 否 | 刷新策略，见[触发器设置](/)。省略字段使用解析后的页面默认值：内置默认 `delta` 基于观察结果在整理后刷新，并排除同级页面；库级等默认设置可以覆盖。 |
| `refresh_after_consolidation` | boolean | 否 | 旧版 `trigger.refresh_after_consolidation` 简写。 |

设置 `trigger.refresh_cron` 可以让页面从整理后重建改为固定 UTC 时间表。两者互斥，因此设置 cron 会清除自动整理后刷新，但保留页面的 `mode` 和 `fact_types`。

---

### update_page_node {#update_page_node}

重命名或移动文件夹／页面，也可以更新页面选项。只修改实际传入的参数；更改 `source_query` 会安排异步刷新。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `node_id` | string | 是 | 要更新的文件夹（`kf-...`）或页面（`kp-...`）ID。 |
| `name` | string | 否 | 节点新名称。 |
| `parent_id` | string | 否 | 要移入的文件夹 ID，或使用 `"root"` 移到顶层。 |
| `source_query` | string | 否 | 仅页面可用，页面要回答的新问题。 |
| `tags` | array | 否 | 仅页面可用，替换标签列表；传 `[]` 清空。 |
| `max_tokens` | integer | 否 | 仅页面可用，生成内容的新 token 上限。 |
| `trigger` | object | 否 | 仅页面可用，要修改的刷新策略字段；按局部更新处理，省略字段保持原值，见[触发器设置](/)。 |
| `refresh_after_consolidation` | boolean | 否 | 仅页面可用，旧版 `trigger.refresh_after_consolidation` 简写。 |

---

### delete_page_node {#delete_page_node}

删除文件夹或页面及其全部子节点；每个被删页面背后的心智模型也会删除。

| 参数 | 类型 | 必填 | 说明 |
|-----------|------|----------|-------------|
| `node_id` | string | 是 | 要删除的文件夹（`kf-...`）或页面（`kp-...`）ID。 |

:::note
页面导出不是 MCP 工具，因为它会把整个库作为一个 Markdown 包返回；请改用 HTTP 接口 `GET /v1/default/banks/{bank_id}/pages/export`。
:::

---

## 知识库工具 {#knowledge-bank-tools}

这些工具操作[知识库](./knowledge-banks)，返回与对应 HTTP API 相同的 JSON。连接 `/mcp/kb/{bank_id}/` 可使用单个知识库；连接 `/mcp/` 时，每个工具可传可选的 `bank_id`。MCP 使用上文所述的认证模式；请在自己的部署中验证租户和操作校验控制。`MEMORANEXUS_API_ENABLE_KB` 关闭时工具会隐藏。

| 工具 | 作用 |
|------|--------------|
| `list_knowledge_banks` | 按最近创建顺序列出知识库（`query`、`limit`、`offset`），仅多库模式可用。 |
| `create_knowledge_bank` | 创建知识库或返回已存在的库（`bank_id`），仅多库模式可用。 |
| `get_knowledge_bank` | 返回按状态和媒体类型统计的文档及片段数。 |
| `delete_knowledge_bank` | 删除知识库及其全部文档。 |
| `search_knowledge_bank` | 按语义搜索片段（`query`、`max_tokens`、`budget`、`tags`、`tags_match`、`tag_groups`、`document_ids`、`media_types`、`enable_reranking`）。 |
| `ingest_knowledge_text` | 导入文本或 Markdown 文档，等待可搜索后返回（`text`、`document_id`、`filename`、`tags`、`strategy`）。 |
| `list_knowledge_documents` | 列出文档（`q`、`status`、`media_type`、`tags`、`limit`、`offset`）。 |
| `get_knowledge_document` | 获取文档及全部片段（`document_id`）。 |
| `delete_knowledge_document` | 删除文档、片段和文件（`document_id`）。 |
| `list_knowledge_tags` | 列出知识库的文档标签，使用次数多的排在前面（`q`、`limit`、`offset`）。 |

:::note
上传文件、下载文档或片段媒体、图片／视频查询、搜索追踪和库级导入设置目前只支持 HTTP，请使用[知识库 API](./api/knowledge-banks)。
:::

---

## 与 AI 助手集成 {#integration-with-ai-assistants}

MCP 服务可与兼容 MCP 的 AI 助手一起使用。Claude Code 和 Claude Desktop 的配置示例见上方[身份验证](/)。

每位用户可以通过以下方式之一配置自己的记忆库：

- 专属库 URL，例如 `/mcp/alice/`（推荐）。
- `X-Bank-Id` 请求头。
