---
sidebar_position: 2
---


# Retain: How MemoraNexus Stores Memories

When you call `retain()`, MemoraNexus transforms conversations and documents into structured, searchable memories that preserve meaning and context.

## What Retain Does

The diagram shows a fictional example with a working LLM and successful processing. Extraction, entity matching, and later retrieval can fail or be inaccurate, and model calls may incur charges. The configuration first created by `app.sh` uses LLM provider `none`; in that mode Retain defaults to text chunking without automatically extracting structured facts. For asynchronous writes, check the operation status: an accepted request does not mean processing has finished.

**Figure: What Retain Does.** An animated diagram on the docs site; its narration, step by step:

- **new facts**
  1. You can send content with optional context and a timestamp; this diagram shows one example.
  2. When retention succeeds, the document and chunks can support later retrieval; behavior depends on configuration.
  3. With a working LLM, extraction can identify facts and context. Extraction and embedding can fail or incur charges.
  4. This example finds two candidate entities. Matching depends on settings and may be incorrect.
  5. Entities can link related facts; matching may create duplicates or merge different entities.
  6. This example uses world facts and shows event and mention times; an event time is not always available.
  7. Entity, temporal, semantic, and causal links can be created when applicable; results depend on configuration and extraction.
  8. In this example retain finishes. If enabled and successful, consolidation may later create observations.
- **possible match, new name**
  1. Two months later, Bob mentions “Alice C.”
  2. In this example the new input is saved and split into chunks…
  3. …and processed with an available LLM. The example extracts a fact mentioning “Alice C.”
  4. This example matches by name and co-occurrence. A match is not proof of identity and can be wrong.
  5. In this example the mention is merged. Another configuration or input could create a separate entity or merge incorrectly.
  6. The example links the extracted fact to Alice Chen. Later retrieval depends on settings, results, and authorization.
  7. In this example an entity link connects the new fact to earlier facts.
  8. The example ends with one more linked fact; inspect actual results and possible identity errors.

---

## Rich Fact Extraction

MemoraNexus doesn't just store what was said — it captures **why**, **how**, and **what it means**.

### What Gets Captured

When you retain "Alice joined Google last spring and was thrilled about the research opportunities", MemoraNexus extracts:

**The core facts:**
- Alice joined Google
- This happened last spring

**The emotions and meaning:**
- She was thrilled
- It represented an important opportunity

**The reasoning:**
- She chose it for the research opportunities

This rich extraction means you can later ask "Why did Alice join Google?" and get a meaningful answer, not just "she joined Google."

### Preserving Context

Traditional systems fragment information:
- "Bob suggested Summer Vibes"
- "Alice wanted something unique"
- "They chose Beach Beats"

MemoraNexus preserves the full narrative:
- "Alice and Bob discussed naming their summer party playlist. Bob suggested 'Summer Vibes' because it's catchy, but Alice wanted something unique. They ultimately decided on 'Beach Beats' for its playful tone."

This means search results include the full context, not disconnected fragments.

---

## Two Types of Facts

Every fact is classified by **whose perspective it captures** — the agent that owns the bank, or the outside world:

| Type           | What it captures                                                              | Example |
|----------------|------------------------------------------------------------------------------|---------|
| **experience** | The bank's own agent acting, observing, or interacting — its first-person history | "I recommended Python to Alice" |
| **world**      | Facts about other people, places, things, and events                          | "Alice works at Google" |

The split is decided by **who is speaking**, not by grammar. A first-person statement is an `experience` only when the speaker *is* the bank's agent. The same words said by someone else are a `world` fact about that person:

- Agent's own log — "I patched the auth bug" → **experience** (the agent did it).
- A user talking to the agent — "I bought a Tesla" → **world** (a fact about the *user*, not the agent).

**Describe the speaker in each item's `context`** to steer this correctly. When retaining transcripts or third-party content, a context like *"Customer Maria is speaking"* ensures her first-person statements are stored as `world` facts about Maria rather than mistaken for the agent's own experiences. For the agent's own logs, a context like *"The assistant is speaking"* attributes its first-person statements to the agent as `experience` facts.

**Note:** When observations and automatic consolidation are enabled, the engine may schedule background consolidation after Retain. Scheduling does not prove that consolidation completed or produced an observation.

---

## Entity Recognition

MemoraNexus automatically identifies and tracks **entities** — the people, organizations, and concepts that matter.

### What Gets Recognized

- **People:** "Alice", "Dr. Smith", "Bob Chen"
- **Organizations:** "Google", "MIT", "OpenAI"
- **Places:** "Paris", "Central Park", "California"
- **Products & Concepts:** "Python", "TensorFlow", "machine learning"

