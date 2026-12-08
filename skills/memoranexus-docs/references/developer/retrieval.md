---
sidebar_position: 3
---


# Recall: How MemoraNexus Retrieves Memories

When you call `recall()`, MemoraNexus can combine several strategies to look for relevant memories. Active strategies depend on the query, deployment and store; results are not guaranteed.

**Figure: Multi-Strategy Retrieval (TEMPR).** An animated diagram on the docs site; its narration, step by step:

- **recall()**
  1. recall() gets a query. Nothing is decided yet about which kind of search fits it best, so every arm that applies runs.
  2. In this example, enabled paths search meaning, words, entities and a time window. Linked temporal neighbors may be outside the window.
  3. Here, each active path supplies candidates; the mark illustrates how many example paths found each memory.
  4. RRF can combine lists using ranks instead of directly comparing the paths’ raw scores.
  5. In this example, candidates pass a configurable cap and a cross-encoder scores query-memory pairs. Other ranking modes may skip this step.
  6. In the applicable path, recency, time and evidence can adjust the score. Other modes may skip these boosts.
  7. Memory text is packed to a target budget. If the budget is positive and none fits, one oversized candidate can be returned.
  8. The caller can inspect the returned memory list; an empty result is possible.

---

## The Challenge of Memory Recall

Different queries need different search approaches:

- **"Alice works at Google"** → needs exact name matching
- **"Where does Alice work?"** → needs semantic understanding
- **"What did Alice do last spring?"** → needs temporal reasoning
- **"Why did Alice leave?"** → needs causal relationship tracing

No single search method handles all these well. Depending on configuration and storage, Recall can combine semantic, keyword, graph and temporal candidate sources.

---

## Four Search Strategies

### Semantic Search

**What it does:** Understands the *meaning* behind words, not just the words themselves.

**Best for:**
- Conceptual matches: "Alice's job" → "Alice works as a software engineer"
- Paraphrasing: "Bob's expertise" → "Bob specializes in machine learning"
- Synonyms: "meeting" matches "conference", "discussion", "gathering"

**Why it matters:** You can ask questions naturally without matching exact keywords.

---

### Keyword Search

**What it does:** Finds exact terms and names, even when they're spelled uniquely.

**Best for:**
- Proper nouns: "Google", "Alice Chen", "MIT"
- Technical terms: "PostgreSQL", "HNSW", "TensorFlow"
- Unique identifiers: URLs, product names, specific phrases

**Why it matters:** Names and terms can provide useful signals even when semantic similarity is weak. Matching depends on the backend and tokenizer; it does not guarantee a result.

**Backends:** The current source provides five pluggable PostgreSQL text-search backends, selected via
`MEMORANEXUS_API_TEXT_SEARCH_EXTENSION`:

| Backend | What it uses | Citus-compatible? |
|---|---|---|
| `native` | PostgreSQL `tsvector` + `ts_rank_cd` full-text relevance ranking (not BM25) | Yes |
| `vchord` | `vchord_bm25` extension | No |
| `pg_textsearch` | Timescale `pg_textsearch` extension | No |
| `pgroonga` | PGroonga (Groonga) full-text extension, `TokenBigram` polyglot tokenizer | No |
| `pg_search` | ParadeDB `pg_search` extension, configurable tokenizer (e.g. `jieba`, `chinese_compatible`, `ngram(2,3)`) via `MEMORANEXUS_API_TEXT_SEARCH_EXTENSION_PG_SEARCH_TOKENIZER` | Yes |

