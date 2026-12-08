---
sidebar_position: 2
---

# RAG vs Memory

> **Historical comparison:** Documentation versions 1.0–1.3 share this earlier outline and fictional examples. The clarifications below reflect the current repository and configuration, not verified behavior of a particular historical release. Check the code and settings for the version you deploy; the examples are not benchmark results.

Retrieval-augmented generation (RAG) supplies retrieved material to a model when answering. MemoraNexus adds an API for maintaining and using persistent memories across interactions. These approaches can complement each other: a RAG application can use a memory engine, and RAG itself can use keyword, graph, hybrid or time-aware retrieval rather than only vector search.

## Capability Comparison

| Capability | RAG application | MemoraNexus |
| --- | --- | --- |
| Search strategies | Depends on the retriever; may combine vector, keyword, graph and other methods | Recall can combine semantic, keyword, graph and temporal retrieval; the available branches and keyword backend depend on configuration |
| Multi-hop connections | Possible when the application indexes and follows relationships | Entities and graph links can help retrieve related memories; results still require evaluation |
| Temporal queries | Can use indexed timestamps and metadata filters if implemented | Can use event-time signals for retrieval and ranking; `temporal_window` is not a hard result filter |
| Entities | Depends on the indexing and retrieval design | Can extract and resolve entities and link co-occurring facts when configured |
| Knowledge over time | Depends on how the application updates its corpus | Retain, observations and mental models can preserve and organize information across sessions |
| Response behavior | Controlled by the application and model | Bank disposition settings, including skepticism, literalism and empathy, can influence Reflect; they do not guarantee a particular answer |

## Architecture Comparison

### RAG

A simple RAG pipeline embeds a query, searches an indexed corpus, selects passages and supplies them to a model. More advanced designs may use several retrievers, graph relationships, filters, reranking and application-managed state.

### MemoraNexus

A typical memory workflow is to Retain content, Recall relevant facts and optionally Reflect to synthesize a response. In the current code, Recall can run enabled retrieval branches, fuse candidates (for example with RRF), and optionally rerank them. Backend, bank settings and model configuration affect which steps run; a cross-encoder and four active branches are not guaranteed. Observation consolidation and mental-model refresh are separate, configurable operations; they need not occur for every query.

For a fresh current `app.sh` configuration, the default LLM provider is `none`: retain uses text chunks without LLM fact extraction. Reflect needs a working effective model provider. The initial configuration also sets `MEMORANEXUS_API_RERANKER_PROVIDER=rrf`, which uses rank-based fusion without a cross-encoder model pass; it does not guarantee relevance. Existing deployments and other startup paths may differ, and configured remote services may incur charges.

## Example Scenarios

The following are illustrations of possible designs, not benchmark measurements or guarantees. Results depend on stored data, retrieval configuration, the model and the query; validate first with isolated synthetic data and then with authorized representative samples.

### Multi-Hop Reasoning

The historical example stored three fictional facts: Alice is the tech lead on Project Atlas, Atlas uses Kubernetes, and its Kubernetes cluster had an outage on Tuesday. It asked, “Was Alice affected by recent issues?” Entity links may help retrieve the related facts, but the chain does **not** prove Alice was personally affected. The response must distinguish evidence from inference. A suitably designed graph-based RAG system can also follow relationships.

### Temporal Queries

The historical fictional example has Alice start a microservices migration in March, complete an authentication service in April and work on performance in October. For “What did Alice do last spring?”, the interpretation depends on the reference date, locale and parser. In the current code, an enabled temporal branch can surface relevant events, but other branches may still return facts outside the period. If an application requires a hard event-date restriction, it must enforce and verify one separately; see the [current Recall time-window documentation](/developer/api/recall#temporal_window).

### Entity Understanding

In the fictional example, an application may retain a user’s Pro subscription, a mobile-app crash in settings, a switch to annual billing and a working desktop app. Entity links can help retrieve related facts for “What do you know about my account?”; check the returned evidence and user access controls. A RAG system can provide similar behavior if it indexes entities and applies the needed filters.

### Knowledge Evolution

In the historical example, a user struggles with asynchronous Python but succeeds with threads in week 1, and implements an async database call in week 3. In the current code, newly retained facts can be consolidated into observations when configured. A mental model may be refreshed to summarize updated evidence when its configured trigger runs or a user requests a refresh. This is not proof of a permanent user preference, and neither consolidation nor refresh should be assumed to occur immediately.

## When to Use Each

| Need | Starting point |
| --- | --- |
| Question answering over a controlled document corpus | RAG or a knowledge-bank workflow |
| Persisting interactions and decisions across sessions | A memory engine, optionally combined with RAG |
| Entity-linked or time-aware retrieval | Either approach, with the relevant indexing and retrieval configured |
| Consistent response guidance | Application prompts and/or MemoraNexus directives and Reflect configuration |
| Strict user isolation or date restrictions | Explicit authorization and verified filters; neither is provided by retrieval branding alone |
