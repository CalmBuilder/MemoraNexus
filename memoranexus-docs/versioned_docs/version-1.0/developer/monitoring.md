# Monitoring

:::note Historical versions
This inherited 1.0/1.1 page is a historical reference; neither release has been tested here. The operating and safety clarifications below describe the current source and cannot establish historical behavior. Metric names, labels, tracing and Compose exposure may differ by deployed version and configuration. Verify them before acting.
:::

MemoraNexus provides comprehensive observability through Prometheus metrics, OpenTelemetry distributed tracing, and pre-built Grafana dashboards.

## Local Development

Before starting anything, inspect the script and Compose configuration, verify the existing Docker network and free host ports, and confirm that the selected environment is safe to expose. Current Compose publishes ports to all host interfaces and grants anonymous Grafana users Admin access. Restrict access or use an isolated trusted development host. It may conflict with existing services; Compose uses the mutable `grafana/otel-lgtm:latest` image and may download it. If the API or worker uses another host or port, update the Prometheus targets too.

For local observability, the current repository provides a Grafana LGTM (Loki, Grafana, Tempo, Mimir) all-in-one stack:

```bash
./scripts/dev/start-monitoring.sh
```

This starts a single Docker container providing:
- **Grafana UI**: http://localhost:3000 (anonymous admin access)
- **Traces (Tempo)**: OTLP endpoint at http://localhost:4318 (HTTP) and http://localhost:4317 (gRPC)
- **Metrics (Prometheus/Mimir)**: The bundled configuration targets `host.docker.internal:8888` for the API and `host.docker.internal:8889` for a separate worker; verify reachability and successful scrapes.
- **Logs (Loki)**: Available for log aggregation
- **Pre-built Dashboards**: MemoraNexus Operations, LLM Metrics, API Service

The bundled Compose file publishes these ports on all host interfaces and grants
anonymous Grafana users the Admin role. Use it only in a trusted development
environment, or restrict access before starting it. The external Docker network
`memoranexus-network` must already exist. Ensure host ports 3000, 4317, and 4318
are available before starting; if you change the published ports, update the
Grafana and OTLP addresses used by clients accordingly.

**Enable tracing in your API:**
```bash
export MEMORANEXUS_API_OTEL_TRACES_ENABLED=true
export MEMORANEXUS_API_OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4318
```

:::note Production Deployment
The local monitoring stack is for development only. In production, deploy Grafana LGTM separately or use commercial platforms (Grafana Cloud, DataDog, New Relic, etc.).
:::

## Grafana Dashboards

Pre-built dashboards are available in the local repository directory `monitoring/grafana/dashboards/`. Import these JSON files into your Grafana instance:

| Dashboard | Description |
|-----------|-------------|
| **MemoraNexus Operations** | Operation rates, latency percentiles, per-bank metrics |
| **MemoraNexus LLM Metrics** | LLM calls, token usage, latency by scope/provider |
| **MemoraNexus API Service** | HTTP requests, error rates, DB pool, process metrics |

The dashboards are automatically provisioned when using the monitoring stack script.

## Metrics Endpoint

The current API exposes Prometheus metrics at `/metrics` when the exporter initializes successfully. Some metrics appear only after relevant operations; a rate needs multiple scrapes. A failed exporter can leave metrics unavailable:

```bash
curl http://localhost:8888/metrics
```

## Health Endpoints

The API server (port 8888) and every worker (port 8889) expose the same three
endpoints. They answer two different questions, and pointing a probe at the wrong
one is the difference between riding out a database blip and turning it into an
outage:

| Endpoint | Checks the database? | Use for |
|----------|----------------------|---------|
| `/health/live` | No | Liveness probes |
| `/health/ready` | Yes | Readiness probes |
| `/health` | Yes | Readiness — alias of `/health/ready`, kept for compatibility |

**`/health/live`** returns 200 whenever the process can serve a request, and does
no I/O to get there:

```json
{ "status": "alive", "version": "0.4.0", "uptime_seconds": 812.4 }
```

