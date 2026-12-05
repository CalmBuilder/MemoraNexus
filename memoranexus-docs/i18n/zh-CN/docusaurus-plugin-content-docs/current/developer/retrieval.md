---
sidebar_position: 3
---

import Figure from '@site/src/components/Figure';
import tempr from '@site/figures/tempr.json';

# 召回：MemoraNexus 如何检索记忆 {#recall-how-memoranexus-retrieves-memories}

调用 `recall()` 时，MemoraNexus 并行使用多种检索策略，尽可能根据问题含义找出相关记忆。

<Figure doc={tempr} />

## 记忆召回的挑战 {#the-challenge-of-memory-recall}

不同问题需要不同的检索方法：

- “Alice 在 Google 工作”需要匹配准确名称。
- “Alice 在哪里工作？”需要理解语义。
- “Alice 去年春天做了什么？”需要判断时间。
- “Alice 为什么离开？”需要追踪因果关系。

一种方法很难同时处理这些问题。因此，系统并行运行四种互补策略，再融合结果。

## 四种检索策略 {#four-search-strategies}

### 语义检索 {#semantic-search}

语义检索比较文本含义，而不只匹配字面词语。它适合查找概念、改写或近义表达，例如用“Alice 的工作”找到“Alice 是软件工程师”。

### 关键词检索 {#keyword-search}

关键词检索适合专有名词、技术术语、网址和产品名称等需要精确匹配的内容。例如，即便查询与文档的语义距离较大，名称仍可作为有效线索。

可以通过 `MEMORANEXUS_API_TEXT_SEARCH_EXTENSION` 选择后端：

| 后端 | 实现 | 兼容 Citus |
| --- | --- | --- |
| `native` | PostgreSQL `tsvector` 和 `ts_rank_cd`；使用 TF-IDF，而非真正的 BM25 | 是 |
| `vchord` | `vchord_bm25` 扩展 | 否 |
| `pg_textsearch` | Timescale `pg_textsearch` 扩展 | 否 |
| `pgroonga` | PGroonga 全文扩展和多语言 `TokenBigram` 分词器 | 否 |
| `pg_search` | ParadeDB `pg_search` 扩展；通过 `MEMORANEXUS_API_TEXT_SEARCH_EXTENSION_PG_SEARCH_TOKENIZER` 选择 `jieba`、`chinese_compatible` 或 `ngram` 等分词器 | 是 |

