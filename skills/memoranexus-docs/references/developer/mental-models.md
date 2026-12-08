

# Mental Models

A **mental model** is a stored document associated with a question about a bank. It can be generated or refreshed from available memory and then read later. A successful creation request or a configured trigger does not guarantee that the document is already generated, up to date, or correct.

Unlike [observations](./observations.md), which can be produced by configured consolidation, mental models are questions a user chooses to curate. Actual extraction, consolidation, and refresh depend on configuration and can fail.

The animation below illustrates one configured scenario with an automatic trigger and incremental refresh; it is not a statement of default settings, guaranteed timing, authorization, or zero-latency reads. Check the operation and content rather than assuming the animation's outcome.

**Figure: Mental Models.** An animated diagram on the docs site; its narration, step by step:

- **create**
  1. This example configures a question and a refresh trigger; automatic refresh is not guaranteed.
  2. Here a submitted refresh attempts to generate content. Tag settings can filter inputs; they do not authorize access.
  3. In this example it may use observations and raw facts; retrieval depends on configuration and model behavior.
  4. If refresh succeeds, the document is stored; inspect the operation and available evidence.
- **configured refresh**
  1. When enabled and successful, consolidation may write a new observation within the configured scope.
  2. Depending on scope and configured triggers, new memory can mark a model stale; a trigger does not guarantee successful refresh.
  3. In a successful delta example, new in-scope memories can guide edits; full fallback or failure is possible.
  4. In this successful delta example one bullet is added; unchanged text is preserved and the previous version can appear in history.
- **read**
  1. When your app needs the answer, it asks for the model by id.
  2. Reading stored content does not start a new LLM synthesis; network, database and permission checks still take time.
  3. Authorized readers can receive stored content. Freshness and the agent’s use of a model do not guarantee accuracy.

---

## The Answer Is Already Written

Reading a previously generated document can avoid repeating a full synthesis on every request. A direct model read returns stored content rather than starting a new LLM synthesis, but it still depends on network, database, authorization, and the presence of usable content. It may return an older or empty document.

Different readers of the same authorized stored version can use the same document, but updates and access rules may change what they see. Review freshness and evidence for important decisions.

[Reflect](./reflect.md) can use several layers when they are available and enabled:

| Layer | How it can be produced | Granularity |
|---|---|---|
| **Mental models** | Curated questions and configured refresh | A document about a question |
| **Observations** | Configured consolidation | Summaries derived from related memories |
| **Raw memories** | Retain, with extraction determined by configuration | Facts or text chunks |

A fresh, relevant model may help answer a question; a stale or incomplete one should be checked against other evidence. Tool availability and the agent's actual behavior depend on configuration and model output.

---

## Updating a Model {#always-current-without-asking}

A model is **not guaranteed to stay current automatically**. In the current implementation, automatic refresh requires an appropriate configured trigger, such as after consolidation or a schedule. The base trigger defaults are `refresh_after_consolidation=false` and `refresh_cron=null`; bank settings or explicit configuration may differ. An explicit refresh is another option.

Creation and refresh via the current HTTP and MCP interfaces submit asynchronous work. Check the operation status and the stored content; a queued or accepted response is not proof of a successful or accurate result. A failed refresh may leave previous or empty content, and some failures pause automatic refreshes until a successful explicit refresh. Configured remote model calls can incur charges.

When `delta` mode has an enabled and compatible [decision model](./decision-models.md), it can assess new memories and sometimes skip the Reflect loop. Provider support, limits, configuration, and failures can lead to fallback. The decision-model requests, retractions, and other refresh stages may still invoke configured services, so costs depend on the deployment. See the related [Pages](./pages.md#decision-model-refresh) design and verify the behavior of your deployed version.

Freshness indicates whether relevant newer memory is detected according to the configured scope and rules. It does not prove accuracy, and it is not a substitute for checking sources. Current `app.sh` first creates a configuration with LLM provider `none`; model-generated refresh needs a working effective provider.

---

## Stable Across Rewrites

Repeated full generation can alter wording or formatting even where the underlying information has not changed. The current system supports a configured `delta` mode that applies structured changes to an existing document. It can fall back to a full refresh when a baseline is missing or the source query changed, and a refresh can fail. Inspect the resulting content and history rather than assuming every update is incremental or correct.

---

## Scope and Isolation

Tags and matching options can scope which memories are used during refresh and which models are returned by a filtered query. Matching semantics depend on the endpoint and request; omitting tags adds no request tag filter, but server-side authorization may still restrict visibility. A tag or bank ID is **not authentication or authorization**. Configure and test server-side access controls separately, especially when serving multiple users or customers.

---

## Provenance

Current model responses and history can contain information about prior content, refresh outcomes, and evidence used. Availability depends on how the model was created, refreshed, and queried; a trace is optional, and evidence may be incomplete. Inspect the returned fields and underlying sources rather than assuming every statement is supported or every refresh produced a new version.

---

**See also:** [Mental Models API](./api/mental-models.md) — creating, refreshing, and configuring them, including refresh triggers, scoping options, and history. Validate the documentation against your deployed version.