Answering at all is the check. MemoraNexus runs request handlers and task work on a
single event loop, so a loop wedged by a blocking call cannot respond inside the
probe timeout — which is exactly the failure a restart fixes. The worker's payload
adds `worker_id`, `is_shutdown`, and `seconds_since_last_poll` (the age of its last
completed claim cycle, `null` before the first one). That last field is there to
alert on: it never changes the status code, because a poller stalled behind a
saturated database is the case where restarting makes things worse.

**`/health` and `/health/ready`** acquire a pooled connection and run `SELECT 1`,
returning 200 when the database is reachable and 503 when it is not. The payload
separates the two ways that can go wrong — `db_acquire_ms` and `db_pool_waiting`
point at pool exhaustion, a slow query at the database itself:

```json
{ "status": "healthy", "database": "connected", "db_acquire_ms": 0.4, "db_pool_waiting": 0 }
```

:::warning Never point a liveness probe at a dependency check
A liveness failure means "restart this process." If your liveness probe checks the
database, then a slow database restarts every pod at once: in-flight requests are
dropped, claimed async operations start over on another pod (and a pod killed
before it hands them back charges each one a retry toward the permanent-failure
cliff), and each restarted pod reconnects to re-warm
its pool against a database that is already struggling. Readiness failing is the
correct response — it takes the pod out of the Service and puts it back when the
database recovers.

The bundled Helm chart is wired this way already (`livenessProbe` → `/health/live`,
`readinessProbe` → `/health`). If you wrote your own manifests against an older
version, move the liveness path over.
:::

## Available Metrics

:::note High-cardinality labels are opt-in
`bank_id` and `tenant` (the tenant schema) are left off every metric by default, because each
one adds a series set per bank or tenant. Turn them on with
`MEMORANEXUS_API_METRICS_INCLUDE_BANK_ID=true` / `MEMORANEXUS_API_METRICS_INCLUDE_TENANT=true`
only on deployments with few banks or tenants. The backlog gauges always carry `tenant`.
:::

### Operation Metrics

| Metric | Type | Labels | Description |
|--------|------|--------|-------------|
| `memoranexus.operation.duration` | Histogram | operation, bank_id, source, budget, max_tokens, success, memories_backend | Duration of operations in seconds |
| `memoranexus.operation.total` | Counter | operation, bank_id, source, budget, max_tokens, success, memories_backend | Total number of operations executed |

