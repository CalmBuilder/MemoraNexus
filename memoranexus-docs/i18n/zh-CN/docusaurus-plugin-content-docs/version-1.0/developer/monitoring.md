# 监控 {#monitoring}

:::note 历史版本
本页继承自 1.0/1.1 历史资料，这两个版本均未在此实测。下文的操作与安全勘误依据当前源码，不能证明历史行为；指标名称、标签、追踪和 Compose 暴露方式可能随实际版本与配置而不同，使用前请核对。
:::

MemoraNexus 可通过 Prometheus 指标、OpenTelemetry 分布式追踪和预置 Grafana 仪表盘观察服务运行情况。

本文的**AI 记忆**指记忆库中保存的事实、观察结果等内容；**进程内存**指程序占用的计算机内存（RAM）。两者不是同一项指标。

## 本地开发 {#local-development}

启动前先检查脚本和 Compose 配置，确认所需 Docker 网络与宿主机端口，并确认环境适合暴露服务。当前 Compose 将端口发布到宿主机所有网卡，Grafana 匿名用户拥有管理员权限；请限制访问，或使用隔离可信的开发主机。启动可能与现有服务冲突；Compose 使用可变的 `grafana/otel-lgtm:latest` 镜像，也可能下载该镜像。如果 API 或 worker 的地址、端口不同，还需更新 Prometheus 采集目标。

当前仓库提供 Grafana LGTM（Loki、Grafana、Tempo、Mimir）一体化组件：

```bash
./scripts/dev/start-monitoring.sh
```

脚本启动一个 Docker 容器，提供：

