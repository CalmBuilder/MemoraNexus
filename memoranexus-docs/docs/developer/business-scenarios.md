---
title: Business scenarios and examples
description: Use projects, customer service, and knowledge search to explore the memory engine.
---

# Business scenarios and examples

Start with a business need, choose the appropriate capability, and check the result against its source. These examples use fictional data in separate test banks. **Answers shown by a model can vary**: verify important dates, amounts, and permissions against authoritative records and let your application make final decisions.

## Capability map

The expected outcomes below describe the intended behavior; **they do not mean every feature has been accepted against your deployment and data**. Test each capability and verify it against its source.

| Need | Approach | Expected result and details |
|---|---|---|
| Remember meetings, tickets, or conversations | Retain text with a document ID and tags. | Find extracted facts and trace them to the source; see [Retain](/developer/retain). |
| Find past information | Recall with semantic, keyword, graph, and temporal retrieval. | Find relevant facts for a question; see [Recall](/developer/retrieval). |
| Answer using several memories | Reflect searches information and generates an answer with optional supporting facts. | Inspect a contextual answer and its sources; see [Reflect](/developer/reflect). |
| Separate users, teams, or projects | Use separate banks and enforce authentication and authorization in your application. | Store memories in separate banks; see [Memory banks API](/developer/api/memory-banks). |
| Filter by department, topic, or date | Add tags and use strict tag matching, groups, or a temporal window. | Narrow the candidates; see [Recall API](/developer/api/recall). |
| Ingest documents with source tracking | Upload supported files or retain text with a document ID; inspect asynchronous operation status. | Process searchable content and trace its document; formats depend on configuration. See [Documents API](/developer/api/documents) and [Retain API](/developer/api/retain). |
| Search policy or handbook passages | Ingest files or text into a knowledge bank and search passages. | Return original passages and document IDs; see [Knowledge banks](/developer/knowledge-banks). |
| Follow connections between people and projects | Use extracted entities, relationships, and graph retrieval. | Find memories connected through shared entities; see [Recall](/developer/retrieval). |
| Consolidate scattered facts | Enable consolidation and inspect observations derived from facts. | Produce updateable conclusions; see [Observations](/developer/observations). |
| Track a standing question | Create and refresh a mental model, such as a customer's communication preferences. | Save and update an answer to that question; see [Mental models](/developer/mental-models). |
| Maintain team knowledge pages | Configure page questions, folders, and refresh behavior. | Generate browsable, refreshable topic pages; see [Pages](/developer/pages). |
| Reduce the cost of some simple decisions | Configure a compatible decision model for supported operations. | Delegate some filtering, ranking, or refresh decisions; results depend on configuration. See [Decision models](/developer/decision-models). |
| Create similar business banks | Define and apply a bank template. | Reuse initialization settings; see [Bank templates](/developer/api/bank-templates). |
| Notify a business system | Register webhooks for retain, consolidation, or model refresh events. | Receive and verify notifications; see [Webhooks API](/developer/api/webhooks). |
| Diagnose unexpected recall | Use recall analysis or trace and inspect filters, candidates, and operation status. | Identify retrieval or filtering problems; see [Recall](/developer/retrieval) and [Operations API](/developer/api/operations). |
| Integrate applications and agents | Use the API, SDK, MCP, or Hermes plugin. | Use memories in an actual application workflow; see [API](/developer/api/quickstart), [Python SDK](/sdks/python), [MCP](/developer/mcp-server), and [Hermes](/developer/hermes-agent-integration). |
| Inspect risk and operational health | Configure memory defense and inspect logs, monitoring, and model usage. | Diagnose unexpected inputs or processing failures; see [Memory defense](/developer/memory-defense) and [Monitoring](/developer/monitoring). |
| Configure, back up, and recover | Configure models and storage, then back up and test restoration. | Retain data through restart and restore from a tested backup; see [Configuration](/developer/configuration) and [Storage](/developer/storage). |

Banks and tags organize and filter data; **they are not authentication or authorization**. A multi-user application and its deployment must enforce identity, bank access, and secret management. Do not trust bank IDs or tags supplied by an arbitrary client.

## Example 1: remember a project decision

Create a new test-only memory bank in the console with ID `demo-starship`. If that ID already exists, choose a new ID and update the variable below. Do not run this example against an existing business bank.

Start the service and database, and configure a working server-side model for fact extraction and reflection. Run these commands on the service host; for remote access use an address reachable from your client. If authentication is enabled, attach the required credentials using your normal secure method.