The table lists documented PostgreSQL backend choices. Citus compatibility and extension availability must be checked for the deployed database and version. See the [`pg_search` docker-compose example](https://github.com/CalmBuilder/MemoraNexus/tree/main/docker/docker-compose/pg_search).

---

### Graph Traversal

**What it does:** Follows connections between entities to find indirectly related information.

**Best for:**
- Indirect relationships: "What does Alice do?" → Alice → Google → Google's products
- Entity exploration: "Bob's colleagues" → Bob → co-workers → shared projects
- Multi-hop reasoning: "Alice's team's achievements"

**Why it matters:** Retrieves facts that aren't semantically or lexically similar but are **structurally connected** through the knowledge graph.

**Example:** Even if Alice and her manager are never mentioned together, graph traversal can find the manager through shared projects or team relationships.

---

### Temporal Search

**What it does:** Uses a detected or caller-supplied time window to surface relevant memories in the temporal retrieval arm.

**Best for:**
- Historical queries: "What did Alice do in 2023?"
- Time ranges: "What happened last spring?"
- Relative time: "What did Bob work on last year?"
- Before/after: "What happened before Alice joined Google?"

**How it works:** When enabled, the temporal arm uses a window extracted from the query or supplied as `temporal_window`. `query_timestamp` is the reference date for relative expressions and recency scoring. The temporal arm selects initial seeds whose recorded times overlap the window and can spread their selection across it. PostgreSQL can then follow temporal and causal links to neighbors outside the window. See [Temporal proximity signal](#temporal-proximity-signal) for scoring details.

**This is not a filter over the entire response.** Even the temporal arm can contain out-of-window neighbors, and semantic, keyword and graph candidates can also fall outside it. The temporal arm is omitted when it is disabled or no window is available. Date extraction, recorded timestamps, backend behavior and configuration all affect the results.

**Why it matters:** Temporal candidates can help answer historical questions, but verify dates and sources when the result matters.

---

## Result Fusion

After enabled strategies return, their candidate lists can be fused; the ranking path depends on configuration:

- Memories appearing in **multiple strategies** rank higher (consensus)
- **Rank matters more than score** (robust across different scoring systems)
- A configured cross-encoder can re-rank candidates by jointly considering the query and memory; other ranking modes can skip this step

**Why fusion matters:** Multiple candidate sources can provide complementary evidence, without guaranteeing a particular rank.

---

## Why Multiple Strategies?

Consider the query: **"What did Alice say about Python last spring?"**

- **Semantic** finds facts about Alice's views on programming
- **Keyword** looks for terms such as "Python"
- **Graph** connects Alice → programming languages → related entities
- **Temporal** starts with candidates in the "last spring" timeframe but linked neighbors and other arms may be outside it

Combining enabled strategies can improve coverage, but it does not guarantee a complete or correct answer.

---

## Token Budget Management

MemoraNexus is built for AI agents, not humans. Traditional search systems return "top-k" results, but agents don't think in terms of result counts—they think in tokens. An agent's context window is measured in tokens, and that's exactly how MemoraNexus measures results.

**How it works:**
- Top-ranked memories selected first
- Skips candidates that do not fit and continues checking shorter ones; a positive budget can return one oversized top candidate when none fits
- You choose a target budget; returned results depend on ranking, filters and available candidates

**Parameters you control:**
- `max_tokens`: Target memory-text budget (default: 4096 tokens); it is not a hard response-size limit
- `budget`: Search depth level (low, mid, high)
- `types`: Filter by world, experience, observation, or all
- `tags`: Filter memories by tags; tags do not authenticate callers or authorize access
- `tags_match`: With non-empty tags, `any` and `all` can include untagged memories; `any_strict` and `all_strict` exclude them. Empty tags normally mean no filter, except `exact`. See [Recall API](./api/recall.md).

### Expanding Context: Chunks

Memories are distilled facts—concise but sometimes missing nuance. When your agent needs deeper context, you can optionally retrieve the source material:

**Chunks** return the raw text that generated each memory—useful when the distilled fact loses important nuance:

```
Memory: "Alice prefers Python over JavaScript"
Chunk:  "Alice mentioned she prefers Python over JavaScript, mainly because
         of its data science ecosystem, though she admits JS is better for
         frontend work and she's been learning TypeScript lately."
```

In the Python SDK, use `include_chunks=True` with `max_chunk_tokens` to request source chunks when available. For HTTP, use `include: {"chunks": {"max_tokens": ...}}`. These are separate from the main memory-text budget; check source availability and configured limits.

---

## Tuning Recall: Quality vs Latency

Different use cases require different trade-offs between **recall quality** and **response speed**. Two parameters control this:

### Budget: Search Depth

Controls candidate search depth. Effects depend on the store, active strategies and reranking configuration; larger settings can increase work without guaranteeing a specific relationship chain.

| Budget | Best For | Trade-off |
|--------|----------|-----------|
| **low** | Quick lookups, simple queries | Fast, may miss indirect connections |
| **mid** | Most queries, balanced | Good coverage, reasonable speed |
| **high** | Complex queries requiring deep exploration | Thorough, slower |

**Example:** A higher budget may consider more candidates for "What did Alice’s manager’s team work on?"; it does not guarantee a particular multi-hop path.

### Max Tokens: Context Window Size

Controls how much memory content to return:

| Max Tokens | ~Pages of Text | Best For | Trade-off |
|------------|----------------|----------|-----------|
| **2048** | ~2 pages | Focused answers, fast LLM | Fewer memories, faster |
| **4096** (default) | ~4 pages | Balanced context | Good coverage, standard |
| **8192** | ~8 pages | Comprehensive context | More memories, slower LLM |

**Example:** "Summarize everything about Alice" benefits from higher max_tokens to include more facts.

### Two Independent Dimensions

Budget and max_tokens control different aspects in fixed-budget mode. In adaptive-budget mode, `max_tokens` also affects the derived candidate budget:

| Parameter | What it controls | Latency impact | Example |
|-----------|------------------|----------------|---------|
| **Budget** | How thoroughly to explore memories | Search time | A higher budget can consider more candidates, without guaranteeing a specific relationship chain |
| **Max Tokens** | How much context to return | LLM processing time | A higher token budget can allow more memory text to be returned |

**Example combinations** (actual latency and coverage depend on the deployment):

| Budget | Max Tokens | Use Case |
|--------|------------|----------|
| high | low | Deep search, return only the best results |
| low | high | Quick search, return everything found |
| high | high | Comprehensive research queries |
| low | low | Fast chatbot responses |

### Recommended Configurations

| Use Case | Budget | Max Tokens | Why |
|----------|--------|------------|-----|
| **Chatbot replies** | low | 2048 | Fast responses, focused context |
| **Document Q&A** | mid | 4096 | Balanced coverage and speed |
| **Research queries** | high | 8192 | Comprehensive, multi-hop reasoning |
| **Real-time search** | low | 2048 | Minimize latency |

---

## Scoring & Ranking Deep Dive

Depending on configuration, the ranking pipeline can use **RRF fusion**, **cross-encoder reranking**, and **combined scoring**; some paths skip or replace stages.

### Stage 1: Reciprocal Rank Fusion (RRF)

When RRF is used, enabled strategy results are merged using [Reciprocal Rank Fusion](https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf). RRF combines ranked lists by rewarding items that appear highly ranked across multiple strategies, without relying on raw scores (which aren't comparable across different retrieval methods).

**Formula:**

```
score(d) = Σ  1 / (k + rank_i(d))
           i
```

Where:
- **k = 60** (smoothing constant — prevents top-ranked items from dominating)
- **rank_i(d)** = position of document *d* in strategy *i* (1-indexed)
- The sum runs over all strategies where *d* appears

**Within basic RRF, enabled strategies use equal weights** — fusion uses rank position, not the source, so no strategy gets an implicit multiplier. You can, however, deliberately bias a source with [`MEMORANEXUS_API_RECALL_STRATEGY_BOOSTS`](./configuration.md): that boost is applied at a separate stage — before the reranking pre-filter cap, and again after a cross-encoder rerank — not inside the RRF fusion above. The pre-cap step runs only when the merged pool exceeds the cap, and it does not rewrite RRF scores. A passthrough reranker (mode `rrf`, an `rrf` provider, or a failover chain that has degraded to `rrf`) skips the post-rerank nudge: within the cap the setting then does nothing, and above the cap it only changes who is kept.

**Why RRF over raw score merging?** Each retrieval strategy produces scores on a different scale (cosine similarity, keyword relevance, graph activation). These scores aren't comparable — a keyword-search score of 12.5 and a cosine similarity of 0.85 don't mean the same thing. RRF sidesteps this by using only rank positions, so different raw score scales do not need to be compared directly; the outcome still depends on the candidates and their positions.

**Example:** A memory ranked #1 in semantic and #5 in keyword search:
```
RRF score = 1/(60+1) + 1/(60+5) = 0.0164 + 0.0154 = 0.0318
```

A memory ranked #1 in semantic only:
```
RRF score = 1/(60+1) = 0.0164
```

The first memory ranks higher because it has **consensus** across strategies.

---

### Stage 2: Cross-Encoder Reranking

RRF gives a good initial ranking, but it's based on positions, not on deep query-document understanding. The cross-encoder evaluates each candidate against the query as a pair, producing a relevance score.

**Pre-filtering:** The default candidate cap is 300, configurable with `MEMORANEXUS_API_RERANKER_MAX_CANDIDATES`; current source supports nonzero `_LOW`, `_MID`, and `_HIGH` overrides. When the merged pool exceeds the cap, configured [`MEMORANEXUS_API_RECALL_STRATEGY_BOOSTS`](./configuration.md) can reduce some ranking bias in candidate selection, but fusion and truncation can still discard candidates from other sources. With `trace: true`, `rerank_prefilter` reports details when trimming occurs.

**Why rerank after RRF?** RRF is position-based — it knows a memory ranked well across strategies, but it never actually reads the query and the memory together. The cross-encoder does: it takes the query and each candidate as a pair and produces a relevance score based on their full interaction. This catches nuances that position-based fusion misses, like a memory that ranked #1 in keyword search because it matched a common term but is actually irrelevant to the query's intent.

**Score normalization:** Cross-encoders output raw logits (which can be negative). Scores that already fall within [0, 1] — as returned by calibrated external API rerankers (e.g. Cohere, SiliconFlow, ZeroEntropy, Alibaba, Jina) — are passed through unchanged to preserve their absolute confidence. Raw logits outside [0, 1] are normalized to [0, 1] using the sigmoid function:

```
CE_normalized = 1 / (1 + e^(-raw_logit))
```

**Batch processing:** Candidates are scored in batches — **32 pairs** for the local reranker, **128 pairs** for TEI.

:::tip No cross-encoder?
When RRF passthrough is explicitly configured or a configured failover chain serves RRF, the pipeline can derive synthetic scores from RRF rank. A missing or failed cross-encoder does not by itself guarantee a successful fallback; that depends on the configured chain. In the passthrough path, strategy boosts do not add a post-rerank nudge; when over the cap, they can affect which candidates are kept.
:::

---

### Stage 2 With a Decision Model {#decision-model-ranking}

When a [decision model](./decision-models.md) is set up for recall, it takes the cross-encoder's place. It asks of each candidate on its own whether showing it would help answer the question, telling it the date the question is asked (the recall's question date, else today), and orders the pool by that.

That order is final. Recall skips Stage 3's recency, temporal and proof-count boosts, publishes no reranker score (`scores.reranker` is `null`), and rejects [`min_scores.reranker`](./api/recall.md#min_scores) with HTTP 400 — use `min_scores.final` instead. If the decision model fails or refuses after retries, the recall fails unless a configured fallback succeeds. With [`MEMORANEXUS_API_RECALL_DECISION_MODEL_FALLBACK=true`](./configuration.md#decision-model), that recall uses the configured reranker (`MEMORANEXUS_API_RERANKER_*`, failover chain included). Stage 3's boosts apply on this fallback path; `scores.reranker` is returned only for a provider that produces relevance scores, and is `null` for RRF or rank-scored providers. `min_scores.reranker` is still refused, since a recall cannot know in advance which one will rank it.

With [`MEMORANEXUS_API_RECALL_DECISION_MODEL_PRUNE=true`](./configuration.md#decision-model), recall also drops the candidates judged no help instead of only ordering them. The best candidate survives this pruning stage; later score filters or token limits can still leave no results. To keep the cross-encoder for recall while other operations use the decision model, set `MEMORANEXUS_API_RECALL_DECISION_MODEL_PROVIDER=none`.

---

### Stage 3: Combined Scoring (Boosts)

The normalized cross-encoder score is adjusted by three **multiplicative boosts** that incorporate signals the cross-encoder can't see: recency, temporal proximity, and evidence strength.

**Why multiplicative instead of additive?** The adjustment scales with the base score. It can still change the relative order of close candidates; it is not a guarantee of relevance.

**Formula:**

```
final_score = CE_normalized × recency_boost × temporal_boost × proof_count_boost
```

Each boost is centered at 1.0 (neutral) and controlled by an alpha that caps how much it can swing:

```
boost = 1 + α × (signal - 0.5)
```

| Boost | α | Max adjustment | What it rewards |
|-------|---|----------------|-----------------|
| **Recency** | 0.2 (set with [`MEMORANEXUS_API_RECENCY_ALPHA`](./configuration.md#retrieval)) | ±10% at the default | Recent memories over older ones |
| **Temporal proximity** | 0.2 | ±10% | Memories close to a queried time window |
| **Proof count** | 0.1 | ±5% | Observations backed by more evidence |

#### Recency signal

With the current default linear mode, the basic signal decays over 365 days. The decay function, window and recency alpha are configurable; coarse calendar periods receive special treatment:

```
recency = clamp(1.0 - days_ago / 365, 0.1, 1.0)
```

With the default α of 0.2, a memory from the query timestamp has recency 1.0 (+10% boost). A memory from 6 months before the query timestamp has recency ~0.5 (neutral). A memory more than a year before the query timestamp has recency 0.1 (-8% penalty). If no `query_timestamp` is provided, the server's current time is used. Memories without dates get 0.5 (neutral — no boost or penalty). For a coarse month or year, current source uses the end of the period and caps its recency signal at neutral.

#### Temporal proximity signal

When a temporal window is available, the temporal signal can measure how close a candidate is to its center. The window can come from the query or an explicit `temporal_window`:

```
temporal_proximity = 1.0 - min(days_from_center / (window_days / 2), 1.0)
```

A memory at the center of the window gets 1.0 (+10% boost). A memory at the edge gets 0.0 (-10% penalty). Candidates without a temporal proximity signal use 0.5 (neutral).

#### Proof count signal

For observation-type memories, rewards those backed by more evidence using a logarithmic curve:

```
proof_norm = clamp(0.5 + ln(proof_count) / 10, 0.0, 1.0)
```

| Proof count | proof_norm | Boost |
|-------------|-----------|-------|
| 1 | 0.5 | Neutral |
| 3 | 0.61 | +1.1% |
| 10 | 0.73 | +2.3% |
| 150+ | 1.0 | +5% (max) |

#### Maximum combined range

With all boosts at their extremes:
- **Best case:** ×1.10 × 1.10 × 1.05 ≈ **+27%**
- **Worst case:** ×0.90 × 0.90 × 0.95 ≈ **-23%**

These ranges describe the default coefficients; configuration and other ranking modes can change the result. Even small adjustments can reorder close candidates.

---

### Stage 4: Token Truncation

On the normal combined-scoring path, eligible candidates are sorted and packed by memory-text tokens. An item that does not fit is skipped while later items are considered. If `max_tokens` is positive and no eligible candidate fits, the top eligible candidate can be returned whole over budget; if `max_tokens <= 0`, no facts are selected. Filtering, missing candidates or authorization can still lead to an empty response. Chunks and other included data have separate limits.

---

### How Budget Maps to Pipeline Parameters

The `budget` parameter (low/mid/high) controls **search depth** — how many candidates each strategy considers. Each level maps to a **recall budget** number that flows through every pipeline stage:

| Budget | Recall budget (fixed mode) | Env var override |
|--------|---------------------------|-----------------|
| **low** | 100 | `MEMORANEXUS_API_RECALL_BUDGET_FIXED_LOW` |
| **mid** | 300 (default) | `MEMORANEXUS_API_RECALL_BUDGET_FIXED_MID` |
| **high** | 1000 | `MEMORANEXUS_API_RECALL_BUDGET_FIXED_HIGH` |

This recall budget flows through the pipeline as follows:

| Pipeline stage | How the recall budget is used |
|----------------|-------------------------------|
| **Semantic search** | `LIMIT recall_budget` in SQL, with the ANN candidate list sized to match for the query (on pgvector, `hnsw.ef_search`, capped at that setting's maximum of 1000) |
| **Keyword search** | `LIMIT recall_budget` in SQL |
| **Graph traversal** | Limits returned graph candidates; entity expansion also has separate limits |
| **Temporal search** | Selects seeds within a window when enabled; linked neighbors can lie outside it |
| **Result consideration** | Top recall_budget × 2 results considered for token filtering |

Reranking pre-filter defaults to 300 candidates (`MEMORANEXUS_API_RERANKER_MAX_CANDIDATES`); current source can override the cap per budget level. Adaptive mode also derives the recall budget from `max_tokens`.

:::info Adaptive budgeting
An alternative budget mode scales the recall budget with `max_tokens` instead of using fixed values:

```
recall_budget = clamp(max_tokens × ratio, min, max)
```

| Budget | Ratio | Env var override |
|--------|-------|-----------------|
| low | 2.5% of max_tokens | `MEMORANEXUS_API_RECALL_BUDGET_ADAPTIVE_LOW` |
| mid | 7.5% of max_tokens | `MEMORANEXUS_API_RECALL_BUDGET_ADAPTIVE_MID` |
| high | 25% of max_tokens | `MEMORANEXUS_API_RECALL_BUDGET_ADAPTIVE_HIGH` |

The result is clamped to a floor of **20** (`MEMORANEXUS_API_RECALL_BUDGET_MIN`) and a ceiling of **2000** (`MEMORANEXUS_API_RECALL_BUDGET_MAX`).

Enable with `MEMORANEXUS_API_RECALL_BUDGET_FUNCTION=adaptive`.
:::

---

### Graph Scoring Detail

The graph traversal (link expansion) combines three independent signals additively for each candidate:

| Signal | Score formula | Range |
|--------|--------------|-------|
| **Entity overlap** | tanh(shared_entity_count × 0.5) | [0, ~1.0] |
| **Semantic link** | Precomputed kNN link weight | Construction threshold defaults to 0.7; configurable |
| **Causal link** | Causal link weight | [0, 1.0] |

```
graph_score = entity_score + semantic_score + causal_score   ∈ [0, 3]
```

The additive combination rewards **convergent evidence** — a memory connected to the query through multiple signal types ranks higher than one connected through a single strong signal.

**Why tanh for entity scores?** Raw shared-entity count is unbounded — a high-fanout entity like "user" could produce counts of 50+, drowning out the other two signals. `tanh(count × 0.5)` saturates naturally: the first few shared entities matter a lot (1→0.46, 2→0.76, 3→0.91), but additional ones contribute diminishing returns, keeping the entity signal in [0, 1] alongside semantic and causal scores.

**Why additive instead of multiplicative here?** Unlike the combined scoring boosts, graph signals are independent evidence channels, not adjustments to a base score. A memory might be connected only through causal links (no shared entities, no semantic similarity) — multiplicative combination would zero it out. Additive scoring lets each signal contribute independently, and the outer RRF fusion handles ranking across strategies.

**Entity signal example:** A memory sharing 1 entity with the query scores tanh(0.5) ≈ 0.46. Two shared entities score tanh(1.0) ≈ 0.76. Three or more saturate near 0.91+.

---

## Next Steps

- [**Retain**](./retain.md) — How memories are stored with rich context
- [**Reflect**](./reflect.md) — How disposition influences reasoning
- [**Recall API**](./api/recall.md) — Code examples, parameters, and tag filtering