**Labels:**
- `operation`: Operation type (`retain`, `recall`, `reflect`, plus async worker task types such as `consolidation`)
- `bank_id`: Memory bank identifier
- `source`: Where the operation was triggered from (`api`, `reflect`, `internal`, `worker`)
- `budget`: Budget level if specified (`low`, `mid`, `high`)
- `max_tokens`: Max tokens if specified
- `success`: How the operation ended: `true`, `false`, `cancelled` when the client disconnected
  before a recall or reflect finished, or `rejected` when it was refused before it ran (an
  [operation validator](./extensions#operationvalidatorextension) rejected it, or the caller's tag
  scope does not allow it). Neither a cancellation nor a rejection is a failure, so
  `success="false"` stays a server-side signal; the `cancelled` duration shows how long clients
  waited before giving up.
- `memories_backend`: The store serving the bank, when the memories extension names one
  (`MemoriesExtension.backend_name_for`). Absent by default, so existing series are unchanged; a
  deployment whose banks live in different stores uses it to compare their latency without
  turning on `tenant`. Recall phase metrics recorded inside the operation carry it too.

The `source` label allows distinguishing between:
- `api`: Direct API calls from clients
- `reflect`: Internal recall calls made during reflect operations
- `internal`: Other internal operations
- `worker`: Async worker completions recorded when a claimed task reaches a terminal outcome

For `source="worker"`, the `success` label is a completion-throughput signal:
`false` means the task raised out to the poller after retries were exhausted or
an unexpected error occurred. Failures handled inside the executor and returned
normally still record `success="true"` here; use
`memoranexus_async_operations{status="failed"}` for the async operation failure
count. This optional backlog gauge requires `MEMORANEXUS_API_METRICS_BACKLOG_ENABLED=true`
and an initialized database pool; its background cache refreshes every 30 seconds.

### Retain Metrics

| Metric | Type | Labels | Description |
|--------|------|--------|-------------|
| `memoranexus.retain.documents.total` | Counter | outcome, bank_id | Retained documents, classified by whether memory units exist after processing; units can be chunks |

**Labels:**
- `outcome`: `facts` when the document has memory units after the retain, `no_facts` when it has none
- `bank_id`: Memory bank identifier

`outcome="no_facts"` records a retain outcome whose document had zero memory units at the check. Metric recording is best effort and data can change afterward. With no units, Recall and Reflect cannot retrieve that document through those units. Within your authorized scope, check the document API’s `memory_unit_count` and operation status; the ratio is a signal, not a complete inventory. A rising share can have several causes, including a restrictive [retain mission](./retain#steering-extraction-with-a-mission). [Reprocessing](./retain#when-a-mission-excludes-everything-in-a-document) may replace existing memory units and incur model costs, and does not guarantee facts will be produced. Before reprocessing, confirm authorization and the exact bank and document IDs, back up data and test in isolation:

```promql
sum(rate(memoranexus_retain_documents_total{outcome="no_facts"}[15m]))
  / sum(rate(memoranexus_retain_documents_total[15m]))
```

### LLM Metrics

| Metric | Type | Labels | Description |
|--------|------|--------|-------------|
| `memoranexus.llm.duration` | Histogram | provider, model, scope, success | Duration of LLM API calls in seconds |
| `memoranexus.llm.calls.total` | Counter | provider, model, scope, success | Total number of LLM API calls |
| `memoranexus.llm.tokens.input` | Counter | provider, model, scope, success, token_bucket | Input tokens for LLM calls |
| `memoranexus.llm.tokens.output` | Counter | provider, model, scope, success, token_bucket | Output tokens from LLM calls |

**Labels:**
- `provider`: LLM provider (`openai`, `anthropic`, `gemini`, `groq`, `ollama`, `lmstudio`, `bedrock`, `litellm`)
- `model`: Model name (e.g., `gpt-4`, `claude-3-sonnet`)
- `scope`: What the LLM call is for (`memory`, `reflect`, `consolidation`, `answer`)
- `success`: Whether the call succeeded (`true`, `false`)
- `token_bucket`: Token count bucket for cardinality control (`0-100`, `100-500`, `500-1k`, `1k-5k`, `5k-10k`, `10k-50k`, `50k+`)

### Consolidation Metrics

| Metric | Type | Labels | Description |
|--------|------|--------|-------------|
| `memoranexus.consolidation.batch_failures` | Counter | failure_class, error_type | Consolidation LLM batch calls that failed, including those whose facts were later recovered |

**Labels:**
- `failure_class`: How the call was treated (`fail_fast` — the model returned something the response schema rejects, so a re-send of the same payload cannot help; `retry` — transport-shaped, an unchanged re-send may succeed; `propagate` — not a batch failure, re-raised to the task handler)
- `error_type`: Exception class name (e.g. `ValidationError`, `JSONDecodeError`)

This is not the same signal as the `failed_consolidation` field in bank stats. That
field counts *facts* still waiting to be consolidated after a failure; when a batch
call fails, consolidation halves the batch and retries, so a call that failed at
batch size 8 and succeeded at size 1 leaves `failed_consolidation` at 0. Everything
the failed response asked for is dropped, though — including any observations it
wanted to delete — so a bank can look completely healthy while its
supersession cleanup does nothing.

Alert on the schema-rejection rate, which no other metric exposes:

Historical expression (not verified for this release): `sum(rate(memoranexus_consolidation_batch_failures_total{failure_class="fail_fast"}[15m]))`. The following expression describes the current exporter and has not been evaluated against a Prometheus server here:

```promql
sum(rate(memoranexus_consolidation_batch_failures_calls_total{failure_class="fail_fast"}[15m]))
```

A sustained non-zero rate usually means the consolidation model does not reliably
emit valid JSON for the response schema. Switching to a model with stronger
structured output, or enabling `MEMORANEXUS_API_LLM_STRICT_SCHEMA_CONSOLIDATION` if
the provider supports grammar-enforced schemas, is the usual fix.

The same count is reported per run as `llm_batch_failures` in the consolidation
operation's result, and the consolidation log summary prints a warning line
whenever it is non-zero. Both count *attempts* — one batch call retried three times
contributes three — so they are not bounded by the number of batches in the run.

### HTTP Request Metrics

| Metric | Type | Labels | Description |
|--------|------|--------|-------------|
| `memoranexus.http.duration` | Histogram | method, endpoint, status_code, status_class | Duration of HTTP requests in seconds |
| `memoranexus.http.requests.total` | Counter | method, endpoint, status_code, status_class | Total number of HTTP requests |
| `memoranexus.http.requests.in_progress` | UpDownCounter | method, endpoint | Number of HTTP requests currently being processed |

**Labels:**
- `method`: HTTP method (`GET`, `POST`, `PUT`, `DELETE`)
- `endpoint`: Template of the route the request matched, with path parameters named rather than filled in (e.g. `/v1/default/banks/{bank_id}/documents/{document_id}`, `/v1/default/banks/{bank_id}/operations/{operation_id}`), so the label has one value per route however many banks, documents or ids are requested. The template does not include a `base_path` / root-path prefix. Requests that match no route (404s) are labelled `unmatched`; a request matched by a route that has no path template is labelled `unknown_route`.
- `status_code`: HTTP status code (`200`, `400`, `500`, etc.)
- `status_class`: Status code class (`2xx`, `4xx`, `5xx`)

### Database Pool Metrics

| Metric | Type | Labels | Description |
|--------|------|--------|-------------|
| `memoranexus.db.pool.size` | Gauge | - | Current number of connections in the pool |
| `memoranexus.db.pool.idle` | Gauge | - | Number of idle connections in the pool |
| `memoranexus.db.pool.min` | Gauge | - | Minimum pool size |
| `memoranexus.db.pool.max` | Gauge | - | Maximum pool size |

### Process Metrics

| Metric | Type | Labels | Description |
|--------|------|--------|-------------|
| `memoranexus.process.cpu.seconds` | Gauge | type | Process CPU time in seconds |
| `memoranexus.process.memory.bytes` | Gauge | type | Process memory usage in bytes |
| `memoranexus.process.open_fds` | Gauge | - | Number of open file descriptors |
| `memoranexus.process.threads` | Gauge | - | Number of active threads |

**Labels:**
- `type` (CPU): `user` or `system`
- `type` (Memory): `rss_max` (maximum resident set size)

Process memory is operating-system RAM, not AI memories. `rss_max` is the process's
lifetime peak resident set size, not its current RSS. These process gauges are
skipped on Windows when Python's `resource` module is unavailable. On systems
without `/proc/self/fd`, the file-descriptor gauge falls back to the soft descriptor
limit rather than the current open count; the thread gauge counts Python threads.

### Histogram Buckets

Custom bucket boundaries are configured for better percentile accuracy:

**Operation Duration Buckets (seconds):**
```
0.1, 0.25, 0.5, 0.75, 1.0, 2.0, 3.0, 5.0, 7.5, 10.0, 15.0, 20.0, 30.0, 60.0, 120.0
```

**LLM Duration Buckets (seconds):**
```
0.1, 0.25, 0.5, 1.0, 2.0, 3.0, 5.0, 10.0, 15.0, 30.0, 60.0, 120.0
```

**HTTP Duration Buckets (seconds):**
```
0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0, 30.0
```

## Prometheus Configuration

In this example `localhost` is the host or container running Prometheus. If the
API runs elsewhere, use an address Prometheus can reach; the bundled LGTM stack
uses `host.docker.internal:8888`.

```yaml
scrape_configs:
  - job_name: 'memoranexus'
    static_configs:
      - targets: ['localhost:8888']
```

## Example Queries

These examples use the names emitted by the current OpenTelemetry Prometheus
exporter. They have not been evaluated against a Prometheus server in this
environment; validate them with actual scraped samples, especially after changing
the exporter or its version.

### Average operation latency by type
Historical expression (not verified for this release): `rate(memoranexus_operation_duration_sum[5m]) / rate(memoranexus_operation_duration_count[5m])`. The following expression describes the current exporter and has not been evaluated against a Prometheus server here:

```promql
sum by (operation) (rate(memoranexus_operation_duration_seconds_sum[5m]))
  / sum by (operation) (rate(memoranexus_operation_duration_seconds_count[5m]))
```

### LLM calls per minute by provider
Historical expression (not verified for this release): `rate(memoranexus_llm_calls_total[1m]) * 60`. The following expression describes the current exporter and has not been evaluated against a Prometheus server here:

```promql
sum by (provider) (rate(memoranexus_llm_calls_total[1m])) * 60
```

### P95 LLM latency
Historical expression (not verified for this release): `histogram_quantile(0.95, rate(memoranexus_llm_duration_bucket[5m]))`. The following expression describes the current exporter and has not been evaluated against a Prometheus server here:

```promql
histogram_quantile(0.95, sum by (le) (rate(memoranexus_llm_duration_seconds_bucket[5m])))
```

### Total tokens consumed by model
Historical expression (not verified for this release): `sum by (model) (memoranexus_llm_tokens_input_total + memoranexus_llm_tokens_output_total)`. The following expression describes the current exporter and has not been evaluated against a Prometheus server here:

```promql
sum by (model) ({__name__=~"memoranexus_llm_tokens_(input|output)_tokens_total"})
```

This is the sum of reported input and output tokens. Cached input is already
included in input; separately reported reasoning tokens may not be included in
output, so this is not necessarily the provider's complete billing total.

### Internal vs API recall operations
Historical expression (not verified for this release): `sum by (source) (rate(memoranexus_operation_total{operation="recall"}[5m]))`. The following expression describes the current exporter and has not been evaluated against a Prometheus server here:

```promql
sum by (source) (rate(memoranexus_operation_operations_total{operation="recall"}[5m]))
```

### HTTP requests per second by endpoint
```promql
sum by (endpoint) (rate(memoranexus_http_requests_total[1m]))
```

### HTTP error rate (5xx)
```promql
sum(rate(memoranexus_http_requests_total{status_class="5xx"}[5m])) / sum(rate(memoranexus_http_requests_total[5m]))
```

### P95 HTTP latency
```promql
histogram_quantile(0.95, sum by (le) (rate(memoranexus_http_duration_seconds_bucket[5m])))
```

### Database pool utilization
Historical expression (not verified for this release): `memoranexus_db_pool_size / memoranexus_db_pool_max`. The following expression describes the current exporter and has not been evaluated against a Prometheus server here:

```promql
(memoranexus_db_pool_size - memoranexus_db_pool_idle) / memoranexus_db_pool_max
```

### Active database connections
```promql
memoranexus_db_pool_size - memoranexus_db_pool_idle
```

### CPU usage rate
```promql
rate(memoranexus_process_cpu_seconds{type="user"}[1m])
```

The result is user-mode CPU seconds per second (cores), not a percentage, and
does not include system-mode CPU time.

---

## Distributed Tracing

MemoraNexus supports OpenTelemetry distributed tracing for memory operations and LLM calls, following GenAI semantic conventions v1.37+.

### Configuration

See [Configuration - OpenTelemetry Tracing](./configuration#opentelemetry-tracing) for environment variables.

**Quick Start:**
```bash
# Enable tracing
export MEMORANEXUS_API_OTEL_TRACES_ENABLED=true
export MEMORANEXUS_API_OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4318

# View traces with Grafana LGTM (local dev)
./scripts/dev/start-monitoring.sh
# Open http://localhost:3000 → Explore → Tempo
```

Supports any OTLP-compatible backend (Grafana LGTM, Langfuse, OpenLIT, DataDog, New Relic, Honeycomb, [Pydantic Logfire](https://logfire.pydantic.dev), etc.).

### Span Hierarchy

**Parent Spans (Operations):**
- `memoranexus.retain` - Memory ingestion
- `memoranexus.recall` - Memory retrieval
  - `memoranexus.recall_embedding` - Query embedding
  - `memoranexus.recall_retrieval` - Parallel search (semantic, BM25, graph, temporal)
  - `memoranexus.recall_fusion` - Reciprocal Rank Fusion
  - `memoranexus.recall_rerank` - Cross-encoder reranking
- `memoranexus.reflect` - Agentic reasoning
  - `memoranexus.reflect_tool_call` - Tool execution (recall, lookup, etc.)
- `memoranexus.consolidation` - Observation synthesis
- `memoranexus.mental_model_refresh` - Mental model updates

Trace events can include prompts, memory data and model outputs; restrict collection and viewer access according to data sensitivity.

**Child Spans (LLM Calls):**
- Named by scope (e.g., `memoranexus.memory`, `memoranexus.reflect`)
- Contain full prompts/completions as events
- Follow GenAI semantic conventions for attributes

### Span Attributes

**Operation Spans:**
- `memoranexus.operation` - Operation type
- `memoranexus.bank_id` - Memory bank ID
- `memoranexus.query` - Query text (truncated to 100 chars)
- `memoranexus.fact_types` - Fact types for recall
- `memoranexus.thinking_budget` - Budget allocation
- `memoranexus.max_tokens` - Token limit

**LLM Spans (GenAI Semantic Conventions):**
- `gen_ai.operation.name` - Always `"chat"`
- `gen_ai.provider.name` - Provider (`openai`, `anthropic`, `google`, etc.)
- `gen_ai.request.model` - Model name
- `gen_ai.usage.input_tokens` - Input tokens, cached ones included
- `gen_ai.usage.output_tokens` - Output tokens
- `gen_ai.usage.cache_read.input_tokens` - Cached input tokens, already counted in `input_tokens` (only when the provider reports them)
- `gen_ai.usage.reasoning_tokens` - Reasoning tokens (only when the provider reports them)
- `memoranexus.scope` - LLM call purpose (`memory`, `reflect`, `consolidation`, etc.)
- `memoranexus.bank_id` - Memory bank ID. Every span started inside a bank operation carries it, so a collector can route spans, and their token usage, per bank

**Events:**
- `gen_ai.client.inference.operation.details` - Full prompts and completions

### Trace Context Propagation

MemoraNexus participates in your existing traces rather than starting parallel ones. When a caller sends W3C trace context (the standard `traceparent` header, which most OpenTelemetry HTTP client instrumentations add automatically), MemoraNexus continues that trace: the API request appears as a server span under the caller, and every memory operation and LLM call it triggers nests beneath it.

Requests that arrive without trace context still start their own trace, so nothing changes for un-instrumented callers.

Health and metrics endpoints are excluded from tracing so probe traffic doesn't drown out real work. Set `OTEL_PYTHON_FASTAPI_EXCLUDED_URLS` to a comma-separated list of URL patterns to override this.

### Worker Processes

Standalone worker processes honour the same `MEMORANEXUS_API_OTEL_*` variables as the API and export their own spans. This matters for deployments that run dedicated workers, since consolidation, background retain and mental model refresh — most of the long-running work and token spend — happen there.

Give the worker its own `MEMORANEXUS_API_OTEL_SERVICE_NAME` to separate it from the API in your tracing backend. When left unset, workers report themselves as `memoranexus-worker`.

The inherited historical text described worker spans as separate traces. In current source, a request-queued operation can carry that request's trace context; server-scheduled work such as consolidation starts its own trace. Verify propagation in the deployed version and collector.
