

# Pages

**Pages** are documents associated with questions about a bank. They can be generated from memory, organized into folders, searched, and mirrored as Markdown files. Generation and refresh depend on configuration and can fail; a saved page may be empty, stale, or inaccurate.

The animation illustrates one successful configured flow. It does not guarantee automatic refresh, accuracy, or an up-to-date result; its labels are currently in English.

**Figure: Pages.** An animated diagram on the docs site; its narration, step by step:

- **pages**
  1. This example shows a page generated from available bank memory; content may be incomplete or stale.
  2. Then something happens. Your tools send it to MemoraNexus: an incident, a Slack thread, a code change.
  3. If retention succeeds, the service stores memory according to its configuration.
  4. If configured and successful, consolidation processes them…
  5. …and can update observations; generated results may be wrong.
  6. In this configured example, a refresh is triggered; actual refreshes can fail or be disabled.
  7. This successful delta example edits the document. Other runs can fall back or fail.
  8. Later, another client asks: an AI agent, or a teammate.
  9. A reader can retrieve saved content if available and authorized; it may be stale.
  10. In this example the update was saved. Check the actual content and operation status.

---

## Mental Models, Simplified

A page uses a backing [mental model](./mental-models.md). In the current implementation, the built-in page defaults select [observations](./observations.md), `delta` refresh after consolidation, exclusion of other mental models, and a larger content budget. Bank configuration or a request can override these defaults.

A trigger does not guarantee that consolidation or refresh runs successfully. `delta` can fall back to a full refresh, and the resulting document and evidence should be checked. A newly created `app.sh` configuration uses LLM provider `none`; model-generated content requires an effective, working model configuration and may incur charges. See the [Pages API](./api/pages.md) for defaults and configuration.

---

## Organized Like a Wiki

Pages form a tree of folders; page names must be unique within a folder. In the current implementation, deleting a folder removes its subtree, including backing mental models and their history. Authorization can prevent deletion. Export or back up what you need before deleting.

Folders such as `Architecture/`, `Runbooks/`, and `Decisions/` can group related pages; freshness remains subject to refresh configuration and results.

---

## Projected as Real Files

The CLI can mirror a bank's pages to disk. Use a new, private directory: the default is `./memoranexus-fs`, or configure a different directory. Synchronization can overwrite a same-path file and remove previously mirrored files whose pages disappeared. The control directory may store the configured bearer token; restrict filesystem access to it.

```bash
memoranexus fs mount --bank my-bank
```

The command runs in the foreground until stopped. It mirrors from the API to local Markdown files; it is one-way and files are read-only by default. Even with `--writable`, local edits are not sent back and may be overwritten by a later refresh. A failed sync can leave an older snapshot; inspect status before relying on it.

A Markdown bundle is also available through the API. For a different view of observations, see the [Observation Tree](./observations.md#observation-tree); availability and the cost of configured services depend on the deployment.

---

## Searchable

Page search returns document-level matches and snippets. The current implementation can combine text and vector search; availability, authorization, results, and service costs depend on the backend and configuration.

This differs from [recall](./retrieval.md), which searches individual memories. An agent may choose to call page search; tool availability and output are not guaranteed.

---

## Cheaper Refreshes With a Decision Model {#decision-model-refresh}

For a `delta` refresh with an enabled, compatible [decision model](./decision-models.md), the current implementation may assess new in-scope memories and skip the Reflect loop. The gate can be bypassed because of provider support, configuration, the configurable [`MEMORANEXUS_API_MENTAL_MODEL_DELTA_GATE_MAX_MEMORIES`](./configuration.md#reflect) limit, or failures. If an individual judgment fails after some have succeeded, its memory is conservatively kept rather than necessarily falling back for the whole batch.

A decision-model request may incur a cost and is not included in that refresh's `usage` or `llm_calls` counts. Retractions and other refresh stages can still require model calls even when no new memory is selected; do not treat an empty selection as proof of a free refresh. A previous historical evaluation reported a 20-memory example changing from three LLM calls to one and about 70% fewer input tokens; those figures are not a current MemoraNexus measurement.

The gate can also apply to a [mental model](./api/mental-models.md#refresh-mode) in `delta` mode. Reflect and page refresh currently support the `memoranexus` and `typesafe` decision-model providers; [`mental_model_delta_use_decision_model: false`](./configuration.md#reflect) disables this gate for a bank. Verify effective settings and provider availability.

---

## Why Not Just Raw Files?

Pages can summarize processed memory while the original documents preserve the source material. Extraction, consolidation, and generation can miss context or make mistakes; a page is not guaranteed to resolve every contradiction. Check important claims against their sources.

Deleting a page also deletes its backing mental model and does not guarantee automatic recreation or restoration of its content and history. Retained memories may be used to create a new page, but an identical result is not guaranteed. Back up or export needed data before deletion.

---

## Working With Pages

- **Control plane** — browse the page tree and content, subject to configured access.
- **HTTP API** — see [Pages API](./api/pages.md).
- **CLI** — `memoranexus fs` provides a one-way local mirror.
- **Agent tools** — the [MCP server](./mcp-server.md) and coding-agent integration can expose page tools when configured and authorized. Availability depends on the deployment.

> **📝 Note**
>
Older versions used Knowledge Pages or Knowledge Base names. Compatibility paths are deprecated; check the actual routes and version before depending on them.
