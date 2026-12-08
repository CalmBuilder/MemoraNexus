---
sidebar_position: 2
---

# RAG vs Memory

Retrieval-augmented generation (RAG) supplies retrieved material to a model when answering. MemoraNexus adds an API for maintaining and using persistent memories across interactions. These approaches can complement each other: a RAG application can use a memory engine, and RAG itself can use keyword, graph, hybrid or time-aware retrieval rather than only vector search.

## Capability Comparison

| Capability | RAG application | MemoraNexus |
| --- | --- | --- |
| Search strategies | Depends on the retriever; may combine vector, keyword, graph and other methods | Recall can combine semantic, BM25, graph and temporal retrieval; available branches depend on configuration |
| Multi-hop connections | Possible when the application indexes and follows relationships | Entities and graph links can help retrieve related memories; results still require evaluation |
| Temporal queries | Can use indexed timestamps and metadata filters if implemented | Can use event-time signals for retrieval and ranking; `temporal_window` is not a hard result filter |
| Entities | Depends on the indexing and retrieval design | Extracts and resolves entities and may link co-occurring facts |
| Knowledge over time | Depends on how the application updates its corpus | Retain, observations and mental models can preserve and organize information across sessions |
| Response behavior | Controlled by the application and model | Bank disposition settings can influence Reflect; they do not guarantee a particular answer |

## Architecture Comparison

### RAG

A simple RAG pipeline embeds a query, searches an indexed corpus, selects passages and supplies them to a model. More advanced designs may use several retrievers, graph relationships, filters, reranking and application-managed state.

### MemoraNexus

A typical memory workflow is to Retain content, Recall relevant facts and optionally Reflect to synthesize a response. Recall can run enabled retrieval branches, fuse candidates and rerank them. Bank settings and the configured models affect which steps run. Observation consolidation and mental-model refresh are separate, configurable operations; they need not occur for every query.

## Example Scenarios

The following are illustrations of possible designs, not benchmark measurements or guarantees. Results depend on stored data, retrieval configuration, the model and the query; validate them on your own workload.

### Multi-Hop Reasoning

Suppose the bank contains facts that Alice leads Project Atlas, Atlas uses Kubernetes, and its Kubernetes cluster had an outage on Tuesday. A query such as “What recent incidents might be relevant to Alice's project?” can use entity links to find related facts. Finding the chain does **not** prove Alice was personally affected; the response should distinguish evidence from inference. A suitably designed graph-based RAG system can also follow relationships.

### Temporal Queries

Suppose Alice started a migration in March, completed an authentication service in April and worked on performance in October. For “What did Alice do last spring?”, the query timestamp provides the reference for interpreting “last spring”. The temporal branch can surface relevant events, but other retrieval branches may still return facts outside that period. If an application requires a hard date restriction, it must enforce and verify one separately; see [Recall time windows](./api/recall.md#temporal_window).

### Entity Understanding

Across sessions an application may retain that a user has a subscription, encountered a mobile-app crash, switched to annual billing and has a working desktop app. Entity links can help retrieve related facts for “What do you know about my account?”; check the returned evidence and user access controls. A RAG system can provide similar behavior if it indexes entities and applies the needed filters.

### Knowledge Evolution

If a user first struggles with asynchronous Python and later implements an async database call, newly retained facts can be consolidated into observations. A mental model may be refreshed to summarize the updated evidence when its configured trigger runs or a user requests a refresh. This is not proof of a permanent user preference, and neither consolidation nor refresh should be assumed to occur immediately.

## When to Use Each

| Need | Starting point |
| --- | --- |
| Question answering over a controlled document corpus | RAG or a knowledge-bank workflow |
| Persisting interactions and decisions across sessions | A memory engine, optionally combined with RAG |
| Entity-linked or time-aware retrieval | Either approach, with the relevant indexing and retrieval configured |
| Consistent response guidance | Application prompts and/or MemoraNexus directives and Reflect configuration |
| Strict user isolation or date restrictions | Explicit authorization and verified filters; neither is provided by retrieval branding alone |
