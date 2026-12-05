---
title: "Historical upstream evaluation of NVIDIA Nemotron 3.5 Embed"
authors: [andrewneeser]
slug: "2026/10/21/nemotron-3-5-embed-in-memoranexus"
date: 2026-10-21T11:30
tags: [memoranexus, agent-memory, embeddings, recall, nemotron, nvidia, benchmarks]
description: "Historical upstream embedding-model comparisons. These figures are not measurements of this MemoraNexus deployment."
image: /img/blog/nemotron-3-5-embed-locomo-brand.png
hide_table_of_contents: true
---

> **Historical upstream material:** This article was adapted from the upstream project. Its performance figures, adoption claims, integrations and hosted features describe their original context and are not verified claims about this MemoraNexus deployment.

Embedding models are one of the core models inside MemoraNexus. Every memory MemoraNexus retains is turned into a vector embedding, and every recall searches those vectors to find memories by meaning, alongside keyword, graph and time search. A better embedding model gives everything downstream a better set of memories to work with.

The upstream project evaluated NVIDIA Nemotron 3.5 Embed and seven other embedding models on LoCoMo, BEAM, multilingual retrieval tasks and single-GPU query latency. The reported results below are preserved as historical reference; they have not been rerun for this MemoraNexus deployment.

<!-- truncate -->

## TL;DR

- **#1 on memory retrieval** on LoCoMo (93.8%) and BEAM 100K (65.9%), against seven other embedding models including OpenAI text-embedding-3-small, BGE-M3 and Qwen3-Embedding-0.6B.
- **#1 in the historical upstream embedding leaderboard**, with the highest reported MRR and recall@5.
- **It reads the whole passage.** With a 32,768-token context, Nemotron finds 21.7 points more evidence in stored conversation passages than BGE-small-en v1.5 on LoCoMo.
- **Best on million-token histories**: 44.2% recall@10 on BEAM 1M and 38.0% on BEAM 10M.
- **Best across eight languages**: 55.1 mean nDCG@10 on 27 public retrieval tasks.
- **30 ms per query on one NVIDIA L4.** Faster than Qwen3-Embedding-0.6B, a model just over half its size, in half the time of Qwen3-Embedding-4B, a model four times its size, and more accurate than both.

![Results for Nemotron 3.5 Embed 1B and seven other embedding models across memory retrieval, long passages, long conversations, latency and eight languages](/img/blog/nemotron-3-5-embed-results-table-brand.svg)

## 1. It finds the right memory more often

In the upstream evaluation, each model ranked the same retained LoCoMo and BEAM conversations, with only the embedding model changed. The score is the share of questions with an evidence memory in the top 10.

![Memory retrieval on LoCoMo](/img/blog/nemotron-3-5-embed-locomo-brand.svg)

![Memory retrieval on BEAM 100K](/img/blog/nemotron-3-5-embed-beam-100k-brand.svg)

Nemotron is first on both, ahead of OpenAI, BGE-M3, Qwen3 and four strong small models. BEAM 100K is the harder test: every model loses ground, and Nemotron holds the top spot.

## 2. It reads the whole passage

Alongside each memory, MemoraNexus keeps the conversation passage it came from, 600 to 800 tokens on average. Recall can search those passages directly, and a model can only match what it reads. Nemotron reads up to 32,768 tokens, so every passage is embedded whole.