如果需要在横向扩展的 Citus PostgreSQL 集群上使用真正的 BM25 排序，上述列表中可选的是 `pg_search`。仓库提供 [pg_search Compose 示例](https://github.com/CalmBuilder/MemoraNexus/tree/main/docker/docker-compose/pg_search)。

### 图遍历 {#graph-traversal}

图遍历沿实体之间的关联寻找间接信息，适合查询同事、共同项目和多跳关系。即使两个事实的文字或语义并不相似，它们也可能通过知识图谱中的实体相连。

例如，Alice 与其经理没有在同一句话里出现，系统仍可能通过团队或共同项目发现两者的关系。具体结果取决于已建立的事实和关联。

### 时间检索 {#temporal-search}

时间检索理解“去年春天”“2023 年”或“加入某公司之前”等表达，找到事件时间与查询窗口重叠的记忆。

窗口内首先按语义相关性选择候选，而不是只取最近记录。系统还将时间窗口划分为若干区间，优先从有结果的区间中选择最相关的记录，减少结果集中在某一段时间的情况。靠近窗口中心的记忆可获得轻微加权，见[时间接近度信号](#temporal-proximity-signal)。

这种方式也适合大量记忆使用相近时间戳的场景：即使时间窗口覆盖多数记录，系统仍优先挑选与问题相关的内容。

## 结果融合 {#result-fusion}

四种策略完成后，系统融合它们的候选结果：

- 多种策略都找到的记忆通常会排名更高。
- 融合主要依据**排名位置**，避免不同检索器的原始分值无法比较。
- 随后可使用重排序模型同时评估问题与记忆内容。

例如，一条记忆既与问题语义相近，又包含正确的实体，通常比只满足其中一项的记忆更有优势。

## 为什么使用多种策略？ {#why-multiple-strategies}

对于“去年春天 Alice 对 Python 说过什么？”：

- 语义检索寻找 Alice 对编程的观点。
- 关键词检索关注 `Python`。
- 图遍历扩展 Alice、编程语言和相关实体的关系。
- 时间检索限定“去年春天”。

融合多路结果有助于弥补单一检索方法的不足，但不能保证每次查询一定找到完整答案。

## Token 预算 {#token-budget-management}

智能体的上下文窗口按 token 计算。召回通常先考虑排名较高的记忆，再按输出预算选择能够放入的结果。

主要参数包括：

- `max_tokens`：返回记忆文本的 token 上限，默认值为 4096。
- `budget`：搜索深度，支持 `low`、`mid`、`high`。
- `types`：筛选世界事实、经历事实、观察结果或全部类型。
- `tags` 和 `tags_match`：按标签筛选；详细匹配选项见 [Recall API](./api/recall)。

### 扩展上下文：原文分块 {#expanding-context-chunks}

记忆通常是提炼后的事实，可能不包含原文的全部细节。需要引用或更多上下文时，可以请求生成该记忆的原始文本分块。例如：

```text
记忆：Alice 更喜欢 Python。
原文：Alice 说自己主要因为数据科学生态而偏好 Python，
     但她也认为 JavaScript 更适合前端工作。
```

使用 `include_chunks=True` 启用相关内容，并使用 `max_chunk_tokens` 控制分块的 token 预算。

## 调节召回：质量与延迟 {#tuning-recall-quality-vs-latency}

不同场景对搜索深度和响应速度的要求不同。`budget` 与 `max_tokens` 是两个相互独立的维度。

### Budget：搜索深度 {#budget-search-depth}

该参数影响图遍历深度、候选池大小和重排序工作量：

| Budget | 适用情况 | 取舍 |
| --- | --- | --- |
| `low` | 快速查找、简单问题 | 速度较快，可能遗漏间接关系 |
| `mid` | 大多数问题 | 覆盖率与速度较均衡 |
| `high` | 需要多跳探索的复杂问题 | 搜索更充分，耗时更长 |

例如，查询“Alice 的经理所在团队做了什么”时，较高预算可用于探索 Alice、经理、团队和项目之间的多跳关系。

### Max Tokens：上下文大小 {#max-tokens-context-window-size}

| `max_tokens` | 大致文本量 | 适用情况 | 取舍 |
| --- | --- | --- | --- |
| 2048 | 约 2 页 | 聚焦回答 | 返回内容较少、处理较快 |
| 4096（默认） | 约 4 页 | 均衡上下文 | 覆盖率与处理量均衡 |
| 8192 | 约 8 页 | 需要更多上下文 | 返回更多内容，也会增加后续模型处理量 |

页数只是粗略估计，实际长度取决于语言和内容。

### 两个独立维度 {#two-independent-dimensions}

`budget` 影响探索范围和检索时间；`max_tokens` 影响返回的上下文数量和后续模型处理量。高 `budget`、低 `max_tokens` 可深入搜索后只返回少量结果；低 `budget`、高 `max_tokens` 则快速搜索并允许返回更多已找到的内容。

### 配置建议 {#recommended-configurations}

| 场景 | Budget | Max Tokens | 原因 |
| --- | --- | --- | --- |
| 聊天回复 | low | 2048 | 响应快，上下文聚焦 |
| 文档问答 | mid | 4096 | 平衡覆盖率与速度 |
| 研究查询 | high | 8192 | 适合较复杂的多跳查询 |
| 实时搜索 | low | 2048 | 尽量降低延迟 |

这些只是起点，应结合实际召回质量、延迟和费用调整。

## 评分与排序详解 {#scoring--ranking-deep-dive}

主要流程包括 RRF 融合、重排序、结合额外信号评分，最后按 token 预算截取。

### 阶段一：倒数排名融合（RRF） {#stage-1-reciprocal-rank-fusion-rrf}

并行检索完成后，系统使用[倒数排名融合](https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf)合并排名。RRF 奖励在多路结果中排名靠前的候选，而不直接比较不同策略的原始分数：

```text
score(d) = Σ 1 / (k + rank_i(d))
           i
```

其中 `k = 60` 为平滑常量，`rank_i(d)` 是候选 `d` 在第 `i` 路中的名次，从 1 开始；求和只包括出现该候选的策略。

RRF 内部四路策略权重相同。可通过 `MEMORANEXUS_API_RECALL_STRATEGY_BOOSTS` 在其他阶段有意提升某一路：该调整发生在重排序候选截断前，并在交叉编码器重排后再次应用，而非改变上面的 RRF 融合公式。截断前的步骤仅在候选数超过上限时运行，不重写 RRF 分数。如果实际使用透传 RRF 重排序，则不执行重排后的调整：未达到上限时该设置不改变结果，超过上限时仅影响哪些候选被保留。

不同检索器的分值量纲不同：例如 BM25 的 12.5 与余弦相似度的 0.85 不能直接比较。RRF 只使用名次，避免先校准不同分值：

```text
语义第 1 名、关键词第 5 名：1/(60+1) + 1/(60+5) = 0.0318
仅在语义中排第 1 名：      1/(60+1)              = 0.0164
```

第一条记忆得到多路支持，因此融合分数更高。

### 阶段二：交叉编码器重排序 {#stage-2-cross-encoder-reranking}

交叉编码器将问题与每条候选记忆配对，输出相关性分数。与只看名次的 RRF 相比，它能识别关键词虽然匹配、实际含义却不相关的情况。

**预筛选：**默认先按 RRF 结果保留前 300 个候选，可通过 `MEMORANEXUS_API_RERANKER_MAX_CANDIDATES` 调整。配置检索策略加权时，加权发生在截断之前：它通过调整该策略的排名位置，让该路更深处的候选有机会保留，同时不直接按倍数缩放原始分值。请求 `trace: true` 时，`rerank_prefilter` 会报告上限、保留和丢弃数量、启用的加权以及各策略的候选构成。

**分值归一化：**外部重排服务已经返回 `[0, 1]` 时保持原值；超出该范围的原始 logit 使用 sigmoid 转换：

```text
CE_normalized = 1 / (1 + e^(-raw_logit))
```

本地重排序默认每批处理 32 对问题和候选，TEI 默认每批处理 128 对。

:::tip 没有交叉编码器时
没有可用交叉编码器时，系统可使用 RRF 排名生成分布在 `[0.1, 1.0]` 的合成分数，使后续加权仍可工作。此路径不会执行检索策略加权的重排后调整：候选未超过上限时不改变结果；超过时只改变保留对象，之后仍按 RRF 派生分数及其他加权排序。
:::

### 阶段二：使用决策模型 {#decision-model-ranking}

如果为召回配置了[决策模型](./decision-models)，它会代替交叉编码器，逐条判断候选是否有助于回答问题，并参考问题日期（未指定时为当天）排序。

该排序为最终顺序：系统跳过阶段三的新近程度、时间接近度和证据数量加权；`scores.reranker` 为 `null`，`min_scores.reranker` 会返回 HTTP 400，应使用 `min_scores.final`。决策模型重试后仍失败或拒绝时，召回会失败。

设置 `MEMORANEXUS_API_RECALL_DECISION_MODEL_FALLBACK=true` 后，可回退到通过 `MEMORANEXUS_API_RERANKER_*` 配置的交叉编码器及其故障切换链；此时会应用阶段三加权并返回重排分数，但由于事先不能确定使用哪一种排序，`min_scores.reranker` 仍不可用。设置 `MEMORANEXUS_API_RECALL_DECISION_MODEL_PRUNE=true` 可丢弃被判断为无帮助的候选，排名最好的候选始终保留。若其他操作使用决策模型，而召回仍使用交叉编码器，可将 `MEMORANEXUS_API_RECALL_DECISION_MODEL_PROVIDER` 设置为 `none`。

### 阶段三：综合评分与加权 {#stage-3-combined-scoring-boosts}

归一化后的交叉编码器分数，可结合三个额外信号进行**乘法加权**：

```text
final_score = CE_normalized × recency_boost × temporal_boost × proof_count_boost
boost = 1 + α × (signal - 0.5)
```

乘法调整与基础相关性成比例，避免低相关记录仅因较新而获得过大的固定加分。每项加权以 1.0 为中性值，`α` 控制幅度：

| 加权 | α | 默认最大调整 | 作用 |
| --- | --- | --- | --- |
| 新近程度 | 0.2，可用 `MEMORANEXUS_API_RECENCY_ALPHA` 调整 | ±10% | 偏重新近发生的记忆 |
| 时间接近度 | 0.2 | ±10% | 偏重接近查询时间窗口中心的记忆 |
| 证据数量 | 0.1 | ±5% | 偏重有更多证据的观察结果 |

#### 新近程度信号 {#recency-signal}

相对记忆发生日期，在 365 天范围内线性衰减：

```text
recency = clamp(1.0 - days_ago / 365, 0.1, 1.0)
```

默认 `α=0.2` 时，查询时刻发生的记忆为 1.0（+10%）；约半年前为 0.5（中性）；一年以上为 0.1（−8%）。未传 `query_timestamp` 时使用服务器当前时间；没有日期的记忆为 0.5。

#### 时间接近度信号 {#temporal-proximity-signal}

仅在问题包含时间表达时启用，衡量记忆日期与时间窗口中心的距离：

```text
temporal_proximity = 1.0 - min(days_from_center / (window_days / 2), 1.0)
```

窗口中心为 1.0（默认 +10%），边缘为 0.0（默认 −10%）；非时间查询统一使用 0.5。

#### 证据数量信号 {#proof-count-signal}

对于观察结果，证据越多，加权通常越高；增长采用对数曲线：

```text
proof_norm = clamp(0.5 + ln(proof_count) / 10, 0.0, 1.0)
```

| 证据数量 | `proof_norm` | 加权 |
| --- | --- | --- |
| 1 | 0.5 | 中性 |
| 3 | 0.61 | +1.1% |
| 10 | 0.73 | +2.3% |
| 150 或更多 | 1.0 | +5%（最大） |

#### 综合调整范围 {#maximum-combined-range}

三个加权均达到极值时，最大约为 `1.10 × 1.10 × 1.05 ≈ +27%`，最小约为 `0.90 × 0.90 × 0.95 ≈ −23%`。这些信号用于微调排序，而不是取代基础相关性判断。

### 阶段四：按 Token 截取 {#stage-4-token-truncation}

结果按 `final_score` 排序，从前往后装入 `max_tokens` 预算。只计算记忆文本，不计算元数据；如果某条太长而放不下，系统会跳过它并继续尝试后面的较短记录。如果没有任何记录能放入，仍会完整返回排名第一的结果。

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
| BM25 检索 | SQL 使用 `LIMIT recall_budget` |
| 图遍历 | 最多探索 `recall_budget` 个节点 |
| 时间扩散 | 通过链接激活最多 `recall_budget` 个节点 |
| 结果筛选 | 考虑前 `recall_budget × 2` 个结果进入 token 筛选 |

重排序预筛选上限与 `budget` 独立，默认 300，可通过 `MEMORANEXUS_API_RERANKER_MAX_CANDIDATES` 调整。

:::info 自适应预算
也可根据 `max_tokens` 计算召回预算：

```text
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
| 语义链接 | 预计算的 kNN 链接权重 | `[0.7, 1.0]` |
| 因果链接 | 因果链接权重 | `[0, 1.0]` |

```text
graph_score = entity_score + semantic_score + causal_score   ∈ [0, 3]
```

多种信号共同支持的候选可获得更高分数。实体数量不设上限时，像“用户”这样的高连接度实体可能淹没其他信号；`tanh` 使其逐渐饱和：共享 1、2、3 个实体的分数约为 0.46、0.76、0.91，后续增益逐渐减小。

这里采用加法，是因为这些信号是独立证据，而不是对同一基础分数的调整。如果只存在因果链接、没有共有实体或语义链接，乘法会将结果压为零。外层 RRF 再处理不同检索策略之间的排序。

## 后续阅读 {#next-steps}

- [记忆写入](./retain)：保存带上下文的记忆。
- [认知反思](./reflect)：了解配置如何影响回答。
- [召回 API](./api/recall)：查看代码示例、参数和标签筛选。
