---
title: "How to Move Your Agent's Memory Off a Vector Database"
authors: [benfrank241]
slug: "2026/07/28/migrate-agent-memory-off-vector-database"
date: 2026-07-28T12:00
tags: [memoranexus, agent-memory, vector-database, migration, pinecone, chroma, tutorial]
description: "A practical guide to migrating agent memory off a vector database like Pinecone or Chroma to MemoraNexus: what to export, how to map it, and what you gain."
image: /img/blog/migrate-agent-memory-vector-database-brand.png
hide_table_of_contents: true
---

> **API token examples:** `YOUR_API_TOKEN` is a placeholder for a token provided by your server operator only if authentication is required; the default local server has no account authentication.


> **Historical upstream material:** This article was adapted from the upstream project. Its performance figures, adoption claims, integrations and hosted features describe their original context and are not verified claims about this MemoraNexus deployment.

> **Historical service notice:** This article describes an upstream hosted offering. MemoraNexus has no configured managed cloud, hosted signup or hosted inference service. Use a server you operate; historical hosted-service and pricing instructions below are not current.


![Migrating agent memory from a vector database to MemoraNexus: export text and metadata, retain in batches, gain entities and observations](/img/blog/migrate-agent-memory-vector-database-brand.svg)

If you built agent memory the way most tutorials tell you to, it lives in a vector database. You embed each message, upsert it into Pinecone or Chroma with some metadata, and query by cosine similarity at runtime. It works, until it doesn't: the same person shows up under three slightly different names, last month's decision ranks the same as today's, and duplicate facts pile up because nothing ever reconciles them. We [made the case](/blog/2026/05/12/case-against-external-vector-dbs-agent-memory) that a vector database is the wrong default for agent memory in the first place. This post is the other half: if you already have one, how do you get out?

The short version is that you do not migrate vectors. You migrate the text, and let [MemoraNexus](/) rebuild everything else.

<!-- truncate -->

## TL;DR

- **Do not export embeddings.** MemoraNexus re-embeds on ingest with its own model. Export the raw text plus metadata.
- **Map each namespace or index to a bank.** A bank is MemoraNexus's isolation boundary, the same role a Pinecone namespace plays.
- **Re-`retain` the text in batches.** That single call runs extraction, entity resolution, embedding, and background consolidation, which is exactly the machinery your vector DB was not doing.
- **Verify with `recall` and `reflect`**, then decommission the second service.

## Step 1: stand up MemoraNexus

No hosted MemoraNexus signup is configured. Use a server you operate and configure its endpoint and any required credentials.

```python
from memoranexus_client import MemoraNexus

# Cloud
client = MemoraNexus(base_url="http://localhost:8888", api_key="YOUR_API_TOKEN")

# or self-hosted
# client = MemoraNexus(base_url="http://localhost:8888")
```

To self-host instead, run the container and point the client at it:

```bash
# Requires a locally built memoranexus:local image; no public image is configured.
docker run -it --pull never --name memoranexus --restart unless-stopped \
  -p 8888:8888 -p 9999:9999 \
  -e MEMORANEXUS_API_LLM_API_KEY=$OPENAI_API_KEY \
  -v memoranexus-data:/home/memoranexus/.pg0 \
  memoranexus:local
```

## Step 2: rethink the unit you are moving

This is the step people skip, and it is the one that matters. In a vector database, the unit is a row: an embedding, the chunk of text it came from, and a bag of metadata. In MemoraNexus, the unit is a *fact* inside a *bank*, and facts are connected to entities and to each other.

So the mapping is not row-to-row. It is:

| Vector DB | MemoraNexus |
|---|---|
| Index / namespace | Bank (`bank_id`) |
| Embedding vector | Discarded, re-embedded on ingest |
| Stored text / chunk | `content` passed to `retain` |
| `user_id` in metadata | Usually the `bank_id`, one bank per user |
| Topic / category metadata | `tags` for filtered recall |
| Timestamp metadata | `event_date`, so temporal ranking works |

The practical consequence: if your Pinecone index used a `user_id` metadata field to keep tenants apart, that field becomes the bank, not a filter. Per-user isolation stops being a query-time `where` clause you have to remember and becomes a structural boundary. If you are unsure how finely to slice, we wrote a [field guide on bank strategy](/blog/2026/07/16/bank-strategy-agent-memory).

