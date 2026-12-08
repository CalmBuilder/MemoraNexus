# 性能 {#performance}

> **历史版本提示：**本页保留历史文档结构，内容包含依据当前仓库的勘误；这些修订不能证明历史发行版具有相同行为。请核对实际部署版本的代码与配置。

本页介绍 MemoraNexus 的性能特点和调优思路。实际效果受数据量、硬件、模型、数据库和配置影响，应在自己的环境中测量。

> **测量范围：** 下文的时间和加速幅度来自历史示例，不是对当前 MemoraNexus 部署的实测结果或性能保证。模型质量、费用和吞吐量也需要分别验证。

## 概览 {#overview}

- **Retain（写入）**：支持批量处理和异步操作。
- **Recall（召回）**：根据搜索预算查找相关记忆。
- **Reflect（认知反思）**：结合记忆和模型生成回答。

## 设计思路：为读取做准备 {#design-philosophy-optimized-for-fast-reads}

记忆通常写入一次、读取多次，因此系统会在写入阶段做一部分准备工作，例如生成向量、提取事实，以及建立关系和时间信息。PostgreSQL 的向量索引可以帮助近似检索。

这样 Recall 可以复用已处理的信息，但不能保证每次查询都在固定时间内完成；数据规模、重排器和机器负载都会影响耗时。

### 性能示例 {#performance-comparison}

以下数字仅保留原文中的历史示例，不能代表当前项目的实际性能：

| 操作 | 历史示例耗时 | 可能的主要耗时 | 可以评估的方向 |
|---|---|---|---|
| Recall | 100–600 毫秒 | CPU 上的重排 | 调整重排设备或预算 |
| Reflect | 800–3000 毫秒 | 大模型生成 | 比较模型和输出长度 |
| Retain | 每批 500–2000 毫秒 | 大模型事实提取 | 比较模型和并发能力 |

当写入可在后台处理、而用户需要频繁查询时，这种读写取舍可能有帮助；读写比例和延迟目标应由实际业务决定。

---

## Retain 性能 {#retain-performance}

启用大模型提取时，写入可能包含事实提取、实体识别、时间与关系处理以及向量生成，模型调用可能占用较多时间。仅保存文本分块的配置有不同的处理路径。

### 如何选择提取模型 {#memoranexus-doesnt-need-a-smart-model}

较小的模型可能适合结构化提取，但不应只比较速度。请使用自己的样本测试准确率、支持的功能、延迟和价格。

提高吞吐时可以依次检查：

