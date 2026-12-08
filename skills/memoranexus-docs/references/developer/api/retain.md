
# Ingest Data

> **🚨 Example data**
>
These excerpts use a fixed `my-bank` and document IDs. Reusing IDs may replace existing data. Use a disposable service and unique, authorized test IDs; excerpts omit the full scripts' guard and setup. The current complete examples leave the test bank in place rather than deleting it.
Store documents, conversations, and raw content in MemoraNexus to create searchable memories. With model extraction configured, the server can extract facts and entities. A fresh `app.sh` configuration defaults to LLM provider `none`: it stores text chunks without automatically extracting structured facts. Verify important model output.

When model extraction is enabled, **Retain** can analyze content, extract facts and entities, and build relationships. Behavior depends on the configured extraction mode and model.

{/* Import raw source files */}

> **ℹ️ How Retain Works**
>
Learn about fact extraction, entity resolution, and graph construction in the [Retain Architecture](../retain.md) guide.
> **💡 Prerequisites**
>
Make sure you've completed the [Quick Start](./quickstart.md) to install the client and start the server.
## Store a Document

A single retain call accepts one or more **items**. Each item is a piece of raw content — a conversation, a document, a note — that MemoraNexus will analyze and decompose into one or many memories. Document and chunk text are stored by default; facts extracted by an enabled model are also stored. Set `MEMORANEXUS_API_STORE_DOCUMENT_TEXT=false`, or the corresponding bank setting, to stop separately storing document and chunk text; append mode is then unavailable. This does not guarantee that raw text is absent from memories or attachments: chunks mode stores raw chunks as memory facts, and model-generated facts may also contain source text.

### Python

```python
client.retain(
    bank_id="my-bank",
    content="Alice works at Google as a software engineer"
)
```

### Node.js

```javascript
await client.retain('my-bank', 'Alice works at Google as a software engineer');
```

### CLI

```bash
memoranexus memory retain my-bank "Alice works at Google as a software engineer"
```

### Go

```go
_, _, basicErr := client.MemoryAPI.RetainMemories(ctx, "my-bank").
	RetainRequest(memoranexus.RetainRequest{
		Items: []memoranexus.MemoryItem{
			{Content: memoranexus.TextContent("Alice works at Google as a software engineer")},
		},
	}).Execute()
if basicErr != nil {
	log.Fatalf("Retain request failed: %v", basicErr)
}
```

### Retaining a Conversation

A full conversation should be retained as a single item. The LLM can parse any format — plain text, JSON, Markdown, or any structured representation — as long as it clearly conveys who said what and when. The example below uses a simple `Name (timestamp): text` format.

### Python

```python
# Retain an entire conversation as a single document.
# Format each message as "Name (timestamp): text" so the LLM can attribute
# facts to the right person and resolve temporal references across the thread.
conversation = "\n".join([
    "Alice (2024-03-15T09:00:00Z): Hi Bob! Did you end up going to the doctor last week?",
    "Bob (2024-03-15T09:01:00Z): Yes, finally. Turns out I have a mild peanut allergy.",
    "Alice (2024-03-15T09:02:00Z): Oh no! Are you okay?",
    "Bob (2024-03-15T09:03:00Z): Yeah, nothing serious. Just need to carry an antihistamine.",
    "Alice (2024-03-15T09:04:00Z): Good to know. We'll avoid peanuts at the team lunch.",
])

client.retain(
    bank_id="my-bank",
    content=conversation,
    context="team chat",
    timestamp="2024-03-15T09:04:00Z",
    document_id="chat-2024-03-15-alice-bob",
)
```

### Node.js

```javascript
// Retain an entire conversation as a single document.
// Format each message as "Name (timestamp): text" so the LLM can attribute
// facts to the right person and resolve temporal references across the thread.
const conversation = [
    'Alice (2024-03-15T09:00:00Z): Hi Bob! Did you end up going to the doctor last week?',
    'Bob (2024-03-15T09:01:00Z): Yes, finally. Turns out I have a mild peanut allergy.',
    'Alice (2024-03-15T09:02:00Z): Oh no! Are you okay?',
    'Bob (2024-03-15T09:03:00Z): Yeah, nothing serious. Just need to carry an antihistamine.',
    'Alice (2024-03-15T09:04:00Z): Good to know. We\'ll avoid peanuts at the team lunch.',
].join('\n');

await client.retain('my-bank', conversation, {
    context: 'team chat',
    timestamp: '2024-03-15T09:04:00Z',
    documentId: 'chat-2024-03-15-alice-bob',
});
```

