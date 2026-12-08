---
sidebar_position: 9
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Use a trusted package source or build from the checkout, and validate each integration separately.

# Memory Approaches Comparison Demo {#memory-approaches-comparison-demo}

:::warning Historical application, source unavailable
This page describes a historical Streamlit comparison application. Its standalone application source, `run.sh` and distribution source are not provided in this repository, so the application and its side-by-side results have not been verified here. The old `memoranexus:local` image and launch commands are not a ready-to-use distribution. The comparisons below explain ideas; they do not establish that one method is always more accurate, faster or cheaper.
:::

Compare three ways an LLM application can use prior information: send only the current request, include conversation history, or retrieve previously stored memories. The application decides what to send to the model in all three cases.

## Quick Start {#quick-start}

On a supported Linux machine, follow the [installation guide](/developer/installation) to prepare the source checkout and PostgreSQL with pgvector. From the repository root, start the MemoraNexus services:

```bash
./app.sh start
```

This starts the MemoraNexus server and console; it does **not** start the unavailable Streamlit application. Use the [business scenarios and examples](/developer/business-scenarios) to try a current memory workflow with fictional data, and verify the results on your own deployment.

When `app.sh` first creates its configuration, its language-model provider defaults to `none`. In that mode, text can be retained as chunks, while fact extraction and Reflect need a configured language model. Existing configuration may differ. Model, embedding, and other external services can incur costs; consult [configuration](/developer/configuration) before enabling them.

## What This Demo Shows {#what-this-demo-shows}

### The Problem with Traditional Approaches {#the-problem-with-traditional-approaches}

| Approach | Information supplied to the model | What to consider |
|---|---|---|
| No saved history | The current request, plus any context the application explicitly supplies. | Earlier turns are unavailable unless the application supplies them another way. |
| Conversation history | Some or all previous messages, according to the application. | Context limits or application policy may require truncation; longer prompts can cost more. |
| MemoraNexus | The application stores content and can retrieve relevant memories for a later request. | Results depend on completed writes, the query, configuration, permissions and available data. Retrieval can miss or return irrelevant information. |

### Key Insight {#key-insight}

The old description proposed keeping only four messages to demonstrate truncation. That was an artificial setting, not a benchmark or a universal context limit. Retrieval may help find older information, but it does not guarantee that every relevant fact will be found or used correctly.

## Testing the Demo {#testing-the-demo}

The original comparison interface is unavailable. To design a similar experiment, use a new, isolated test memory bank and fictional statements such as “Lin Lan is a data analyst” and “Lin Lan prefers Python.” Ask a later question about the preferred language; compare the original statements, stored memory, retrieved results and final answer. Wait for any asynchronous write to finish before checking recall.

For a fair comparison, record the context provided to each approach and repeat the same questions. Measure answer accuracy, latency and actual token or service cost for your deployment instead of assuming an outcome. The [business scenarios](/developer/business-scenarios) provide current examples; their expected results still require validation on your system.

## Features {#features}

The historical page described a three-column comparison, context debug panels, a memory explorer, configurable history limits and LiteLLM model selection. The missing application prevents verifying those interface features in this project. The repository does contain a [LiteLLM integration](/sdks/integrations/litellm); validate that integration and its dependencies separately.

## Prerequisites {#prerequisites}

For the current server, follow the installation and configuration guides for supported Linux, PostgreSQL with pgvector, and the embedding or language-model services required by the workflow you choose. Some operations and integrations need additional credentials or dependencies. Use fictional data and an isolated test bank, and enforce authentication and authorization in your deployment.

## Setup {#setup}

### Historical run.sh {#using-runsh-recommended}

The old page referred to a `run.sh` that checked dependencies and started the comparison. That script is not provided here; do not assume the historical command is runnable.

### Historical manual setup {#manual-setup}

The original instructions also referred to a Streamlit `app.py` and package-manager installs. The application source is not provided, and this project has not configured trusted public PyPI or npm publication. Installing dependencies alone does not recreate the application. See the GitHub Release or build the relevant packages from the checkout and verify their dependencies.

### Starting MemoraNexus Server {#starting-memoranexus-server}

Start the current services with `./app.sh start` as described above. The historical local Docker image reference is not a published image source; use the current installation instructions and your own trusted images or configuration.

## Configuration {#configuration}

### Sidebar Options {#sidebar-options}

The missing interface was described as allowing provider and model selection, a history-message limit, an API address, bank and entity identifiers, recall budget and generation settings. These are historical UI descriptions, not confirmed controls in the current server console. Bank IDs and tags organize or filter data; they are not authorization. Configure and enforce access separately.

## Supported Models {#supported-models}

The historical application listed the following examples. A provider or model may have changed or become unavailable; availability, credentials, cost and compatibility must be checked for the specific service and integration. No hosted model service is configured by this project.

### OpenAI {#openai}

Historical examples: `gpt-4o`, `gpt-4o-mini`, `gpt-4-turbo`, `gpt-4` and `gpt-3.5-turbo`.

### Anthropic {#anthropic}

Historical examples: `claude-3-5-sonnet-20241022`, `claude-3-5-haiku-20241022`, `claude-3-opus-20240229` and `claude-3-sonnet-20240229`.

### Groq {#groq}

Historical examples: `groq/llama-3.1-70b-versatile`, `groq/llama-3.1-8b-instant` and `groq/mixtral-8x7b-32768`.

## Environment Variables {#environment-variables}

The old application mentioned `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GROQ_API_KEY` and `MEMORANEXUS_URL`. These names describe that historical example, not a complete configuration for the current server. Use the current [configuration reference](/developer/configuration) and the integration documentation, provide credentials through your deployment's secure mechanism, and do not include real keys in screenshots or shared files.

## Troubleshooting {#troubleshooting}

### MemoraNexus server not responding {#memoranexus-server-not-responding}

Check service status and logs with `./app.sh status` and `./app.sh logs`. Verify the configured address, database readiness and any authentication before retrying; the old Streamlit interface cannot be restored by starting the server alone.

### memoranexus-litellm not installed {#memoranexus-litellm-not-installed}

The integration source exists in this repository, but the old public package install command is not a configured distribution for this project. Consult the [integration guide](/sdks/integrations/litellm) and use a trusted source or an independently built package.

### API key errors {#api-key-errors}

Check the configured provider, credential source and permissions without printing or sharing the key. Different services can use different credentials. A configured model can incur charges.

## Related {#related}

- [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) — source repository.
- [memoranexus-litellm](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/litellm) — LiteLLM integration source.

## License {#license}

MIT
