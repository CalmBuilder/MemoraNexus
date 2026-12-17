
# Pages

Markdown documents organized in a folder tree and backed by mental models. Examples use fixed IDs; choose unique IDs in an isolated test bank before creating, moving or deleting nodes. The displayed snippets omit the full example scripts’ safety guard and setup: initialize the client, bank and any needed folder or page IDs before running them. Bank selection and tags do not grant authorization. The scripts can delete fixed resources; use a disposable server, database and working directory.

A page is backed by a [mental model](./mental-models.md) but is configured as a document. With the built-in defaults it reads the bank's [observations](../observations.md), excludes other mental models and can refresh incrementally after consolidation. Server, tenant, bank or request trigger overrides can change those defaults. See [Pages](../pages.md) for the concepts behind the API.

{/* Import raw source files */}

All endpoints below are relative to a bank:

```
/v1/default/banks/{bank_id}/pages
```

---

## Get the Tree

Returns a nested tree of folders and pages visible to the caller, subject to authorization and requested filters. Page bodies are **not** included — fetch a page to read its content.

### Python

```python
# Fetch all the bank's pages as a nested folder/page tree (no page bodies)
tree = client.get_page_tree(BANK_ID)

for root in tree.roots:
    print(f"{root.kind}: {root.name}")
    for child in root.children:
        print(f"  {child.kind}: {child.name} (stale: {child.is_stale})")
```

### Node.js

```javascript
// Fetch all the bank's pages as a nested folder/page tree (no page bodies)
const tree = await client.getPageTree(BANK_ID);

for (const root of tree.roots) {
    console.log(`${root.kind}: ${root.name}`);
    for (const child of root.children ?? []) {
        console.log(`  ${child.kind}: ${child.name} (stale: ${child.is_stale})`);
    }
}
```

### CLI

```bash
# Show the folder/page tree (no page bodies)
memoranexus pages tree "$BANK_ID"
```

### Go

```go
// Fetch all the bank's pages as a nested folder/page tree (no page bodies)
tree, _, _ := client.PagesAPI.GetPageTree(ctx, kpBankID).Execute()

for _, root := range tree.Roots {
	fmt.Printf("%s: %s\n", root.Kind, root.Name)
	for _, child := range root.Children {
		fmt.Printf("  %s: %s (stale: %v)\n", child.Kind, child.Name, child.GetIsStale())
	}
}
```

```json
{
  "roots": [
    {
      "id": "kf-9f2c...",
      "kind": "folder",
      "name": "Operations",
      "parent_id": null,
      "mental_model_id": null,
      "managed": false,
      "description": null,
      "tags": [],
      "timestamp": "2026-08-01T11:04:02+00:00",
      "is_stale": null,
      "children": [
        {
          "id": "kp-2e85...",
          "kind": "page",
          "name": "Deploying the API",
          "parent_id": "kf-9f2c...",
          "mental_model_id": "mm-77ab...",
          "managed": false,
          "description": "How is the API deployed?",
          "tags": ["ops"],
          "timestamp": "2026-08-03T09:12:44+00:00",
          "is_stale": true,
          "children": []
        }
      ]
    }
  ]
}
```

| Field | Description |
|---|---|
| `kind` | `folder` or `page` |
| `mental_model_id` | The backing mental model (pages only) |
| `description` | The page's source query — the question that rebuilds it |
| `timestamp` | Last refresh for a page, last update for a folder |
| `is_stale` | Pages only: a batch staleness signal based on scoped writes. The check uses `last_memory_seen_at`, falling back to `last_refreshed_at`; if neither is present, the page is marked stale. It is not a guarantee about content (see below). |
| `last_refresh_failed_at` | Pages only: a recorded refresh failure time, if available. Automatic refresh is paused when this value is present and the backing model’s `last_refreshed_at` (the page `timestamp`) is absent or strictly earlier. Direct content edits may also update it. Recording can fail; inspect the operation and logs. Explicit refresh may run and successful refresh can clear the failure. |
| `managed` | `true` when the node is flagged as system-owned rather than hand-authored |