### CLI

```bash
# Retain an entire conversation as a single document.
CONVERSATION="Alice (2024-03-15T09:00:00Z): Hi Bob! Did you end up going to the doctor last week?
Bob (2024-03-15T09:01:00Z): Yes, finally. Turns out I have a mild peanut allergy.
Alice (2024-03-15T09:02:00Z): Oh no! Are you okay?
Bob (2024-03-15T09:03:00Z): Yeah, nothing serious. Just need to carry an antihistamine.
Alice (2024-03-15T09:04:00Z): Good to know. We'll avoid peanuts at the team lunch."

memoranexus memory retain my-bank "$CONVERSATION" \
    --context "team chat" \
    --doc-id "chat-2024-03-15-alice-bob"
```

### Go

```go
// Retain an entire conversation as a single document.
conversation := "Alice (2024-03-15T09:00:00Z): Hi Bob! Did you end up going to the doctor last week?\n" +
	"Bob (2024-03-15T09:01:00Z): Yes, finally. Turns out I have a mild peanut allergy.\n" +
	"Alice (2024-03-15T09:02:00Z): Oh no! Are you okay?\n" +
	"Bob (2024-03-15T09:03:00Z): Yeah, nothing serious. Just need to carry an antihistamine.\n" +
	"Alice (2024-03-15T09:04:00Z): Good to know. We'll avoid peanuts at the team lunch."

docID := "chat-2024-03-15-alice-bob"
context_ := "team chat"
ts := "2024-03-15T09:04:00Z"
_, _, conversationErr := client.MemoryAPI.RetainMemories(ctx, "my-bank").
	RetainRequest(memoranexus.RetainRequest{
		Items: []memoranexus.MemoryItem{
			{
				Content:    memoranexus.TextContent(conversation),
				Context:    *memoranexus.NewNullableString(&context_),
				DocumentId: *memoranexus.NewNullableString(&docID),
				Timestamp: *memoranexus.NewNullableTimestamp(&memoranexus.Timestamp{
					String: &ts,
				}),
			},
		},
	}).Execute()
if conversationErr != nil {
	log.Fatalf("Retain request failed: %v", conversationErr)
}
```

When the conversation grows — a new message arrives — just retain again with the full updated content and the same `document_id`. The default replace mode updates the existing document and its memories; current implementations may reuse unchanged chunks. Check operation status and results rather than assuming every fact was extracted correctly.

---

## Parameters

### content

The content to store is required. The current HTTP API accepts a plain text string or an ordered list of supported content blocks; images require a compatible model and configuration. When model extraction is enabled, chunks can be sent to the LLM for fact extraction. Document and chunk text are also stored by default unless document-text storage is disabled. A single `content` value can produce many memories depending on how much information it contains.

### timestamp

When the event described in the content actually occurred. Three forms are accepted:

| Value | Behaviour |
|-------|-----------|
| Omitted / `null` | Defaults to the current time at ingestion. |
| ISO 8601 string (e.g. `"2024-01-15T10:30:00Z"`) | Uses the provided datetime. |
| `"unset"` | Leaves the content event time unspecified; other timestamps such as creation time may still exist. Use this for timeless material such as reference documents, books, or fictional content where no real event time exists. |

The timestamp is injected into the LLM fact-extraction prompt so the model can resolve relative temporal references in the content — for example, if the content says "last Monday", the model uses the provided timestamp as the anchor to pin down the actual date. When `"unset"` is passed the prompt shows `Event Date: Unknown`, allowing the model to correctly return `N/A` for the `when` field of every extracted fact. Providing a real timestamp also enables temporal recall queries like "What happened last spring?" to work correctly.

### context

A short label describing the source or situation — for example `"team meeting"`, `"slack"`, or `"support ticket"`. It is injected directly into the LLM prompt, so it actively shapes how facts are extracted. The same sentence can mean something very different depending on context: "the project was terminated" in a `"performance review"` context versus a `"product roadmap"` context produces different memories.

Providing context consistently is one of the highest-leverage things you can do to improve memory quality.

### Python

