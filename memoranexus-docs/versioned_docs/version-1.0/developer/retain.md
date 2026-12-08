---
sidebar_position: 2
---

import Figure from '@site/src/components/Figure';
import retainFigure from '@site/figures/retain.json';

# Retain: How MemoraNexus Stores Memories

> **Historical documentation:** Versions 1.0 and 1.1 share this earlier page. The clarifications below describe the current repository and do not establish either historical release’s behavior. Check the code and settings of the version you deploy.

Depending on the effective configuration, `retain()` can transform conversations and documents into searchable memories. Model extraction, entity matching and retrieval can be incomplete or inaccurate, and model calls may incur charges.

## What Retain Does

The diagram is a fictional example with a working LLM and successful processing. The configuration first created by `app.sh` uses LLM provider `none`; Retain then defaults to text chunks without automatically extracting structured facts. A queued asynchronous request is not proof of completion; check its operation status.

The literal `my-bank`, document and attachment IDs below are examples, not permissions. Before any write or reprocessing, use an isolated deployment and a unique authorized test bank and confirm the caller’s identity and access. Bank IDs and tags do not themselves enforce access control.

<Figure doc={retainFigure} />

---

## Rich Fact Extraction

With a suitable configured model, MemoraNexus can try to extract **why**, **how**, and **what it means** as well as what was said. Results are probabilistic; verify them against the source.

### What Gets Captured

For the fictional text "Alice joined Google last spring and was thrilled about the research opportunities", a model might extract:

**The core facts:**
- Alice joined Google
- This happened last spring

**The emotions and meaning:**
- She was thrilled
- It represented an important opportunity

**The reasoning:**
- A possible connection to the research opportunities (the source does not explicitly establish her decision process)

A later answer may use these extracted facts, but neither the inference nor a correct answer is guaranteed; check the source and evidence.

### Preserving Context

An illustrative system might fragment information:
- "Bob suggested Summer Vibes"
- "Alice wanted something unique"
- "They chose Beach Beats"

A configured extractor might instead retain a fuller narrative:
- "Alice and Bob discussed naming their summer party playlist. Bob suggested 'Summer Vibes' because it's catchy, but Alice wanted something unique. They ultimately decided on 'Beach Beats' for its playful tone."

Search results can still be incomplete or truncated; verify their context.

---

## Two Types of Facts

Extracted facts may be classified by **whose perspective they capture** — the agent associated with the bank, or the outside world:

| Type           | What it captures                                                              | Example |
|----------------|------------------------------------------------------------------------------|---------|
| **experience** | The bank's own agent acting, observing, or interacting — its first-person history | "I recommended Python to Alice" |
| **world**      | Facts about other people, places, things, and events                          | "Alice works at Google" |

The extraction prompt considers **who is speaking**, not grammar alone; the model can still misclassify. A first-person statement is an `experience` only when the speaker *is* the bank's agent. The same words said by someone else are a `world` fact about that person:

- Agent's own log — "I patched the auth bug" → **experience** (the agent did it).
- A user talking to the agent — "I bought a Tesla" → **world** (a fact about the *user*, not the agent).

**Describe the speaker in each item's `context`** to steer this correctly. When retaining transcripts or third-party content, a context like *"Customer Maria is speaking"* can help the model classify her statements as `world` facts instead of the agent's own experiences. Check the resulting facts. For the agent's own logs, a context like *"The assistant is speaking"* attributes its first-person statements to the agent as `experience` facts.

**Note:** When observations and automatic consolidation are enabled, the engine may schedule background consolidation after Retain. Scheduling is not proof that consolidation completed or produced an observation.

---

## Entity Recognition

With appropriate extraction settings, MemoraNexus can identify and track **entities** — people, organizations, and concepts. Detection and resolution can fail or be inaccurate.

### What Gets Recognized

- **People:** "Alice", "Dr. Smith", "Bob Chen"
- **Organizations:** "Google", "MIT", "OpenAI"
- **Places:** "Paris", "Central Park", "California"
- **Products & Concepts:** "Python", "TensorFlow", "machine learning"

### Entity Resolution

Different mentions may be unified through **fuzzy name matching**, with co-occurrence and temporal information considered where applicable:
- "Alice" + "Alice Chen" + "Alice C." → a possible match, not proof of one person

Name similarity contributes to resolution; close variants do not necessarily merge. Names that do not resemble each other (a nickname and an unrelated formal name, for example) are not unified on the name alone, though shared co-occurring entities can still link them.

**Why it matters:** Queries can find facts connected to matched mentions, but cannot be assumed to retrieve everything.