1. 服务提供方的并发、速率限制和延迟。例如 [Groq](https://groq.com) 提供 `gpt-oss-20b` 等模型，也可以评估自建模型；选择前应核对费用与质量。
2. 是否可以把相关内容分批提交，同时遵守服务端及提供方的请求和条目限制。
3. 大批任务是否适合使用异步模式，并跟踪操作状态。
4. 是否需要并发处理不同 `document_id`；并发量应结合模型和数据库容量调整。

### 异步批次处理 {#automatic-batch-optimization}

异步写入会按配置对较大的内容拆分处理；默认批次阈值为 10,000 token。提交后应通过返回的操作 ID 检查任务结果。批次阈值、请求限制和实际资源占用仍需要根据部署调整。

### 影响吞吐的因素 {#throughput}

内容的大小和复杂度、模型服务限流、数据库写入能力以及 CPU／内存资源都会影响吞吐量。

---

## 本地和小型环境调优 {#tuning-for-local--small-environments}

本机或共享模型服务的并发能力可能远低于云端服务。并发设置过高会造成排队、超时，或者占满其他应用需要的资源。

### 大模型并发 {#llm-concurrency}

全局 `MEMORANEXUS_API_LLM_MAX_CONCURRENT` 默认值为 `32`。本地模型槽位较少时，可以先从较低值测试：

```bash
export MEMORANEXUS_API_LLM_MAX_CONCURRENT=2
```

如果模型服务同时供其他应用使用，要为它们留出容量。也可以在全局上限内，为写入和整理设置各自的并发上限：

```bash
# global=4; lower retain/consolidation caps may leave capacity for reflect
export MEMORANEXUS_API_LLM_MAX_CONCURRENT=4
export MEMORANEXUS_API_RETAIN_LLM_MAX_CONCURRENT=1
export MEMORANEXUS_API_CONSOLIDATION_LLM_MAX_CONCURRENT=1
```

这些设置限制并发，并不保证某个操作一定有空闲资源；需要结合实际负载验证。

### 超时和重试 {#timeouts-and-retries}

在 CPU 上加载或运行本地模型可能较慢。默认 `MEMORANEXUS_API_LLM_TIMEOUT` 为 120 秒；可根据实际生成时间调整超时和重试次数：

当两个超时变量都未显式设置时，Reflect 有独立的 30 秒默认值。`MEMORANEXUS_API_REFLECT_LLM_TIMEOUT` 优先；如果没有设置它，才使用显式配置的全局超时。

```bash
export MEMORANEXUS_API_LLM_TIMEOUT=300        # allow slow local generation
export MEMORANEXUS_API_LLM_MAX_RETRIES=2      # fail faster locally — retries rarely help a slow box
```

过多重试可能延长失败时间，也可能产生额外调用。请结合服务限流规则和费用检查设置。

### 较小模型和推理强度 {#smaller-faster-models--and-reasoning-effort}

可以为不同操作选择模型；先确认模型支持所需接口和输出格式，并测试效果：

```bash
# Reflect on a small/fast model; retain on a slightly stronger structured-output model
export MEMORANEXUS_API_REFLECT_LLM_MODEL="your-small-fast-model"
export MEMORANEXUS_API_RETAIN_LLM_MODEL="your-structured-output-model"
```

如果提供方支持推理强度，可以按需要设置；具体效果取决于模型和服务：

```bash
export MEMORANEXUS_API_LLM_REASONING_EFFORT=low
```

整理任务默认每次向模型发送 8 条事实。上下文有限时，可以降低单次批量，但这也可能增加调用次数：

```bash
export MEMORANEXUS_API_CONSOLIDATION_LLM_BATCH_SIZE=2   # default 8; lower = smaller prompts, more calls
```

### 内置 llama.cpp {#built-in-llamacpp-tuning}

`llamacpp` 提供方可以管理本地 llama.cpp 子进程。下面是可供测试的配置示例，GPU 层数和上下文大小需要与你的设备匹配：

```bash
export MEMORANEXUS_API_LLM_PROVIDER=llamacpp
export MEMORANEXUS_API_LLM_MAX_CONCURRENT=2        # retain + consolidation without blocking
export MEMORANEXUS_API_LLAMACPP_GPU_LAYERS=-1      # -1 = offload all layers to GPU; 0 = CPU only
export MEMORANEXUS_API_LLAMACPP_CONTEXT_SIZE=8192  # lower to save RAM/VRAM; raise for big batches
export MEMORANEXUS_API_LLAMACPP_EXTRA_ARGS="--n_threads 8"  # match physical cores on CPU-only boxes
# export MEMORANEXUS_API_LLAMACPP_NO_GRAMMAR=true  # faster, but less reliable JSON output
```

完整选项见 [llama.cpp 配置](./configuration#built-in-llamacpp)。关闭语法约束可能影响输出可靠性。

### CPU 上的重排 {#reranker-on-cpu}

没有 GPU 时，交叉编码器重排可能成为瓶颈。下面的选项适用于不同设备；注释中的加速数字是历史示例，不保证当前部署获得相同速度或质量：

```bash
# Apple Silicon (MPS): test half precision with your workload
export MEMORANEXUS_API_RERANKER_LOCAL_FP16=true

# Sort pairs by length before batching; measure speed and quality
export MEMORANEXUS_API_RERANKER_LOCAL_BUCKET_BATCHING=true

# Cap reranker parallelism so it doesn't thrash a small CPU under load (default 4)
export MEMORANEXUS_API_RERANKER_LOCAL_MAX_CONCURRENT=2

# On macOS, force CPU if MPS/XPC causes instability
# export MEMORANEXUS_API_RERANKER_LOCAL_FORCE_CPU=true
```

也可以减少进入重排的候选数。默认上限为 300，降低该值可能减少耗时，但也可能影响结果质量：

```bash
export MEMORANEXUS_API_RERANKER_MAX_CANDIDATES=100   # default 300; RRF pre-filters the rest
```

`flashrank` 是可供评估的另一种重排器：

```bash
export MEMORANEXUS_API_RERANKER_PROVIDER=flashrank
```

也可对简单查询使用较低的 `budget`，将较高预算留给需要更多上下文的任务。应同时比较结果质量，详见 [Recall 性能](#recall-performance)。

---

## Recall 性能 {#recall-performance}

### 预算 {#budget}

`budget` 控制搜索使用的预算。下表是选择方向，不是质量或延迟保证：

| 预算 | 适用思路 |
|---|---|
| `low` | 简单查找或实时对话 |
| `mid` | 常规查询，平衡资源和覆盖范围 |
| `high` | 需要更充分搜索的复杂问题 |

### 优化方法 {#optimization}

1. 按问题复杂度选择预算。
2. 使用 `max_tokens` 控制返回内容大小；默认值为 4096。
3. 需要查看记忆来源的原文时，使用 `include_chunks`。

### 数据库性能 {#database-performance}

PostgreSQL 部署可使用 pgvector 和 HNSW 索引进行近似向量搜索。实际查询时间取决于数据规模、索引、数据库配置及负载；历史文章中的示例耗时和规模不能直接作为当前部署的承诺。

## Reflect 性能 {#reflect-performance}

### 组成 {#performance-characteristics}

Reflect 通常包括记忆检索和大模型生成。历史文章给出的检索约 100–600 毫秒、生成约 500–2000 毫秒，仅用于说明两部分开销，并非当前部署实测。

### 优化方法 {#optimization-strategies}

1. 上下文足够时选择较低预算，并检查回答质量。
2. 通过 `context` 提供相关背景，帮助模型更有针对性地回答。

## 实践建议 {#best-practices}

### 操作 {#operations}

- 根据问题复杂度选择预算，不要默认给所有请求最高预算。
- 将相关写入合理分批，并遵守服务限制。
- 对适合缓存的重复查询，在应用侧设计缓存和失效策略。
- 使用 `trace` 查看各阶段耗时和结果。

### 扩展 {#scaling}

- 可以评估多个 API 实例配合共享 PostgreSQL 和负载均衡的部署方式。
- 使用自己的工作负载测量支持的并发量，并检查数据库连接池和 CPU。
- 模型调用受提供方配额和计费影响，应按实际服务配置。

### 成本 {#cost-optimization}

- 使用自己的样本比较模型准确率、延迟和价格。
- 提供方支持时，可评估异步写入的 `MEMORANEXUS_API_RETAIN_BATCH_ENABLED=true`；实际价格和完成时间以服务提供方为准。
- 合理设置 `max_tokens`、搜索预算和文本分块大小，并同时验证质量。

### 监控 {#monitoring}

启用监控后，可从 `/metrics` 查看部署实际暴露的操作、模型和 HTTP 指标，关注延迟分位数、吞吐量和错误率。具体指标名称与标签以当前配置和实际输出为准。