```python
client.retain(
    bank_id="my-bank",
    content="Alice got promoted to senior engineer",
    context="career update",
    timestamp="2024-03-15T10:00:00Z"
)
```

### Node.js

```javascript
await client.retain('my-bank', 'Alice got promoted to senior engineer', {
    context: 'career update',
    timestamp: '2024-03-15T10:00:00Z'
});
```

### CLI

```bash
memoranexus memory retain my-bank "Alice got promoted" \
    --context "career update"
```

### Go

```go
ctxLabel := "career update"
ts2 := "2024-03-15T10:00:00Z"
_, _, contextErr := client.MemoryAPI.RetainMemories(ctx, "my-bank").
	RetainRequest(memoranexus.RetainRequest{
		Items: []memoranexus.MemoryItem{
			{
				Content: memoranexus.TextContent("Alice got promoted to senior engineer"),
				Context: *memoranexus.NewNullableString(&ctxLabel),
				Timestamp: *memoranexus.NewNullableTimestamp(&memoranexus.Timestamp{
					String: &ts2,
				}),
			},
		},
	}).Execute()
if contextErr != nil {
	log.Fatalf("Retain request failed: %v", contextErr)
}
```

### metadata

Arbitrary key-value string pairs that provide context about this item. For example: `{"source": "slack", "channel": "engineering", "thread_id": "T123"}`. Metadata is included in the fact extraction prompt, so the LLM can use it as additional context when extracting facts — for instance, knowing the document title or source can improve accuracy. It can be stored with extracted facts and may be returned for some recalled results, but metadata may be absent or `null`, especially for derived observations; clients must handle that case.

For the current HTTP `MemoryItem`, metadata must be a string-to-string object or `null` for the entire field. Do not send `null` or numbers as individual values: validation rejects them. Omit an unwanted key or explicitly send a string; file-upload metadata uses a separate request model.

### document_id

A caller-supplied string that groups one or more items under a logical document. This field is the key to making retain **idempotent**.

With `document_id`, the default replace mode updates the existing document and associated memories to reflect the submitted content. Eligible unchanged chunks or facts may be reused; changed or removed content can replace prior facts. Only reuse IDs for documents you are authorized to update.

If you omit `document_id`, MemoraNexus assigns a random UUID, so re-ingesting the same content will create duplicate memories. How items without a `document_id` are grouped depends on the rest of the request:

| Request | Result |
|---------|--------|
| No item has a `document_id` | Within each strategy group, items go into **one** new document. A request too large for one pass (over `MEMORANEXUS_API_RETAIN_BATCH_TOKENS`) is split into parts, and each part becomes its own document. |
| Some items have a `document_id`, others don't | Within a strategy group, each item without one becomes its **own** new document. It is never folded into another item's document, so replacing or deleting that document leaves it alone. |
| Items share the same `document_id` | Within one strategy group, a synchronous batch can fold items into one document in request order, subject to splitting. The queued async path rejects duplicate IDs within a group. Different strategy groups do not guarantee a merge; the same ID can be updated by more than one group. |

An item with an attachment always gets its own document when it has no `document_id`, so it counts as an item *with* one in the table above.

To keep items separate, give each one a distinct `document_id`. To fold items into one document, use a synchronous batch in one strategy group with the same ID and verify splitting and deployed-version behavior.

### update_mode

Controls how MemoraNexus handles an existing document when you retain with a `document_id` that already exists.

| Value | Behaviour |
|-------|-----------|
| `"replace"` *(default)* | Updates the same-ID document and associated memories using the new content. Eligible unchanged chunks or facts may be reused; prior facts are not guaranteed to remain. |
| `"append"` | Concatenates the new content onto the existing document text and reprocesses the combined document. When eligible, delta retain can reuse unchanged chunks; boundary changes, configuration or other conditions may cause additional extraction. |

Append mode requires a `document_id` — without one there is no existing document to append to.

**When to use append**: Use `"append"` for content that grows incrementally — for example, a log file, a journal, or a chat transcript where you receive new messages one at a time. Instead of re-sending the entire history on each update, send only the new content with `update_mode: "append"` and MemoraNexus will efficiently merge it with what it already has.

```json
{
  "items": [
    {
      "content": "New entry to add to the existing document.",
      "document_id": "my-growing-doc",
      "update_mode": "append"
    }
  ]
}
```

### entities

