# 监控

MemoraNexus 通过 Prometheus 指标、OpenTelemetry 分布式追踪和预构建的 Grafana 仪表板提供全面的可观测性。

## 本地开发

对于本地可观测性，请使用 Grafana LGTM（Loki、Grafana、Tempo、Mimir）一体化栈：

```bash
./scripts/dev/start-monitoring.sh
```

这将启动一个单 Docker 容器，提供以下内容：
- **Grafana UI**: http://localhost:3000 （匿名管理员访问）
- **追踪 (Tempo)**: OTLP 端点位于 http://localhost:4318 (HTTP) 和 http://localhost:4317 (gRPC)
- **指标 (Prometheus/Mimir)**: 自动抓取 http://localhost:8888/metrics
- **日志 (Loki)**: 可用于日志聚合
- **预构建仪表板**: MemoraNexus 操作、LLM 指标、API 服务

**在您的 API 中启用追踪：**
```bash
export MEMORANEXUS_API_OTEL_TRACES_ENABLED=true
export MEMORANEXUS_API_OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4318
```

:::note 生产部署
本地监控堆栈仅用于开发。在生产环境中，请单独部署 Grafana LGTM 或使用商业平台（如 Grafana Cloud、DataDog、New Relic 等）。
:::

## Grafana 仪表板