```bash
export MN_API_URL="http://127.0.0.1:8888"
export MN_BANK_ID="demo-starship"
curl -fsS "$MN_API_URL/health/ready"
```

To limit calls for this example, disable automatic consolidation in this **new test bank**. Fact extraction still calls a model. Enable consolidation when your application needs observations and mental models.

```bash
curl -fsS -X PATCH "$MN_API_URL/v1/default/banks/$MN_BANK_ID/config" \
  -H 'Content-Type: application/json' \
  -d '{"updates":{"enable_auto_consolidation":false}}'
```

Retain a fictional meeting note:

```bash
curl -fsS --max-time 180 -X POST "$MN_API_URL/v1/default/banks/$MN_BANK_ID/memories" \
  -H 'Content-Type: application/json' \
  -d '{
    "items": [{
      "content": "At the December 4, 2026 meeting, Lin Lan was confirmed as the Starship project lead, with a budget of 720,000 yuan and acceptance on January 20, 2027. The budget changed because the customer added data migration work.",
      "document_id": "meeting-demo-001",
      "tags": ["project:starship"]
    }],
    "async": false
  }'
```

This synchronous request waits for completion but still calls a model. Reusing `document_id` replaces the existing document and its extracted memories; **do not overwrite real history that must be retained**. With asynchronous ingestion, an operation ID only means the task was accepted; check its final status.

Recall the facts:

```bash
curl -fsS --max-time 180 -X POST "$MN_API_URL/v1/default/banks/$MN_BANK_ID/memories/recall" \
  -H 'Content-Type: application/json' \
  -d '{
    "query": "Who leads the Starship project, what are its budget and acceptance date, and why did the budget change?",
    "types": ["world", "experience"],
    "budget": "mid",
    "max_tokens": 2048,
    "tags": ["project:starship"],
    "tags_match": "any_strict"
  }'
```

Inspect `results` against the meeting note. The model may split the note into several facts. If the facts are missing, inspect the retain response, bank ID, tags, and model configuration; an HTTP success alone is not sufficient.

Ask Reflect to formulate an answer:

```bash
curl -fsS --max-time 180 -X POST "$MN_API_URL/v1/default/banks/$MN_BANK_ID/reflect" \
  -H 'Content-Type: application/json' \
  -d '{
    "query": "Who is the project lead, what is the budget and acceptance date, and why did the budget change?",
    "budget": "low",
    "max_tokens": 512,
    "tags": ["project:starship"],
    "tags_match": "any_strict",
    "fact_types": ["world", "experience"],
    "exclude_mental_models": true,
    "include": {"facts": {}}
  }'
```

Inspect `text` and `based_on`, then compare with the original in the console or `GET /v1/default/banks/{bank_id}/documents/meeting-demo-001`. A fluent answer is not proof of correctness. The `usage` field helps inspect model consumption.

## Example 2: customer preferences and isolation

A support team wants to remember that customer A prefers email and customer B prefers telephone:

1. Create separate test banks for A and B and retain each fictional preference in the corresponding bank.
2. Recall the preferred channel in each bank and compare the result with that customer's source.
3. Try accessing the other bank with each customer's credentials and check that your deployment's authorization policy rejects unauthorized access. Bank separation does not provide authorization by itself.
4. Record the source and date when a preference changes. Use separate document IDs when an audit history is required, and decide in your application which source is current.

Tags such as `channel:email` and `topic:billing` can narrow a search. Control security-relevant filters on a trusted server. Do not retain passwords, tokens, or sensitive information that should not be stored long term.

## Example 3: retrieve a policy passage

A memory bank stores facts extracted from experiences. A knowledge bank searches passages from ingested material. They manage data separately: creating a knowledge bank does not automatically copy existing files into it.

This example creates a timestamped test knowledge bank and ingests a fictional policy. It does not call Reflect; knowledge search can still require downloading or running an embedding model. Make sure your deployment has knowledge banks enabled. New configurations created by `app.sh` default to `MEMORANEXUS_API_KB_EMBEDDINGS_PROVIDER=text`, reusing the memory engine's embedding model for text and the text layer of documents. Semantic search over images, audio, or video requires a separately configured multimodal embedder.

An older configuration using the local multimodal provider can fail if dependencies such as `torch` are absent. Check for existing documents before changing providers. **Do not switch embedding models for a nonempty knowledge bank without a migration**: models can be incompatible even when their vector dimensions match. Back up and separately plan and validate vector rebuilding and migration. Re-ingesting identical content may be skipped as unchanged, so do not assume a simple re-upload rebuilds vectors.

