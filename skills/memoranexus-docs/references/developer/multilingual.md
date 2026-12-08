

# Multilingual Support

When a working model is configured, MemoraNexus can ask it to preserve the input or query language during extraction and reflection. These are prompt instructions, not hard guarantees: output language, names, meaning, retrieval quality, and correctness must be checked. Model calls may incur charges.

## How It Works

The diagram illustrates a configured example and its labels are in English. It does not guarantee language preservation, successful retrieval, or a particular index configuration.

**Figure: Multilingual Support.** An animated diagram on the docs site; its narration, step by step:

- **retain()**
  1. Your agent retains Chinese text that mentions English company names.
  2. Current prompts request the source language and original names; a model may still produce different output.
  3. This fictional example stores Chinese facts and names as shown; actual extraction can differ or fail.
  4. This example configures a multilingual embedding model and tokenizer. Defaults and search quality depend on the deployment.
  5. This example stores two facts; verify the actual language and operation result.
- **recall()**
  1. A query in Chinese.
  2. In this configured example, vector and keyword retrieval find candidates; actual results can differ.
  3. This example finds two facts. Reranking and language support depend on effective settings.
  4. This example returns saved facts. Retrieval, access, and output depend on configuration.
- **reflect()**
  1. A question in Chinese.
  2. Reflect searches the bank like before…
  3. …through the same indexes…
  4. …and in this example finds two facts; other results can differ.
  5. This example answers in Chinese; the actual model may produce another language.
  6. MEMORANEXUS_API_LLM_OUTPUT_LANGUAGE requests a language through a prompt; it is not a guarantee.

In the current implementation, prompts can ask the model to keep facts in the source language and answer Reflect in the question's language. An explicit output-language instruction can change that request. The LLM may ignore either instruction; input, names, and identifiers should be checked against the source.

---

## Retain with Non-English Content

With a working LLM, Retain can attempt to extract facts from non-English text. The configuration first created by `app.sh` uses LLM provider `none`; Retain then defaults to text chunks rather than automatic structured-fact extraction. A queued asynchronous request is not proof of completion.

> **⚠️ Example data and side effects**
>
The snippets below import sections from a **current shared example**. They write to fixed bank IDs `multilingual-user` and `multilingual-team-eval`; the full example script later deletes those banks. Use an isolated deployment, replace the IDs with unique authorized test banks, and do not run its cleanup against existing data. The later snippets reuse the `memoranexus` client initialized in the first snippet. The snippets use synchronous Retain; a server with `MEMORANEXUS_API_RETAIN_BATCH_ENABLED=true` rejects synchronous requests. Disable that mode in the isolated deployment or adapt the test to async and check completion before reading. Comments and outputs are illustrative, not verified results.
### Example: Chinese Content

The first snippet needs the API address below before it runs; replace it with the address of your isolated test deployment. This snippet creates a client without a key; if the deployment requires authentication, modify its initializer to pass `api_key` securely and do not commit credentials.

```python
MEMORANEXUS_URL = "http://127.0.0.1:8888"
```

```python
from memoranexus_client import MemoraNexus

memoranexus = MemoraNexus(base_url=MEMORANEXUS_URL)

# Retain Chinese content
memoranexus.retain(
    bank_id="multilingual-user",
    content="""
    张伟是一位资深软件工程师，在腾讯工作了五年。
    他专门研究分布式系统，并领导了公司微服务架构的开发。
    """,
    context="团队概述"
)

# Query in Chinese - get Chinese results
results = memoranexus.recall(
    bank_id="multilingual-user",
    query="告诉我关于张伟的信息"
)

# Facts are returned in Chinese:
# - 张伟是一位资深软件工程师，在腾讯工作了五年
# - 张伟专门研究分布式系统，并领导了公司微服务架构的开发
```

### Example: Japanese Content

```python
memoranexus.retain(
    bank_id="multilingual-user",
    content="""
    田中さんはソフトウェアエンジニアで、東京のスタートアップで働いています。
    彼女はPythonとTypeScriptが得意で、毎日コードレビューをしています。
    """,
    context="チームプロフィール"
)

# Query in Japanese
results = memoranexus.recall(
    bank_id="multilingual-user",
    query="田中さんについて教えてください"
)
```

---

## Reflect with Non-English Queries

Reflect can be prompted to answer in the query language, subject to model behavior and any configured instruction. Inspect the actual answer and evidence.

### Example: Chinese Reflection