A list of entities you want to guarantee are recognized, merged with any entities the LLM extracts automatically. Each entry has a `text` field (the entity name) and an optional `type` (e.g., `"PERSON"`, `"ORG"`, `"CONCEPT"` — defaults to `"CONCEPT"` if omitted).

Use this when you know certain entities are important but the LLM might miss them or refer to them inconsistently across different parts of the content. Providing entities explicitly ensures they are always linked in the knowledge graph.

### resolve_entities

By default the names you pass in `entities` are **resolved** against the entities already in the bank: a name close to an existing one may be matched onto it rather than creating its own entity, based on name similarity plus how strongly it co-occurs with the other names in the same item. That is usually what you want — it is how `Dr. Waller` and `Dr Waller` end up as one entity instead of two.

Set `resolve_entities: false` when the names you are passing are authoritative and must be stored exactly as written. An existing entity is then reused only when its name matches case-insensitively, any other name creates a new entity, and your names are never merged with each other (`Alice` and `Alice Smith` stay two entities).

This applies **only to the entities you supply**. Auto-extracted entities are always resolved, because they are the extractor's guess at a name rather than yours — turning resolution off for them would fill the bank with near-duplicate entities.

The same flag exists on [editing a memory](./memories.md#resolving-entity-names), where it matters most: a correction you type by hand is exactly the case where a similar existing entity should not win.

### tags and document_tags

Tags let recall requests filter memories by their labels. For a non-empty tag filter, the default `tags_match: "any"` includes untagged memories as well as matching memories; strict modes can exclude untagged memories. An empty tag list has mode-specific behavior and `all_strict` with no tags is unfiltered. Without `tag_groups`, the default `any` mode and no tags leave recall unfiltered; explicit `exact` with no tags selects only untagged memories. Tags are a retrieval filter, not an authorization boundary: enforce access controls separately when a bank serves multiple users or sessions.

Use consistent naming patterns to keep tag filtering predictable. Common conventions: `user:<id>` for per-user scoping, `session:<id>` for session isolation, `room:<id>` for chat rooms, `topic:<name>` for category filtering. The bank also exposes a list-tags endpoint that returns all tags with their memory counts, useful for UI autocomplete or wildcard expansion.

See [Recall API](./recall.md#tags) for filtering by tags during retrieval.

### observation_scopes

Controls which [observations](../observations.md) this memory contributes to during consolidation. Each requested scope runs a consolidation pass. It may create or update observations, or produce none; existing matches may carry additional tags.

> **ℹ️ Scope isolation**
>
For a tagged scope, consolidation searches existing observations using `all_strict`: observations must contain every scope tag and untagged observations are excluded, but observations with additional tags can also match. An untagged scope uses an unfiltered search. Scope labels are not an authorization boundary; use separate banks and access controls when strict isolation is required.
The examples below use a lesson transcript retained with `tags: ["student:alice", "teacher:bob", "session-id:s1"]`. They show requested scopes, not guaranteed observations or answers.

#### combined *(default)*

One consolidation pass uses the full tag set as its requested scope. Existing matches may carry additional tags.

- Requested scopes: `["student:alice", "teacher:bob", "session-id:s1"]`
- A separate scope for `student:alice` alone is not created by this mode; retrieval can still match observations based on the query and filters.
- A separate scope for `teacher:bob` alone is not created by this mode.
- The combined scope contains all three labels; whether it is returned depends on the actual query and filters.

**Use when** the memory is meaningful only as a whole and you never need to query any single tag in isolation.

#### shared

One consolidation pass over a single global, **untagged** scope. The memory's own tags are ignored for observation scoping (they stay on the source facts for recall filtering), so memories with different tags may be organized together within the same untagged scope.

- Scope created: an untagged scope (`[]`); the number of resulting observations is not guaranteed.
- With non-empty tags, non-strict modes may include untagged observations; strict modes exclude them. An empty tag list has mode-specific behavior.
- If each session has a unique `session-id:…`, `combined` and `per_tag` request additional scopes; `shared` uses one global scope where content from different sessions may be consolidated together.

**Use when** your tags are per-call provenance (e.g. session ids) that you want for recall filtering and debugging but not as a consolidation boundary — keep the tag on `tags` and set `observation_scopes: "shared"`. Documents already retained without it can be moved in place with a [document PATCH](../observations.md#changing-scopes).

> **🚨 `shared` vs `[[]]` vs `[]`**
>
`shared` is equivalent to the explicit scope `[[]]` — a list containing one empty scope. Do **not** confuse it with `[]` (an empty list), which declares *zero* scopes and silently falls back to `combined`.
#### per_tag

One consolidation pass per individual tag. Each tag is processed as its own scope; whether an existing observation matches depends on the configured matching behavior.

- Requested scopes: `["student:alice"]` · `["teacher:bob"]` · `["session-id:s1"]`
- These scopes may help explore questions about Alice, Bob or session s1; results depend on actual memories, consolidation and query filters.
- This mode does not request separate `["student:alice", "teacher:bob"]` or `["teacher:bob", "session-id:s1"]` scopes. Existing observations with additional tags may still match.

**Use when** content involves multiple tags that each represent an independent subject — the most common choice for multi-party content like conversations, lessons, or support sessions.

#### all_combinations

One pass per subset of tags — singles, pairs, triples, and so on. For 3 tags that is 7 passes; additional passes may increase model cost.

- Requested scopes: all `"per_tag"` scopes above, plus `["student:alice", "teacher:bob"]` · `["student:alice", "session-id:s1"]` · `["teacher:bob", "session-id:s1"]` · `["student:alice", "teacher:bob", "session-id:s1"]`
- These scopes may help explore the questions above, including Alice's performance with Bob; they do not guarantee a matching observation or answer.

**Use when** you need observations at every granularity — per tag, per pair, per group.

#### custom

Pass an explicit list of tag sets. Each inner list is one scope.

```json
[["student:alice"], ["teacher:bob"], ["teacher:bob", "session-id:s1"]]
```

- The requested scopes are those three sets. They may help with questions about Alice, Bob and session s1, but do not guarantee a result.
- No separate `["session-id:s1"]` scope is requested; an existing observation carrying additional tags may still match.

**Use when** you know exactly which combinations are meaningful and want to avoid unnecessary passes.

#### Tag globs in custom scopes

A tag containing `*` is a glob, matched against the memory's own tags: `topic:*` stands for whatever `topic:` tags the memory carries. This lets you scope by a tag whose value you don't know when you send the request — typically one added by an [entity label](./memory-banks.md#entity-labels) with `tag: true` during extraction.

With a memory tagged `["topic:billing", "user:alice", "source:agent-a", "session:7"]`:

| `observation_scopes` | Requested scopes |
|---|---|
| `[["topic:*"]]` | `["topic:billing"]` |
| `[["topic:*", "user:*"]]` | `["topic:billing", "user:alice"]` |
| `[["topic:*"], ["user:*"]]` | `["topic:billing"]` · `["user:alice"]` |
| `[["topic:*", "team:x"]]` | `["team:x", "topic:billing"]` |

- A glob matching several tags puts all of them in the scope.
- A scope whose globs match nothing is skipped. If every scope is skipped, the memory falls back to `combined` — it never becomes untagged.
- Tags the scope leaves out (`source:`, `session:` above) stay on the memory for recall filtering; they just don't split observations. Memories about the same topic from different agents or sessions may therefore be consolidated together; batching and cost depend on the data and configuration.

> **🚨 Tags left out of the scope are not on the observation**
>
With `[["topic:*"]]`, Alice's and Bob's billing facts build one observation tagged only `topic:billing`. A recall filtered to `user:alice` won't match it, and anyone who can see `topic:billing` reads both. Add `user:*` to the scope to keep users apart.
#### Bank default

When an item sends no `observation_scopes`, the bank's [`default_observation_scopes`](./memory-banks.md#default_observation_scopes) applies (`combined` unless set). It accepts any value above, so `[["topic:*"]]` there groups every client's memories by topic without changing any client. The default is stored on each memory at retain, so changing it later doesn't re-scope memories already retained (reprocessing a document applies the current default) — move them with a [document PATCH](../observations.md#changing-scopes).

### Response

The synchronous retain response includes:

- `success` — whether the operation completed without errors
- `bank_id` — the memory bank that received the content
- `items_count` — number of items processed
- `async` — whether processing ran asynchronously
- `usage` — token usage for the LLM calls (`input_tokens`, `output_tokens`, `total_tokens`), only present for synchronous operations

---

## Batch Ingestion

Multiple items can be submitted in a single request. Batch ingestion is the recommended approach — it reduces network overhead and lets MemoraNexus optimize extraction across related content.

### Python

```python
client.retain_batch(
    bank_id="my-bank",
    items=[
        {"content": "Alice works at Google", "context": "career", "document_id": "conversation_001_msg_1"},
        {"content": "Bob is a data scientist at Meta", "context": "career", "document_id": "conversation_001_msg_2"},
        {"content": "Alice and Bob are friends", "context": "relationship", "document_id": "conversation_001_msg_3"}
    ]
)
```

### Node.js

```javascript
await client.retainBatch('my-bank', [
    { content: 'Alice works at Google', context: 'career', document_id: 'conversation_001_msg_1' },
    { content: 'Bob is a data scientist at Meta', context: 'career', document_id: 'conversation_001_msg_2' },
    { content: 'Alice and Bob are friends', context: 'relationship', document_id: 'conversation_001_msg_3' }
]);
```

### CLI

```bash
# Batch ingestion via individual retain calls (CLI processes items one at a time)
memoranexus memory retain my-bank "Alice works at Google" \
    --context "career" --doc-id "conversation_001_msg_1"
memoranexus memory retain my-bank "Bob is a data scientist at Meta" \
    --context "career" --doc-id "conversation_001_msg_2"
memoranexus memory retain my-bank "Alice and Bob are friends" \
    --context "relationship" --doc-id "conversation_001_msg_3"
```

### Go

```go
doc1 := "conversation_001_msg_1"
doc2 := "conversation_001_msg_2"
doc3 := "conversation_001_msg_3"
ctx1 := "career"
ctx2 := "relationship"
_, _, batchErr := client.MemoryAPI.RetainMemories(ctx, "my-bank").
	RetainRequest(memoranexus.RetainRequest{
		Items: []memoranexus.MemoryItem{
			{Content: memoranexus.TextContent("Alice works at Google"), Context: *memoranexus.NewNullableString(&ctx1), DocumentId: *memoranexus.NewNullableString(&doc1)},
			{Content: memoranexus.TextContent("Bob is a data scientist at Meta"), Context: *memoranexus.NewNullableString(&ctx1), DocumentId: *memoranexus.NewNullableString(&doc2)},
			{Content: memoranexus.TextContent("Alice and Bob are friends"), Context: *memoranexus.NewNullableString(&ctx2), DocumentId: *memoranexus.NewNullableString(&doc3)},
		},
	}).Execute()
if batchErr != nil {
	log.Fatalf("Retain request failed: %v", batchErr)
}
```

---

## Files

Upload files directly — MemoraNexus converts them to text and extracts memories automatically. File processing always runs asynchronously and returns operation IDs for tracking.

**Supported formats:** PDF, DOCX, DOC, PPTX, PPT, XLSX, XLS, images (JPG, PNG, GIF, etc. — OCR support depends on the configured parser), audio (MP3, WAV, FLAC, etc. — transcription), HTML, and plain text formats (TXT, MD, CSV, JSON, YAML, etc.)

### Python

```python
# Upload files and retain their contents as memories.
# Supports: PDF, DOCX, PPTX, XLSX, images (OCR), audio (transcription), and text formats.
# Pass file paths — the client reads and uploads them automatically.
result = client.retain_files(
    bank_id="my-bank",
    files=[EXAMPLES_DIR / "sample.pdf"],
    context="quarterly report",
)
print(result.operation_ids)  # Track processing via the operations endpoint
```

### Node.js

```javascript
// Upload files and retain their contents as memories.
// Supports: PDF, DOCX, PPTX, XLSX, images (OCR), audio (transcription), and text formats.
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const __dirname = dirname(fileURLToPath(import.meta.url));
const pdfBytes = readFileSync(join(__dirname, 'sample.pdf'));
const result = await client.retainFiles('my-bank', [
    new File([pdfBytes], 'sample.pdf'),
], { context: 'quarterly report' });
console.log(result.operation_ids);  // Track processing via the operations endpoint
```

### CLI

```bash
# Set SAMPLE_FILE to a synthetic file safe to upload.
memoranexus memory retain-files my-bank "$SAMPLE_FILE"

# Set TEST_DOCUMENTS_DIR to a directory containing only test files.
memoranexus memory retain-files my-bank "$TEST_DOCUMENTS_DIR/"

# Alternative: queue that test directory for background processing.
# memoranexus memory retain-files my-bank "$TEST_DOCUMENTS_DIR/" --async
```

### Go

```go
// Open a file and upload it — MemoraNexus converts it to text and extracts memories.
// Supports: PDF, DOCX, PPTX, XLSX, images (OCR), audio (transcription), and text formats.
f, err := os.Open("../../memoranexus-docs/examples/api/sample.pdf")
if err != nil {
	log.Fatalf("Failed to open file: %v", err)
}
defer f.Close()

fileResp, _, uploadErr := client.FilesAPI.FileRetain(ctx, "my-bank").
	Files([]*os.File{f}).
	Request(`{"files_metadata": [{"context": "quarterly report"}]}`).
	Execute()
if uploadErr != nil {
	log.Fatalf("File retain request failed: %v", uploadErr)
}
if fileResp == nil {
	log.Fatal("File retain returned no response")
}
fmt.Println("Operation IDs:", fileResp.GetOperationIds()) // Check conversion and subsequent retain operations.
```

The file retain endpoint always returns asynchronously. The response contains a conversion operation ID for each uploaded file, which you can inspect via `GET /v1/default/banks/{bank_id}/operations`. Conversion completion does not mean the memory is ready: it submits a separate retain operation. Check the later operation and document result as well.

By default, upload up to 10 files per request (100 MB total); both limits are configurable. Each file becomes a separate document with optional per-file metadata:

### Python

```python
# Upload multiple files with per-file metadata (up to 10 files per batch).
# Each file gets its own context, document_id, and tags.
result = client.retain_files(
    bank_id="my-bank",
    files=[
        EXAMPLES_DIR / "sample.pdf",
        EXAMPLES_DIR / "sample.pdf",  # Replace with a second file path
    ],
    files_metadata=[
        {"context": "quarterly report", "document_id": "q1-report", "tags": ["project:alpha"]},
        {"context": "meeting notes", "document_id": "q1-notes", "tags": ["project:alpha"]},
    ],
)
print(result.operation_ids)  # One operation ID per file
```

### Node.js

```javascript
// Upload multiple files with per-file metadata (up to 10 files per request)
const batchResult = await client.retainFiles('my-bank', [
    new File([pdfBytes], 'report.pdf'),
    new File([pdfBytes], 'notes.pdf'),
], {
    filesMetadata: [
        { context: 'quarterly report', document_id: 'q1-report', tags: ['project:alpha'] },
        { context: 'meeting notes', document_id: 'q1-notes', tags: ['project:alpha'] },
    ]
});
console.log(batchResult.operation_ids);  // One operation ID per file
```

### CLI

```bash
# Set SAMPLE_FILE to a synthetic file safe to upload.
memoranexus memory retain-files my-bank "$SAMPLE_FILE"

# Set TEST_DOCUMENTS_DIR to a directory containing only test files.
memoranexus memory retain-files my-bank "$TEST_DOCUMENTS_DIR/"

# Alternative: queue that test directory for background processing.
# memoranexus memory retain-files my-bank "$TEST_DOCUMENTS_DIR/" --async
```

### Go

```go
// Open a file and upload it — MemoraNexus converts it to text and extracts memories.
// Supports: PDF, DOCX, PPTX, XLSX, images (OCR), audio (transcription), and text formats.
f, err := os.Open("../../memoranexus-docs/examples/api/sample.pdf")
if err != nil {
	log.Fatalf("Failed to open file: %v", err)
}
defer f.Close()

fileResp, _, uploadErr := client.FilesAPI.FileRetain(ctx, "my-bank").
	Files([]*os.File{f}).
	Request(`{"files_metadata": [{"context": "quarterly report"}]}`).
	Execute()
if uploadErr != nil {
	log.Fatalf("File retain request failed: %v", uploadErr)
}
if fileResp == nil {
	log.Fatal("File retain returned no response")
}
fmt.Println("Operation IDs:", fileResp.GetOperationIds()) // Check conversion and subsequent retain operations.
```

> **ℹ️ File Storage**
>
File bytes are stored server-side during processing (PostgreSQL by default, or a configured S3/GCS/Azure backend). Configure storage via `MEMORANEXUS_API_FILE_STORAGE_TYPE`. By default, the server attempts to delete the original file bytes after successful conversion and retain submission; failed conversion or deletion may leave them stored. `MEMORANEXUS_API_FILE_DELETE_AFTER_RETAIN=false` disables that cleanup. External parser retention follows its own policy. This is separate from document-text storage. See [Configuration](../configuration.md#file-processing) for details.
---

## Async Ingestion

For large batches, use async ingestion to avoid blocking your application:

### Python

```python
# Start async ingestion (returns immediately)
result = client.retain_batch(
    bank_id="my-bank",
    items=[
        {"content": "Large batch item 1", "document_id": "large-doc-1"},
        {"content": "Large batch item 2", "document_id": "large-doc-2"},
    ],
    retain_async=True
)

# Check if it was processed asynchronously
print(result.var_async)  # True
```

### Node.js

```javascript
// Start async ingestion (returns immediately)
await client.retainBatch('my-bank', [
    { content: 'Large batch item 1', document_id: 'large-doc-1' },
    { content: 'Large batch item 2', document_id: 'large-doc-2' },
], {
    async: true
});
```

### CLI

```bash
memoranexus memory retain my-bank "Meeting notes" --async
```

### Go

```go
// Start async ingestion (returns immediately)
asyncTrue := true
largeDoc1 := "large-doc-1"
largeDoc2 := "large-doc-2"
retainResp, _, asyncErr := client.MemoryAPI.RetainMemories(ctx, "my-bank").
	RetainRequest(memoranexus.RetainRequest{
		Items: []memoranexus.MemoryItem{
			{Content: memoranexus.TextContent("Large batch item 1"), DocumentId: *memoranexus.NewNullableString(&largeDoc1)},
			{Content: memoranexus.TextContent("Large batch item 2"), DocumentId: *memoranexus.NewNullableString(&largeDoc2)},
		},
		Async: &asyncTrue,
	}).Execute()

if asyncErr != nil {
	log.Fatalf("Async retain request failed: %v", asyncErr)
}
if retainResp == nil {
	log.Fatal("Async retain returned no response")
}
// The request may still be processing; check its operation status.
fmt.Println("Async:", retainResp.GetAsync())
```

When `async: true`, the call returns immediately with an `operation_id`. If items use different retain strategies, `operation_ids` contains the operations for all groups and `operation_id` is the first one for compatibility. Processing runs in the background via the worker service. No `usage` metrics are returned for async operations.

### Safe Retries with `operation_id`

If an async retain response is lost or times out, you can't tell whether the operation was created. Retrying blindly risks enqueuing the same work twice — duplicate extraction, embeddings, and provider spend.

Supply your own `operation_id` (any UUID) to make retries safe:

```json
{
  "items": [{ "content": "Alice works at Google", "document_id": "conv_123" }],
  "async": true,
  "operation_id": "3f2b8c1a-9d4e-4a7b-9c2f-1e6d5a4b3c2d"
}
```

- While the operation record exists, retry the same request with the same `operation_id`; a same-bank `batch_retain` replay returns the existing operation and does not enqueue new work. The server does not compare request bodies: changing content while reusing that ID still returns the old operation, so the changed content is not submitted.
- Reusing an ID belonging to another bank or operation type returns HTTP `409`. If the old operation record is no longer retained, the same ID may create new work.
- Omitting `operation_id` keeps the default behavior — each request creates a new operation.
- Generate the id **before** you send the request and reuse it across retries. `operation_id` is ignored for synchronous retain. For an async request with a caller-supplied ID, all item `strategy` fields must be omitted or `null`, or all must carry the same explicit value; an omitted field and an explicit value form different groups even if the default resolves to that value.

### Lower Costs with Provider Batch APIs {#cut-costs-50-with-provider-batch-apis}

Async retain can use a compatible provider Batch API for fact extraction. Historical examples cite discounts of 50% and processing windows up to 24 hours for OpenAI, Groq, and Gemini; verify current availability, pricing, and timing with your provider.

```bash
export MEMORANEXUS_API_RETAIN_BATCH_ENABLED=true
```

With this server option enabled, the current HTTP Retain endpoint rejects synchronous requests with HTTP 400; use `async: true`.

MemoraNexus submits fact extraction calls as a batch job to the provider, polls for completion, and processes results automatically. No changes to your API calls are needed.

> **📝 Note**
>
Batch API cost savings require `async=true` in your retain request and a compatible provider (OpenAI, Groq, or Gemini).