```bash
export MN_API_URL="${MN_API_URL:-http://127.0.0.1:8888}"
export MN_KB_ID="demo-policy-$(date +%s)"
curl -fsS -X POST "$MN_API_URL/v1/default/knowledge-banks" \
  -H 'Content-Type: application/json' \
  -d "{\"bank_id\":\"$MN_KB_ID\"}"

curl -fsS --max-time 180 -X POST "$MN_API_URL/v1/default/knowledge-banks/$MN_KB_ID/ingest" \
  -H 'Content-Type: application/json' \
  -d '{
    "items": [{
      "document_id": "policy-demo-001",
      "text": "Example policy: department heads must approve business trips in advance. Travel and accommodation claims require valid receipts.",
      "tags": ["policy"]
    }],
    "async": false
  }'

curl -fsS --max-time 180 -X POST "$MN_API_URL/v1/default/knowledge-banks/$MN_KB_ID/search" \
  -H 'Content-Type: application/json' \
  -d '{"query":"Who approves a business trip?","budget":"low","max_tokens":512}'
```

Inspect the passage `text` and `document_id` in `results`. For a real policy, also check the document version, effective date, and the user's authorization. Re-ingesting the same `document_id` replaces the existing document; use separate IDs and manage effective dates when versions must be retained.

## Example 4: create a reviewable project summary

Using the test bank from example 1, create a mental model for the project lead, budget, acceptance date, and the reason for the budget change. This submits a background reflection that can call a model multiple times. The example does not schedule automatic refreshes. Choose another ID if `demo-project-summary` already exists.

```bash
curl -fsS -X POST "$MN_API_URL/v1/default/banks/$MN_BANK_ID/mental-models" \
  -H 'Content-Type: application/json' \
  -d '{
    "id": "demo-project-summary",
    "name": "Starship project decision summary",
    "source_query": "Who is the Starship project lead, what are the budget and acceptance date, and why did the budget change?",
    "tags": ["project:starship"],
    "max_tokens": 512,
    "trigger": {"refresh_after_consolidation": false}
  }'
```

The returned `operation_id` means the refresh was submitted, not that it finished. Set it below, check that the operation completed, and then read the summary:

```bash
export MN_OPERATION_ID="replace-with-returned-operation-id"
curl -fsS "$MN_API_URL/v1/default/banks/$MN_BANK_ID/operations/$MN_OPERATION_ID"
curl -fsS "$MN_API_URL/v1/default/banks/$MN_BANK_ID/mental-models/demo-project-summary"
```

The expected summary covers Lin Lan, 720,000 yuan, January 20, 2027, and the added data migration work. Compare every item with the meeting note. When facts change, refresh the model manually or automatically as configured; an old summary is not a live source of truth.

## Example 5: notify a ticketing system

A ticketing system needs an update after a meeting note has been retained:

1. Prepare an HTTP receiver and signing secret under your control. Start in a test environment and check that MemoraNexus can reach it.
2. Register a webhook in the test memory bank for `retain.completed`, with the signing secret. See the [Webhook API](/developer/api/webhooks) for the request format.
3. Retain another fictional meeting note and wait for processing and delivery. Check `event`, `bank_id`, and `data.document_id` at your receiver, and inspect delivery status in the console or delivery API.
4. Verify the signature over the raw request body and deduplicate by `event_id` before updating a ticket. Delivery failures are retried, so an event can arrive more than once; inspect delivery records when troubleshooting.

The expected outcome is an event identifying the bank and document, without repeatedly polling. Actual delivery depends on your network and receiver and must be verified in your own test environment.

## Go further

- **Long-term summaries:** After retaining facts and completing consolidation, create a mental model with a specific question and inspect its sources, refresh operation, and result. Refreshing can call a model multiple times. A summary is not an original source.
- **Event notifications:** Configure a controlled webhook receiver for events such as `retain.completed` and `mental_model.refreshed`. Test signatures, events, and delivery records before automating a workflow. Handle actual delivery failures rather than assuming every notification arrived.
- **Files, entities, and troubleshooting:** Ingest supported files, inspect documents and entity relationships, and use recall analysis and operation status to diagnose results. File parsing and recognition depend on the format and deployment configuration.
- **Backups and operations:** Back up the database and manage access using your deployment procedures; test restoration before depending on it. Verify bank IDs before deleting test data.

For plain-language definitions, see [Concepts in plain language](/developer/concepts-in-plain-language). To connect an agent, see [Hermes Agent integration](/developer/hermes-agent-integration).