```python
# Store facts about team members (in Chinese)
memoranexus.retain(
    bank_id="multilingual-team-eval",
    content="张伟是一位优秀的软件工程师，完成了五个重大项目。他总是按时交付，代码整洁有良好的文档。",
    context="绩效评估"
)

memoranexus.retain(
    bank_id="multilingual-team-eval",
    content="李明最近加入团队。他错过了第一个截止日期，代码有很多bug。",
    context="绩效评估"
)

# Reflect in Chinese
result = memoranexus.reflect(
    bank_id="multilingual-team-eval",
    query="谁是更可靠的工程师？"
)

# Response is in Chinese:
# "我认为张伟更可靠。张伟完成了五个重大项目，按时交付，代码质量高..."
```

---

## Mixed Language Content

Mixed-language inputs can be submitted, but a model may translate, omit, or misinterpret parts of them. Test the actual language pair and application.

### Example: Chinese Text with English Company Names

```python
memoranexus.retain(
    bank_id="multilingual-user",
    content="""
    王芳在Google北京办公室工作，她是一名高级产品经理。
    之前她在Microsoft和Amazon工作过。
    她负责管理YouTube在中国市场的推广策略。
    """,
    context="员工资料"
)

# Facts preserve both languages:
# - 王芳在Google北京办公室工作，担任高级产品经理
# - 王芳曾在Microsoft和Amazon工作过
# - 王芳负责管理YouTube在中国市场的推广策略
```

---

## Supported Languages

Language coverage depends on the effective LLM, embedding and reranking models, text-search backend, and settings. The historical page lists Chinese, Japanese, Korean, several European languages, Arabic, Hebrew, Turkish, Hindi, Bengali, Tamil, Thai, Vietnamese, and Indonesian as examples; it is not a tested support matrix for this project.

Check each provider's current model documentation and test the full retain, recall, and reflect workflow with representative data. A model's ability to understand a language alone does not guarantee correct extraction, retrieval, or output.

---

## Configuring for Multilingual Use

The following configuration snippets are historical examples, not commands to apply to an existing database without a plan. Values shown in `.env` are read when the relevant service is configured and started; the effective provider and version determine whether a model-specific setting is used.

### 1. LLM (For Extraction and Reflect) {#1-llm-required}

A working LLM is needed for model-based fact extraction and Reflect. Select a model that supports the target language and validate its actual output, cost, and data handling. Text chunking can work without an LLM.

### 2. Embedding Model (Recommended)

The current core `local` embedding default is `BAAI/bge-small-en-v1.5`; `app.sh` first generates an `onnx` configuration instead. The example below changes a `local` model name only and has no effect on an `onnx` provider by itself. Consult the effective configuration and the chosen model's language, dimension, input/prefix, and license requirements.

Before changing a model on an existing deployment, back up and verify recovery, then plan and test a complete isolated migration covering memories, mental models, and independent knowledge banks. Equal dimensions do not establish compatible embedding spaces. The setting below can affect existing data if applied without such a plan:

```bash
# In your .env file
MEMORANEXUS_API_EMBEDDINGS_LOCAL_MODEL=BAAI/bge-m3
```

The historical page mentioned these models and language counts; verify current model documentation and actual performance rather than treating the counts or rankings as a project guarantee:

| Model | Historical language claim | Notes |
|-------|---------------------------|-------|
| `BAAI/bge-m3` | 100+ | Verify dimensions and input requirements |
| `intfloat/multilingual-e5-large` | 100+ | Verify dimensions and input requirements |
| `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` | 50+ | Verify dimensions and input requirements |

### 3. Reranker Model (Recommended) {#3-reranker-model-only-for-other-languages}

Current core defaults to `BAAI/bge-reranker-v2-m3` for the `local` reranker, while `app.sh` first selects `rrf`, which does not load that model. The following changes a model name only when the effective reranker provider is `local`; model availability, supported languages, downloads, and cost depend on the deployment.

```bash
# In your .env file
MEMORANEXUS_API_RERANKER_LOCAL_MODEL=BAAI/bge-reranker-v2-m3
```

Historical examples include `BAAI/bge-reranker-v2-m3` and `cross-encoder/mmarco-mMiniLMv2-L12-H384-v1`; check their current model information and evaluate on your own language data.

### 4. BM25 / Full-Text Search Backend

