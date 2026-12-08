---
title: Memory Concepts in Plain Language
sidebar_label: Concepts in Practice
---

# Memory Concepts in Plain Language

This guide explains **Retain, the Recall Analyzer, Reflect, mental models, and webhooks** using a simple project example. You can use the management console or the HTTP examples below.

Suppose you want an assistant to remember that Lin leads the Starboat project, its budget is 720,000 yuan, and acceptance is due on January 20, 2027. Later, the assistant can find those facts or prepare an answer from the stored evidence.

| Name | In plain language | What it does |
| --- | --- | --- |
| **Retain** | Give information to a memory bank | Stores a document and, depending on configuration, extracts searchable facts |
| **Recall Analyzer** | A dashboard for a search | Shows which memories were found, retrieval paths, and how results were ranked |
| **Reflect** | Ask an assistant to research its memories | Uses related evidence to compose an answer with available references |
| **Mental model** | A saved answer to a recurring question | Stores a summary that can be read and refreshed as configured |
| **Webhook** | Notify another system when something happens | Sends subscribed events to a receiver you provide |

## Before you begin

Run `./app.sh start` from the project directory, then select or create a memory bank in the console. These examples use the local API and a new bank:

```bash
MN_API="http://127.0.0.1:8888"
MN_BANK="example-project-$(python3 -c 'import uuid; print(uuid.uuid4().hex)')"
printf 'Demo bank: %s\n' "$MN_BANK"

curl --fail --silent --show-error \
  -X PUT "$MN_API/v1/default/banks/$MN_BANK" \
  -H 'Content-Type: application/json' \
  -d '{"name":"Starboat project example"}'
```

The command generates a random UUID for the demo bank; select the printed ID in the console later. The people, project, and amounts in these examples are fictional. The examples assume the API has no additional authentication configured; add the credentials required by your own deployment. **Banks and tags organize and filter data; they do not replace authentication or access control.**

Retain, Reflect, and mental-model generation normally need a configured model. Model, remote embedding, and automatic-consolidation services may incur charges. Start with a small amount of fictional data and check your provider's usage.

## 1. Retain: turn information into memories {#retain}

**What it is:** Retain is the write entry point. You send text or a document; the service stores it and, depending on configuration, extracts facts, entities, and time information for later retrieval. Related facts may also be consolidated in the background.

**When to use it:** Save a customer's preferences, meeting decisions, maintenance records, or an agent's experience after completing a task.

**How to use it:** Select the demo bank and submit text with a stable `document_id`. By default, writing the same `document_id` again in the same bank replaces the old document content and extracted memories, so do not reuse this ID in a business bank. This request is asynchronous: save the returned operation ID and wait for completion before recalling the data.

```bash
curl --fail --silent --show-error \
  -X POST "$MN_API/v1/default/banks/$MN_BANK/memories" \
  -H 'Content-Type: application/json' \
  -d '{
    "items": [{
      "content": "Lin leads the Starboat project. Its budget is 720,000 yuan and acceptance is due January 20, 2027.",
      "document_id": "meeting-001",
      "tags": ["project:starboat"]
    }],
    "async": true
  }'
```

Copy the returned `operation_id` into this command:

```bash
MN_OPERATION_ID="replace-with-the-returned-operation-id"
curl --fail --silent --show-error \
  "$MN_API/v1/default/banks/$MN_BANK/operations/$MN_OPERATION_ID"
```

Wait for `completed`; if child operations are listed, check that they have completed too. If a task fails or remains pending, inspect the operation and service logs. A document may produce several facts or none; inspect the actual results rather than assuming a fixed extraction.

[Retain concepts](./retain.md) · [Retain API](./api/retain.md)

## 2. Recall Analyzer: understand a search {#recall-analyzer}

**What it is:** Recall finds relevant stored information. The console's **Recall Analyzer** is a diagnostic view that sends a Recall request with `trace: true` and displays retrieval paths, merged rankings, and results.

**When to use it:** If an answer is incomplete, check whether the information was stored, then whether it was retrieved, and inspect tags, dates, and ranking. The analyzer diagnoses retrieval; it is not itself the model's final answer.

**In the console:**

1. Select the demo bank ID printed by the command above.
2. Open **Recall Analyzer** and ask, “What is Starboat's budget and acceptance date?”
3. Select fact types, tags, time range, and search budget as needed, then run Recall.
4. Inspect results and trace details. Enable source chunks in the view when you need to check the original wording.

The equivalent API request is:

```bash
curl --fail --silent --show-error \
  -X POST "$MN_API/v1/default/banks/$MN_BANK/memories/recall" \
  -H 'Content-Type: application/json' \
  -d '{
    "query": "What is the Starboat project budget and acceptance date?",
    "types": ["world", "experience"],
    "budget": "low",
    "max_tokens": 1024,
    "tags": ["project:starboat"],
    "tags_match": "any_strict",
    "trace": true
  }'
```

`results` contains memories and `trace` contains diagnostic information. Available retrieval paths depend on your configuration. `any_strict` requires at least one supplied tag and excludes untagged memories. If nothing is returned, check the bank, operation status, tags, and fact types. A score alone does not prove that a fact is correct.

**Two different analyzers:** The console's Recall Analyzer shows the overall search trace. `MEMORANEXUS_API_QUERY_ANALYZER` configures how the backend recognizes time expressions such as “last month”; it is a different component.

