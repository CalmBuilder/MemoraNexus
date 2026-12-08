

# Reflect: Agentic Reasoning with Disposition

> **📝 Model required**
>
The initial `app.sh` configuration uses an LLM provider of `none`. Configure an available LLM provider before using Reflect; it cannot answer with provider `none`.
When you call `reflect()`, MemoraNexus can use an **agentic loop** to search for evidence and generate a contextual response influenced by the bank's disposition. Retrieval, model output, and available evidence can vary.

**Figure: Reflect Agent Loop.** An animated diagram on the docs site; its narration, step by step:

- **reflect()**
  1. reflect() gets a question that needs reasoning, not just lookup.
  2. The bank’s mission, disposition and eligible directives inform the agent’s instructions before retrieval.
  3. The agent can call one or more tools in an iteration. It can begin with curated mental models.
  4. A fresh mental model can be enough to answer. This one covers the team, not the ML project, so the agent keeps looking.
  5. In this example, observations consolidate information from multiple facts.
  6. Observation search reports stale because some facts have not yet been consolidated. The agent can search stored facts for more evidence.
  7. recall() searches stored facts using the configured retrieval strategies. Important facts should be checked against their sources.
  8. The newer fact is what the stale observation was missing: Alice asked to move to ML herself.
  9. Recall may include source chunks when configured; expand can request additional source context when available.
  10. The agent calls done. Cited IDs are filtered against retrieved items. The iteration limit depends on configuration and budget; a search can return no evidence.
  11. The response can be influenced by applicable directives and disposition. Evidence can be requested and should be checked.

The diagram illustrates one possible path, not a guaranteed tool order or result.

---

## How It Works

Unlike simple retrieval, reflect is an **agentic system** that:

1. **Autonomously gathers evidence** — The agent decides what information it needs and calls appropriate tools
2. **Uses hierarchical retrieval** — Can search mental models, observations, and stored facts
3. **Applies disposition** — Shapes reasoning based on the bank's personality traits
4. **Applies applicable directives** — Passes global rules and rules matching the reflect tag scope to the model
5. **Cites sources** — Can identify memories and observations used

### The Agentic Loop

The reflect agent runs in a loop with access to these tools:

| Tool | Purpose | Priority |
|------|---------|----------|
| `search_mental_models` | User-curated summaries — the top match is returned in full even above the budget; later matches are packed individually when they fit, otherwise shown as snippets | Configuration dependent |
| `read_mental_models` | Read selected pages using a token budget; the first readable page can exceed it | When a snippet looks relevant |
| `search_observations` | Consolidated knowledge | High |
| `recall` | Stored facts (verify against their original sources) | Fallback |
| `expand` | Get more context for a memory | As needed |
| `done` | Complete with final answer | When ready |

The agent:
- **Attempts retrieval** before answering; no relevant evidence may be found, and the request can fail.
- **Uses a bounded number of iterations**; current code derives the limit from server configuration and the request budget.
- **Filters cited IDs** against retrieved items; this does not establish that the answer or source is true.

### Hierarchical Retrieval Strategy

The agent can use this retrieval hierarchy when the relevant tools are available:

1. **[Mental Models](api/mental-models.md)** — User-curated summaries you've pre-computed for common queries
2. **[Observations](observations.md)** — Consolidated knowledge with freshness awareness
3. **Stored Facts** — Candidate evidence for verification when observations are stale

**Mental models** are saved reflect responses that you create for frequently asked questions. They can be useful curated knowledge; retrieval order depends on configuration, and decision-model mode can search layers in parallel. See the [Mental Models API](api/mental-models.md) for how to create and manage them.

When an observation search reports **stale** results, the agent may search stored facts for support. Verify important claims against their original sources.

### Decision-Model Orchestration {#decision-model-orchestration}

When an enabled [decision model](./decision-models.md) is configured for Reflect, it can reduce LLM turns:

1. The LLM can rewrite the request as a search query.
2. Enabled retrieval layers can run **in parallel** using that query.
3. The decision model can filter evidence and assess whether it is sufficient.
4. The LLM can answer or continue retrieval based on the result and available budget.

The actual calls and layers depend on configuration, available evidence and failures; lower cost or a successful answer is not guaranteed.

