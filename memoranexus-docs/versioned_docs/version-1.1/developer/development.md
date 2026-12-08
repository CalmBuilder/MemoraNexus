---
sidebar_position: 7
---

# Development Guide

> **Historical document:** This page preserves an older development-guide snapshot shared by documentation versions 1.0–1.3. It does not establish that these instructions work with any particular historical release or the current checkout. Several commands and paths have changed; do not run the old examples against an existing environment without checking them. For present-day setup, see the [current development guide](/developer/development).

The original guide described a local environment for contributing to MemoraNexus. The notes below distinguish the historical instructions from the current repository.

## Prerequisites

The snapshot listed Python 3.11+, [uv](https://docs.astral.sh/uv/), Docker and Docker Compose, and either LLM provider credentials or a local/subscription-backed provider such as Ollama or GitHub Copilot. Requirements depend on the version and features being used; check the current guide and the selected provider before installing or paying for anything.

## Local Development Setup

### 1. Clone the Repository

The original clone example was:

```bash
git clone https://github.com/CalmBuilder/MemoraNexus.git memoranexus
cd memoranexus
```

This checks out the repository's default branch, not necessarily the historical documentation version. Choose and verify the revision appropriate for your work.

### 2. Install Dependencies

The historical example used `uv sync` from the repository root. It can change the local environment and download dependencies. Check the selected revision's workspace configuration before running it; use the current guide for present-day setup.

### 3. Start PostgreSQL

The snapshot used `cd docker && docker-compose up -d postgres`. That command does not select the current repository's `docker/memoranexus-compose.yaml`, which requires explicit database variables. The current project-managed mapping defaults to host port `55434`, not the historical example's `5432`.

Check which PostgreSQL/pgvector instance you intend to use and its existing data and configuration. For current setup options, including an existing external database, consult the current development guide before starting another service.

### 4. Configure Environment

The historical guide suggested `cp .env.example .env` unconditionally. **Do not run that over an existing `.env`: it can overwrite configuration.** Inspect the target and preserve existing settings before creating or changing a file.

The old example assumed a local database URL on port `5432` and showed Groq settings with `llama-3.1-70b-versatile` and a placeholder key. Those are historical examples, not current credentials, endpoint settings, model availability, or pricing. Do not paste secrets into documentation or public logs.

For the current repository, `app.sh` uses `.env.memoranexus`, while `scripts/dev/start-api.sh` reads `.env`. Confirm which entry point and database you actually use; see the current guide for setup. The first `app.sh` configuration defaults to provider `none`, which uses text chunks without LLM fact extraction; Reflect needs an effective model provider.

### 5. Start the API Server

The historical command `./scripts/start-server.sh --env local` is not present in the current repository. The earlier guide used `http://localhost:8888` as its example address; the actual bind address and port depend on your configuration, and the port may already be in use. Follow the current development guide for current launch commands.

## Running Tests

The snapshot suggested `uv run pytest`, a specific `tests/test_retrieval.py` path, and `uv run pytest -v`; that specific path is not present in the current checkout. Broader tests may require a database, external downloads, provider credentials, or billable model calls. Read the relevant tests and use an isolated environment before running them.

For the current checkout, this focused SDK-example test uses fakes and does not call a model:

```bash
python3 -m unittest discover -s scripts/tests -p 'test_python_sdk_example.py'
```

## Code Generation

### Regenerate API Clients

The historical guide listed `./scripts/generate-clients.sh` for the Python and TypeScript clients. A script with this name exists in the current checkout, but it removes or regenerates generated code and Rust build output and may download tools or images. Inspect the script and protect local changes before running it; see the current development guide for its current scope.

### Export OpenAPI Schema

The historical `./scripts/export-openapi.sh` is not present in the current checkout. The current `./scripts/generate-openapi.sh` updates the documentation site's generated schema; inspect its effects and protect local changes before running it.

## Project Structure

This tree is the historical illustration, not the layout of the current repository:

```
memoranexus/
├── memoranexus-api/          # Main API server
│   ├── memoranexus_api/
│   │   ├── api/           # HTTP endpoints
│   │   ├── engine/        # Memory engine, retrieval, reasoning
│   │   └── web/           # Server entry point
│   └── tests/
├── memoranexus-clients/      # Generated SDK clients
│   ├── python/
│   └── typescript/
├── memoranexus-console/ # Admin UI (Next.js)
├── docker/                 # Docker Compose setup
└── scripts/               # Development scripts
```

The current implementation lives under `memoranexus-core/memoranexus_api/`; consult the current development guide for the rest of the current layout.

## Contributing

The guide states that MemoraNexus does not accept pull requests from outside the team. To report a bug or request a feature, [open an issue](https://github.com/CalmBuilder/MemoraNexus/issues/new/choose). See [CONTRIBUTING.md](https://github.com/CalmBuilder/MemoraNexus/blob/main/CONTRIBUTING.md) for the current policy.

## Troubleshooting

### Database Connection Issues

The snapshot used `docker-compose ps` and a `psql` URL with fixed example credentials and port `5432`. Do not assume those values match an existing database. For the current setup, check the selected database and its actual connection settings without exposing credentials; consult the current development guide.

### ML Model Download

The historical guide described downloading embedding and reranking models on first run and caching them in `~/.cache/huggingface/`. Actual downloads and locations depend on provider and configuration. In the current `app.sh` workflow, `HF_HOME` defaults to `.memoranexus/huggingface` when unset.

### Port Conflicts

The old port-change example used the now-absent `./scripts/start-server.sh`. Check which process owns a port and the configuration for the selected startup method before changing or restarting a service. The current development guide describes its current port settings.
