---
sidebar_position: 3
---

import Figure from '@site/src/components/Figure';
import tempr from '@site/figures/tempr-zh-CN.json';

# 召回：MemoraNexus 如何检索记忆 {#recall-how-memoranexus-retrieves-memories}

:::note 历史版本说明
本页保留历史文档内容，并根据当前源码修正容易误解的说明；这不代表历史发行版的行为已得到验证。实际结果取决于部署版本和配置。
:::

调用 `recall()` 时，MemoraNexus 可以结合多种策略查找相关记忆；实际分路取决于配置、查询和存储实现，不能保证找到所需结果。

<Figure doc={tempr} />

## 记忆召回的挑战 {#the-challenge-of-memory-recall}

不同问题需要不同的检索方法：

- “Alice 在 Google 工作”需要匹配准确名称。
- “Alice 在哪里工作？”需要理解语义。
- “Alice 上一个春天做了什么？”需要判断时间。
- “Alice 为什么离开？”需要追踪因果关系。

一种方法很难同时处理这些问题。根据配置和存储实现，系统可以结合语义、关键词、图关系和时间候选结果。

## 四种检索策略 {#four-search-strategies}

### 语义检索 {#semantic-search}

语义检索比较文本含义，而不只匹配字面词语。它适合查找概念、改写或近义表达，例如用“Alice 的工作”找到“Alice 是软件工程师”。

### 关键词检索 {#keyword-search}

关键词检索适合专有名词、技术术语、网址和产品名称等需要精确匹配的内容。例如，即便查询与文档的语义距离较大，名称仍可作为有效线索。

可以通过 `MEMORANEXUS_API_TEXT_SEARCH_EXTENSION` 选择后端：

| 后端 | 实现 | 兼容 Citus |
| --- | --- | --- |
| `native` | PostgreSQL `tsvector` 和 `ts_rank_cd` 全文相关性排序，不是 BM25 | 是 |
| `vchord` | `vchord_bm25` 扩展 | 否 |
| `pg_textsearch` | Timescale `pg_textsearch` 扩展 | 否 |
| `pgroonga` | PGroonga 全文扩展和多语言 `TokenBigram` 分词器 | 否 |
| `pg_search` | ParadeDB `pg_search` 扩展；通过 `MEMORANEXUS_API_TEXT_SEARCH_EXTENSION_PG_SEARCH_TOKENIZER` 选择 `jieba`、`chinese_compatible` 或 `ngram(2,3)` 等分词器 | 是 |