预构建的仪表板位于 [`monitoring/grafana/dashboards/`](https://github.com/anthropics/memoranexus/tree/main/monitoring/grafana/dashboards)。将这些 JSON 文件导入到您的 Grafana 实例中：

| 仪表板 | 描述 |
|-----------|-------------|
| **MemoraNexus 操作** | 操作速率、延迟百分位数、按银行划分的指标 |
| **MemoraNexus LLM 指标** | LLM 调用、令牌使用量、按范围/提供商划分的延迟 |
| **MemoraNexus API 服务** | HTTP 请求、错误率、数据库连接池、进程指标 |

当使用监控堆栈脚本时，仪表板会自动配置。

## 指标端点

MemoraNexus 在 `/metrics` 暴露 Prometheus 指标：

```bash
curl http://localhost:8888/metrics
```

## 健康端点

API 服务器（端口 8888）和每个工作进程（端口 8889）都暴露相同的三个
端点。它们回答两个不同的问题，将探针指向错误的端点是将数据库小故障演变为
中断的区别所在：

| 端点 | 检查数据库？ | 用途 |
|----------|----------------------|---------|
| `/health/live` | 否 | 存活探针 (Liveness probes) |
| `/health/ready` | 是 | 就绪探针 (Readiness probes) |
| `/health` | 是 | 就绪 — `/health/ready` 的别名，为兼容性保留 |

**`/health/live`** 只要进程能够处理请求就返回 200，且无需进行 I/O 即可达成：

```json
{ "status": "alive", "version": "0.4.0", "uptime_seconds": 812.4 }
```

只要能响应就是检查。MemoraNexus 在单个事件循环上运行请求处理程序和任务工作，因此被阻塞调用卡住的事件循环无法在探针超时内响应——这正是重启可以修复的故障。工作进程的负载添加了 `worker_id`、`is_shutdown` 和 `seconds_since_last_poll`（其上一个已完成声明周期的年龄，第一个周期之前为 `null`）。最后一个字段用于发出警报：它从不改变状态码，因为轮询器因饱和的数据库而停滞的情况正是重启会使情况变得更糟的场景。

**`/health` 和 `/health/ready`** 获取一个池化连接并运行 `SELECT 1`，
当数据库可达时返回 200，不可达时返回 503。负载区分了两种出错方式——`db_acquire_ms` 和 `db_pool_waiting`
指向池耗尽，数据库本身的慢查询：

```json
{ "status": "healthy", "database": "connected", "db_acquire_ms": 0.4, "db_pool_waiting": 0 }
```

:::warning 切勿将存活探针指向依赖项检查
存活失败意味着“重启此进程”。如果您的存活探针检查数据库，那么缓慢的数据库重启会同时重启所有 Pod：进行中的请求会被丢弃，已声明的异步操作会以递增的 `retry_count` 重新排队，走向永久失败的悬崖，并且每个重启的 Pod 都会重新连接以在已经挣扎的数据库中重新预热其连接池。就绪失败是正确的响应——它将 Pod 从 Service 中移除，并在数据库恢复后将其放回。

捆绑的 Helm Chart 已经这样接线（`livenessProbe` → `/health/live`，
`readinessProbe` → `/health`）。如果您针对旧版本编写了自己的清单，请将存活路径移过去。
:::

## 可用指标

:::note 高基数标签是可选的
`bank_id` 和 `tenant`（租户模式）默认情况下会从每个指标中省略，因为每个
都会为每个银行或租户添加一组系列。使用
`MEMORANEXUS_API_METRICS_INCLUDE_BANK_ID=true` / `MEMORANEXUS_API_METRICS_INCLUDE_TENANT=true`
仅在拥有少量银行或租户的部署中开启它们。积压计数器始终携带 `tenant`。
:::

### 操作指标

| 指标 | 类型 | 标签 | 描述 |
|--------|------|--------|-------------|
| `memoranexus.operation.duration` | 直方图 | operation, bank_id, source, budget, max_tokens, success, memories_backend | 操作持续时间（秒） |
| `memoranexus.operation.total` | 计数器 | operation, bank_id, source, budget, max_tokens, success, memories_backend | 执行的总操作数 |

**标签：**
- `operation`: 操作类型（`retain`、`recall`、`reflect`，以及异步工作进程任务类型如 `consolidation`）
- `bank_id`: 记忆库标识符
- `source`: 触发操作的来源（`api`、`reflect`、`internal`、`worker`）
- `budget`: 如果指定了预算级别（`low`、`mid`、`high`）
- `max_tokens`: 如果指定了最大令牌数
- `success`: 操作结束的方式：`true`、`false`、`cancelled` 当客户端在 recall 或 reflect 完成之前断开连接，或者 `rejected` 当它在运行之前被拒绝（[操作验证器](./extensions.md#rejecting-an-operation) 拒绝了它，或者调用者的标签范围不允许它）。取消和拒绝都不是失败，因此 `success="false"` 保持为服务端信号；`cancelled` 持续时间显示客户端放弃前等待了多久。
- `memories_backend`: 提供服务银行的存储，当记忆扩展命名了一个时（`MemoriesExtension.backend_name_for`）。默认情况下不存在，因此现有系列保持不变；拥有不同存储中银行的部署使用它来比较它们的延迟，而无需开启 `tenant`。Recall 阶段指标在操作内部记录时也携带它。

`source` 标签允许区分：
- `api`: 来自客户端的直接 API 调用
- `reflect`: reflect 操作期间进行的内部 recall 调用
- `internal`: 其他内部操作
- `worker`: 当声明的任务达到最终结果时记录的异步工作进程完成

对于 `source="worker"`，`success` 标签是一个完成吞吐量信号：
`false` 意味着任务在重试耗尽或发生意外错误后抛出给轮询器。在执行器内部处理并正常返回的错误仍然在此处记录为 `success="true"`；使用
`memoranexus_async_operations{status="failed"}` 作为权威的异步操作
失败状态。

### Retain 指标

| 指标 | 类型 | 标签 | 描述 |
|--------|------|--------|-------------|
| `memoranexus.retain.documents.total` | 计数器 | outcome, bank_id | 由 retain 处理的文档，按提取结果划分 |

**标签：**
- `outcome`: `facts` 当文档在 retain 后有记忆单元，`no_facts` 当它没有时
- `bank_id`: 记忆库标识符

`outcome="no_facts"` 是文档已存储但未产生记忆的信号。这些文档对 `recall` 和 `reflect` 不可见，直到它们被 [重新处理](/developer/retain#when-a-mission-excludes-everything-in-a-document)——没有其他东西报告它们，因为 retain 本身成功了。上升的比例通常意味着 [retain 任务](/developer/retain#steering-extraction-with-a-mission) 排除了比预期更多的内容：

```promql
sum(rate(memoranexus_retain_documents_total{outcome="no_facts"}[15m]))
  / sum(rate(memoranexus_retain_documents_total[15m]))
```

### LLM 指标

| 指标 | 类型 | 标签 | 描述 |
|--------|------|--------|-------------|
| `memoranexus.llm.duration` | 直方图 | provider, model, scope, success | LLM API 调用的持续时间（秒） |
| `memoranexus.llm.calls.total` | 计数器 | provider, model, scope, success | LLM API 调用的总数 |
| `memoranexus.llm.tokens.input` | 计数器 | provider, model, scope, success, token_bucket | LLM 调用的输入令牌 |
| `memoranexus.llm.tokens.output` | 计数器 | provider, model, scope, success, token_bucket | LLM 调用的输出令牌 |

**标签：**
- `provider`: LLM 提供商（`openai`、`anthropic`、`gemini`、`groq`、`ollama`、`lmstudio`、`bedrock`、`litellm`）
- `model`: 模型名称（例如，`gpt-4`、`claude-3-sonnet`）
- `scope`: LLM 调用的用途（`memory`、`reflect`、`consolidation`、`answer`）
- `success`: 调用是否成功（`true`、`false`）
- `token_bucket`: 用于基数控制的令牌计数桶（`0-100`、`100-500`、`500-1k`、`1k-5k`、`5k-10k`、`10k-50k`、`50k+`）

### 合并指标

| 指标 | 类型 | 标签 | 描述 |
|--------|------|--------|-------------|
| `memoranexus.consolidation.batch_failures` | 计数器 | failure_class, error_type | 失败的合并 LLM 批处理调用，包括那些事实后来被恢复的调用 |

**标签：**
- `failure_class`: 如何处理调用（`fail_fast` —— 模型返回的内容被响应模式拒绝，因此重新发送相同的负载无济于事；`retry` —— 传输形状，未更改的重新发送可能会成功；`propagate` —— 不是批处理失败，重新引发到任务处理程序）
- `error_type`: 异常类名称（例如 `ValidationError`、`JSONDecodeError`）

这与银行统计信息中的 `failed_consolidation` 字段不是同一个信号。该字段计算 *事实* 在失败后仍等待合并的数量；当批处理调用失败时，合并将批处理减半并重试，因此在批次大小为 8 时失败并在大小为 1 时成功的调用会将 `failed_consolidation` 保持在 0。尽管失败响应要求的所有内容都被丢弃——包括任何它想要删除的观察结果——所以一个银行可能看起来完全健康，而其替代清理却毫无作用。

对模式拒绝率发出警报，这是其他指标未暴露的：

```promql
sum(rate(memoranexus_consolidation_batch_failures_total{failure_class="fail_fast"}[15m]))
```

持续的零非零率通常意味着合并模型不能可靠地为响应模式生成有效的 JSON。切换到具有更强结构化输出的模型，或者如果提供商支持语法强制模式则启用 `MEMORANEXUS_API_LLM_STRICT_SCHEMA_CONSOLIDATION` 通常是修复方法。

相同的计数在每次运行时作为 `llm_batch_failures` 在合并操作的结果中报告，并且合并日志摘要在非零时打印警告行。两者都计算 *尝试次数*——一次批处理调用重试三次贡献三次——因此它们不受运行中批处理数量的限制。

### HTTP 请求指标

| 指标 | 类型 | 标签 | 描述 |
|--------|------|--------|-------------|
| `memoranexus.http.duration` | 直方图 | method, endpoint, status_code, status_class | HTTP 请求的持续时间（秒） |
| `memoranexus.http.requests.total` | 计数器 | method, endpoint, status_code, status_class | HTTP 请求的总数 |
| `memoranexus.http.requests.in_progress` | UpDownCounter | method, endpoint | 当前正在处理的 HTTP 请求数量 |

**标签：**
- `method`: HTTP 方法（`GET`、`POST`、`PUT`、`DELETE`）
- `endpoint`: 请求匹配的路由模板，路径参数已命名而非填充（例如 `/v1/default/banks/{bank_id}/documents/{document_id}`、`/v1/default/banks/{bank_id}/operations/{operation_id}`），以便每个路由有一个标签值，无论请求了多少银行、文档或 ID。模板不包括 `base_path` / 根路径前缀。不匹配任何路由的请求（404）标记为 `unmatched`；由没有路径模板的路由匹配的请求标记为 `unknown_route`。
- `status_code`: HTTP 状态码（`200`、`400`、`500` 等）
- `status_class`: 状态码类别（`2xx`、`4xx`、`5xx`）

### 数据库连接池指标

| 指标 | 类型 | 标签 | 描述 |
|--------|------|--------|-------------|
| `memoranexus.db.pool.size` | 仪表盘 | - | 池中当前的连接数 |
| `memoranexus.db.pool.idle` | 仪表盘 | - | 池中空闲连接的数量 |
| `memoranexus.db.pool.min` | 仪表盘 | - | 最小池大小 |
| `memoranexus.db.pool.max` | 仪表盘 | - | 最大池大小 |

### 进程指标

| 指标 | 类型 | 标签 | 描述 |
|--------|------|--------|-------------|
| `memoranexus.process.cpu.seconds` | 仪表盘 | type | 进程 CPU 时间（秒） |
| `memoranexus.process.memory.bytes` | 仪表盘 | type | 进程内存使用量（字节） |
| `memoranexus.process.open_fds` | 仪表盘 | - | 打开的文件描述符数量 |
| `memoranexus.process.threads` | 仪表盘 | - | 活动线程数量 |

**标签：**
- `type` (CPU): `user` 或 `system`
- `type` (Memory): `rss_max`（最大驻留集大小）

### 直方图桶

配置自定义桶边界以获得更好的百分位准确性：

**操作持续时间桶（秒）：**
```
0.1, 0.25, 0.5, 0.75, 1.0, 2.0, 3.0, 5.0, 7.5, 10.0, 15.0, 20.0, 30.0, 60.0, 120.0
```

**LLM 持续时间桶（秒）：**
```
0.1, 0.25, 0.5, 1.0, 2.0, 3.0, 5.0, 10.0, 15.0, 30.0, 60.0, 120.0
```

**HTTP 持续时间桶（秒）：**
```
0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0, 30.0
```

## Prometheus 配置

```yaml
scrape_configs:
  - job_name: 'memoranexus'
    static_configs:
      - targets: ['localhost:8888']
```

## 示例查询

### 按类型划分的平均操作延迟
```promql
rate(memoranexus_operation_duration_sum[5m]) / rate(memoranexus_operation_duration_count[5m])
```

### 按提供商划分的每分钟 LLM 调用
```promql
rate(memoranexus_llm_calls_total[1m]) * 60
```

### P95 LLM 延迟
```promql
histogram_quantile(0.95, rate(memoranexus_llm_duration_bucket[5m]))
```

### 按模型消耗的总令牌
```promql
sum by (model) (memoranexus_llm_tokens_input_total + memoranexus_llm_tokens_output_total)
```

### 内部与 API recall 操作
```promql
sum by (source) (rate(memoranexus_operation_total{operation="recall"}[5m]))
```

### 按端点划分的每秒 HTTP 请求
```promql
sum by (endpoint) (rate(memoranexus_http_requests_total[1m]))
```

### HTTP 错误率 (5xx)
```promql
sum(rate(memoranexus_http_requests_total{status_class="5xx"}[5m])) / sum(rate(memoranexus_http_requests_total[5m]))
```

### P95 HTTP 延迟
```promql
histogram_quantile(0.95, sum by (le) (rate(memoranexus_http_duration_seconds_bucket[5m])))
```

### 数据库连接池利用率
```promql
memoranexus_db_pool_size / memoranexus_db_pool_max
```

### 活动数据库连接
```promql
memoranexus_db_pool_size - memoranexus_db_pool_idle
```

### CPU 使用率
```promql
rate(memoranexus_process_cpu_seconds{type="user"}[1m])
```

---

## 分布式追踪

MemoraNexus 支持 OpenTelemetry 分布式追踪，用于记忆操作和 LLM 调用，遵循 GenAI 语义约定 v1.37+。

### 配置

有关环境变量，请参阅 [配置 - OpenTelemetry 追踪](./configuration#opentelemetry-tracing)。

**快速开始：**
```bash
# Enable tracing
export MEMORANEXUS_API_OTEL_TRACES_ENABLED=true
export MEMORANEXUS_API_OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4318

# View traces with Grafana LGTM (local dev)
./scripts/dev/start-monitoring.sh
# Open http://localhost:3000 → Explore → Tempo
```

支持任何 OTLP 兼容的后端（Grafana LGTM、Langfuse、OpenLIT、DataDog、New Relic、Honeycomb、[Pydantic Logfire](https://logfire.pydantic.dev) 等）。

### Span 层次结构

**父 Spans（操作）：**
- `memoranexus.retain` - 记忆摄取
- `memoranexus.recall` - 记忆检索
  - `memoranexus.recall_embedding` - 查询嵌入
  - `memoranexus.recall_retrieval` - 并行搜索（语义、BM25、图、时间）
  - `memoranexus.recall_fusion` - 倒数等级融合
  - `memoranexus.recall_rerank` - 交叉编码器重排序
- `memoranexus.reflect` - 代理推理
  - `memoranexus.reflect_tool_call` - 工具执行（recall、查找等）
- `memoranexus.consolidation` - 观察综合
- `memoranexus.mental_model_refresh` - 心智模型更新

**子 Spans（LLM 调用）：**
- 按范围命名（例如，`memoranexus.memory`、`memoranexus.reflect`）
- 包含完整的提示/补全作为事件
- 遵循 GenAI 语义约定的属性

### Span 属性

**操作 Spans：**
- `memoranexus.operation` - 操作类型
- `memoranexus.bank_id` - 记忆库 ID
- `memoranexus.query` - 查询文本（截断为 100 个字符）
- `memoranexus.fact_types` - recall 的事实类型
- `memoranexus.thinking_budget` - 预算分配
- `memoranexus.max_tokens` - 令牌限制

**LLM Spans（GenAI 语义约定）：**
- `gen_ai.operation.name` - 始终为 `"chat"`
- `gen_ai.provider.name` - 提供商（`openai`、`anthropic`、`google` 等）
- `gen_ai.request.model` - 模型名称
- `gen_ai.usage.input_tokens` - 输入令牌
- `gen_ai.usage.output_tokens` - 输出令牌
- `memoranexus.scope` - LLM 调用目的（`memory`、`reflect`、`consolidation` 等）
- `memoranexus.bank_id` - 记忆库 ID。在每个银行操作内部启动的每个 span 都携带它，因此收集器可以按银行路由 span 及其令牌使用情况

**事件：**
- `gen_ai.client.inference.operation.details` - 完整提示和补全

### Trace 上下文传播

MemoraNexus 参与您现有的追踪，而不是启动并行追踪。当调用者发送 W3C trace context（标准 `traceparent` 头，大多数 OpenTelemetry HTTP 客户端自动添加），MemoraNexus 继续该追踪：API 请求显示为调用者下的服务器 span，并且它触发的每个记忆操作和 LLM 调用都嵌套在其下。

没有 trace context 到达的请求仍然启动自己的追踪，因此未注入的调用者没有任何变化。

健康和指标端点被排除在追踪之外，以免探针流量淹没真实工作。设置 `OTEL_PYTHON_FASTAPI_EXCLUDED_URLS` 为逗号分隔的 URL 模式列表以覆盖此设置。

### 工作进程

独立的工作进程尊重与 API 相同的 `MEMORANEXUS_API_OTEL_*` 变量并导出自己的 spans。这对于运行专用工作进程的部署很重要，因为合并、后台 retain 和心智模型刷新——大部分长时间运行的工作和令牌消耗——都在那里发生。

让工作进程拥有自己的 `MEMORANEXUS_API_OTEL_SERVICE_NAME` 以在您的追踪后端中将它与 API 分开。如果未设置，工作进程将自己报告为 `memoranexus-worker`。

工作进程 spans 目前是其自己的追踪：后台操作不与队列它的请求链接，因为它在该请求返回很久之后才运行。