Vector and keyword retrieval serve different purposes. The PostgreSQL keyword arm can be disabled or omitted for some queries, and language quality depends on the configured dictionary or tokenizer. The current core's `native` default uses PostgreSQL's `english` dictionary; it may be unsuitable for CJK or other languages and should be evaluated on real examples.

- `MEMORANEXUS_API_TEXT_SEARCH_EXTENSION` selects `native`, `vchord`, `pg_textsearch`, `pgroonga`, or `pg_search` for supported PostgreSQL deployments.
- `MEMORANEXUS_API_TEXT_SEARCH_EXTENSION_NATIVE_LANGUAGE` selects the installed PostgreSQL dictionary for `native`; its core default is `english`.

| Backend | Current code path and conditions |
|---------|----------------------------------|
| `native` | PostgreSQL dictionaries such as `english` or `simple`; installed dictionaries and language quality vary. |
| `vchord` | Uses the `llmlingua2` tokenizer and requires its PostgreSQL extension. |
| `pg_textsearch` | Current code uses an English tokenizer; requires the corresponding extension. |
| `pgroonga` | Current indexes use `TokenBigram` and `NormalizerNFKC150`; requires the extension. |
| `pg_search` | Supports a configured tokenizer such as `chinese_compatible`, `jieba`, `chinese_lindera`, `japanese_lindera`, `korean_lindera`, or `ngram(2,3)`; requires the extension and compatible configuration. |

These examples are `.env` values, not instructions to alter the existing shared PostgreSQL. Before changing backend, dictionary, or tokenizer, back up and verify recovery, check extension availability and permissions, and test the appropriate index/migration path in isolation. Behavior depends on backend, existing indexes and data, and startup migration settings.

**Choosing for a single-language bank** (e.g. all Spanish content):
```bash
MEMORANEXUS_API_TEXT_SEARCH_EXTENSION=native
MEMORANEXUS_API_TEXT_SEARCH_EXTENSION_NATIVE_LANGUAGE=spanish
```

**Choosing for a CJK or mixed-language bank**:
```bash
MEMORANEXUS_API_TEXT_SEARCH_EXTENSION=pgroonga
```

> **📝 PostgreSQL extension availability**
>
`pgroonga` and `pg_search` require compatible installed PostgreSQL extensions; do not assume the embedded database or an existing server provides them. The repository has `docker/docker-compose/pgroonga/` and `docker/docker-compose/pg_search/` examples, which must be reviewed for your environment before use. This page does not verify them against your existing database.
`native` dictionary settings and `pgroonga` tokenizer settings are separate. Test actual tokenization, permissions, index state, and multilingual recall rather than assuming all languages work identically.

#### Requesting the LLM Output Language {#forcing-the-llm-output-language}

`MEMORANEXUS_API_LLM_OUTPUT_LANGUAGE` adds an instruction requesting one language in supported LLM-generated Retain, consolidation, and Reflect paths. It does not mechanically enforce a language, translate all existing records, or guarantee that names and identifiers remain unchanged. Treat the following as an example value and verify outputs:

```bash
# Request Spanish from supported LLM calls (retain, consolidation, reflect).
MEMORANEXUS_API_LLM_OUTPUT_LANGUAGE=Spanish
```

This setting describes the intent, not a guarantee. A configured output language and the text-search tokenizer are independent; changing one does not rebuild the other.

#### Default behaviour when no output language is set

When the setting is absent, current prompts request the source language for extracted facts and observations, and ordinarily the question language for Reflect. Observation prompts request per-observation language selection and preservation of names and identifiers. These are instructions to a probabilistic model, not guaranteed automatic detection, literal name preservation, a majority-language rule enforced by code, or guaranteed convergence. Verify stored data and answers.

---

## Best Practices

### 1. Use Multilingual Models for Non-English Content

Choose embedding and optional reranking models suited to your languages and data, then evaluate retrieval. Model support alone does not ensure storage, indexing, or semantic correctness.

### 2. Keep Content in One Language Per Retain Call

Single-language inputs may simplify testing, but results are model-dependent; mixed inputs should also be tested where the application needs them.

### 3. Query in the Same Language as Your Content

Test both same-language and cross-language questions with your effective models and text backend. Neither route guarantees recall quality.

---

## Technical Details

Current language behavior is largely prompt-based rather than a guarantee from a separate language detector. It requires appropriate providers for model-based stages and does not guarantee quality, language coverage, or lower cost. Inspect prompts, results, and configuration for your deployed version.