表中列出 PostgreSQL 后端；扩展是否可用、是否兼容 Citus，需针对实际数据库和版本验证。仓库提供 [pg_search Compose 示例](https://github.com/CalmBuilder/MemoraNexus/tree/main/docker/docker-compose/pg_search)。

### 图遍历 {#graph-traversal}

图遍历沿实体之间的关联寻找间接信息，适合查询同事、共同项目和多跳关系。即使两个事实的文字或语义并不相似，它们也可能通过知识图谱中的实体相连。

例如，Alice 与其经理没有在同一句话里出现，系统仍可能通过团队或共同项目发现两者的关系。具体结果取决于已建立的事实和关联。

### 时间检索 {#temporal-search}

启用时间检索后，系统可以解析“上一个春天”“2023 年”等表达，也可以接收调用者传入的 `temporal_window`，为时间分路选择窗口内的起始候选。

时间分路在窗口内按语义相关性选择起始候选，也可能分时间段挑选，以减少结果只集中在一个时段。PostgreSQL 实现还可能沿时间或因果关系扩展到窗口之外的邻居。`query_timestamp` 是解析相对时间和计算新近程度的参考时间。靠近窗口中心的候选可获得加权，见[时间接近度信号](#temporal-proximity-signal)。

**时间窗口不是对最终结果的全局过滤。**时间分路扩展出的邻居，以及语义、关键词和图分路，都可能包含窗口之外的记忆。关闭时间检索或没有可用窗口时，时间分路不会执行。重要日期应回到来源核验。

## 结果融合 {#result-fusion}

启用的策略返回候选后，系统可以融合结果；具体排序取决于配置：

- 多种策略都找到的记忆通常会排名更高。
- 融合主要依据**排名位置**，避免不同检索器的原始分值无法比较。
- 若启用交叉编码器，可把问题与记忆配对后再排序；也可能使用 RRF 透传或决策模型等其他路径。

例如，一条记忆既与问题语义相近，又包含正确的实体，通常比只满足其中一项的记忆更有优势。

## 为什么使用多种策略？ {#why-multiple-strategies}

对于“上一个春天 Alice 对 Python 说过什么？”：

- 语义检索寻找 Alice 对编程的观点。
- 关键词检索关注 `Python`。
- 图遍历扩展 Alice、编程语言和相关实体的关系。
- 时间检索从“上一个春天”窗口中选择起始候选；沿关系扩展的邻居和其他分路仍可能返回窗口外的记忆。

融合多路结果有助于弥补单一检索方法的不足，但不能保证每次查询一定找到完整答案。

## Token 预算 {#token-budget-management}

智能体的上下文窗口按 token 计算。召回通常先考虑排名较高的记忆，再按输出预算选择能够放入的结果。

主要参数包括：

- `max_tokens`：记忆文本的目标预算，默认值为 4096；它不是整个响应大小的硬上限。
- `budget`：搜索深度，支持 `low`、`mid`、`high`。
- `types`：筛选世界事实、经历事实、观察结果或全部类型。
- `tags` 和 `tags_match`：按标签筛选。当 `tags` 非空时，`any`、`all` 可能包含无标签记忆，`any_strict`、`all_strict` 会排除无标签记忆；空标签一般不筛选，`exact` 例外。标签不是认证或授权，权限应由服务端保证。详情见 [Recall API](./api/recall)。

### 扩展上下文：原文分块 {#expanding-context-chunks}

记忆通常是提炼后的事实，可能不包含原文的全部细节。需要引用或更多上下文时，可以请求生成该记忆的原始文本分块。例如：

```
Memory: "Alice prefers Python over JavaScript"
Chunk:  "Alice mentioned she prefers Python over JavaScript, mainly because
         of its data science ecosystem, though she admits JS is better for
         frontend work and she's been learning TypeScript lately."
```

在 Python SDK 中可用 `include_chunks=True` 和 `max_chunk_tokens` 请求可用的来源分块；HTTP 请求使用 `include: {"chunks": {"max_tokens": ...}}`。分块预算与记忆文本预算分别计算，具体内容取决于来源是否可用。

## 调节召回：质量与延迟 {#tuning-recall-quality-vs-latency}

不同场景对搜索深度和响应速度的要求不同。固定预算模式下，`budget` 和 `max_tokens` 分别控制搜索深度与返回文本；自适应模式下，`max_tokens` 也会影响计算出的候选预算。

### Budget：搜索深度 {#budget-search-depth}

该参数影响候选搜索规模；实际效果取决于存储、启用的分路和排序方式，预算增加不保证找到特定关系：

| Budget | 适用情况 | 取舍 |
| --- | --- | --- |
| `low` | 快速查找、简单问题 | 速度较快，可能遗漏间接关系 |
| `mid` | 大多数问题 | 覆盖率与速度较均衡 |
| `high` | 需要多跳探索的复杂问题 | 搜索更充分，耗时更长 |

例如，查询“Alice 的经理所在团队做了什么”时，较高预算可能探索更多候选，但不保证找到某条关系链。

### Max Tokens：上下文大小 {#max-tokens-context-window-size}

| `max_tokens` | 大致文本量 | 适用情况 | 取舍 |
| --- | --- | --- | --- |
| 2048 | 约 2 页 | 聚焦回答 | 返回内容较少、处理较快 |
| 4096（默认） | 约 4 页 | 均衡上下文 | 覆盖率与处理量均衡 |
| 8192 | 约 8 页 | 需要更多上下文 | 返回更多内容，也会增加后续模型处理量 |

页数只是粗略估计，实际长度取决于语言和内容。

### 两个独立维度 {#two-independent-dimensions}

`budget` 影响探索范围和检索时间；`max_tokens` 影响返回的上下文数量和后续模型处理量。自适应预算模式还会按 `max_tokens` 计算候选预算。高 `budget`、低 `max_tokens` 可深入搜索后只返回少量结果；低 `budget`、高 `max_tokens` 则快速搜索并允许返回更多已找到的内容。

### 配置建议 {#recommended-configurations}

| 场景 | Budget | Max Tokens | 原因 |
| --- | --- | --- | --- |
| 聊天回复 | low | 2048 | 响应快，上下文聚焦 |
| 文档问答 | mid | 4096 | 平衡覆盖率与速度 |
| 研究查询 | high | 8192 | 适合较复杂的多跳查询 |
| 实时搜索 | low | 2048 | 尽量降低延迟 |

这些只是起点，应结合实际召回质量、延迟和费用调整。

## 评分与排序详解 {#scoring--ranking-deep-dive}

根据配置，排序流程可以使用 RRF 融合、交叉编码器重排序和额外信号加权；部分路径会跳过或替换某些步骤，之后再按 token 预算选择结果。

### 阶段一：倒数排名融合（RRF） {#stage-1-reciprocal-rank-fusion-rrf}

采用 RRF 时，系统使用[倒数排名融合](https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf)合并排名。RRF 奖励在多路结果中排名靠前的候选，而不直接比较不同策略的原始分数：

```
score(d) = Σ  1 / (k + rank_i(d))
           i
```

其中 `k = 60` 为平滑常量，`rank_i(d)` 是候选 `d` 在第 `i` 路中的名次，从 1 开始；求和只包括出现该候选的策略。

基础 RRF 对已启用的分路使用相同权重。可通过 [`MEMORANEXUS_API_RECALL_STRATEGY_BOOSTS`](./configuration) 在其他阶段有意提升某一路：该调整发生在重排序候选截断前，并在交叉编码器重排后再次应用，而非改变上面的 RRF 融合公式。截断前的步骤仅在候选数超过上限时运行，不重写 RRF 分数。如果实际使用透传 RRF 重排序，则不执行重排后的调整：未达到上限时该设置不改变结果，超过上限时仅影响哪些候选被保留。

不同检索器的分值量纲不同：例如关键词检索分数 12.5 与余弦相似度的 0.85 不能直接比较。RRF 只使用名次，避免先校准不同分值：

```
RRF score = 1/(60+1) + 1/(60+5) = 0.0164 + 0.0154 = 0.0318
```

仅在语义检索中排名第一的对照：

```
RRF score = 1/(60+1) = 0.0164
```

第一条记忆得到多路支持，因此融合分数更高。

### 阶段二：交叉编码器重排序 {#stage-2-cross-encoder-reranking}

交叉编码器将问题与每条候选记忆配对，输出相关性分数。与只看名次的 RRF 相比，它能识别关键词虽然匹配、实际含义却不相关的情况。

**预筛选：**默认候选上限为 300，可用 `MEMORANEXUS_API_RERANKER_MAX_CANDIDATES` 调整；当前源码也支持 `_LOW`、`_MID`、`_HIGH` 非零覆盖值。合并候选超出上限时，配置的 [`MEMORANEXUS_API_RECALL_STRATEGY_BOOSTS`](./configuration) 可以减轻部分排序偏置，但融合和截断仍可能淘汰其他分路的候选。请求 `trace: true` 且发生截断时，`rerank_prefilter` 会报告详情。

**分值归一化：**外部重排服务已经返回 `[0, 1]` 时保持原值；超出该范围的原始 logit 使用 sigmoid 转换：

```
CE_normalized = 1 / (1 + e^(-raw_logit))
```

本地重排序默认每批处理 32 对问题和候选，TEI 默认每批处理 128 对。

:::tip 没有交叉编码器时
显式配置 RRF 透传，或配置的故障切换链实际由 RRF 提供结果时，系统可以根据 RRF 排名生成合成分数。仅仅因为交叉编码器不存在或失败，并不能保证自动回退成功；这取决于故障切换配置。透传路径不执行重排后的策略加权；候选超出上限时，加权仍可能影响保留哪些候选。
:::

### 阶段二：使用决策模型 {#decision-model-ranking}

如果为召回配置了[决策模型](./decision-models)，它会代替交叉编码器，逐条判断候选是否有助于回答问题，并参考问题日期（未指定时为当天）排序。

该排序为最终顺序：系统跳过阶段三的新近程度、时间接近度和证据数量加权；`scores.reranker` 为 `null`，[`min_scores.reranker`](./api/recall#min_scores) 会返回 HTTP 400，应使用 `min_scores.final`。决策模型重试后仍失败或拒绝时，除非配置的回退路径成功，否则召回会失败。

设置 [`MEMORANEXUS_API_RECALL_DECISION_MODEL_FALLBACK=true`](./configuration) 后，可回退到通过 `MEMORANEXUS_API_RERANKER_*` 配置的重排序提供方及其故障切换链；此时会应用阶段三加权；只有实际提供相关性分数的服务会返回 `scores.reranker`，RRF 或按排名打分的回退会返回 `null`，但由于事先不能确定使用哪一种排序，`min_scores.reranker` 仍不可用。设置 [`MEMORANEXUS_API_RECALL_DECISION_MODEL_PRUNE=true`](./configuration) 可丢弃被判断为无帮助的候选，裁剪阶段会保留排名最好的候选，但后续分数过滤或 token 预算仍可能产生空结果。若其他操作使用决策模型，而召回仍使用交叉编码器，可将 `MEMORANEXUS_API_RECALL_DECISION_MODEL_PROVIDER` 设置为 `none`。

### 阶段三：综合评分与加权 {#stage-3-combined-scoring-boosts}

归一化后的交叉编码器分数，可结合三个额外信号进行**乘法加权**：

```
final_score = CE_normalized × recency_boost × temporal_boost × proof_count_boost
```

```
boost = 1 + α × (signal - 0.5)
```

乘法调整与基础相关性成比例，避免低相关记录仅因较新而获得过大的固定加分。每项加权以 1.0 为中性值，`α` 控制幅度：

| 加权 | α | 默认最大调整 | 作用 |
| --- | --- | --- | --- |
| 新近程度 | 0.2，可用 [`MEMORANEXUS_API_RECENCY_ALPHA`](./configuration#retrieval) 调整 | ±10% | 偏重新近发生的记忆 |
| 时间接近度 | 0.2 | ±10% | 偏重接近查询时间窗口中心的记忆 |
| 证据数量 | 0.1 | ±5% | 偏重有更多证据的观察结果 |

#### 新近程度信号 {#recency-signal}

当前默认的线性模式中，基本新近度信号按 365 天衰减；衰减函数、时间窗口和加权系数可以配置：

```
recency = clamp(1.0 - days_ago / 365, 0.1, 1.0)
```

默认 `α=0.2` 时，查询时刻发生的记忆为 1.0（+10%）；约半年前为 0.5（中性）；一年以上为 0.1（−8%）。未传 `query_timestamp` 时使用服务器当前时间；没有日期的记忆为 0.5。对只有月份或年份等粗略时间的记忆，当前源码从时间段结束处计算，并将新近度信号限制在中性值以内。

#### 时间接近度信号 {#temporal-proximity-signal}

存在时间窗口时，可以衡量候选记忆日期与窗口中心的距离；窗口既可以由问题中的时间表达解析，也可以通过 `temporal_window` 显式指定：

```
temporal_proximity = 1.0 - min(days_from_center / (window_days / 2), 1.0)
```

窗口中心为 1.0（默认 +10%），边缘为 0.0（默认 −10%）；没有时间接近度信号的候选使用 0.5（中性）。

#### 证据数量信号 {#proof-count-signal}

对于观察结果，证据越多，加权通常越高；增长采用对数曲线：

```
proof_norm = clamp(0.5 + ln(proof_count) / 10, 0.0, 1.0)
```

| 证据数量 | `proof_norm` | 加权 |
| --- | --- | --- |
| 1 | 0.5 | 中性 |
| 3 | 0.61 | +1.1% |
| 10 | 0.73 | +2.3% |
| 150 或更多 | 1.0 | +5%（最大） |

#### 综合调整范围 {#maximum-combined-range}

三个加权均达到极值时，最大约为 `1.10 × 1.10 × 1.05 ≈ +27%`，最小约为 `0.90 × 0.90 × 0.95 ≈ −23%`。这只是默认系数下的计算范围；配置和排序模式不同会改变结果。即使幅度较小，也可能改变分数接近的候选顺序。

### 阶段四：按 Token 截取 {#stage-4-token-truncation}

在普通组合评分路径中，系统按顺序将符合条件的记忆文本装入 `max_tokens` 预算；放不下的候选会跳过，再尝试后续内容。正预算且所有符合条件的候选都放不下时，可能完整返回首条并超出预算；`max_tokens <= 0` 时不返回事实。权限、过滤和无候选等情况仍可能导致空结果；分块等附加内容有独立限制。

### Budget 如何映射到流水线 {#how-budget-maps-to-pipeline-parameters}

固定预算模式将搜索深度映射为候选数量：

| Budget | 固定召回预算 | 环境变量 |
| --- | --- | --- |
| low | 100 | `MEMORANEXUS_API_RECALL_BUDGET_FIXED_LOW` |
| mid | 300（默认） | `MEMORANEXUS_API_RECALL_BUDGET_FIXED_MID` |
| high | 1000 | `MEMORANEXUS_API_RECALL_BUDGET_FIXED_HIGH` |

| 阶段 | 使用方式 |
| --- | --- |
| 语义检索 | SQL 使用 `LIMIT recall_budget`；pgvector 的 `hnsw.ef_search` 随候选规模调整，最高 1000 |
| 关键词检索 | SQL 使用 `LIMIT recall_budget` |
| 图遍历 | 限制返回的图候选数量；实体扩展另有限制 |
| 时间检索 | 启用时从窗口内选种子；沿关系扩展的邻居可能在窗口外 |
| 结果筛选 | 考虑前 `recall_budget × 2` 个结果进入 token 筛选 |

重排序预筛选默认上限为 300，可通过 `MEMORANEXUS_API_RERANKER_MAX_CANDIDATES` 调整；当前源码也支持按预算级别覆盖。自适应模式中，`max_tokens` 还会影响召回预算。

:::info 自适应预算
也可根据 `max_tokens` 计算召回预算：

```
recall_budget = clamp(max_tokens × ratio, min, max)
```

| Budget | 比例 | 环境变量 |
| --- | --- | --- |
| low | `max_tokens` 的 2.5% | `MEMORANEXUS_API_RECALL_BUDGET_ADAPTIVE_LOW` |
| mid | `max_tokens` 的 7.5% | `MEMORANEXUS_API_RECALL_BUDGET_ADAPTIVE_MID` |
| high | `max_tokens` 的 25% | `MEMORANEXUS_API_RECALL_BUDGET_ADAPTIVE_HIGH` |

默认下限为 20（`MEMORANEXUS_API_RECALL_BUDGET_MIN`），上限为 2000（`MEMORANEXUS_API_RECALL_BUDGET_MAX`）。设置 `MEMORANEXUS_API_RECALL_BUDGET_FUNCTION=adaptive` 启用。
:::

### 图评分细节 {#graph-scoring-detail}

图遍历对每个候选将三种独立信号相加：

| 信号 | 公式或来源 | 范围 |
| --- | --- | --- |
| 共有实体 | `tanh(shared_entity_count × 0.5)` | `[0, ~1.0]` |
| 语义链接 | 预计算的 kNN 链接权重 | 构建阈值默认 0.7，可配置 |
| 因果链接 | 因果链接权重 | `[0, 1.0]` |

```
graph_score = entity_score + semantic_score + causal_score   ∈ [0, 3]
```

多种信号共同支持的候选可获得更高分数。实体数量不设上限时，像“用户”这样的高连接度实体可能淹没其他信号；`tanh` 使其逐渐饱和：共享 1、2、3 个实体的分数约为 0.46、0.76、0.91，后续增益逐渐减小。

这里采用加法，是因为这些信号是独立证据，而不是对同一基础分数的调整。如果只存在因果链接、没有共有实体或语义链接，乘法会将结果压为零。外层 RRF 再处理不同检索策略之间的排序。

## 后续阅读 {#next-steps}

- [记忆写入](./retain)：保存带上下文的记忆。
- [认知反思](./reflect)：了解配置如何影响回答。
- [召回 API](./api/recall)：查看代码示例、参数和标签筛选。
