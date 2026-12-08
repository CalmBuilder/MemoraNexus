

# Best Practices

Practical guidance for agents and developers integrating MemoraNexus memory into production systems.

**Contents**
- [Core Concepts](#core-concepts) — Memory banks, taxonomy, memory types
- [Bank Configuration](#bank-configuration) — Missions, dispositions, entity labels
- [Retaining Data](#retaining-data) — Content format, context, document_id, [tags](#tags-naming-conventions), observation scopes
- [Recalling Memories](#recalling-memories) — Budget, tag filtering, entity label filtering, include options, query_timestamp
- [Reflecting](#reflecting) — Recall vs reflect, response_schema, auditing
- [Mental Models](#mental-models) — When to create, tag strategy, refresh
- [Anti-patterns](#anti-patterns)

---

## Core Concepts

### Memory Banks

> The Python examples below use the current source SDK API; confirm the available version and installation in the [Python SDK guide](sdks/python.md). Use a dedicated test bank and initialize `client` and `bank_id` before running examples. When `app.sh` first creates its configuration, the global LLM provider is `none`: Retain is forced into `chunks` mode and observations are disabled. If Reflect’s effective provider is also `none`, its HTTP API returns 400. Configure an available model for LLM fact extraction and Reflect.

A **memory bank** organizes memories for a user, agent, or context. Retain, recall, and reflect target a bank; banks keep their data separate. A bank ID is not a credential: your deployment must authenticate callers and authorize access to each bank.

- One bank per user is the most common pattern for multi-user applications
- One bank per agent is common for agent-specific long-term memory
- A shared bank with tags can work for cross-user analysis (see [Tags](#tags-naming-conventions))

Retain can create a bank on first use when the deployment permits it. Create and configure a separate test bank before ingesting data, and verify your access controls.

---

### Taxonomy

| Operation | What it does | When to call it |
|-----------|-------------|-----------------|
| **Retain** | Ingests conversations, documents, or notes and extracts facts, entities, and relationships. By default the source document text is also stored; configure `store_document_text` when appropriate. | After a conversation turn or session ends |
| **Recall** | Retrieves memories using semantic, keyword, graph, and temporal strategies, subject to configuration. Returns ranked results. | Before generating a response that benefits from past context |
| **Reflect** | Autonomous reasoning loop: searches memory, synthesizes an answer, and returns it directly. Uses mental models and observations hierarchically. | When you want MemoraNexus to answer a question, not just retrieve facts |
| **Observations** | Knowledge consolidated from memories, with links to supporting facts and proof counts. Inspect the sources and verify generated conclusions. | Background consolidation; automatic scheduling depends on configuration |
| **Mental Models** | Stored answers to standing questions that can be refreshed. Reading a stored model avoids generating that document again for each read; latency and freshness depend on the deployment. | Create for repeated questions or slowly changing profiles |

---

### Memory Types

Recall can return three kinds of memory. Retain extracts `world` and `experience` facts; consolidation can produce `observation` entries:

| Type | Description | Example |
|------|-------------|---------|
| `world` | Facts about people, places, events, and user preferences | "The user moved to Berlin in 2024" |
| `experience` | The bank agent’s own actions, observations, and interactions | "I recommended Python to Alice" |
| `observation` | Consolidated belief grounded in multiple supporting facts; deduplicated and refined over time with tracked evidence | "User consistently prefers async communication (5 supporting memories)" |

Use `types` filtering in recall to target specific memory types.

---

## Bank Configuration

Configure a bank for your domain before ingesting data. Missions can influence extraction and synthesis; evaluate the results on representative inputs.

### Writing Effective Missions

All three missions accept plain language. Be specific about your domain — vague missions produce vague results.

#### `retain_mission`

Injected into the fact extraction prompt. Tells the LLM what to extract and what to ignore.

| Quality | Example |
|---------|---------|
| **Good** | `Always extract technical decisions, API design choices, architectural trade-offs, blockers, and error messages. Ignore greetings, small talk, and scheduling logistics.` |
| **Good** | `Extract personal preferences, ongoing commitments, deadlines, health info, and relationship details. Ignore filler phrases and pleasantries.` |
| **Bad** | `Extract all information` — too vague, extracts noise |
| **Bad** | `Be helpful` — not an extraction directive |

**Tips:**
- List the fact *types* you want (preferences, decisions, errors, commitments)
- List what to *ignore* — this is as important as what to include
- Match the mission to your actual data type (conversations vs documents vs tickets)

#### `observations_mission`

Steers what patterns are synthesized during consolidation. Runs after retain.

```
Identify evolving preferences, recurring patterns, behavioral shifts, and contradictions
with prior knowledge. Focus on durable patterns — not transient states. Highlight when
user behavior contradicts previous observations.
```

**Tips:**
- Emphasize "durable patterns" to avoid ephemeral observation noise
- Mention contradiction detection explicitly if you need historical tracking
- Match scope to how often you expect patterns to change

#### `reflect_mission`

Sets the agent persona and reasoning frame for `reflect` operations.

| Use Case | Mission |
|----------|---------|
| Coding assistant | `You are a senior developer helping optimize the user's workflow. Always factor in past technical decisions, current project context, and stated preferences. Be direct and opinionated.` |
| Customer support | `You are a support agent with full context of this customer's history. Reference past tickets and resolutions where relevant. Be concise and solution-focused.` |
| Personal assistant | `You are a personal assistant who remembers everything important to the user. Personalize every response using what you know about their preferences, schedule, and ongoing projects.` |
| Medical assistant | `You are a health assistant. Reference the user's history accurately. Always recommend consulting a professional for medical decisions. Do not speculate.` |

---

### Disposition Traits

Dispositions affect `reflect` only (not `recall`). Scale 1–5.

| Trait | 1 | 5 |
|-------|---|---|
| `skepticism` | Trusts all memories at face value | Questions contradictions, flags uncertain info |
| `literalism` | Liberal interpretation, infers intent | Strict literal reading, no inference |
| `empathy` | Clinical, neutral tone | Warm, personal, emotionally aware |

**Common profiles:**

| Agent type | Skepticism | Literalism | Empathy |
|------------|------------|------------|---------|
| Code review | 4 | 5 | 1 |
| Customer support | 2 | 3 | 4 |
| Personal assistant | 2 | 2 | 4 |
| Medical assistant | 5 | 4 | 3 |
| Research assistant | 4 | 4 | 2 |

---

### Entity Labels

Define a controlled vocabulary for classification. The model attempts to extract and normalize values; inspect its results.

```json
{
  "entity_labels": [
    {
      "key": "tech_stack",
      "type": "multi-values",
      "values": [
        {"value": "python", "description": "Python programming language"},
        {"value": "typescript", "description": "TypeScript / Node.js"},
        {"value": "react", "description": "React frontend framework"}
      ]
    },
    {
      "key": "priority",
      "type": "value",
      "tag": true,
      "values": [
        {"value": "high", "description": "Urgent or blocking"},
        {"value": "low", "description": "Nice to have"}
      ]
    }
  ]
}
```

- **`type: "value"`** — single value per entity (last write wins)
- **`type: "multi-values"`** — accumulates multiple values
- **`tag: true`** — extracted label values are also added as tags (enables filtering by entity value)

Use entity labels when you need consistent classification — domain-specific terms, status values, priority levels, engagement types.

---

## Retaining Data

### Content Format

When appropriate, provide enough original context for extraction. Follow your data-handling rules; a summary may be necessary for privacy, size, or cost.

| Format | Recommendation |
|--------|---------------|
| JSON conversation array | One option for preserving structure and roles |
| Prefixed plain text | Acceptable — `[ISO-timestamp] role: text` per line |
| Markdown / HTML / raw text | Works for documents and notes |
| Pre-summarized text | May omit relationships or dates; use when appropriate for privacy, size, or cost |

**Conversation JSON example:** In the Python SDK, serialize this message array with `json.dumps(messages, ensure_ascii=False)` before passing it as `content`; chat-message dictionaries are not the supported content-block list.

```json
[
  {"role": "user",      "content": "I'm using React for the frontend.", "timestamp": "2025-06-01T10:30:00Z"},
  {"role": "assistant", "content": "Got it. What state management are you using?"},
  {"role": "user",      "content": "Zustand. We moved away from Redux last quarter."}
]
```

**Why context matters:** A short summary can omit time references, relationships, or reasons. Keep the details your task needs, subject to your data-handling policy.

---

### The `context` Field

An optional description of the *nature and source* of the content. Use it when it helps explain the input.

```python
# Good — specific, descriptive
context="Customer support ticket #12345 from user Alice about a billing discrepancy"
context="Developer's architecture review session for the payments service"
context="User's onboarding form: stated goals, current tools, and team size"
context="Weekly standup notes: blockers, progress, and upcoming tasks"

# Bad — generic, adds no signal
context="some data"
context="conversation"
# Omitted entirely — extraction uses no context
```

---

### The `document_id` Field

A `document_id` identifies a logical document. By default, retaining new content under an existing ID updates/replaces that document and its associated memories. Confirm the target and keep a separate ID when historical versions must remain available. See [Retain API](developer/api/retain.md#document_id).

**Rules:**
- Use stable, meaningful IDs (session ID, ticket ID, document UUID)
- Use the same ID for updated content only when replacing that document is intended
- Use distinct IDs for versions that must remain independently available; a random ID on every retry may create duplicates

Before running the example, create a separate test bank and initialize `client`, `bank_id`, `session_id`, and `full_conversation` in the same session. Do not reuse an existing business document ID.

```python
# Use a separate test bank and session; reusing the document ID replaces its content.
client.retain_batch(bank_id=bank_id, items=[{
    "content": full_conversation,
    "document_id": f"session-{session_id}",
}])

# A fresh random document ID on every retry can create duplicates.
```

---

### The `timestamp` Field

Set whenever you have temporal context. Enables temporal retrieval strategies.

- ISO 8601 format: `"2025-06-01T10:32:00Z"`
- For conversations: set to when the conversation *started*
- Omitting it uses the ingestion time; use `"unset"` for material without an event date. Neither choice by itself disables temporal retrieval.

---

### Tags: Naming Conventions

Tags can filter recall and reflect results. A nonempty tag list is required for `any_strict` or `all_strict` to restrict results; an empty tag list alone does not restrict those modes. Tags and bank IDs do not authenticate callers or provide authorization; enforce identity and allowed bank/tag access on a trusted server.

**Standard naming conventions:**

| Pattern | Example | Use for |
|---------|---------|---------|
| `user:<id>` | `user:alice`, `user:u_123` | Per-user filtering, with separate authorization |
| `session:<id>` | `session:s_abc` | Session-scoped memories |
| `team:<name>` | `team:engineering` | Shared team knowledge |
| `topic:<name>` | `topic:billing`, `topic:technical` | Domain filtering |
| `scope:<name>` | `scope:private`, `scope:public` | Visibility tiers |

**Multi-user deployments:** Apply tags consistently and enforce access independently. Untagged memories can match non-strict filters; a caller that can choose or omit filters must not be trusted to enforce its own permissions.

```python
# Multi-tenant retain — always tag with user ID
items=[{
    "content": conversation,
    "tags": ["user:alice", "session:s_abc", "topic:billing"],
    "document_id": f"session-{session_id}",
}]
```

---

### Metadata Schema

Use for source tracking and downstream linking. **Not filterable** — use tags for filtering.

```python
# Source tracking
metadata={"source": "slack", "channel": "#engineering", "thread_id": "T123456"}

# Ticket linking
metadata={"ticket_id": "JIRA-123", "priority": "high", "reporter": "alice"}

# Document provenance
metadata={"url": "https://...", "section": "pricing-faq", "version": "2025-Q1"}
```

Metadata may be returned with recalled memories when present; it can help link to source systems for UI display or audit trails. It can be absent, so do not assume every result has it.

---

### Observation Scopes

Controls how tag combinations are used during consolidation. Observation scopes are not an authorization boundary and do not guarantee exact-scope isolation; enforce access independently.

| Value | Behavior | When to use |
|-------|----------|------------|
| `"combined"` | One pass with all tags together | Default — single-user banks, general use |
| `"per_tag"` | One pass per tag independently | Group observations by individual tags; enforce authorization separately |
| `"all_combinations"` | All possible subsets of tags | Complex multi-dimensional analysis (expensive) |
| Custom list | Explicit scope list | Choose observation groupings; enforce access separately |

**Custom scope example (still requires independent access controls):**

```python
# Observations scoped to: user-level, team-level, and combined
observation_scopes=[
    ["user:alice"],
    ["team:engineering"],
    ["user:alice", "team:engineering"],
]
```

---

### Sync vs Async

| Mode | When to use |
|------|-------------|
| `retain_async=False` (Python SDK default) | Wait for the retain result before proceeding |
| `retain_async=True` | Submit background work and check every returned operation ID until it reaches a final state |

A completed synchronous retain can be followed by recall. For an asynchronous retain, acceptance does not mean extraction is complete: if `operation_ids` is returned, check every ID; otherwise check `operation_id`. Use the result only after all relevant operations succeed.

---

## Recalling Memories

### Budget Selection

| Budget | Use when |
|--------|----------|
| `low` | Simple fact lookups or high-frequency calls |
| `mid` | Relationship queries or broader retrieval *(default)* |
| `high` | More complex exploration that justifies additional work |

Latency and cost depend on the model, configuration, data volume, and deployment. Measure them on your workload.

Default to `mid`. Use `low` for high-frequency agent loops. Reserve `high` for explicit "deep recall" user-triggered flows.

---

### Tag Filtering Modes

| Mode | Includes untagged? | Condition |
|------|-------------------|-----------|
| `any` *(default)* | Yes | At least one tag matches, OR untagged |
| `all` | Yes | All specified tags present, OR untagged |
| `any_strict` | No | At least one tag matches |
| `all_strict` | No | All specified tags present |

**Decision guide:**
- Shared global knowledge + per-user: `tags=["user:alice"], tags_match="any"` — returns Alice's memories and untagged global memories
- Restrict a particular query to Alice-tagged memories: `tags=["user:alice"], tags_match="any_strict"`. This is a filter, not authorization.
- Multi-condition AND: `tags=["user:alice", "topic:billing"], tags_match="all_strict"` — only where both tags present

**`tag_groups` for complex filters:**

Tag groups use `and`/`or`/`not` compound nodes and `{"tags": [...], "match": "..."}` leaf nodes. The following filter assumes trusted rules for applying `scope:shared`; never let an untrusted caller grant itself access by choosing tags.

```python
# Alice's billing memories OR explicitly shared billing memories.
result = client.recall(
    bank_id=bank_id,
    query="...",
    tag_groups=[
        {"or": [
            {"tags": ["user:alice", "topic:billing"], "match": "all_strict"},
            {"tags": ["scope:shared", "topic:billing"], "match": "all_strict"},
        ]}
    ]
)
```

---

### `include` Options

| Option | Default | Enable when |
|--------|---------|-------------|
| HTTP `include.entities` | Enabled by default for HTTP; Python SDK `include_entities` defaults to `False` | Return entity context when needed |
| `include.chunks` | Disabled | Agent needs exact wording or source quotation |
| `include.source_facts` | Disabled | Tracing observation provenance for auditing |

---

### `types` Filtering

| Value | Returns |
|-------|---------|
| *(not set)* | All types |
| `["observation"]` | Consolidated patterns only; performance depends on the workload |
| `["world", "experience"]` | Extracted facts only; compare them with the original source for citation-sensitive queries |

---

### Filtering by Memory Shape with Entity Labels

When a single bank contains semantically similar memories that serve different purposes (e.g., concise operating rules vs. detailed troubleshooting procedures), ranking alone cannot reliably distinguish them — two memories about "entrypoints" will score similarly regardless of whether one is a one-line rule and the other is a multi-step runbook.

Use [entity labels](developer/api/memory-banks.md#entity-labels) with `tag: true` to classify facts at retain time and hard-filter at recall time.

**1. Define a label group on the bank:**

```json
{
  "entity_labels": [
    {
      "key": "memory_type",
      "description": "The type of knowledge: 'rule' for concise operating rules and canonical guidance, 'procedure' for step-by-step technical instructions and troubleshooting notes",
      "type": "value",
      "optional": false,
      "tag": true,
      "values": [
        { "value": "rule",      "description": "Concise operating rule or canonical guidance" },
        { "value": "procedure", "description": "Step-by-step technical instruction or troubleshooting note" }
      ]
    }
  ]
}
```

**2. Retain normally** — the model attempts classification and can attach `memory_type:rule` or `memory_type:procedure` as a tag. Inspect the stored results; classification is not guaranteed.

**3. Filter at recall time:**

```python
# Request rule-tagged memories; still enforce authorization separately.
result = client.recall(
    bank_id=bank_id,
    query="which entrypoint should I use?",
    tags=["memory_type:rule"],
    tags_match="any_strict"
)
```

A nonempty strict tag filter narrows retrieval; an empty tag list alone does not constrain `any_strict` or `all_strict`. Verify the configured backend and returned results. A filter does not replace authorization.

---

### `query_timestamp`

Set for time-sensitive queries. Anchors relative temporal expressions and recency scoring to a specific point in time.

```python
from datetime import datetime, timezone

# "What was the team working on in January?"
client.recall(bank_id=bank_id, query="team priorities", query_timestamp="2025-01-31T23:59:59Z")

# Current context (most common)
client.recall(bank_id=bank_id, query="user preferences", query_timestamp=datetime.now(timezone.utc).isoformat())
```

---

## Reflecting

### Recall vs Reflect

| Use `recall` when | Use `reflect` when |
|-------------------|--------------------|
| Agent will reason over facts itself | You want MemoraNexus to reason and return an answer |
| You want to inspect available source facts | You need a synthesized response |
| You're building a RAG pipeline | You want an autonomous multi-step search loop |
| You prefer to do the reasoning in your application | You can accept additional reasoning work |
| You want to inspect individual retrieved facts | You need a contextual answer |

---

### `response_schema`

Use when you need structured output for programmatic consumption. Check `structured_output` and `structured_output_error`: the text answer can succeed while structured extraction fails.

```python
result = client.reflect(
    bank_id=bank_id,
    query="What are the user's top 3 technical preferences?",
    response_schema={
        "type": "object",
        "properties": {
            "preferences": {
                "type": "array",
                "items": {"type": "string"},
                "maxItems": 3
            },
            "confidence": {"type": "number", "minimum": 0, "maximum": 1}
        },
        "required": ["preferences", "confidence"]
    }
)
# Check result.structured_output and result.structured_output_error before using the values.
```

---

### Auditing and Debugging

| Option | Purpose |
|--------|---------|
| SDK `include_facts=True` | Includes supporting memories and mental models in `based_on` |
| SDK `include_tool_calls=True` | Includes a trace of tool and LLM calls for debugging |

Choose these options according to your audit and privacy requirements. Trace data can contain sensitive request and memory content; control access and retention.

---

## Mental Models

Mental models are stored answers to standing questions. Reading an existing model avoids generating that document on each read. Creation and refresh can be asynchronous, incur model calls, and fail; verify the operation and freshness.

### When to Create

- Common repeated queries that should return consistent answers
- Agents that repeatedly read the same stored answer, after measuring latency in their deployment
- User profiles or personas read on every request
- Knowledge summaries reviewed or approved by humans
- Cross-session state that changes slowly (preferences, skills, background)

### Tag Strategy

Use an initialized `client` and a separate test `bank_id` below. Creating and refreshing models can invoke a paid model.

Mental-model tags affect refresh input and filtered retrieval. They do not establish caller identity or authorization; enforce access separately.

```python
# Use a separate test bank; create a model for Alice's tagged memories.
client.create_mental_model(
    bank_id=bank_id,
    name="Alice's Technical Profile",
    source_query="Summarize Alice's technical background, preferred stack, and current projects",
    tags=["user:alice"],
)

# An untagged model can use memories across the bank; check permissions first.
client.create_mental_model(
    bank_id=bank_id,
    name="Team Engineering Standards",
    source_query="What are the team's agreed engineering standards and conventions?",
    # No tags — can read across the bank; authorization remains separate
)
```

### Refresh Strategy

| Trigger | When to use |
|---------|------------|
| Manual via API | After significant data updates or review cycles |
| `trigger={"refresh_after_consolidation": True}` | When observations update frequently and the model should stay current |

Create narrow, scoped models — one per knowledge dimension. A mental model titled "Everything about the user" is as useful as none.

**Model granularity examples for a personal assistant:**
- "User Profile" — demographics, preferences, stated goals
- "Current Projects" — active work, deadlines, blockers
- "Technical Stack" — languages, tools, frameworks used
- "Communication Style" — formality preferences, response length preferences

---

## Anti-patterns

| Anti-pattern | Problem | Fix |
|-------------|---------|-----|
| Removing needed context before retain | Can lose relationships, time references, and reasons | Preserve necessary details while following data-handling rules |
| Using a new random `document_id` on every retry | Can create duplicate documents | Reuse an ID only when replacement is intended; preserve versions separately |
| Omitting useful context | May make extraction ambiguous | Describe the source when useful |
| Using `metadata` for filtering | Metadata is not filterable | Use `tags` for anything you'll filter on |
| Vague or generic missions | Generic extraction = noisy, low-value memories | Be specific about domain, data type, what to ignore |
| Treating tags as authorization | Callers may choose or omit filters unless access is enforced | Authenticate and authorize on the server; use strict filters as an additional constraint |
| Recalling before asynchronous retain finishes | Newly submitted memories may not be available | Wait for the operation to complete and verify the result |
| One mental model for everything | Low accuracy, slow refresh, hard to scope | Create one model per knowledge dimension |
| `high` budget for every recall | Expensive, slow, usually unnecessary | Use `low` for simple lookups, `mid` default |
| Omitting a known `timestamp` | Ingestion time is used and may not describe the event | Provide the event time when known; use `"unset"` for timeless content |