- **Grafana 界面**：[http://localhost:3000](http://localhost:3000)，开发环境允许匿名管理员访问。
- **追踪 Tempo**：OTLP HTTP 端点 [http://localhost:4318](http://localhost:4318)，gRPC 端点 [http://localhost:4317](http://localhost:4317)。
- **指标 Prometheus/Mimir**：配置从容器访问宿主机的 `host.docker.internal:8888` API 和 `host.docker.internal:8889` 独立 worker；应核对连通性和实际抓取结果。
- **日志 Loki**：可用于日志聚合。
- **预置仪表盘**：MemoraNexus Operations、LLM Metrics 和 API Service。

预置 Compose 配置使用已有的 Docker 网络 `memoranexus-network`；启动前需确认网络存在，并确保宿主机的 3000、4317、4318 端口空闲。如果修改发布端口，客户端使用的 Grafana 和 OTLP 地址也需相应调整。Prometheus 在容器中通过 `host.docker.internal:8888` 访问宿主机 API，并配置抓取独立 worker 的 8889 端口；请确保端点对容器可达。Compose 默认将这些端口发布到宿主机所有网卡，且 Grafana 匿名用户拥有管理员权限；只应在可信开发环境中使用，或在启动前限制访问。

**为 API 启用追踪：**

```bash
export MEMORANEXUS_API_OTEL_TRACES_ENABLED=true
export MEMORANEXUS_API_OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4318
```

:::note 生产环境部署
本地监控栈仅供开发使用。生产环境请单独部署 Grafana LGTM，或使用 Grafana Cloud、DataDog、New Relic 等商业平台。
:::

## Grafana 仪表盘 {#grafana-dashboards}

预置仪表盘位于本地仓库的 `monitoring/grafana/dashboards/` 目录。可将其中的 JSON 文件导入自己的 Grafana：

| 仪表盘 | 内容 |
|--------|------|
| **MemoraNexus Operations** | 操作速率、延迟百分位和按记忆库划分的指标。 |
| **MemoraNexus LLM Metrics** | LLM 调用、token 用量，以及按用途和服务商划分的延迟。 |
| **MemoraNexus API Service** | HTTP 请求、错误率、数据库连接池和进程指标。 |

使用上述监控栈脚本时，仪表盘会自动配置。按库细分需要显式开启下文的 `bank_id` 指标标签。

## 指标端点 {#metrics-endpoint}

当前 API 的 exporter 初始化成功时，在 `/metrics` 暴露 Prometheus 指标；初始化失败可能导致指标不可用：

```bash
curl http://localhost:8888/metrics
```

指标通常在对应操作或模型调用发生后才出现；`rate` 查询还需要至少两个抓取样本。看不到某条指标时，应先检查端点、采集设置及对应业务是否发生。

## 健康检查端点 {#health-endpoints}

API 服务默认使用 8888 端口，独立 worker 默认使用 8889 端口，二者提供相同的三个健康检查路径。它们回答的问题不同：应区分进程是否存活，以及依赖数据库的服务是否准备好接收工作。

| 端点 | 检查数据库？ | 用途 |
|------|--------------|------|
| `/health/live` | 否 | 存活探针（liveness）。 |
| `/health/ready` | 是 | 就绪探针（readiness）。 |
| `/health` | 是 | 就绪检查；为兼容保留的 `/health/ready` 别名。 |

**`/health/live`** 只要进程能响应请求就返回 200，不为检查执行外部 I/O：

```json
{ "status": "alive", "version": "0.4.0", "uptime_seconds": 812.4 }
```

能否及时响应就是检查本身。MemoraNexus 的请求处理和任务工作运行在同一个事件循环；若阻塞调用卡住循环，探针会在超时前收不到响应，此时重启可能帮助恢复。worker 的响应额外包含 `worker_id`、`is_shutdown`、`seconds_since_last_poll`；最后一项是最近一次已完成领取周期距今的时间，首次完成前为 `null`，可用于告警，但不会改变 HTTP 状态码。数据库饱和导致轮询停滞时，反复重启可能使情况更差。

**`/health` 和 `/health/ready`** 获取连接池中的连接并执行 `SELECT 1`；数据库可达时返回 200，否则返回 503。成功响应中的 `db_acquire_ms` 和 `db_pool_waiting` 有助于识别连接池等待，查询缓慢则可能指向数据库本身：

```json
{ "status": "healthy", "database": "connected", "db_acquire_ms": 0.4, "db_pool_waiting": 0 }
```

连接获取或查询抛出异常时，响应可能只有错误信息而没有完整连接池统计；应结合日志和连接池指标排查，不能假定每个 503 响应都包含这些字段。

:::warning 不要让存活探针检查外部依赖
存活探针失败意味着“重启进程”。如果让它检查数据库，数据库变慢时可能导致所有 Pod 同时重启：在途请求被丢弃，已领取的异步操作在其他 Pod 从头执行；若 Pod 在归还任务前被杀死，还会消耗重试次数，最终可能永久失败。重启的 Pod 又会同时重连并预热连接池，进一步增加数据库压力。

此时更合适的做法是让**就绪检查**失败：Pod 暂时移出 Service，数据库恢复后再接回。

项目自带 Helm chart 已按此配置（`livenessProbe` → `/health/live`，`readinessProbe` → `/health`）。如果自己维护的是旧版清单，应调整存活探针路径。
:::

## 可用指标 {#available-metrics}

:::note 高基数标签默认关闭
`bank_id` 和 `tenant`（租户 schema）默认不会附加到常规指标，因为每个记忆库或租户都会增加一组时序。只有库或租户较少时才考虑设置 `MEMORANEXUS_API_METRICS_INCLUDE_BANK_ID=true` / `MEMORANEXUS_API_METRICS_INCLUDE_TENANT=true`。积压量仪表在启用时始终包含 `tenant`。
:::

### 操作指标 {#operation-metrics}

| 指标 | 类型 | 标签 | 说明 |
|------|------|------|------|
| `memoranexus.operation.duration` | Histogram | operation, bank_id, source, budget, max_tokens, success, memories_backend | 操作耗时，单位秒。 |
| `memoranexus.operation.total` | Counter | operation, bank_id, source, budget, max_tokens, success, memories_backend | 执行的操作总数。 |

**标签：**

- `operation`：操作类型，如 `retain`、`recall`、`reflect`，以及 `consolidation` 等异步 worker 任务类型。
- `bank_id`：记忆库标识；默认关闭该标签。
- `source`：操作触发来源，如 `api`、`reflect`、`internal`、`worker`。
- `budget`：显式指定时的预算级别：`low`、`mid`、`high`。
- `max_tokens`：显式指定时的最大 token 数。
- `success`：操作结束状态。`true` 为成功，`false` 为服务端失败；客户端在 Recall 或 Reflect 完成前断开时为 `cancelled`；操作在执行前被拒绝时为 `rejected`，例如被[操作验证器](./extensions#operationvalidatorextension)或调用方标签范围拒绝。取消和拒绝不计为失败，因此 `success="false"` 仍可作为服务端故障信号；`cancelled` 的耗时反映客户端放弃前等待了多久。
- `memories_backend`：记忆库实际使用的存储，由记忆存储扩展通过 `MemoriesExtension.backend_name_for` 命名时才附加；默认没有此标签，已有时序不变。不同库使用不同存储时，可借此比较延迟，而不必启用 `tenant`；操作内部的 Recall 阶段指标也带此标签。

`source` 的含义：

- `api`：客户端直接调用 API。
- `reflect`：Reflect 内部触发的 Recall。
- `internal`：其他内部操作。
- `worker`：已领取异步任务达到终态时记录的 worker 完成事件。

对于 `source="worker"`，`success` 主要反映任务完成吞吐：`false` 表示重试耗尽后异常仍传到轮询器，或发生了意外错误；执行器内部处理后正常返回的失败仍可能记录为 `success="true"`。查看异步操作失败数量可使用 `memoranexus_async_operations{status="failed"}`；此可选积压指标需要设置 `MEMORANEXUS_API_METRICS_BACKLOG_ENABLED=true` 并初始化数据库连接池，其后台缓存每 30 秒刷新一次。

### Retain 指标 {#retain-metrics}

| 指标 | 类型 | 标签 | 说明 |
|------|------|------|------|
| `memoranexus.retain.documents.total` | Counter | outcome, bank_id | 按处理后是否有记忆单元统计 Retain 文档；单元也可能是文本分块。 |

**标签：**

- `outcome`：Retain 后文档有记忆单元为 `facts`，没有则为 `no_facts`。
- `bank_id`：记忆库标识；默认关闭该标签。

`outcome="no_facts"` 记录一次 Retain 结果：检查时该文档没有记忆单元。指标记录是尽力而为的，数据之后也可能变化；没有记忆单元时，Recall 和 Reflect 无法通过这些单元检索该文档。在获授权范围内，可结合文档 API 的 `memory_unit_count` 和操作状态核对；该占比是排查信号，不是完整清单。比例持续上升可能有多种原因，例如 [Retain 任务说明](./retain#steering-extraction-with-a-mission)范围过窄。[重新处理](./retain#when-a-mission-excludes-everything-in-a-document)可能替换已有记忆单元并产生模型费用，也不保证生成事实；操作前应确认授权及准确的库和文档 ID，备份并在隔离环境测试：

```promql
sum(rate(memoranexus_retain_documents_total{outcome="no_facts"}[15m]))
  / sum(rate(memoranexus_retain_documents_total[15m]))
```

如果观察窗口内没有处理任何文档，分母可能为零；解读比例时应同时检查文档处理量。

### LLM 指标 {#llm-metrics}

| 指标 | 类型 | 标签 | 说明 |
|------|------|------|------|
| `memoranexus.llm.duration` | Histogram | provider, model, scope, success | LLM API 调用耗时，单位秒。 |
| `memoranexus.llm.calls.total` | Counter | provider, model, scope, success | LLM API 调用总数。 |
| `memoranexus.llm.tokens.input` | Counter | provider, model, scope, success, token_bucket | LLM 调用输入 token 数。 |
| `memoranexus.llm.tokens.output` | Counter | provider, model, scope, success, token_bucket | LLM 调用输出 token 数。 |

**标签：**

- `provider`：LLM 服务商，如 `openai`、`anthropic`、`gemini`、`groq`、`ollama`、`lmstudio`、`bedrock`、`litellm`。
- `model`：模型名称，例如 `gpt-4`、`claude-3-sonnet`。
- `scope`：调用用途，如 `memory`、`reflect`、`consolidation`、`answer`。
- `success`：是否成功，`true` 或 `false`。
- `token_bucket`：按 token 数量分桶以控制标签基数：`0-100`、`100-500`、`500-1k`、`1k-5k`、`5k-10k`、`10k-50k`、`50k+`。

### 整理指标 {#consolidation-metrics}

| 指标 | 类型 | 标签 | 说明 |
|------|------|------|------|
| `memoranexus.consolidation.batch_failures` | Counter | failure_class, error_type | 整理时失败的 LLM 批调用数，包括其中事实之后被恢复的调用。 |

**标签：**

- `failure_class`：失败如何处理。`fail_fast` 表示模型输出不符合响应 schema，原样重发没有帮助；`retry` 表示传输类问题，原样重发可能成功；`propagate` 表示不是批处理失败，会向上抛给任务处理器。
- `error_type`：异常类名，例如 `ValidationError`、`JSONDecodeError`。

这不同于记忆库统计中的 `failed_consolidation`：后者统计失败后仍等待整理的**事实数**。批调用失败时，整理会把批次减半并重试；例如批大小 8 时失败、大小 1 时成功，`failed_consolidation` 仍可能为 0。但是失败响应请求的操作会被丢弃，包括它希望删除的观察结果，因此库看似健康，替代旧结论的清理仍可能没有发生。

可对其他指标无法直接反映的 schema 拒绝率设置告警：

历史原文表达式（未验证是否适用于该历史版本）：`sum(rate(memoranexus_consolidation_batch_failures_total{failure_class="fail_fast"}[15m]))`。下方为当前 exporter 的表达式，尚未在此环境的 Prometheus 中运行验证：

```promql
sum(rate(memoranexus_consolidation_batch_failures_calls_total{failure_class="fail_fast"}[15m]))
```

如果该速率持续非零，通常说明整理模型不能稳定输出符合响应 schema 的 JSON。可考虑切换到结构化输出更强的模型；若服务商支持语法约束 schema，也可启用 `MEMORANEXUS_API_LLM_STRICT_SCHEMA_CONSOLIDATION`。

同一计数还会作为 `llm_batch_failures` 写入每次整理操作的结果；只要非零，整理日志摘要也会输出警告。二者统计的是**尝试次数**：同一批调用重试失败三次计为三次，因此可以大于本次运行的批次数。

### HTTP 请求指标 {#http-request-metrics}

| 指标 | 类型 | 标签 | 说明 |
|------|------|------|------|
| `memoranexus.http.duration` | Histogram | method, endpoint, status_code, status_class | HTTP 请求耗时，单位秒。 |
| `memoranexus.http.requests.total` | Counter | method, endpoint, status_code, status_class | HTTP 请求总数。 |
| `memoranexus.http.requests.in_progress` | UpDownCounter | method, endpoint | 当前正在处理的 HTTP 请求数。 |

**标签：**

- `method`：HTTP 方法，如 `GET`、`POST`、`PUT`、`DELETE`。
- `endpoint`：匹配路由的模板，路径参数保留名称而不是具体值，例如 `/v1/default/banks/{bank_id}/documents/{document_id}`、`/v1/default/banks/{bank_id}/operations/{operation_id}`；因此无论访问多少个库、文档或 ID，同一路由只产生一个标签值。模板不包括 `base_path` / root-path 前缀。未匹配任何路由的请求（404）标为 `unmatched`；匹配路由但没有路径模板时标为 `unknown_route`。
- `status_code`：HTTP 状态码，如 `200`、`400`、`500`。
- `status_class`：状态码类别，如 `2xx`、`4xx`、`5xx`。

### 数据库连接池指标 {#database-pool-metrics}

| 指标 | 类型 | 标签 | 说明 |
|------|------|------|------|
| `memoranexus.db.pool.size` | Gauge | - | 连接池中当前已建立的连接数，包括空闲连接。 |
| `memoranexus.db.pool.idle` | Gauge | - | 连接池中的空闲连接数。 |
| `memoranexus.db.pool.min` | Gauge | - | 连接池最小大小。 |
| `memoranexus.db.pool.max` | Gauge | - | 连接池最大大小。 |

### 进程指标 {#process-metrics}

| 指标 | 类型 | 标签 | 说明 |
|------|------|------|------|
| `memoranexus.process.cpu.seconds` | Gauge | type | 进程累计 CPU 时间，单位秒。 |
| `memoranexus.process.memory.bytes` | Gauge | type | 进程所占系统 RAM，单位字节。 |
| `memoranexus.process.open_fds` | Gauge | - | 打开的文件描述符数；部分平台使用上限作为回退值。 |
| `memoranexus.process.threads` | Gauge | - | 活跃 Python 线程数。 |

**标签：**

- `type`（CPU）：`user` 或 `system`。
- `type`（进程内存）：`rss_max`，即驻留内存的历史峰值。

进程内存指操作系统 RAM，不是 AI 记忆库中的记忆。`rss_max` 是进程生命周期内的驻留内存**峰值**，不是当前 RSS。Windows 上如果 Python 的 `resource` 模块不可用，这些进程仪表不会输出。没有 `/proc/self/fd` 的系统上，文件描述符仪表退回到软限制值，不代表当前打开数量；线程仪表统计 Python 线程，不一定等同全部操作系统原生线程。

### 直方图分桶 {#histogram-buckets}

为提高百分位统计精度，系统配置了以下自定义桶边界。

**操作耗时桶（秒）：**

```
0.1, 0.25, 0.5, 0.75, 1.0, 2.0, 3.0, 5.0, 7.5, 10.0, 15.0, 20.0, 30.0, 60.0, 120.0
```

**LLM 耗时桶（秒）：**

```
0.1, 0.25, 0.5, 1.0, 2.0, 3.0, 5.0, 10.0, 15.0, 30.0, 60.0, 120.0
```

**HTTP 耗时桶（秒）：**

```
0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0, 30.0
```

## Prometheus 配置 {#prometheus-configuration}

下例中的 `localhost` 指运行 Prometheus 的主机或容器本身。若 API 位于其他位置，请改为 Prometheus 可达的地址；项目自带的 LGTM 栈使用 `host.docker.internal:8888`。

```yaml
scrape_configs:
  - job_name: 'memoranexus'
    static_configs:
      - targets: ['localhost:8888']
```

## 查询示例 {#example-queries}

以下查询使用当前 OpenTelemetry Prometheus 导出器产生的名称，与上面列出的 OpenTelemetry 原始指标名可能不同。它们尚未在此环境的 Prometheus 服务上实际执行；请用真实抓取样本验证，尤其是在更换导出器或版本后。

### 按操作类型统计平均耗时 {#average-operation-latency-by-type}

历史原文表达式（未验证是否适用于该历史版本）：`rate(memoranexus_operation_duration_sum[5m]) / rate(memoranexus_operation_duration_count[5m])`。下方为当前 exporter 的表达式，尚未在此环境的 Prometheus 中运行验证：

```promql
sum by (operation) (rate(memoranexus_operation_duration_seconds_sum[5m]))
  / sum by (operation) (rate(memoranexus_operation_duration_seconds_count[5m]))
```

### 按服务商统计每分钟 LLM 调用次数 {#llm-calls-per-minute-by-provider}

历史原文表达式（未验证是否适用于该历史版本）：`rate(memoranexus_llm_calls_total[1m]) * 60`。下方为当前 exporter 的表达式，尚未在此环境的 Prometheus 中运行验证：

```promql
sum by (provider) (rate(memoranexus_llm_calls_total[1m])) * 60
```

### LLM 耗时 P95 {#p95-llm-latency}

历史原文表达式（未验证是否适用于该历史版本）：`histogram_quantile(0.95, rate(memoranexus_llm_duration_bucket[5m]))`。下方为当前 exporter 的表达式，尚未在此环境的 Prometheus 中运行验证：

```promql
histogram_quantile(0.95, sum by (le) (rate(memoranexus_llm_duration_seconds_bucket[5m])))
```

### 按模型统计输入与输出 token 总数 {#total-tokens-consumed-by-model}

历史原文表达式（未验证是否适用于该历史版本）：`sum by (model) (memoranexus_llm_tokens_input_total + memoranexus_llm_tokens_output_total)`。下方为当前 exporter 的表达式，尚未在此环境的 Prometheus 中运行验证：

```promql
sum by (model) ({__name__=~"memoranexus_llm_tokens_(input|output)_tokens_total"})
```

这里相加的是服务商报告的输入与输出 token。缓存输入已经包含在输入中；单独报告的推理 token 不一定包含在输出中，所以该值未必等于服务商账单的完整计费总量。

### 区分内部和 API 发起的 Recall {#internal-vs-api-recall-operations}

历史原文表达式（未验证是否适用于该历史版本）：`sum by (source) (rate(memoranexus_operation_total{operation="recall"}[5m]))`。下方为当前 exporter 的表达式，尚未在此环境的 Prometheus 中运行验证：

```promql
sum by (source) (rate(memoranexus_operation_operations_total{operation="recall"}[5m]))
```

### 按端点统计每秒 HTTP 请求数 {#http-requests-per-second-by-endpoint}

```promql
sum by (endpoint) (rate(memoranexus_http_requests_total[1m]))
```

### HTTP 错误率（5xx） {#http-error-rate-5xx}

```promql
sum(rate(memoranexus_http_requests_total{status_class="5xx"}[5m])) / sum(rate(memoranexus_http_requests_total[5m]))
```

### HTTP 耗时 P95 {#p95-http-latency}

```promql
histogram_quantile(0.95, sum by (le) (rate(memoranexus_http_duration_seconds_bucket[5m])))
```

### 数据库连接池使用率 {#database-pool-utilization}

历史原文表达式（未验证是否适用于该历史版本）：`memoranexus_db_pool_size / memoranexus_db_pool_max`。下方为当前 exporter 的表达式，尚未在此环境的 Prometheus 中运行验证：

```promql
(memoranexus_db_pool_size - memoranexus_db_pool_idle) / memoranexus_db_pool_max
```

此处使用的是活动连接数占最大连接数的比例；空闲连接不计入分子。

### 活跃数据库连接数 {#active-database-connections}

```promql
memoranexus_db_pool_size - memoranexus_db_pool_idle
```

### CPU 使用速率 {#cpu-usage-rate}

```promql
rate(memoranexus_process_cpu_seconds{type="user"}[1m])
```

结果是每秒消耗的用户态 CPU 秒数，可理解为使用的 CPU 核心数；它不是百分比，也不包括系统态 CPU 时间。

---

## 分布式追踪 {#distributed-tracing}

MemoraNexus 为 AI 记忆操作和 LLM 调用提供 OpenTelemetry 分布式追踪，遵循 GenAI 语义约定 v1.37 及以上。

### 配置 {#configuration}

环境变量见[配置参考：OpenTelemetry 追踪](./configuration#opentelemetry-tracing)。

**快速开始：**

```bash
# Enable tracing
export MEMORANEXUS_API_OTEL_TRACES_ENABLED=true
export MEMORANEXUS_API_OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4318

# View traces with Grafana LGTM (local dev)
./scripts/dev/start-monitoring.sh
# Open http://localhost:3000 → Explore → Tempo
```

支持任何兼容 OTLP 的后端，例如 Grafana LGTM、Langfuse、OpenLIT、DataDog、New Relic、Honeycomb、[Pydantic Logfire](https://logfire.pydantic.dev)。

### Span 层级 {#span-hierarchy}

**父 Span（操作）：**

- `memoranexus.retain`：写入 AI 记忆。
- `memoranexus.recall`：召回 AI 记忆。
  - `memoranexus.recall_embedding`：查询向量化。
  - `memoranexus.recall_retrieval`：并行搜索，包括语义、BM25、图和时间检索。
  - `memoranexus.recall_fusion`：倒数排名融合。
  - `memoranexus.recall_rerank`：重排序。
- `memoranexus.reflect`：智能体推理。
  - `memoranexus.reflect_tool_call`：执行 Recall、lookup 等工具。
- `memoranexus.consolidation`：综合生成观察结果。
- `memoranexus.mental_model_refresh`：更新心智模型。

具体阶段是否出现取决于启用的检索分支和本次操作。

**子 Span（LLM 调用）：**

- 按用途命名，例如 `memoranexus.memory`、`memoranexus.reflect`。
- 将完整提示词和模型输出作为事件记录。
- 属性遵循 GenAI 语义约定。

由于追踪事件可能包含用户输入、记忆内容和模型输出，部署采集及查看权限时应按实际数据敏感度控制访问。

### Span 属性 {#span-attributes}

**操作 Span：**

- `memoranexus.operation`：操作类型。
- `memoranexus.bank_id`：记忆库 ID。
- `memoranexus.query`：查询文本，截断到 100 个字符。
- `memoranexus.fact_types`：Recall 使用的事实类型。
- `memoranexus.thinking_budget`：分配的预算。
- `memoranexus.max_tokens`：token 上限。

**LLM Span（GenAI 语义约定）：**

- `gen_ai.operation.name`：始终为 `"chat"`。
- `gen_ai.provider.name`：提供方，例如 `openai`、`anthropic`、`google`。
- `gen_ai.request.model`：模型名称。
- `gen_ai.usage.input_tokens`：输入 token，已包含缓存命中的部分。
- `gen_ai.usage.output_tokens`：输出 token。
- `gen_ai.usage.cache_read.input_tokens`：已缓存的输入 token，已包含在 `input_tokens` 中；只有服务商报告时才出现。
- `gen_ai.usage.reasoning_tokens`：推理 token；只有服务商报告时才出现。
- `memoranexus.scope`：LLM 调用目的，如 `memory`、`reflect`、`consolidation`。
- `memoranexus.bank_id`：记忆库 ID。库操作内部创建的 Span 会带上它，便于采集器按库路由追踪和 token 用量。

**事件：**

- `gen_ai.client.inference.operation.details`：完整提示词和模型输出。

### 追踪上下文传递 {#trace-context-propagation}

MemoraNexus 会参与已有 trace，而不是另外创建一条平行 trace。调用方发送 W3C trace context，即标准 `traceparent` 请求头时，MemoraNexus 延续该 trace：API 请求作为服务端 Span 出现在调用方之下，它触发的记忆操作和 LLM 调用继续嵌套其下。多数 OpenTelemetry HTTP 客户端埋点会自动添加该请求头。

未携带追踪上下文的请求仍会开始自己的 trace，因此未接入追踪的调用方无需改变。

健康检查与指标端点默认排除在追踪之外，避免探针流量淹没业务。可通过 `OTEL_PYTHON_FASTAPI_EXCLUDED_URLS` 设置逗号分隔的 URL 模式，覆盖默认值。

### Worker 进程 {#worker-processes}

独立 worker 与 API 使用相同的 `MEMORANEXUS_API_OTEL_*` 环境变量，并导出自己的 Span。独立 worker 部署中，整理、后台 Retain、心智模型刷新等耗时和 token 消耗较高的工作主要在这里发生，因此需要同时配置追踪。

可为 worker 设置独立的 `MEMORANEXUS_API_OTEL_SERVICE_NAME`，以便在追踪后端与 API 区分；未设置时 worker 默认使用 `memoranexus-worker`。

继承的历史原文将 worker Span 描述为独立 trace。当前源码中，请求入队的后台操作可以携带请求的追踪上下文；服务自身调度的工作（例如整理）会开始自己的 trace。请在实际部署版本和采集器中验证上下文传递。