If the evidence-sufficiency check fails, the loop falls back to LLM-driven agent turns. If evidence pruning fails, it keeps the unfiltered evidence and can continue the decision-model flow. The overall request can still fail. Currently this mode supports only the `memoranexus` and `typesafe` providers; with another provider Reflect keeps agent turns and logs a warning. Turn it off for one bank with [`reflect_use_decision_model: false`](configuration.md#reflect).

---

## Why Reflect?

Retrieving information and reasoning over it are different tasks; output consistency depends on the model, configuration and evidence.

### The Problem

Without reflect:
- **Consistent character**: The application must manage response style itself
- **Knowledge synthesis**: A separate process is needed to connect related facts
- **Reasoning context**: The application must supply accumulated knowledge itself
- **Differentiated responses**: The application must configure its own behavior

### The Value

With reflect:
- **Consistent character**: A "detail-oriented, cautious" bank emphasizes risks and thorough planning
- **Evolving knowledge**: Observations strengthen and adapt as evidence accumulates
- **Contextual reasoning**: "Based on what I know about your team's remote work success..."
- **Differentiated behavior**: Support bots sound diplomatic, code reviewers sound direct

### When to Use Reflect

| Use `recall()` when... | Use `reflect()` when... |
|------------------------|-------------------------|
| You need raw facts | You need reasoned interpretation |
| You're building your own reasoning | You want disposition-consistent responses |
| You need maximum control | You want the bank to "think" for itself |
| Simple fact lookup | Forming recommendations |

**Illustrative examples (not complete SDK calls):**
- `recall("Alice")` → Retrieves matching memories within the request filters and limits.
- `reflect("Should we hire Alice?")` → Can use relevant evidence to generate an answer; check citations and conclusions.

---

## Disposition Traits

When you create a memory bank, you can configure its disposition using three traits. These traits influence how the bank interprets information and reasons during `reflect()`:

| Trait | Scale | Low (1) | High (5) |
|-------|-------|---------|----------|
| **Skepticism** | 1-5 | Trusting, accepts information at face value | Skeptical, questions and doubts claims |
| **Literalism** | 1-5 | Flexible interpretation, reads between the lines | Literal interpretation, takes things at face value |
| **Empathy** | 1-5 | Detached, focuses on facts | Empathetic, considers emotional context |

### Mission: Natural Language Identity

Beyond numeric traits, you can provide a natural language **mission** that describes the bank's identity and reasoning context:

Use a disposable test service and an authorized account. This example creates a randomly named bank and updates its configuration; it does not delete the bank. Save the printed ID for any later, deliberate cleanup. Install a compatible SDK and set the API URL and token for your deployment.

```python
from uuid import uuid4

from memoranexus_client import MemoraNexus

bank_id = f"reflect-example-{uuid4().hex}"
api_url = os.environ.get("MEMORANEXUS_API_URL", "http://127.0.0.1:8888")
api_key = os.environ.get("MEMORANEXUS_API_KEY") or None

with MemoraNexus(base_url=api_url, api_key=api_key) as client:
    client.create_bank(bank_id=bank_id)
    client.update_bank_config(
        bank_id,
        reflect_mission="You are a software architect. Prefer simple, well-supported designs.",
        disposition_skepticism=4,
        disposition_literalism=4,
        disposition_empathy=2,
    )

print("Created test bank:", bank_id)
```

The reflect mission frames how the agent reasons and responds:
- Provides identity context: who the agent is and what it cares about
- Shapes how disposition traits are applied in practice
- Keeps reasoning consistent across conversations

> **ℹ️ Per-operation missions**
>
The reflect mission only affects `reflect()`. To steer what gets extracted during `retain()`, use [`retain_mission`](api/memory-banks.md#retain-configuration). To control what gets synthesised into observations, use [`observations_mission`](api/memory-banks.md#observations-configuration).
---

## Disposition Shapes Reasoning

Two banks with different dispositions, given identical facts about remote work:

**Bank A** (low skepticism, high empathy):
> "Remote work enables flexibility and work-life balance. The team seems happier and more productive when they can choose their environment."

**Bank B** (high skepticism, low empathy):
> "Remote work claims need verification. What are the actual productivity metrics? The anecdotal benefits may not translate to measurable outcomes."

**Same facts → Potentially different conclusions** because disposition can influence interpretation.

---

## Disposition Presets by Use Case

Different use cases benefit from different disposition configurations:

| Use Case | Recommended Traits | Why |
|----------|-------------------|-----|
| **Customer Support** | skepticism: 2, literalism: 2, empathy: 5 | Trusting, flexible, understanding |
| **Code Review** | skepticism: 4, literalism: 5, empathy: 2 | Questions assumptions, precise, direct |
| **Legal Analysis** | skepticism: 5, literalism: 5, empathy: 2 | Highly skeptical, exact interpretation |
| **Therapist/Coach** | skepticism: 2, literalism: 2, empathy: 5 | Supportive, reads between lines |
| **Research Assistant** | skepticism: 4, literalism: 3, empathy: 3 | Questions claims, balanced interpretation |

---

## Directives: Expressed Rules {#directives-hard-rules}

Disposition traits influence reasoning style. **Directives** express rules for the model when they apply to the current reflect scope. Untagged directives are global; tagged directives require matching reflect tags. This does not guarantee model compliance. See [Memory Banks: Directives](api/memory-banks.md#directives) for matching and defaults.

### When to Use Directives

Use directives to communicate desired constraints, for example:

- **Compliance rules**: "Never recommend specific stocks or financial products"
- **Privacy constraints**: "Never share personal data with third parties"
- **Style requirements**: "Always respond in formal English"
- **Domain guardrails**: "Always cite sources when making factual claims"

### Directive Scope and Tags

Untagged directives are eligible for any request scope; tagged directives require matching request tag conditions. Without `tags` or `tag_groups` conditions, only untagged directives are eligible. Setting `apply_all_directives: true` ignores request-side tag filtering, but does not bypass the caller's server-side scope. Reflect loads only the first page of up to 100 matching active directives, so it may omit others. See [Memory Banks: Directive Scope and Tags](api/memory-banks.md#directive-scope-and-tags).

> **🚨 Authorization and enforcement**
>
Tags and directives do not provide authentication or authorization. Models can deviate from directives; enforce access, privacy and compliance requirements separately in the application or service.
### Directives vs Disposition

| Aspect | Disposition | Directives |
|--------|-------------|------------|
| **Nature** | Soft influence | Instructions for the model |
| **Effect** | Shapes interpretation and tone | Requests the model to follow the rules |
| **Violation** | Possible | Possible; enforce critical requirements separately |
| **Example** | High skepticism → questions claims | "Never make medical diagnoses" |

> **💡 Tip**
>
Use disposition for personality and character. Use directives for compliance and guardrails.
See [Memory Banks: Directives](api/memory-banks.md#directives) for how to create and manage directives.

---

## What You Get from Reflect

When you call `reflect()`:

**Returns:**
- **Response text** — Disposition-influenced answer from the agent
- **based_on** — Optional evidence: request HTTP `include.facts: {}` or use SDK `include_facts=True`.
- **trace** — Optional tool and LLM call trace: request HTTP `include.tool_calls: {}` or use SDK `include_tool_calls=True`.
- **structured_output** — Optional parsed response when `response_schema` is supplied; extraction can fail.
- **usage** — Token usage metrics when available.

**Illustrative response:** Request HTTP `include: {"facts": {}}` to include `based_on`.

```json
{
  "text": "Based on Alice's ML expertise and her work at Google, she'd be an excellent fit for the research team lead position...",
  "based_on": {
    "memories": [
      {"id": "mem-123", "text": "Alice has 5 years of ML experience", "type": "world"},
      {"id": "mem-456", "text": "Alice worked at Google on search ranking", "type": "experience"}
    ],
    "mental_models": [],
    "directives": [
      {"id": "dir-001", "name": "Formal Language", "content": "Always respond in formal English"}
    ]
  },
  "usage": {"input_tokens": 1500, "output_tokens": 500, "total_tokens": 2000}
}
```

The agent attempts to gather evidence and filter cited IDs. A returned citation does not guarantee the answer is accurate.

---

## Structured Output

Reflect returns prose by default. Pass a `response_schema` (a JSON Schema **object** with a
`properties` map) to *also* get a machine-readable version of the same answer:

```json
{
  "query": "How does Alice fit the research lead role?",
  "response_schema": {
    "type": "object",
    "properties": {
      "recommendation": { "type": "string" },
      "strengths": { "type": "array", "items": { "type": "string" } },
      "confidence": { "type": "number" }
    },
    "required": ["recommendation"]
  }
}
```

On successful extraction, the response can carry both the prose and the structured view:

```json
{
  "text": "Based on Alice's ML expertise and her work at Google, she'd be an excellent fit...",
  "structured_output": {
    "recommendation": "Strong fit for research lead",
    "strengths": ["5 years of ML experience", "Search ranking at Google"],
    "confidence": 0.9
  }
}
```

**How it works.** Current code first generates a natural-language answer and then asks the model to extract a structured view. This can involve an additional model call. The result is not guaranteed to be faithful or factually correct; validate important fields against the answer and original evidence.

**When extraction fails.** If the main Reflect operation succeeds but structured extraction fails, current code can return the prose answer with `structured_output_error` and no `structured_output`. A missing field alone does not establish why it is absent. Failures in the main operation can still fail the request.

**Schema rules.** In current code, `properties` must be a non-empty object; an optional top-level `type`, if supplied, must be `object`. Supported property types include `string`, `number`, `integer`, `boolean`, `array`, and `object`; a supplied `required` list must name declared properties. The API validates this schema shape before the call. Extraction still depends on the model, and an empty required value is logged rather than rejected by this extraction step.

### Structured output for mental models

A pinned mental model can carry its own `response_schema` in its trigger config. When structured extraction succeeds, a refresh can store `structured_output` next to the markdown content. Current code uses the **final stored document** as its extraction input, including for delta-mode refreshes. Validate the extracted result; it is not guaranteed to reproduce the whole document.

### Building a schema (no code)

In the control plane, the reflect view and the mental-model dialogs include a **Build schema**
editor with a **Visual** mode (add fields — name, type, required, description) and a **Code** mode
(raw JSON). The page itself shows only whether a schema is set; all editing happens in the
builder, so you never hand-write JSON unless you want to.

---

## Why Disposition Matters

Without disposition, all AI assistants sound the same. With disposition:

- **Customer support bots** can be diplomatic and empathetic
- **Code review assistants** can be direct and thorough
- **Creative assistants** can be open to unconventional ideas
- **Risk analysts** can be appropriately cautious

Disposition creates **consistent character** across conversations while observations **evolve with evidence**.

---

## Next Steps

- [**Observations**](./observations.md) — How knowledge is consolidated
- [**Retain**](./retain.md) — How rich facts are stored
- [**Recall**](./retrieval.md) — How multi-strategy search works
- [**Reflect API**](./api/reflect.md) — Code examples and parameters