[Retrieval and ranking](./retrieval.md) · [Recall API](./api/recall.md)

## 3. Reflect: answer using memories {#reflect}

**What it is:** Reflect searches available mental models, observations, or raw facts and asks a model to formulate an answer. Recall returns the retrieved memories; Reflect tries to answer the question using evidence.

**When to use it:** Summarize a customer's long-term preferences, explain why a project changed, or prepare a background briefing. Use Recall directly when your application wants the raw results.

**How to use it:** Open **Reflect** in a selected bank or call the API:

```bash
curl --fail --silent --show-error \
  -X POST "$MN_API/v1/default/banks/$MN_BANK/reflect" \
  -H 'Content-Type: application/json' \
  -d '{
    "query": "Using stored memories, summarize Starboat’s lead, budget, and acceptance date.",
    "budget": "low",
    "max_tokens": 512,
    "include": {"facts": {}}
  }'
```

`text` is the answer; `based_on` can contain supporting memories depending on the request and result. Check references and original material, especially for dates, money, or changed facts. Models can make mistakes, so important decisions need human review.

`budget: "low"` can reduce the permitted reasoning steps, but a Reflect request can still make multiple model calls. `max_tokens` limits the response, not total input tokens or total cost.

[Reflect concepts](./reflect.md) · [Reflect API](./api/reflect.md)

## 4. Mental models: save an answer to a common question {#mental-models}

**What it is:** A mental model is a summary generated from memories and saved for reuse. Give the system a recurring question, such as “What is the Starboat project's current status?” The initial answer is generated in the background, then can be read or refreshed.

**When to use it:** Maintain a customer preference summary, project status, or reusable context for an agent.

**In the console:** Open **Pages** in a bank, select **Mental Models**, enter a name and source question, then check the background operation and review the saved content and sources.

**API example:**

```bash
curl --fail --silent --show-error \
  -X POST "$MN_API/v1/default/banks/$MN_BANK/mental-models" \
  -H 'Content-Type: application/json' \
  -d '{
    "id": "project-progress",
    "name": "Starboat project status",
    "source_query": "Summarize the Starboat project lead, budget, and acceptance date from memories.",
    "tags": ["project:starboat"],
    "max_tokens": 256,
    "trigger": {"budget": "low", "refresh_after_consolidation": false}
  }'
```

The response includes `mental_model_id` and `operation_id`. Wait for the operation to complete, then read the saved summary:

```bash
curl --fail --silent --show-error \
  "$MN_API/v1/default/banks/$MN_BANK/mental-models/project-progress"
```

This example uses a fixed ID; choose another if it already exists. Creation starts a background generation. **Reading saved content does not regenerate it.** The example disables refresh after consolidation and sets no schedule; configure automatic updates explicitly when needed. Generation and refresh can each make multiple model calls, and `max_tokens` is not a total-cost cap.

[Mental model concepts](./mental-models.md) · [Creation, refresh, and history](./api/mental-models.md)

## 5. Webhooks: notify your application {#webhooks}

**What it is:** A webhook is an outbound notification. You register an HTTP receiver you control; MemoraNexus sends requests to it when subscribed events happen. You must provide the receiver and handle repeat deliveries.

**When to use it:** Update a business status after a document's memories are written, notify a workflow after consolidation, or refresh your own cache after a mental model changes.

**In the console:** Open Webhook settings for the bank, enter the receiver URL and signing secret, choose events, and save. Start the receiver first, trigger an event, and check delivery history.

**API example:** Replace the URL with your own reachable HTTPS receiver. This example reads the signing secret interactively rather than placing it in example code.

```bash
MN_WEBHOOK_URL="https://your-service.example/webhooks/memory"
read -r -s -p "Webhook signing secret: " MN_WEBHOOK_SECRET; printf '\n'
export MN_WEBHOOK_URL MN_WEBHOOK_SECRET
python3 - <<'PY' | curl --fail --silent --show-error \
  -X POST "$MN_API/v1/default/banks/$MN_BANK/webhooks" \
  -H 'Content-Type: application/json' --data-binary @-
import json, os
print(json.dumps({
    "url": os.environ["MN_WEBHOOK_URL"],
    "secret": os.environ["MN_WEBHOOK_SECRET"],
    "event_types": ["retain.completed"],
}))
PY
unset MN_WEBHOOK_SECRET
```

The response includes the webhook `id` but does not echo its secret. Retain another test document; the receiver should receive a `retain.completed` event. A batch can emit one event per document; retries can deliver the same event again, so deduplicate by `event_id` and verify the signature. Inspect deliveries with:

```bash
MN_WEBHOOK_ID="replace-with-the-returned-webhook-id"
curl --fail --silent --show-error \
  "$MN_API/v1/default/banks/$MN_BANK/webhooks/$MN_WEBHOOK_ID/deliveries"
```

The receiver must be reachable from the **API server or container**. Loopback and private-network destinations are blocked by default. For an internal receiver, an administrator can set the minimal `MEMORANEXUS_API_WEBHOOK_ALLOWED_HOSTS` allowlist on the server and restart it. Do not broadly allow an entire internal network just for a test.

[Webhook events, signatures, and retries](./api/webhooks.md)

## Where should I start?

A practical order is: **create a bank → Retain information → inspect Recall → ask Reflect → save a mental model if useful → configure a webhook when you need notifications**. If a step fails, check its operation status and input before continuing.
