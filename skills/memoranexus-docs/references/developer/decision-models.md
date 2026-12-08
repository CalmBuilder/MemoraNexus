

# Decision Models

A **decision model** can answer typed judgment questions, such as yes/no choices or relevance estimates. Depending on configuration and provider support, MemoraNexus can use it in parts of recall, consolidation, Reflect, and page refresh. It is optional; calls can fail, take time, produce wrong judgments, or incur provider charges. Fewer LLM calls are possible, not guaranteed.

> **📝 Hosted inference**
>
No MemoraNexus hosted inference service or decision-model weights are configured. Select and configure a compatible provider you operate before enabling a decision model.
The figures below have English labels and illustrate selected scenarios, not guaranteed results or all failure paths.

---

## Judging Is Not Writing

Some tasks ask whether a memory is useful, whether a fact repeats an observation, whether evidence is sufficient, or whether a page might change. A decision model can return structured judgments for supported steps; a separate LLM can be used to write text. Both can make mistakes and use resources; validate important outputs and assess charges for the actual provider.

---

## Ranking What Recall Returns

Recall's ranking depends on its configured retrieval and reranking providers; a cross-encoder is one option, not a requirement. When a compatible decision-model reranker is selected, it can judge candidates for usefulness and consider the request date.

**Figure: Recall with a Decision Model.** An animated diagram on the docs site; its narration, step by step:

- **recall()**
  1. recall() gets a question. Nothing about the call changes when a decision model is set up.
  2. In this example four enabled strategies contribute candidates; deployed configurations can differ.
  3. Instead of a cross-encoder, the decision model is asked about each candidate on its own: would showing it help answer? It is told the date the question is asked.
  4. This reranker sets an order without the cross-encoder recency or proof boosts; results can be wrong.
  5. Pruning can drop candidates and retains the top-ranked candidate at this stage; later filters and budgets still apply.

In that reranker path, its ordering is used without the cross-encoder's usual recency, temporal, or proof-count boosts. Optional pruning can remove candidates judged unhelpful, retaining the top-ranked candidate at that stage; later filtering and budgets can still affect the final output. See [Recall](./retrieval.md#decision-model-ranking).

---

## Settling Facts Before the LLM

Consolidation can turn facts into [observations](./observations.md). When decision-model triage is enabled and applicable, a consistent restatement may be attached as evidence and some chatter may be skipped. New or changed information, absent candidates, uncertain judgments, a bank mission, and failures can require the LLM path. The decision model does not itself write observation text.

An inherited historical evaluation reported about 40% fewer LLM calls with the same pass rate for its consolidation scenario. This is not a current MemoraNexus measurement. See [Observations](./observations.md#decision-model-triage).

---

## Knowing When Reflect Has Enough

[Reflect](./reflect.md) can use an LLM to choose retrieval tools and synthesize an answer. With a supported and enabled decision-model orchestration path, it may search available layers in parallel, filter evidence, and assess whether more retrieval is needed. The selected sources, iterations, outcome, and cost depend on configuration and model behavior.

**Figure: Reflect with a Decision Model.** An animated diagram on the docs site; its narration, step by step:

- **reflect()**
  1. reflect() gets a question that needs reasoning.
  2. One LLM call turns the request into a search query.
  3. In this example, available configured layers run in parallel; other settings can select a different path.
  4. The decision model can filter evidence; its judgments may be wrong.
  5. Then it judges whether that evidence already answers the request. If not, the LLM writes the next query and another round runs.
  6. It is enough, so the next LLM call writes the answer.
  7. This example uses two LLM calls. Decision-model requests, failures, and other paths can change cost and outcome.

The illustration shows one example, not a promised number of calls. See [Reflect](./reflect.md#decision-model-orchestration).

---

## Refreshing Pages {#refreshing-only-what-changed}

A [page](./pages.md) can use a `delta` refresh. With an enabled, compatible decision model, the current gate can assess new in-scope memories and sometimes skip the Reflect loop. Provider support, configuration, limits, or failures can make it fall back; an individual failed judgment after prior successes can instead keep that memory. The decision-model requests may incur charges and are not included in that refresh's `usage` or `llm_calls` totals. Retractions and other stages may still call a model even if no new memory is selected.

**Figure: Page Refresh with a Decision Model.** An animated diagram on the docs site; its narration, step by step:

- **refresh**
  1. This configured delta example considers five new memories. Retractions and other work may also be needed.
  2. If the compatible gate is enabled and applies, it can ask whether each new memory may change the page.
  3. In this example two are selected. Failed judgments may conservatively retain a memory or cause fallback.
  4. Selected memories can guide editing; retractions and other stages may still invoke models when none are selected.
  5. An inherited historical evaluation reported fewer LLM calls for one example; this is not a current project measurement.

An inherited historical evaluation reported a 20-memory refresh changing from three LLM calls to one and about 70% fewer input tokens; it is not a current MemoraNexus measurement. See [Pages](./pages.md#decision-model-refresh).

---

## Handling Failures {#safe-to-lose}

Failure behavior depends on the operation and where failure occurs:

- **Consolidation:** a failed judgment can leave that fact for the LLM path.
- **Reflect and page refresh:** some failures or unsupported configurations fall back; individual judgment failures can instead retain affected memory. Other errors can still fail an operation.
- **Recall:** a failed decision reranker can use a configured fallback reranker; without a working fallback, the recall can fail.

Current Reflect and page refresh support the `memoranexus` and `typesafe` decision-model providers. Other providers or unavailable endpoints do not imply those paths are active. Calls may appear in the bank's model-call log when tracing is available, but buffered records can be lost; use provider billing and deployment monitoring as well.

## Run It Yourself {#run-it-yourself}

No hosted inference endpoint is configured by default. You can run `hs-decide-1-flash` as a private service and use `hs-embed-1` and `hs-rerank-1` locally; the project README describes download, deployment and configuration. You can also configure another compatible service; see [Configuration](./configuration.md#decision-model). The following is an alternative example of local reranker and embedding settings. Check model requirements, licenses, resource usage, and availability; startup may download model files.

Before switching embeddings on an existing deployment, back up and verify recovery, then plan and test an isolated migration covering memories, mental models, and independent knowledge banks. Matching dimensions do not establish compatible vector spaces. Review the model's input/prefix requirements before using these settings.

```bash
export MEMORANEXUS_API_RERANKER_PROVIDER=local
export MEMORANEXUS_API_RERANKER_LOCAL_MODEL=BAAI/bge-reranker-v2-m3
export MEMORANEXUS_API_EMBEDDINGS_PROVIDER=local
export MEMORANEXUS_API_EMBEDDINGS_LOCAL_MODEL=intfloat/multilingual-e5-small
```

For service and model configuration, see [Models › Embeddings](./models.md#embeddings-local) and [Models › Reranker](./models.md#reranker-local).

---

## Next Steps

- [**Configuration › Decision model**](./configuration.md#decision-model) — settings and providers.
- [**Models › Decision Model**](./models.md#decision-model) — model configuration.
- [**Recall**](./retrieval.md#decision-model-ranking) · [**Observations**](./observations.md#decision-model-triage) · [**Reflect**](./reflect.md#decision-model-orchestration) · [**Pages**](./pages.md#decision-model-refresh) — related operations. Verify each page against your deployed version.