### Entity Resolution

The same entity mentioned different ways gets unified through **fuzzy name matching**, reinforced by co-occurrence and temporal proximity:
- "Alice" + "Alice Chen" + "Alice C." → one person

Because resolution keys off name similarity, close variants merge automatically. Names that do not resemble each other (a nickname and an unrelated formal name, for example) are not unified on the name alone, though shared co-occurring entities can still link them.

**Why it matters:** You can ask "What do I know about Alice?" and get everything, even if she was mentioned as "Alice Chen" in some conversations.

Resolution is a judgement call, so it can go the other way too: on a bank with a lot of history, a short new name that resembles an existing entity — and that turns up alongside entities the existing one is already associated with — can be absorbed into it instead of becoming its own entity. If you see facts about a new person attached to an unrelated entity, [How entity resolution decides](configuration.md#how-entity-resolution-decides) explains what is being compared and which setting makes matching stricter.

### Context-Aware Disambiguation

If "Alice" appears with "Google" and "Stanford" multiple times, a new "Alice" mentioning those is likely the same person. MemoraNexus uses co-occurrence patterns to disambiguate common names.

### Entity Labels

You can define a controlled vocabulary of `key:value` classification labels (e.g. `pedagogy:scaffolding`, `engagement:active`) that are extracted at retain time and stored as entities. Because labels become entities, they automatically link related memories in the knowledge graph and improve both semantic and keyword retrieval. Labels can optionally also write to the memory unit's tags, enabling standard tag-based filtering during recall and reflect.

Unlike regular entities, label entities never merge by name similarity — distinct label values must stay distinct, so they resolve by exact match only and are excluded from fuzzy name matching altogether.

See [entity_labels in the bank config](api/memory-banks.md#entity-labels) for full configuration details.

---

## Building Connections

Memories aren't isolated — MemoraNexus creates a **knowledge graph** with four types of connections:

### Entity Connections

All facts mentioning the same entity are linked together.

**Enables:** "Tell me everything about Alice" → retrieves all Alice-related facts

### Time-Based Connections

Facts close in time are connected, with stronger links for closer dates.

**Enables:** "What else happened around then?" → finds contextually related events

### Meaning-Based Connections

Semantically similar facts are linked, even if they use different words.

**Enables:** "Tell me about similar topics" → finds thematically related information

### Causal Connections

Cause-effect relationships are explicitly tracked.

**Enables:** "Why did this happen?" → trace reasoning chains
**Example:** "Alice felt burned out" ← caused by ← "She worked 80-hour weeks"

---

## Understanding Time

MemoraNexus tracks **two temporal dimensions**:

### When It Happened

For events (meetings, trips, milestones), MemoraNexus records when they occurred.
- "Alice got married in June 2024" → occurred in June 2024

For general facts (preferences, characteristics), there's no specific occurrence time.
- "Alice prefers Python" → ongoing preference

### When You Learned It

MemoraNexus also tracks when you told it each fact.

**Why both?**

Imagine in January 2025, someone tells you "Alice got married in June 2024":
- **Historical queries** work: "What did Alice do in 2024?" → finds the marriage
- **Recency ranking** works: Recent mentions get priority in search
- **Temporal reasoning** works: "What happened before her marriage?" → finds earlier events

Without this distinction, old information would either be unsearchable by date or treated as irrelevant.

---

## Tagging Memories

Tags can filter results, including in a bank used by multiple users. Tags and bank IDs do not provide identity authentication or enforce authorization; configure and verify access controls on the server.

- **Item tags**: Tag individual memories with specific scopes
- **Document tags**: Apply tags to all items in a batch
- **Tag filtering**: Filter during recall/reflect by tags

See [Retain API](./api/retain.md) for code examples and [Recall API](./api/recall.md) for filtering options.

---

## Images and Files in Your Content

A lot of what a document actually says lives in its pictures: the screenshot of
the button an instruction refers to, the diagram holding an escalation path, the
chart that *is* the data. `content` accepts an ordered list of blocks so those sit
where they belong, instead of being summarised into a caption beforehand:

```json
{
  "content": [
    {"type": "text",  "text": "To reset the VPN, click the button shown:"},
    {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": "..."}},
    {"type": "text",  "text": "...then reconnect."}
  ]
}
```

A plain string still works exactly as before — nothing about text-only retain
changes.

The point is **position**. Extraction sends the text and the pictures together,
in order, so the model reads the screenshot beside the sentence that introduces
it. "Click the button shown below" is meaningless on its own; next to the
picture it becomes a fact that names the button.

### What comes back

Facts read naturally — `[image: image/png]` marks where an attachment was, never
a content hash — and each memory carries the attachments **it was drawn from**,
with a URL you can fetch:

```json
{
  "text": "The escalation path for a stuck sync begins by contacting Tier 3 Platform.",
  "attachments": [
    {"id": "c414cd0e204d", "kind": "image", "media_type": "image/png",
     "url": "/v1/default/banks/my-bank/attachments/c414cd0e204d"}
  ]
}
```

Facts that came from the prose have no `attachments`, even when the same document
is full of pictures. So an attachment shown next to a memory means the model
looked at it to produce that memory — it is evidence, not decoration.

An observation carries the attachments of the facts it was consolidated from, so
a screenshot still reaches you when recall or reflect answers from the
observation rather than the raw fact. Reflect's `based_on` (with
`include.facts`) returns each cited memory with its `attachments`, plus the
`document_id`, `chunk_id`, `tags` and `metadata` it was stored with.

### What to expect from charts and tables

An attachment carrying structured data is transcribed rather than summarised:
each row, bar or labelled value becomes its own fact, carrying its label, its
figure, and how it is drawn. A chart therefore produces many more memories than a
screenshot does — that is deliberate, since a summary of a twenty-bar chart keeps
three values and silently drops seventeen, and later questions ask about the ones
it dropped.

Very dense pages are still sampled rather than exhausted: a single extraction pass
over an infographic listing a hundred entries will capture a large share of them,
not all of them.

### Requirements

- A model that can read images. By default that is the bank's retain model, but
  it does not have to be: `MEMORANEXUS_API_VLM_MODEL` names a **vision slot** used
  only for the chunks that actually carry an attachment, leaving every text-only
  chunk on the retain LLM. So a bank whose documents are mostly prose can keep a
  cheap text model and pay for vision only where there is something to look at.
- If that model cannot read images — or if MemoraNexus cannot tell, which is the
  case for gateway backends serving mixed catalogues — the retain is refused
  with `422` rather than dropping the attachment silently. See
  [`MEMORANEXUS_API_VLM_VISION`](configuration.md#llm-provider).
- Batch retain (`MEMORANEXUS_API_RETAIN_BATCH_ENABLED`) cannot carry attachments,
  and also refuses with `422`.

This is different from [`POST /files/retain`](configuration.md#file-processing),
which converts a whole file to markdown as its **own** document. That is still the
right tool for a scanned report you want parsed — but it separates the file from
the prose that referred to it, which is exactly what inline attachments avoid.

For storage, size limits and accepted media types, see
[Inline attachments in retain](configuration.md#inline-attachments-in-retain).

---

## What You Get

After `retain()` completes:

- **Structured facts** that preserve meaning, emotions, and reasoning
- **Unified entities** that resolve different name variations
- **Knowledge graph** with entity, temporal, semantic, and causal links
- **Temporal grounding** for both historical and recency-based queries
- **Optional tags** for filtering during recall

All stored in your isolated **memory bank**, ready for `recall()` and `reflect()`.

---

## Cutting Conversations by Task

Before extraction, retain cuts a document into chunks of about 3,000 characters. On a conversation that cut can fall in the middle of a task: what was tried lands in one chunk and the verdict on it in the next, so no single memory holds the whole thread.

Set [`retain_chunking`](api/memory-banks.md#retain-chunking) to `scan` *(experimental)* and MemoraNexus reads the conversation first, then cuts it where one task ends and the next begins:

**Figure: Scan chunking: cut a conversation by task, not by size.** An animated diagram on the docs site; its narration, step by step:

- **fixed**
  1. With fixed chunking, retain cuts the text every ~3,000 characters, wherever that lands.
  2. The cuts fall in the middle of tasks: the fix and the user's verdict on it end up in different chunks.
  3. Each chunk is extracted on its own, so no call sees a whole task.
  4. The memories hold pieces of each thread. Which fix was right? Which change was shipped?
- **scan**
  1. With scan, MemoraNexus first writes a short outline: one line per turn.
  2. One LLM call reads the outline and says where each task starts.
  3. The conversation becomes one piece per task. Tiny pieces join a neighbour; huge ones are capped at 40k characters.
  4. Each piece goes through normal fact extraction as one chunk.
  5. Fewer memories, each holding a whole thread: what was tried, what worked, and the verdict.

Text that isn't a conversation is still cut by size. See [`retain_chunking`](api/memory-banks.md#retain-chunking) for how pieces are chosen and how to turn it on.

## Steering Extraction with a Mission

By default, `retain()` extracts all significant facts from the content. You can narrow this focus with a **retain mission** (`retain_mission`) — a plain-language description of what this bank should pay attention to.

```
e.g. Always include technical decisions, API design choices, and architectural trade-offs.
     Ignore meeting logistics, greetings, and social exchanges.
```

The mission is injected into the extraction prompt alongside the built-in rules — it steers the LLM without replacing the extraction logic. It works with the LLM-based extraction modes (`concise`, `verbose`, `verbatim`, `custom`) and is ignored in `chunks` mode.

For finer control, you can also change the **extraction mode**:

| Mode | When to use |
|------|-------------|
| `concise` *(default)* | General-purpose — selective, fast |
| `verbose` | When you need richer facts with full context and relationships |
| `custom` | When you want to write your own extraction rules entirely |
| `verbatim` | When you need the original chunk text preserved, with LLM-extracted metadata such as entities and dates |
| `chunks` | When you want to store chunks as-is with no LLM call or extracted metadata |

Set `retain_mission` and `retain_extraction_mode` via the [bank config API](api/memory-banks.md#retain-configuration), or with the [`MEMORANEXUS_API_RETAIN_MISSION`](configuration.md#retain) and [`MEMORANEXUS_API_RETAIN_EXTRACTION_MODE`](configuration.md#retain) environment variables.

### When a mission excludes everything in a document

A mission narrows what becomes a memory — and content that produces no facts produces no memories at all. A successfully processed document record may still exist, depending on storage settings, but `recall` and `reflect` do not directly search its source text as a memory when it has no memory units. Raw original text is not retained when `store_document_text` is disabled. Tightening a mission therefore trades away retrieval of the raw source, not just fact creation.

A successfully processed retain can finish with zero facts; check completion separately for asynchronous requests. These signals may help investigate when configured and available:

| Where | What to look for |
|-------|------------------|
| [`retain.completed` webhook](api/webhooks.md#retaincompleted) | `data.memory_unit_count: 0` |
| [Metrics](monitoring.md#retain-metrics) | `memoranexus.retain.documents.total{outcome="no_facts"}` |

You can inspect `memory_unit_count` through the documents API, within the caller’s authorized scope and pagination. A zero is a diagnostic signal, not proof about all related memories.

Extraction is not fully deterministic — a borderline document can yield facts on one run and none on the next. Treat a zero as "this document needs another pass" rather than as a permanent verdict.

Reprocessing requires saved original text. The current implementation queues forced re-extraction using replace mode, which can remove or replace the document’s existing memory units; results may differ and model calls may incur charges. Back up and verify recovery, confirm identity, authorization and exact bank/document IDs, and test in an isolated environment first. A successful response contains an operation ID, not completion; check operation status. If original-text storage was disabled or the text is unavailable, this route cannot reprocess that document. The following is an endpoint template, not a command to run against existing data:

```
POST /v1/default/banks/{bank_id}/documents/{document_id}/reprocess
```

---

## Observation Consolidation

When observations and automatic consolidation are enabled, a completed `retain()` can schedule **observation consolidation** in the background. This process may:

1. Analyze new facts against existing observations
2. Create new observations when patterns emerge
3. Refine existing observations with new evidence
4. Track which facts support each observation

Consolidation is asynchronous and may fail or be disabled. A synchronous Retain waits for its own processing; an asynchronous Retain only queues work. Neither response proves that later consolidation has completed.

See [Observations](./observations.md) for details on how consolidation works.

---

## Memory Defense and Source Provenance

### receipt_uri (optional)

Type: `string`.

The current public Retain `MemoryItem` does not declare `receipt_uri`, and this repository does not provide the previously described `security_events` store. An optional defense extension may populate `receipt_uri` in a `memory_defense.triggered` webhook; the value may be absent. It is not proof that a receipt was stored or verified.

### 422 — Memory Defense violation

With an enabled and configured Memory Defense extension, a synchronous Retain whose entire processed group is blocked can return 422 with a violation list. This historical example is illustrative: current violation fields are `index`, `detector`, and `message`; `severity` in the sample is not guaranteed:

```json
{
  "detail": {
    "violations": [
      { "index": 0, "detector": "prompt_injection", "severity": "high", "message": "..." }
    ]
  }
}
```

A successful synchronous response for a partially blocked group does not mean every item was retained. For asynchronous Retain the initial response is an acknowledgement; inspect operation status and configured audit or webhook outputs. Audit logging and webhook delivery depend on configuration and can be absent or fail; do not assume a `security_events` record exists.

See [Memory Defense](./memory-defense) for the full guide.

---

## Next Steps

- [**Observations**](./observations.md) — How knowledge is consolidated after retain
- [**Recall**](./retrieval.md) — How multi-strategy search retrieves relevant memories
- [**Reflect**](./reflect.md) — How the agentic loop uses observations
- [**Retain API**](./api/retain.md) — Code examples and parameters