Resolution is a judgement call, so it can go the other way too: on a bank with a lot of history, a short new name that resembles an existing entity — and that turns up alongside entities the existing one is already associated with — can be absorbed into it instead of becoming its own entity. If you see facts about a new person attached to an unrelated entity, [How entity resolution decides](/developer/configuration#how-entity-resolution-decides) explains what is being compared and which setting makes matching stricter.

### Context-Aware Disambiguation

If "Alice" appears with "Google" and "Stanford" multiple times, a new "Alice" mentioning those is likely the same person. MemoraNexus uses co-occurrence patterns to disambiguate common names.

### Entity Labels

You can define a controlled vocabulary of `key:value` classification labels (e.g. `pedagogy:scaffolding`, `engagement:active`) that are extracted at retain time and stored as entities. Because labels become entities, they can link related memories in the knowledge graph; the retrieval effect depends on extraction, indexing and configuration. Labels can optionally also write to the memory unit's tags, enabling standard tag-based filtering during recall and reflect.

Unlike regular entities, label entities never merge by name similarity — distinct label values must stay distinct, so they resolve by exact match only and are excluded from fuzzy name matching altogether.

See [entity_labels in the bank config](/developer/api/memory-banks#entity-labels) for full configuration details.

---

## Building Connections

Depending on processing and configuration, MemoraNexus can create a **knowledge graph** with connections such as the following. Connections and retrieval results are not guaranteed:

### Entity Connections

Facts resolved to the same entity can be linked together.

**Enables:** "Tell me everything about Alice" → may retrieve Alice-related facts

### Time-Based Connections

Facts close in time can be connected; available timestamps and configuration affect the result.

**Enables:** "What else happened around then?" → finds contextually related events

### Meaning-Based Connections

Semantically similar facts can be linked, even if they use different words.

**Enables:** "Tell me about similar topics" → finds thematically related information

### Causal Connections

Cause-effect relationships may be extracted and linked; verify any inferred cause.

**Enables:** "Why did this happen?" → trace reasoning chains
**Example:** "Alice felt burned out" ← caused by ← "She worked 80-hour weeks"

---

## Understanding Time

MemoraNexus tracks **two temporal dimensions**:

### When It Happened

For events (meetings, trips, milestones), MemoraNexus can record an inferred or supplied occurrence time; it may be absent or inaccurate.
- "Alice got married in June 2024" → occurred in June 2024

For general facts (preferences, characteristics), there's no specific occurrence time.
- "Alice prefers Python" → ongoing preference

### When You Learned It

MemoraNexus also tracks when you told it each fact.

**Why both?**

Imagine in January 2025, someone tells you "Alice got married in June 2024":
- **Historical queries** can use occurrence time: "What did Alice do in 2024?" → finds the marriage
- **Recency ranking** can consider recent mentions, depending on the query and configuration
- **Temporal reasoning** can use event times: "What happened before her marriage?" → finds earlier events

These examples illustrate possible uses, not a guarantee of retrieval or ranking.

---

## Tagging Memories

Tags can filter results, including in a bank used by multiple users. Tags and bank IDs do not provide identity authentication or enforce authorization; configure and verify access controls on the server.

- **Item tags**: Tag individual memories with specific scopes
- **Document tags**: Apply tags to all items in a batch
- **Tag filtering**: Filter during recall/reflect by tags

See [Retain API](./api/retain) for code examples and [Recall API](./api/recall) for filtering options.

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

The point is **position**. When supported and configured, extraction sends the text and the pictures together,
in order, so the model reads the screenshot beside the sentence that introduces
it. "Click the button shown below" is meaningless on its own; next to the
picture a model may extract a fact naming the button, but the result still needs verification.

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
is full of pictures. Attachment links express the extraction-time attribution; they do not prove the model interpreted the image correctly or that the resulting fact is true.

An observation carries the attachments of the facts it was consolidated from, so
a screenshot still reaches you when recall or reflect answers from the
observation rather than the raw fact. Reflect's `based_on` (with
`include.facts`) returns each cited memory with its `attachments`, plus the
`document_id`, `chunk_id`, `tags` and `metadata` it was stored with.

### What to expect from charts and tables

The model can try to extract individual rows or labelled chart values, but it may summarize, miss, or misread them. Dense pages are especially difficult; check source images and test with representative material.

### Requirements

- A model that can read images. By default that is the bank's retain model, but
  it does not have to be: `MEMORANEXUS_API_VLM_MODEL` names a **vision slot** used
  only for the chunks that actually carry an attachment, leaving every text-only
  chunk on the retain LLM. So a bank whose documents are mostly prose can keep a
  cheap text model and pay for vision only where there is something to look at.
- If that model cannot read images — or if MemoraNexus cannot tell, which is the
  case for gateway backends serving mixed catalogues — the retain is refused
  with `422` rather than dropping the attachment silently. See
  [`MEMORANEXUS_API_LLM_VISION`](/developer/configuration#llm-provider) and the per-slot `MEMORANEXUS_API_VLM_VISION` override. Set capability overrides only after confirming the actual model supports images.
- Batch retain (`MEMORANEXUS_API_RETAIN_BATCH_ENABLED`) cannot carry attachments,
  and also refuses with `422`.

This is different from [`POST /files/retain`](/developer/configuration#file-processing),
which converts a whole file to markdown as its **own** document. That is still the
right tool for a scanned report you want parsed — but it separates the file from
the prose that referred to it, which is exactly what inline attachments avoid.

For storage, size limits and accepted media types, see
[Inline attachments in retain](/developer/configuration#inline-attachments-in-retain).

---

## What You Get

After successful `retain()` processing, depending on the mode and configuration, you may get:

- **Structured facts** that preserve meaning, emotions, and reasoning
- **Unified entities** that resolve different name variations
- **Knowledge graph** with entity, temporal, semantic, and causal links
- **Temporal grounding** for both historical and recency-based queries
- **Optional tags** for filtering during recall

These are associated with a **memory bank**. A bank ID alone does not establish isolation or authorization, and successful processing does not guarantee every expected fact or link.

---

## Steering Extraction with a Mission

With a configured LLM extraction mode, `retain()` attempts to extract significant facts; it may miss or misinterpret information. You can narrow this focus with a **retain mission** (`retain_mission`) — a plain-language description of what this bank should pay attention to.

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

The effective mode depends on bank and server configuration. With the `app.sh` initial LLM provider `none`, Retain uses `chunks` rather than model extraction.

Set `retain_mission` and `retain_extraction_mode` via the [bank config API](/developer/api/memory-banks#retain-configuration), or with the [`MEMORANEXUS_API_RETAIN_MISSION`](/developer/configuration#retain) and [`MEMORANEXUS_API_RETAIN_EXTRACTION_MODE`](/developer/configuration#retain) environment variables.

### When a mission excludes everything in a document

A mission narrows what becomes a memory — and content that produces no facts produces no memories at all. The document record may still exist, subject to successful processing and storage settings, but its source text is not directly searched as a memory by `recall` and `reflect` when it has no memory units. Raw text is not retained when `store_document_text` is disabled. Tightening a mission therefore trades away retrieval of the raw source, not just fact creation.

A successfully processed retain can finish with zero facts; check completion separately for asynchronous requests. These signals may help investigate when configured and available:

| Where | What to look for |
|-------|------------------|
| [`retain.completed` webhook](/developer/api/webhooks#retaincompleted) | `data.memory_unit_count: 0` |
| [Metrics](/developer/monitoring#retain-metrics) | `memoranexus.retain.documents.total{outcome="no_facts"}` |

You can also inspect `memory_unit_count` through the documents API, within the caller’s authorized scope and pagination. A zero is a diagnostic signal, not proof about all related memories.

Extraction is not fully deterministic — a borderline document can yield facts on one run and none on the next. Treat a zero as "this document needs another pass" rather than as a permanent verdict.

Reprocessing requires saved original text. In the current implementation it queues forced re-extraction using replace mode, which can remove or replace the document’s existing memory units; results may differ and model calls may incur charges. Back up and verify recovery, confirm identity, authorization and exact bank/document IDs, and test in an isolated environment first. A successful response contains an operation ID, not completion; check operation status. If original-text storage was disabled or the text is unavailable, this route cannot reprocess that document. The following is an endpoint template, not a command to run against existing data:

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

See [Observations](./observations) for details on how consolidation works.

---

## Memory Defense and Source Provenance

### receipt_uri (optional)

Type: `string`.

This historical section mentioned a receipt pointer. The current public Retain `MemoryItem` does not declare `receipt_uri`, and this repository does not provide the claimed `security_events` store. An optional defense extension may populate `receipt_uri` in a `memory_defense.triggered` webhook; the value may be absent. It is not proof that a receipt was stored or verified.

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

- [**Observations**](./observations) — How knowledge is consolidated after retain
- [**Recall**](./retrieval) — How multi-strategy search retrieves relevant memories
- [**Reflect**](./reflect) — How the agentic loop uses observations
- [**Retain API**](./api/retain) — Code examples and parameters