In current source, tree `detail=metadata` is the default and computes `is_stale`; `detail=basic` skips that check, so the page field can be `null`.

### How `is_stale` is decided

The tree checks writes against each page’s scope, including tags, `tag_groups` and `fact_types`; see [staleness checking](./mental-models.md#staleness-gating). Current staleness checks use strict matching for ordinary tag filters and group leaves: a refresh configured with `any` or `all` may read untagged memories, while an untagged write alone may not mark a tagged page stale. A flagged page is a signal to investigate, not a promise that the next refresh rewrites content.

In current source the tree uses a batched write-watermark check. A full [`GET /mental-models/{id}`](./mental-models.md) for the backing model also checks missing cited facts, so the two results can differ. Deleting cited evidence need not change the tree flag; eligible automatic models may be scheduled for retraction handling, which can be delayed or fail. Check the current content, evidence and operation status instead of treating the tree as proof of freshness.

---

## Create a Page

In current source, creating a page first stores it with empty content, then submits the first build in the background. Submission can fail after the page was created; check the tree before retrying to avoid duplicates. If an `operation_id` is returned, poll it via the [operations API](./operations.md), then read the page and check its evidence. Completion can still leave an empty page when no eligible evidence is available. A first-time `app.sh` configuration uses `MEMORANEXUS_API_LLM_PROVIDER=none`; model-based page generation requires an effective model configuration and may incur charges.

### Python

```python
# Create a page — content is generated in the background
page = client.create_page(
    BANK_ID,
    name="Deploying the API",
    source_query="How is the API deployed?",
    parent_id=folder.id,
    tags=["ops", "type:runbook"],
)

# Poll the operation to know when the first build has finished
print(f"Page ID: {page.page_id}, operation: {page.operation_id}")
```

### Node.js

```javascript
// Create a page — content is generated in the background
const page = await client.createPage(
    BANK_ID,
    'Deploying the API',
    'How is the API deployed?',
    { parentId: folder.id, tags: ['ops', 'type:runbook'] },
);

// Poll the operation to know when the first build has finished
console.log(`Page ID: ${page.page_id}, operation: ${page.operation_id}`);
```

### CLI

```bash
# Create a page — content is generated in the background
memoranexus pages create-page "$BANK_ID" \
  "Deploying the API" \
  "How is the API deployed?" \
  --parent-id "$FOLDER_ID" \
  --tags ops,type:runbook
```

### Go

```go
// Create a page — content is generated in the background
page, _, _ := client.PagesAPI.CreatePage(ctx, kpBankID).
	CreatePageRequest(memoranexus.CreatePageRequest{
		Name:        "Deploying the API",
		SourceQuery: "How is the API deployed?",
		ParentId:    *memoranexus.NewNullableString(&folder.Id),
		Tags:        []string{"ops", "type:runbook"},
	}).Execute()

// Poll the operation to know when the first build has finished
fmt.Printf("Page ID: %s, operation: %s\n", page.PageId, page.GetOperationId())
```

```json
{
  "page_id": "kp-2e85...",
  "mental_model_id": "mm-77ab...",
  "operation_id": "op-1d0f..."
}
```

### Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `name` | string | Yes | Page name. Must be unique within its folder, case-insensitively — a duplicate returns `409`. (Enforced on PostgreSQL only.) |
| `source_query` | string | Yes | The question the page answers, re-asked on every refresh. |
| `parent_id` | string | No | Folder to create the page in. `null` (or omitted) creates it at the root. |
| `tags` | list | No | Page tags can scope refresh — see [Tags Are a Filter](#tags-are-a-filter). `type:<x>` also sets the rendered type; it participates in flat-tag filtering when that filter is used. |
| `max_tokens` | int | No | Content budget. Defaults to `4096` (a plain mental model defaults to `2048`). |
| `trigger` | object | No | Refresh configuration — see below. |

### Tags Are a Filter

Page `tags` can also scope which memories a refresh reads. Without a `trigger.tag_groups` override or a different configured `tags_match`, a tagged page defaults to **`all_strict`**: a matching memory must carry every page tag, and untagged memories are excluded. Explicit `trigger.tag_groups` takes precedence over flat tags, including when the group list is empty; independent authorization scopes still apply.

So a page created like this:

```json
{
  "name": "Homelab Infrastructure",
  "source_query": "NAS, ThinkPad, docker containers, jellyfin",
  "tags": ["type:runbook", "homelab", "infrastructure"]
}
```

uses only memories tagged `type:runbook` **and** `homelab` **and** `infrastructure` when the default flat-tag matching is in effect. If memories do not carry all these tags, the refresh may find no eligible evidence and keep the existing content empty. A direct [recall](./recall.md) without the same filter can still return other memories.

When flat-tag filtering is used, `type:<x>` can narrow retrieval like other page tags even though it also sets the rendered type.

The following examples assume no `trigger.tag_groups` override:

| You want | Do this |
|---|---|
| The page built without a flat tag filter | Set `tags` to `[]` and `trigger.tags_match` to `any`; independent tag groups and caller authorization still apply. With `exact`, empty tags instead select untagged memories. |
| The tags to scope the page, but untagged memories still included | Keep `tags`, add `"trigger": {"tags_match": "all"}` |
| Only memories carrying every tag | Keep `tags` and the `all_strict` default. Enforce user or tenant authorization separately. |

If flat tags are causing an empty page, you can `PATCH` with `{"tags": [], "trigger": {"tags_match": "any"}}` or another suitable filter, then explicitly refresh it: changing tags alone does not schedule a refresh. Tags are stored on the backing mental model. Clearing flat tags does not remove a separate `tag_groups` filter or the caller's authorization scope.

See [tag matching modes](./recall.md#tags) for the full semantics of `any`, `all`, `any_strict`, `all_strict`, and `exact`.

### Default Trigger

The built-in document-oriented trigger defaults are shown below. At creation, resolved server/tenant/bank `page_default_trigger` settings are merged over them, then any fields explicitly supplied in the request are merged last:

```json
{
  "mode": "delta",
  "fact_types": ["observation"],
  "exclude_mental_models": true,
  "refresh_after_consolidation": true
}
```

With these built-in defaults unchanged, the page uses consolidated observations and excludes other mental models; consolidation can trigger incremental refreshes subject to staleness, rate limits and failure handling.

| Setting | Why |
|---|---|
| `fact_types: ["observation"]` | With this scope, the refresh reads observations; the refresh agent is not given the raw-memory Recall tool. Observations and the generated page may still be incomplete or inaccurate; check their evidence. |
| `exclude_mental_models: true` | A page never reflects on sibling pages. Without this, pages would cite each other and drift into a feedback loop where one wrong claim propagates across the bank's pages. |
| `mode: "delta"` | The refresh can attempt to edit the existing document using new information. It can skip, fail or fall back to a full rebuild; neither preservation of manual edits nor an updated document is guaranteed. See [Refresh Mode](./mental-models.md#refresh-mode). |
| `refresh_after_consolidation: true` | Consolidation may trigger a refresh, subject to scope, [staleness](./mental-models.md#staleness-gating), rate limits and failure handling. Content changes are not guaranteed. |

### Page Lifecycle

1. **Create** — an empty page is stored, then a background refresh is submitted. The response carries an `operation_id` when submission succeeds.
2. **First build** — an initial full generation can run; it may fail or leave the page empty.
3. **Consolidation** — new memories may be consolidated into observations, depending on configuration.
4. **Staleness check** — automatic triggers can check the page’s resolved scope.
5. **Delta refresh** — an eligible run can attempt an incremental edit; it may skip, fail, fall back to full generation or handle retracted evidence. Check the operation and resulting content.

With the built-in observation scope, a refresh may inspect underlying evidence when available and allowed by configuration, including retained chunks or stored documents. Disabling `store_document_text` does not erase previously stored documents or guarantee chunks are absent. If `MEMORANEXUS_API_REFLECT_SOURCE_FACTS_MAX_TOKENS` is enabled — off by default — observation search may also return grounding facts.

> **ℹ️ Info**
>
A supplied `trigger` is a **patch**: only fields you send are applied; the rest keep the resolved defaults, including any server/tenant/bank override. Sending `{"trigger": {"tags_match": "all"}}` changes flat-tag matching when no `tag_groups` override applies, while leaving `mode`, `fact_types`, `exclude_mental_models`, and `refresh_after_consolidation` as they are. The one exception is the two refresh triggers, which stay mutually exclusive: setting `refresh_cron` clears `refresh_after_consolidation`, and vice versa.
Every [mental model trigger setting](./mental-models.md#trigger-settings) is accepted here — including `refresh_cron` for scheduled rebuilds instead of consolidation-driven ones, and `tag_groups` for compound tag scoping.

---

## Create a Folder

### Python

```python
# Create a folder (omit parent_id, or pass None, to create it at the root)
folder = client.create_page_folder(BANK_ID, name="Operations")

print(f"Folder ID: {folder.id}")
```

### Node.js

```javascript
// Create a folder (omit parentId, or pass null, to create it at the root)
const folder = await client.createPageFolder(BANK_ID, 'Operations');

console.log(`Folder ID: ${folder.id}`);
```

### CLI

```bash
# Create a folder (omit --parent-id to create it at the root)
memoranexus pages create-folder "$BANK_ID" "Operations"
```

### Go

```go
// Create a folder (leave ParentId unset to create it at the root)
folder, _, _ := client.PagesAPI.CreatePageFolder(ctx, kpBankID).
	CreateFolderRequest(memoranexus.CreateFolderRequest{Name: "Operations"}).
	Execute()

fmt.Printf("Folder ID: %s\n", folder.Id)
```

| Parameter | Type | Required | Description |
|---|---|---|---|
| `name` | string | Yes | Folder name |
| `parent_id` | string | No | Parent folder. Omit or pass `null` for the root. |

A `parent_id` that does not exist, or that points at a page rather than a folder, returns `400`.

---

## Read a Page

Returns the page rendered as a markdown document.

### Python

```python
# Read a page as a markdown document
document = client.get_page(BANK_ID, page.page_id)

print(document.type)      # "runbook" — from the type:runbook tag
print(document.body)      # the synthesized markdown body
print(document.markdown)  # YAML frontmatter + body
```

### Node.js

```javascript
// Read a page as a markdown document
const document = await client.getPage(BANK_ID, page.page_id);

console.log(document.type);      // "runbook" — from the type:runbook tag
console.log(document.body);      // the synthesized markdown body
console.log(document.markdown);  // YAML frontmatter + body
```

### CLI

```bash
# Read a page as a markdown document
memoranexus pages get-page "$BANK_ID" "$PAGE_ID"
```

### Go

```go
// Read a page as a markdown document
document, _, _ := client.PagesAPI.GetPage(ctx, kpBankID, page.PageId).Execute()

fmt.Println(document.Type)      // "runbook" — from the type:runbook tag
fmt.Println(document.GetBody()) // the synthesized markdown body
fmt.Println(document.Markdown)  // YAML frontmatter + body
```

```json
{
  "id": "kp-2e85...",
  "name": "Deploying the API",
  "type": "runbook",
  "description": "How is the API deployed?",
  "tags": ["ops"],
  "timestamp": "2026-08-03T09:12:44+00:00",
  "body": "# Deploying the API\n\n...",
  "markdown": "---\nid: \"kp-2e85...\"\ntype: \"runbook\"\n...\n---\n\n# Deploying the API\n\n..."
}
```

- `body` is the synthesized markdown body on its own. In current source it may be empty, while `markdown` can show `No content yet.` as a display placeholder.
- `markdown` is the full document: a YAML frontmatter block (`id`, `type`, `title`, `description`, `tags`, `timestamp`) followed by the body.
- `type` comes from a `type:<x>` tag and defaults to `page`. The `type:` tag is removed from the returned `tags`.

---

## Search Pages

Page search uses the configured backend. In current source, the PostgreSQL path can combine keyword and vector rankings with Reciprocal Rank Fusion, or use only one available/enabled path. The native keyword backend uses `ts_rank_cd`; do not assume every backend uses BM25 or the same search path. Other stores can rank differently. A returned `score` is a ranking signal for this query, not an accuracy guarantee.

### Python

```python
# Hybrid search (full-text + vector) over whole pages
results = client.search_pages(BANK_ID, q="how do we deploy", limit=5)

for hit in results.results:
    print(f"{hit.scores.final:.3f}  {hit.name}: {hit.snippet}")
```

### Node.js

```javascript
// Hybrid search (full-text + vector) over whole pages
const results = await client.searchPages(BANK_ID, 'how do we deploy', { limit: 5 });

for (const hit of results.results) {
    console.log(`${hit.scores.final.toFixed(3)}  ${hit.name}: ${hit.snippet}`);
}
```

### CLI

```bash
# Hybrid search (full-text + vector) over whole pages
memoranexus pages search "$BANK_ID" "how do we deploy" --limit 5
```

### Go

```go
// Hybrid search (full-text + vector) over whole pages
results, _, _ := client.PagesAPI.SearchPages(ctx, kpBankID).
	Q("how do we deploy").Limit(5).Execute()

for _, hit := range results.Results {
	fmt.Printf("%.3f  %s: %s\n", hit.Scores.Final, hit.Name, hit.Snippet)
}
```

```json
{
  "results": [
    {
      "id": "kp-2e85...",
      "name": "Deploying the API",
      "mental_model_id": "mm-77ab...",
      "snippet": "The API is deployed via ...",
      "scores": {
        "final": 0.98,
        "semantic": 0.61,
        "keyword": 0.4
      },
      "updated_at": "2026-08-03T09:12:44+00:00"
    }
  ],
  "total": 1
}
```

| Parameter | Type | Default | Description |
|---|---|---|---|
| `q` | string | — | Required. Search query (min length 1). |
| `limit` | int | `10` | Maximum results, 1–50. |
| `tags` | string[] | — | Filter page tags according to `tags_match`; `any` and `all` may also include untagged pages. See [Filter by Tags](#filter-by-tags). |
| `tags_match` | string | `any` | `any`, `all`, `any_strict`, `all_strict`, or `exact`. |
| `tag_groups` | string | — | JSON-encoded compound filter, same shape as recall's `tag_groups`. |
| `min_scores` | string | — | JSON-encoded score floors, same shape as recall's `min_scores`, e.g. `{"semantic":0.5}`. See [Score Floors](#score-floors). |

This searches whole pages. To search individual memories, use [recall](./recall.md).

### Score Floors

`scores.final` is a rank, not a match quality: the best page for a query always scores near 1.0, even when no page is about the query. To get an empty result for an unrelated query, set a floor with `min_scores`, the same way as in [recall](./recall.md):

- `semantic`: the lowest vector similarity (0–1) the vector search keeps.
- `keyword`: the lowest keyword (BM25) score the keyword search keeps. Its scale depends on the text search backend.

Each floor only drops results from its own half of the search. A page the other half found still comes back. So a semantic floor alone empties the result only when no page shares a word with the query either. Each hit carries a `scores` object named like recall's: `final` is the rank score results are ordered by, and `semantic` and `keyword` are the scores from each half (`null` when that half did not find it), so you can pick a floor from real queries. There is no `reranker` score: page search runs no reranker. Leave `min_scores` out to filter nothing.

### Python

```python
# Drop weak matches, so a query no page is about comes back empty
results = client.search_pages(BANK_ID, q="how do we deploy", min_scores={"semantic": 0.5})

for hit in results.results:
    print(f"{hit.name}: semantic={hit.scores.semantic} keyword={hit.scores.keyword}")
```

### Node.js

```javascript
// Drop weak matches, so a query no page is about comes back empty
const floored = await client.searchPages(BANK_ID, 'how do we deploy', { minScores: { semantic: 0.5 } });

for (const hit of floored.results) {
    console.log(`${hit.name}: semantic=${hit.scores.semantic} keyword=${hit.scores.keyword}`);
}
```

### CLI

```bash
# Drop weak matches, so a query no page is about comes back empty
memoranexus pages search "$BANK_ID" "how do we deploy" --min-scores '{"semantic":0.5}'
```

### Go

```go
// Drop weak matches, so a query no page is about comes back empty
floored, _, _ := client.PagesAPI.SearchPages(ctx, kpBankID).
	Q("how do we deploy").MinScores(`{"semantic":0.5}`).Execute()

for _, hit := range floored.Results {
	fmt.Printf("%s: semantic=%v keyword=%v\n", hit.Name, hit.Scores.GetSemantic(), hit.Scores.GetKeyword())
}
```

Page search runs no reranker, so `reranker` and `final` are refused with a 400. `GET /mental-models/search` takes the same `min_scores`.

### Filter by Tags

The tree and search take the same tag filters as [recall](./recall.md): `tags` with `tags_match` and/or a compound `tag_groups` expression (JSON-encoded in the query string, since both are `GET` requests). If both are provided they both constrain the results. It matches each page's own tags. The built-in path applies filters before ranking. An external store may rank candidates first and apply tag and authorization filters afterward, returning fewer than `limit`. With active query filters, the tree keeps matching pages plus their ancestor folders. A folder with no matching page under it is left out, because its name can reveal as much as its pages.

As in recall, `any` and `all` can also return **untagged** pages. With a non-empty `tags` filter, `any_strict`, `all_strict`, and `exact` exclude untagged pages. `exact` with empty tags instead matches untagged pages. These query filters do not replace caller authorization.

### Python

```python
# Narrow the tree and search to pages carrying a tag (recall's tags / tags_match / tag_groups)
tree = client.get_page_tree(BANK_ID, tags=["type:runbook"], tags_match="any_strict")
ops_hits = client.search_pages(BANK_ID, q="how do we deploy", tags=["ops"], tags_match="all_strict")
print(f"{len(tree.roots)} runbook roots, {len(ops_hits.results)} ops hits")

# Compound filters use tag_groups: here, runbooks that are not drafts
not_drafts = client.search_pages(
    BANK_ID,
    q="how do we deploy",
    tag_groups=[{"and": [{"tags": ["type:runbook"]}, {"not": {"tags": ["draft"]}}]}],
)
print(f"{len(not_drafts.results)} non-draft runbooks")
```

### Node.js

```javascript
// Narrow the tree and search to pages carrying a tag (recall's tags / tags_match / tag_groups)
const runbooks = await client.getPageTree(BANK_ID, { tags: ['type:runbook'], tagsMatch: 'any_strict' });
const opsHits = await client.searchPages(BANK_ID, 'how do we deploy', { tags: ['ops'], tagsMatch: 'all_strict' });
console.log(`${runbooks.roots.length} runbook roots, ${opsHits.results.length} ops hits`);

// Compound filters use tagGroups: here, runbooks that are not drafts
const notDrafts = await client.searchPages(BANK_ID, 'how do we deploy', {
    tagGroups: [{ and: [{ tags: ['type:runbook'] }, { not: { tags: ['draft'] } }] }],
});
console.log(`${notDrafts.results.length} non-draft runbooks`);
```

### CLI

```bash
# Narrow the tree and search to pages carrying a tag (recall's tags / tags_match / tag_groups)
memoranexus pages tree "$BANK_ID" --tags type:runbook --tags-match any_strict
memoranexus pages search "$BANK_ID" "how do we deploy" --tags ops --tags-match all_strict

# Compound filters use --tag-groups: here, runbooks that are not drafts
memoranexus pages search "$BANK_ID" "how do we deploy" \
    --tag-groups '[{"and":[{"tags":["type:runbook"]},{"not":{"tags":["draft"]}}]}]'
```

### Go

```go
// Narrow the tree and search to pages carrying a tag (recall's tags / tags_match / tag_groups)
runbooks, _, _ := client.PagesAPI.GetPageTree(ctx, kpBankID).
	Tags([]string{"type:runbook"}).TagsMatch("any_strict").Execute()
fmt.Printf("runbook roots: %d\n", len(runbooks.Roots))

// Compound filters use tag_groups, sent as one JSON-encoded query param
notDrafts, _, _ := client.PagesAPI.SearchPages(ctx, kpBankID).
	Q("how do we deploy").
	TagGroups(`[{"and":[{"tags":["type:runbook"]},{"not":{"tags":["draft"]}}]}]`).Execute()
fmt.Printf("non-draft hits: %d\n", len(notDrafts.Results))
```

---

## Update or Move a Node

One `PATCH` renames a node, moves it, and/or updates a page's options. Each field applies only when present in the body.

### Python

```python
# Rename a node, move it, and/or update a page's options.
# Changing source_query rebuilds the page against the new question.
client.update_page_node(
    BANK_ID,
    page.page_id,
    name="Deploying the API (v2)",
    tags=["ops", "type:runbook", "reviewed"],
)
```

### Node.js

```javascript
// Rename a node, move it, and/or update a page's options.
// Changing sourceQuery rebuilds the page against the new question.
await client.updatePageNode(BANK_ID, page.page_id, {
    name: 'Deploying the API (v2)',
    tags: ['ops', 'type:runbook', 'reviewed'],
});
```

### CLI

```bash
# Rename a node, move it, and/or update a page's options.
# Changing --source-query rebuilds the page against the new question.
memoranexus pages update "$BANK_ID" "$PAGE_ID" \
  --name "Deploying the API (v2)" \
  --tags ops,type:runbook,reviewed
```

### Go

```go
// Rename a node, move it, and/or update a page's options.
// Changing SourceQuery rebuilds the page against the new question.
client.PagesAPI.UpdatePageNode(ctx, kpBankID, page.PageId).
	UpdateNodeRequest(memoranexus.UpdateNodeRequest{
		Name: *memoranexus.NewNullableString(memoranexus.PtrString("Deploying the API (v2)")),
		Tags: []string{"ops", "type:runbook", "reviewed"},
	}).Execute()
```

| Parameter | Type | Applies to | Description |
|---|---|---|---|
| `name` | string | Both | New name |
| `parent_id` | string \| null | Both | New parent folder. Pass `null` explicitly to move to the root. |
| `source_query` | string | Pages | New question. The current API commits the update before submitting an async refresh; submission can fail. Check the node and background operations after an error before retrying. |
| `tags` | list | Pages | Replaces the page's tags, affecting [its source scope](#tags-are-a-filter). Pass `[]` to clear flat tags; separate `tag_groups` and authorization scopes still apply. A tags-only change does not schedule a refresh: trigger it explicitly when needed. |
| `max_tokens` | int | Pages | New content budget |
| `trigger` | object | Pages | Refresh settings applied as a patch. Without a `tag_groups` override, `{"tags_match": "all"}` retains flat tags while also allowing untagged memories. |

Sending an empty body returns `400`; an unknown node returns `404`. Renaming or moving a page so that its folder would hold two pages with the same name (case-insensitively) returns `409`, and nothing in the patch is applied. (Enforced on PostgreSQL only.)

---

## Delete a Node

Deletes a folder or page **and its entire subtree**. The mental models backing the deleted pages are removed too; source memories are not deleted by this operation. In current source, an unreadable root can appear missing (404); a visible folder containing pages outside the caller’s read or write scope can be rejected (403). Verify the target and authorization before deleting.

### Python

```python
# Delete a folder or page — deleting a folder removes its whole subtree
client.delete_page_node(BANK_ID, folder.id)
```

### Node.js

```javascript
// Delete a folder or page — deleting a folder removes its whole subtree
await client.deletePageNode(BANK_ID, folder.id);
```

### CLI

```bash
# Delete a folder or page — deleting a folder removes its whole subtree
memoranexus pages delete "$BANK_ID" "$FOLDER_ID" -y
```

### Go

```go
// Delete a folder or page — deleting a folder removes its whole subtree
client.PagesAPI.DeletePageNode(ctx, kpBankID, folder.Id).Execute()
```

```json
{"status": "deleted"}
```

---

## Export as a Markdown Bundle

Returns a portable markdown bundle of pages available within the caller's authorized scope: a nested `index.md`, one `<page-id>.md` per page, and a `<page-id>.log.md` refresh history for pages that have been rebuilt.

### Python

```python
# Export the bank's pages as a portable markdown bundle
bundle = client.export_pages(BANK_ID)

for file in bundle.files:
    print(file.path)  # index.md, <page-id>.md, <page-id>.log.md
```

### Node.js

```javascript
// Export the bank's pages as a portable markdown bundle
const bundle = await client.exportPages(BANK_ID);

for (const file of bundle.files) {
    console.log(file.path);  // index.md, <page-id>.md, <page-id>.log.md
}
```

### CLI

```bash
# Export the bank's pages as a portable markdown bundle
memoranexus pages export "$BANK_ID"
```

### Go

```go
// Export the bank's pages as a portable markdown bundle
bundle, _, _ := client.PagesAPI.ExportPages(ctx, kpBankID).Execute()

for _, file := range bundle.Files {
	fmt.Println(file.Path) // index.md, <page-id>.md, <page-id>.log.md
}
```

```json
{
  "files": [
    {"path": "index.md", "content": "---\ntype: \"index\"\n..."},
    {"path": "kp-2e85....md", "content": "---\nid: \"kp-2e85...\"\n..."},
    {"path": "kp-2e85....log.md", "content": "---\ntype: \"log\"\n..."}
  ]
}
```

> **💡 Mirror it to disk**
>
`memoranexus fs mount --bank my-bank` mirrors this bundle to a local directory. In current source a sync can overwrite same-path files or remove files previously mirrored but no longer present; the control directory can contain a plaintext bearer token. Without a directory argument, the selected path comes from `MEMORANEXUS_FS_DIR` or defaults to `./memoranexus-fs`. Verify the bank and directory first, use an empty isolated directory, and protect it. Local edits are not sent back and can be overwritten by a later refresh, including in `--writable` mode.
---

## Storage

| Table | Holds |
|---|---|
| `knowledge_pages` (named before the rename) | The tree: folders and pages, their names, parents, and ordering. A page row references its backing mental model; a folder row has none. |
| `mental_models` | The content: the document body, its source query, tags, token budget, trigger, and refresh history. |

The page layer owns only tree structure — everything about the content lives on the backing mental model, which is why every [mental model](./mental-models.md) capability applies to pages unchanged.

---

## Endpoint Summary

| Method | Path | Description |
|---|---|---|
| `GET` | `/pages/tree` | Nested folder/page tree with staleness |
| `POST` | `/pages/folders` | Create a folder |
| `POST` | `/pages` | Create a page (async first build) |
| `GET` | `/pages/{page_id}` | Read a page as markdown |
| `GET` | `/pages/search` | Search pages using the configured backend |
| `PATCH` | `/pages/nodes/{node_id}` | Rename, move, or reconfigure a node |
| `DELETE` | `/pages/nodes/{node_id}` | Delete a node and its subtree |
| `GET` | `/pages/export` | Export visible pages as markdown files |

The old `/knowledge-base/...` paths still work but are deprecated and will be removed in 2.x.