![Recall@10 over MemoraNexus's stored conversation passages on LoCoMo](/img/blog/nemotron-3-5-embed-passages-locomo-brand.svg)

On LoCoMo, Nemotron finds 81.9% of the evidence in the top 10 passages, against 79.8% for BGE-M3 and 60.3% for BGE-small-en v1.5 (+21.7 points, 95% interval +18.8 to +25.0).

## 3. It holds up on million-token histories

BEAM's longest tiers hold about 1 million and 10 million tokens of conversation. Each model embeds every turn and ranks them for each question.

![Recall@10 on BEAM 1M](/img/blog/nemotron-3-5-embed-beam-1m-brand.svg)

Nemotron has the highest recall@10 on both tiers: 44.2% at 1M and 38.0% at 10M.

## 4. It works across languages

The upstream project scored models on 27 public retrieval tasks across eight languages, from MIRACL, MLDR, WebFAQ, mMARCO and T2Ranking.

![Mean nDCG@10 across eight languages](/img/blog/nemotron-3-5-embed-multilingual-brand.svg)

![nDCG@10 by language for every model](/img/blog/nemotron-3-5-embed-languages-table.png)

Nemotron scored 55.1 mean nDCG@10 in that upstream evaluation and led in seven of the eight languages. The reported gaps over text-embedding-3-small were largest in Japanese, Korean and Traditional Chinese, nine to eleven points each.

## 5. Historical upstream embedding leaderboard

The historical upstream leaderboard evaluated models end to end for retrieval quality, speed and cost. It reported Nemotron first, with MRR 0.852 and recall@5 94.8%. That hosted leaderboard is unavailable, and these numbers are not MemoraNexus measurements.

![Historical upstream embedding leaderboard; pending recreation](/img/blog/nemotron-3-5-embed-leaderboard-brand.svg)

## 6. It is faster than models a fraction of its size

A 1B embedding model has to earn its place in the recall path. The upstream evaluation reported approximately 30 ms per Nemotron query on one NVIDIA L4, 48 ms for Qwen3-Embedding-0.6B and 59 ms for Qwen3-Embedding-4B. It also reported higher retrieval scores for Nemotron in those historical tests.

![Retrieval quality against query latency on one NVIDIA L4](/img/blog/nemotron-3-5-embed-latency-brand.svg)

Small models like BGE-small-en v1.5 and all-MiniLM-L6-v2 are faster still, at 6 to 11 ms, and remain a reasonable choice for small, English-only memory banks. For long conversations, many languages or large banks, Nemotron finds more.

## Using Nemotron 3.5 Embed with MemoraNexus

Serve the model behind an OpenAI-compatible embeddings endpoint and point MemoraNexus at it:

```bash
MEMORANEXUS_API_EMBEDDINGS_PROVIDER=openai
MEMORANEXUS_API_EMBEDDINGS_OPENAI_BASE_URL=<your endpoint>/v1
MEMORANEXUS_API_EMBEDDINGS_OPENAI_MODEL=nvidia/Nemotron-3.5-Embed-1B-BF16
MEMORANEXUS_API_EMBEDDINGS_OPENAI_API_KEY=<key, or any value for a local server>
MEMORANEXUS_API_EMBEDDINGS_OPENAI_DIMENSIONS=1536
MEMORANEXUS_API_EMBEDDINGS_QUERY_PREFIX="query: "
MEMORANEXUS_API_EMBEDDINGS_PASSAGE_PREFIX="passage: "
```

Two settings matter:

- **Dimensions.** MemoraNexus's pgvector index accepts up to 2,000 dimensions, so set 1,536. Nemotron supports Matryoshka truncation; the historical upstream tests reported that 2,048 dimensions scored within one point of 1,536.
- **Prefixes.** Nemotron expects `query:` on searches and `passage:` on stored text. The two prefix settings add them for you.

## How we measured

- **Same memories for every model.** In the upstream run, LoCoMo (10 conversations, 1,536 questions) and BEAM 100K (20 conversations, 355 questions) were retained once. A memory counts as evidence when it was extracted from a turn the dataset labels as evidence.
- **Semantic retrieval only.** The historical numbers isolate the upstream semantic search. Full recall also uses keyword search, graph traversal, time filtering and a reranker.
- **Comparison models.** OpenAI text-embedding-3-small through its API; BGE-M3, Qwen3-Embedding-0.6B, e5-small-v2, Arctic Embed S, all-MiniLM-L6-v2 and BGE-small-en v1.5 as open models; multilingual-e5-small and multilingual MiniLM on the multilingual tasks; Qwen3-Embedding-4B on the latency comparison. Each ran with its own prompts, native width and context limit.
- **Hardware.** One NVIDIA L4 for Nemotron and the larger open models. Latency is the median of 300 single queries after warm-up, every model in SentenceTransformers on the same L4.

The original upstream team acknowledged early access from the NVIDIA Nemotron team.
