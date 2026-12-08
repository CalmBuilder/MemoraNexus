

# FAQ

Common questions and answers about MemoraNexus.

**Contents**
- [What is MemoraNexus and how does it differ from RAG?](#what-is-memoranexus-and-how-does-it-differ-from-rag)
- [Why use MemoraNexus instead of other solutions?](#why-use-memoranexus-instead-of-other-solutions)
- [Supported clients, integrations, and LLM providers](#which-clients-and-languages-are-supported)
- [Which model should I use?](#which-model-should-i-use-with-memoranexus)
- [Hosting and system requirements](#do-i-need-to-host-my-own-infrastructure)
- [What are "zombie" operations and how do I recover them?](#what-are-zombie-operations-and-how-do-i-recover-them)
- [How do I isolate user data?](#how-do-i-isolate-user-data)
- [Retain, recall, and reflect — what's the difference?](#whats-the-difference-between-retain-recall-and-reflect)
- [When should I use recall vs reflect?](#when-should-i-use-recall-vs-reflect)
- [When should I use mental models?](#when-should-i-use-mental-models)
- [Mental model vs. page](#whats-the-difference-between-a-mental-model-and-a-page)
- [Memory banks vs. knowledge banks](#whats-the-difference-between-a-memory-bank-and-a-knowledge-bank)
- [Latency expectations](#whats-the-typical-latency-for-recall-operations)
- [Tags, metadata, and entity labels](#does-memoranexus-support-metadata-filtering)
- [Controlling which memory types are recalled](#how-do-i-control-which-types-of-memories-are-recalled)
- [Recommended format for conversations](#what-is-the-recommended-format-for-retaining-conversations)
- [How is MemoraNexus's graph different from a traditional knowledge graph?](#how-is-memoranexuss-graph-different-from-a-traditional-knowledge-graph)

---

### What is MemoraNexus and how does it differ from RAG?

MemoraNexus is an agent memory system that provides long-term memory for AI agents using biomimetic data structures. Unlike traditional RAG (Retrieval-Augmented Generation), MemoraNexus:

- **Extracts structured facts** when an LLM extraction mode is enabled; original document and chunk text are also stored by default unless configured otherwise
- **Builds mental models** that consolidate knowledge over time
- **Uses graph-based relationships** between entities and concepts
- **Supports temporal reasoning** with time-aware retrieval
- **Enables disposition-aware reflection** for nuanced reasoning

For a detailed comparison, see [RAG vs Memory](developer/rag-vs-memoranexus.md).

---

### Why use MemoraNexus instead of other solutions?

MemoraNexus is purpose-built for agent memory with unique advantages:

- **Built on proven technology**: PostgreSQL - battle-tested, reliable, and widely understood
- **Flexible architecture**: Supports different deployment configurations; capacity and scaling must be validated for your workload
- **Flexible deployment**: Self-host and configure a supported LLM provider
- **True long-term memory**: Builds mental models that consolidate knowledge over time, not just retrieval
- **Graph-based reasoning**: Understands relationships between entities and concepts for richer context
- **Developer-friendly**: Simple APIs (retain, recall, reflect), SDKs for Python/TypeScript/Go/Rust, integrations with LiteLLM/Vercel AI SDK

MemoraNexus combines memory extraction, retrieval, and optional reflection. Quality and behavior depend on the models and configuration; evaluate it against your own workload.

---

### Which clients and languages are supported?

<ClientsGrid />

---

### Which integrations are supported?

Browse all supported integrations in the Integrations Hub.

---

### Which LLM providers are supported?

- OpenAI
- OpenAI Responses
- Anthropic
- Google Gemini
- Vertex AI
- Groq
- Ollama
- Ollama Cloud
- LM Studio
- llama.cpp
- MiniMax
- DeepSeek
- z.ai
- opencode-go
- Atlas Cloud
- Meta Model API
- Volcano Engine
- OpenRouter
- Requesty
- OpenAI Codex
- ChatGPT
- Claude Code
- Cursor
- Antigravity
- GitHub Copilot
- AWS Bedrock
- Fireworks AI
- Nous Portal
- SuperGrok (OAuth)
- OpenAI Compatible
- LiteLLM (100+)

See [Models](developer/models.md) for the full list of supported providers, recommended models, and configuration examples.

---

### Which model should I use with MemoraNexus?

Select a model based on your own accuracy, latency, and cost requirements. No MemoraNexus benchmark service is currently configured.

See [Models](developer/models.md) for supported providers and configuration examples.

---

### Do I need to host my own infrastructure?

Run MemoraNexus on your own infrastructure. The managed cloud service and public image registry are not configured.

See [Installation](developer/installation.md) and the repository README for setup instructions.

---

### What are the minimum system requirements for self-hosting?

For running the MemoraNexus API server locally:
- Python 3.11+
- Available memory and disk for the API, database, models, and workload; no production minimum has been validated for every deployment
- LLM API key (OpenAI, Anthropic, etc.) or local LLM setup

See [Installation](developer/installation.md) for setup instructions.

---

### What are "zombie" operations and how do I recover them?

A **zombie operation** is a background task stuck in `processing` indefinitely because the worker that claimed it is gone — typically after a Docker container restart. The symptom is a `pending_consolidation` (or similar) counter that never decreases on `/v1/default/banks/{bank_id}/stats`, even though the worker logs show plenty of free slots.

An unstable `MEMORANEXUS_API_WORKER_ID` is one possible cause. A restarted container may use a different hostname and not recognize the former worker's claims. Inspect worker status and logs first; do not assume every long-running task is abandoned.

**Before recovery:** confirm the affected worker is stopped, select the correct database and schema, and use the smallest applicable action. Releasing a claim while its worker is still executing can cause duplicate work. `decommission-workers` releases every processing task in the selected schema, including healthy workers' tasks: stop or isolate all affected workers before using it. The commands default to the `public` schema; pass `--schema` when appropriate. They ask for confirmation by default.

After that, recover with the admin CLI. Replace `YOUR_STOPPED_WORKER_ID` with the confirmed stopped worker's actual ID:

```bash
# If you know which worker is dead:
memoranexus-admin decommission-worker YOUR_STOPPED_WORKER_ID

# Or, fleet-wide release across all workers:
memoranexus-admin decommission-workers
```

To reduce identity changes on restart, set a stable, unique `MEMORANEXUS_API_WORKER_ID` for each live worker (Docker `-e MEMORANEXUS_API_WORKER_ID=...`, or `--worker-id` on bare metal). Never give simultaneously active workers the same ID. The Helm chart's StatefulSet uses the pod name.

See [Admin CLI — Recovering stuck operations](developer/admin-cli.md#recovering-stuck-or-zombie-operations) for the full diagnosis and recovery flow.

---

### How do I isolate user data?

A **memory bank** separates its own memories, entities, relationships, and optional disposition settings from other banks. A bank ID alone is not an authentication or authorization boundary: the service and any gateway must check which caller may access which bank.

Two common designs are:

**1. One bank per user**
- Use a distinct bank ID for each user and enforce authorization on every access.
- Give each bank its own disposition and context when needed.
- Cross-user analysis requires an explicitly authorized design; it is not provided by simply querying one user's bank.

**2. One shared bank with tags**
- Assign string tags such as `user:user-123` when retaining data, and apply appropriate tag filters on reads.
- The default `tags_match="any"` also includes untagged memories; a nonempty tag list with `any_strict` excludes them. For Recall, omitted or empty tags impose no tag restriction with `any`, `all`, `any_strict`, or `all_strict`; with `exact`, they select only untagged memories.
- Caller-supplied tags alone do not enforce access control. Use a trusted server-side authorization and scope policy, such as a correctly implemented operation validator, and test it for every relevant operation.

Choose the design based on your isolation and analysis requirements; verify access controls in the deployed environment. See [Memory Banks](developer/api/memory-banks.md) for management details.

---

### What's the difference between retain, recall, and reflect?

MemoraNexus has three core operations:

- **Retain**: Store data (facts, entities, relationships)
- **Recall**: Search and retrieve raw memory data based on a query
- **Reflect**: Use an AI agent to answer a query using retrieved memories

See [Operations](developer/api/operations.md) for API details.

---

### When should I use recall vs reflect?

**Use recall when:**
- You want raw facts to feed into your own reasoning or prompt
- You need maximum control over how memories are interpreted
- You're doing simple fact lookup (e.g., "What did Alice say about X?")
- You want to avoid the reasoning step in reflect; actual latency depends on the deployment
- You want to build your own answer synthesis layer on top of retrieved memories

**Use reflect when:**
- You want the service to generate an answer from memories; reflect itself makes model calls and can incur cost
- You need disposition-aware responses shaped by the bank's personality traits (skepticism, literalism, empathy)
- The query requires multi-step reasoning across facts, observations, and mental models
- You need structured output (via `response_schema`) from memory-grounded reasoning
- You want to inspect the sources used: enable `include.facts` in the API request (or `include_facts=True` in the Python SDK) to return `based_on` with used memories, mental models, and directives; this is disabled by default

**Key difference**: Recall returns data; reflect returns an answer. Recall gives you raw materials, reflect does the reasoning for you using the bank's disposition and an autonomous search loop.

```
recall("What food does Alice like?")
→ ["Alice loves sushi", "Alice prefers vegetarian options"]   # raw facts

reflect("What should I order for Alice?")
→ "I'd recommend a vegetarian sushi platter — Alice loves sushi and prefers vegetarian options."  # grounded answer
```

See [Recall](developer/api/recall.md) and [Reflect](developer/reflect.md) for full API details.

---

### When should I use mental models?

**Mental models** are saved answers synthesized from a question and a bank's knowledge. You can refresh them manually or configure automatic refresh. Use them when you need:

- Higher-level understanding beyond raw facts (e.g., "User prefers functional programming patterns")
- Long-term behavioral patterns (e.g., "Customer is price-sensitive but values quality")
- A previously generated answer available by lookup, without generating it again at that moment
- Context for AI agent reasoning during **reflect** operations

You create a mental model with a source question. MemoraNexus generates its content; keeping it up to date requires an appropriate refresh trigger or a manual refresh. Reflect may use the saved content as context; verify its freshness and sources. See [Mental Models](developer/api/mental-models.md).

---

### What's the difference between a mental model and a page?

A **page is a mental model** — the same engine, the same refresh behaviour — with two additions: a place in a folder tree, and a set of defaults tuned for documents rather than answers (built from observations only, refreshed incrementally after each consolidation, never influenced by other pages, and a larger content budget).

| | Mental model | Page |
|---|---|---|
| Shape | A standing answer to a question | A markdown document with frontmatter |
| Organization | Flat list, scoped by tags | Nested folders and pages |
| Sources | All fact types by default | Observations only by default |
| Refresh | Off by default | Delta refresh is triggered after consolidation, subject to scheduling and rate limits |
| Typical consumer | Your application or an agent, by lookup | A person or agent browsing and reading |

Use a plain mental model when something in your system looks up the answer. Use a page when the result is meant to be browsed and read directly, like a wiki. Anything you can configure on a mental model can be configured on a page.

See [Mental Models](developer/api/mental-models.md) and the Pages section of the developer docs.

---

### What's the difference between a memory bank and a knowledge bank?

A **memory bank** stores memories derived from supplied content. With LLM extraction enabled, retain extracts facts and entities, and consolidation can build observations. Original document and chunk text are stored by default unless text storage is disabled. The `chunks` mode, including the no-LLM configuration, has different extraction behavior.

A **knowledge bank** stores documents and searches their passages or media. Parsing and custom ingestion strategies may transform content, so check the source file when exact wording matters.

| | Memory bank | Knowledge bank |
|---|---|---|
| You send | conversations, notes, events | files and documents |
| It stores | extracted facts and observations; source text is stored by default unless disabled | documents and indexed passages or media |
| You get back | facts, with their sources | passages, with their page or timestamp |
| Uses an LLM | depends on extraction mode; `chunks` can run without one | built-in ingestion does not require an LLM; custom strategies may use external services |
| Kinds of content | text; image handling requires compatible configuration | text and documents; supported media depend on the parser and embedding model |
| Operations | retain, recall, reflect | ingest, search |

When `app.sh` first creates its configuration, the knowledge bank uses the text embedder. It can index text and extractable document text; semantic search directly over image, audio, or video content requires a compatible multimodal embedding model and its dependencies. Whether a format can be ingested also depends on the parser and configuration. If a custom parser converts media to a transcript, indexing that transcript as text is distinct from embedding the original media.

The two work together: link a knowledge bank to a memory bank and reflect reads both. Knowledge banks and memory banks share one set of bank ids, so a knowledge bank cannot have the id of an existing memory bank.

---

### What's the typical latency for recall operations?

Latency depends on data volume, database indexes, retrieval settings, reranker, hardware, network, and concurrent load. No universal latency target has been validated for this project; measure both with and without reranking on your own workload.

See [Performance](developer/performance.md) for tuning options.

---

### Does MemoraNexus support metadata filtering?

Yes — **tags** are string labels attached during retain and can filter recall/reflect. With a nonempty tag list, default `tags_match="any"` also includes untagged memories; use `any_strict` to exclude them. For Recall, omitted or empty tags impose no tag restriction with `any`, `all`, `any_strict`, or `all_strict`; with `exact`, they select only untagged memories. Filtering is not authorization; enforce access scopes on the server.

The following assumes an initialized synchronous Python `client` and a uniquely named test `bank_id` you are authorized to use. Retain writes data to that bank:

```python
client.retain(
    bank_id=bank_id,
    content="Alice prefers vegetarian food.",
    tags=["user:alice"],
)
client.recall(
    bank_id=bank_id,
    query="What food does Alice prefer?",
    tags=["user:alice"],
    tags_match="any_strict",
)
```

See [Tags](developer/api/retain.md#tags-and-document_tags) for full details including document-level tagging.

**What about filtering by entities?**

Entities (people, places, concepts) extracted from memories can participate in graph-based retrieval. A query about Alice may find related memories, but extraction and retrieval are probabilistic and results should be checked.

If you need explicit tag-based filtering on entity-like values, use **entity labels** with `tag: true`. Entity labels define `key:value` classification fields (e.g. `user:alice`, `topic:algebra`) extracted at retain time. A field may use free text or a configured set of allowed values; the example below uses open `text`, not a controlled vocabulary. Setting `tag: true` on a label group automatically writes each extracted label as a tag on the memory unit, making them available for standard `tags`/`tags_match` filtering:

The dictionary below illustrates a bank configuration; apply it with the configuration API before using the recall call. Automatic extraction can miss or misclassify labels; do not treat it alone as an authorization boundary.

```python
# Bank config: entity label group with tag: true
{
    "entity_labels": [{
        "key": "user",
        "type": "text",
        "tag": True,
        "description": "The user this memory belongs to"
    }]
}

# The label "user:alice" is extracted and also written as a tag
# Filter at recall time using the standard tags parameter
client.recall(bank_id=bank_id, query="...", tags=["user:alice"], tags_match="any_strict")
```

See [Entity Labels](developer/retain.md#entity-labels) for configuration details.

**What about document `metadata`?**

Document metadata (the `metadata` key-value pairs on a retain item) serves a different purpose. It is:
- **Included in the fact extraction prompt**, so the LLM can use it as additional context when extracting facts — for example, knowing the document title or source can improve accuracy.
- **May be returned with recalled facts** when available, so your application can link them to source systems (e.g. a URL, thread ID, or ticket number). The field may be null; do not assume every memory carries source-document metadata.

Metadata is not a filter — use tags when you need recall to be scoped to a subset of documents.

---

### How do I control which types of memories are recalled?

If your bank mixes different shapes of memory (e.g., concise rules and detailed procedures) and recall surfaces the wrong shape for a given query, use **entity labels** with `tag: true` to classify facts during retain and hard-filter them during recall.

1. Define a label group on the bank with `tag: true` and a controlled vocabulary (e.g., `rule` vs `procedure`)
2. Retain the content; when LLM extraction is enabled it attempts to classify the facts. Review the resulting labels.
3. Pass `tags=["memory_type:rule"]` and `tags_match="any_strict"` at recall time to deterministically include only matching memories

A nonempty strict tag filter is a retrieval constraint rather than a scoring preference. It excludes memories that do not match the requested tags, but classification can be incomplete and user-supplied filters do not replace server-side authorization.

See [Best Practices — Filtering by Memory Shape](best-practices.md#filtering-by-memory-shape-with-entity-labels) for a full walkthrough, or [Entity Labels](developer/api/memory-banks.md#entity-labels) for the configuration reference.

---

### What is the recommended format for retaining conversations?

Pass the **entire conversation as a single document** and upsert it as the conversation grows — MemoraNexus chunks it automatically, so you don't need to split it yourself.

**Preferred format: JSON array**

```json
[
  {"role": "user",      "content": "I moved to Berlin last month."},
  {"role": "assistant", "content": "How are you finding it?"},
  {"role": "user",      "content": "Love it, especially the food scene."}
]
```

MemoraNexus has internal chunking optimizations for the JSON array format, since it's the most common conversation shape. With the Python SDK, serialize the message array into a JSON string before passing it as `content` (for example, `conversation = json.dumps(messages, ensure_ascii=False)`); a list of chat-message dictionaries is not the same as the supported content-block list.

**Alternative: prefixed plain text**

```
[2025-06-01T10:32:00Z] user: I moved to Berlin last month.
[2025-06-01T10:32:05Z] assistant: How are you finding it?
[2025-06-01T10:32:20Z] user: Love it, especially the food scene.
```

Adding a username and timestamp prefix to each message improves extraction quality — the LLM uses those signals to attribute facts correctly and reason about timing.

**Use a stable document ID to upsert:** the following assumes an initialized synchronous Python `client` and existing `bank_id`, `conversation`, and `conversation_id` values. Choose an isolated test bank and a unique ID: reusing an ID can replace that document in the bank.

```python
client.retain(
    bank_id=bank_id,
    content=conversation,
    document_id=conversation_id,
)
```

With the default `replace` update mode, re-retaining the same `document_id` replaces that document and its associated memories in the same bank. Check the ID before writing; `append` is a separate mode.

**Don't pre-summarize or pre-extract facts.** MemoraNexus does this automatically and needs the full conversation for context — a message like "yes, exactly" or "I'll go with option 2" is meaningless without the surrounding exchange.

---

### How is MemoraNexus's graph different from a traditional knowledge graph?

MemoraNexus uses an **event-centric graph** that organizes data around moments (conversations, observations, memories) rather than static, isolated facts. Memories are the anchor: entities attach to the memories they appear in, and memories themselves can also be linked directly to each other (more on that below). The closest analogy is a map versus a scrapbook.

**A traditional graph (like Neo4j) is a map.** It shows how places connect directly to each other via roads, mapping rigid structural facts about the world:

```
[Toronto] ──IS_IN──> [Canada]
```

**A MemoraNexus graph is a scrapbook.** Each page is a single memory. On that page, you slap stickers of all the people, concepts, and labels present in that specific moment. The stickers don't touch each other — they just live on the same page together:

```
Scrapbook page: "Math Class"
  [Alice]   [Acme]   [pedagogy:scaffolding]
```

#### How do the two handle change over time?

This is where traditional graphs run into major limitations when used for AI memory.

**A simple current-state graph needs explicit history modeling.** If Alice leaves Acme Corp for Stark Industries, a plain `[WORKS_AT]` edge may need to be updated or qualified with time. Graph systems can also preserve history when their data model records it.

**Separate memories can preserve time context.** A new memory for Tuesday's call can link Alice to `[Stark Industries]` while an older retained memory links her to `[Acme Corp]`. Results still depend on extraction and timestamps; replacement, deletion, or retention policies can change the stored history.

#### Where do the stickers come from? How do I control them?

The creation of stickers happens through a mix of AI automation and developer control:

- **Open-world automation (default):** MemoraNexus's LLM pipeline automatically detects and extracts standard entities — people, places, dates — from raw text and turns them into stickers.
- **Developer control via `entity_labels`:** Define a classification schema and vocabulary using [entity labels](developer/retain.md#entity-labels), for example the `pedagogy` values `scaffolding`, `direct_instruction`, and `socratic_questioning`. This constrains extraction but cannot guarantee correct or complete labels; check the results. With entity labels configured, setting `entities_allow_free_form: false` requests labels-only extraction and disables free-form named entities.

#### Can I build direct entity-to-entity pipelines?

No. In MemoraNexus, entities (people, places, concepts, or classification labels) do not have direct arrows connecting them to one another. Instead, they interact by anchoring to the same parent memory unit — the same scrapbook page.

#### How does MemoraNexus find connections if entities aren't directly linked?

Recall starts with semantic search — finding the memories most relevant to your query as seed pages — and then expands from those seeds through three parallel signals:

- **Shared entities.** If Memory A and Memory B both anchor to the same entity node — like `[pedagogy:scaffolding]` — MemoraNexus traverses `Memory A → [pedagogy:scaffolding] → Memory B`. This is the scrapbook-pages-with-the-same-stickers case.
- **Semantic links between memories.** When a new memory is retained, MemoraNexus precomputes links to its nearest neighbors in embedding space, so semantically related pages connect directly without needing a shared sticker.
- **Causal links between memories.** When extraction identifies a causal relation, retain can create a `caused_by` edge. Other historical relation types may appear in imported data; extraction and links are not guaranteed to be complete or correct.

The semantic layer picks the starting points; the graph fills in the connections through whichever of those three signals is strongest for each candidate.

#### Does this graph structure help reduce hallucinations in my agent?

Retrieved context can help an LLM ground its answer, but it does not guarantee correctness or eliminate hallucinations. Check the retrieved memories, original sources, and generated answer. Useful properties include:

- **Time context.** Separate memories may record events from different periods, provided their extraction and timestamps are correct.
- **Recorded links.** Entity, semantic, and causal connections can help locate related memories; their presence and accuracy must be checked.
- **Multiple sources.** Several relevant memories can offer evidence to compare, but similarity or a shared entity does not by itself prove a claim.

---

## Still have questions?

Report issues on [GitHub](https://github.com/CalmBuilder/MemoraNexus/issues).