## Step 3: export the text, not the vectors

Pull records out of your existing store, keeping the text and the metadata you care about and dropping the embeddings. From Pinecone that is a paginated fetch; from Chroma it is a `collection.get(include=["documents", "metadatas"])`. Either way you end up with a list of plain records:

```python
records = [
    {
        "text": "Customer prefers email over phone for support.",
        "user_id": "user_123",
        "topic": "support",
        "created_at": "2026-05-02T14:30:00Z",
    },
    # ...
]
```

## Step 4: retain in batches

Now replay those records into MemoraNexus. `retain` accepts an `items` list, so you can send many at once instead of one call per record. Group your records by the bank they belong to, then batch:

```python
from collections import defaultdict

by_bank = defaultdict(list)
for r in records:
    by_bank[r["user_id"]].append({
        "content": r["text"],
        "tags": [r["topic"]],
        "event_date": r["created_at"],
    })

for bank_id, items in by_bank.items():
    client.create_bank(bank_id=bank_id, name=f"Memory for {bank_id}")
    # send in chunks so each call stays a reasonable size
    for i in range(0, len(items), 100):
        client.retain(bank_id=bank_id, items=items[i:i + 100])
```

There is no dedicated Pinecone or Chroma importer to install, and you do not need one. This loop is the migration. Each `retain` call does the work your vector database never did: it extracts the durable facts from the text, resolves the entities in them against what is already in the bank, embeds them, and queues background consolidation. `retain` returns quickly and the heavier processing continues asynchronously, so a large migration drains as a queue rather than blocking your script.

One honest caveat: because MemoraNexus re-extracts and re-embeds every record, a big migration is not instant and it does real model work. That is the cost of turning a pile of chunks into a structured memory. You pay it once.

## Step 5: verify, then decommission

Before you tear anything down, confirm the memory reads back the way you expect. Use `recall` for a spot check of the facts and `reflect` when you want to see whether the higher-level understanding survived the move:

```python
client.recall(bank_id="user_123", query="how does this customer like to be contacted?")
client.reflect(bank_id="user_123", query="summarize what we know about this customer")
```

If those look right across a sample of banks, point your application's read path at MemoraNexus and turn off the vector database. You are now running one stateful service instead of two.

## What you actually gained

The migration is worth doing because the destination is not just another store. The same text now gets:

- **Entity resolution.** "Alice", "Alice Chen", and "Alice C." collapse into one entity, so a query about her finds everything, not the third that happened to match your wording.
- **Consolidation.** Repeated and related facts get distilled into observations in the background, instead of accumulating as near-duplicate rows you have to dedupe yourself.
- **Temporal awareness.** Because you carried `event_date` across, MemoraNexus can rank by recency and answer time-bounded questions, rather than treating a year-old note and this morning's as equals.
- **Hybrid retrieval.** Recall runs semantic search, BM25 keyword search, and graph traversal over linked entities together, with a temporal pass when the query has a time element, then fuses and reranks the results. Your old setup did the first of those four and called it memory.

## Frequently asked questions

**Do I lose my embeddings?**
Yes, on purpose. MemoraNexus embeds with its own model, so the vectors would not be compatible anyway. You keep the text, which is the part that carries meaning.

**How do I map a multi-tenant Pinecone index?**
Whatever field kept tenants apart, usually a `user_id`, becomes the `bank_id`. One bank per tenant, isolated by construction.

**Is there a one-click importer?**
No. The migration is the batch `retain` loop above. That is deliberate: ingest has to run extraction and entity resolution, so there is no shortcut that skips the part that makes the memory useful.

**Can I migrate incrementally?**
Yes. Banks are created lazily and `retain` is additive, so you can move one tenant or one namespace at a time and run both systems in parallel until you are confident.

## Further reading

- [Inside retain()](/blog/2026/07/13/inside-retain-agent-memory): what happens to each record the moment you retain it.
- [recall vs reflect](/blog/2026/07/24/recall-vs-reflect): the two ways to read the memory once it is moved.
- [Your 1M-token context window is not memory](/blog/2026/07/22/context-window-is-not-memory): why you retrieve a small slice instead of pasting everything.
