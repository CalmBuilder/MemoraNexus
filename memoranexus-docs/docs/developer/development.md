---
sidebar_position: 7
---

# Development Guide

Set up a local workspace to develop or reproduce issues in MemoraNexus. Run the commands below from the repository root unless noted otherwise.

## Prerequisites

- Python 3.11 or newer and [uv](https://docs.astral.sh/uv/).
- Docker with Docker Compose when using the project-managed PostgreSQL/pgvector instance; an existing compatible PostgreSQL service can be configured instead.
- Node.js and npm for the management console.
- A configured LLM provider for fact extraction and Reflect. The default `app.sh` configuration uses `none`, which supports chunking but not LLM-based extraction or reflection.

## Local Development Setup

### 1. Clone the Repository

```bash
git clone https://github.com/CalmBuilder/MemoraNexus.git memoranexus
cd memoranexus
```

### 2. Install Dependencies

For a manual Python workspace setup:

```bash
uv sync
```

The project also provides `./scripts/dev/setup.sh --help` for its development bootstrap options. The `app.sh start` workflow installs its required dependencies and builds the production console as needed.

### 3. Start PostgreSQL

To use the project-managed PostgreSQL/pgvector container, initialize its configuration and start only the database:

```bash
./app.sh start db
```

This creates `.env.memoranexus` on first use. To use an existing PostgreSQL/pgvector service, configure `MEMORANEXUS_API_DATABASE_URL` in `.env.memoranexus` and manage that external database separately; `app.sh` does not own it.

### 4. Configure Environment

Edit `.env.memoranexus` for the `app.sh` workflow. Configure `MEMORANEXUS_API_LLM_PROVIDER`, the model name, and credentials or base URL required by your provider. Avoid committing this file or publishing credentials. A provider of `none` does not enable LLM fact extraction or Reflect.

The separate development entry point `./scripts/dev/start-api.sh` reads `.env`, not `.env.memoranexus`. If `.env` does not already exist, you can create it from the example without overwriting an existing file:

```bash
if [ ! -e .env ]; then cp .env.example .env; fi
```

Edit `.env` for the development entry point, including the database URL and model configuration. The two configuration files serve different startup paths.

### 5. Start the API Server

Start the API and production-mode console through the project launcher:

```bash
./app.sh start
```

Defaults listen on `0.0.0.0`: the local API is `http://127.0.0.1:8888` and the local console is `http://127.0.0.1:9999/dashboard`. Remote access also depends on the host network and firewall. Check state with:

```bash
./app.sh status
```

For the separate local-development entry points, use `./scripts/dev/start-api.sh`, `./scripts/dev/start-control-plane.sh`, or `./scripts/dev/start.sh`; these use the development configuration described above.

## Running Tests

A focused example test uses fakes and does not call a paid model:

```bash
python3 -m unittest discover -s scripts/tests -p 'test_python_sdk_example.py'
```

Other tests may require PostgreSQL, provider configuration, external downloads or model calls. Inspect the relevant test and configure an isolated environment before running a broader suite.

## Code Generation

### Regenerate API Clients

The generator updates generated SDK files and may replace existing generated output. Review local changes and prerequisites before running it:

```bash
./scripts/generate-clients.sh
```

It generates Python, TypeScript and Go client code; the Rust client is generated during its build. The Python and TypeScript clients live under `memoranexus-clients/python/` and `memoranexus-clients/typescript/`.

### Export OpenAPI Schema

This updates the documentation site's generated schema:

```bash
./scripts/generate-openapi.sh
```

## Project Structure

```text
memoranexus/
├── memoranexus-core/memoranexus_api/  # API and memory engine implementation
├── memoranexus-api/                    # API package and command entry point
├── memoranexus-clients/                # Python, TypeScript, Go and Rust clients
├── memoranexus-console/                # Management console
├── memoranexus-docs/                   # Documentation site
├── docker/                             # Docker Compose configuration
├── scripts/                            # Development and generation scripts
└── app.sh                              # Project launcher
```

## Contributing

MemoraNexus does not accept pull requests from outside the team. To report a bug or request a feature, [open an issue](https://github.com/CalmBuilder/MemoraNexus/issues/new/choose). See [CONTRIBUTING.md](https://github.com/CalmBuilder/MemoraNexus/blob/main/CONTRIBUTING.md) for details.

## Troubleshooting

### Database Connection Issues

For a project-managed database, inspect its state with:

```bash
./app.sh status db
```

If using an external database, check its availability and `MEMORANEXUS_API_DATABASE_URL` using your own database administration tools; do not paste credentials into public logs.

### ML Model Download

Configured local embeddings or rerankers may need model downloads on first use. The location depends on provider configuration; `app.sh` defaults its model cache under `.memoranexus/huggingface` unless `HF_HOME` is set.

### Port Conflicts

If a port is occupied, change `MEMORANEXUS_API_PORT` or `MEMORANEXUS_CONSOLE_PORT` in `.env.memoranexus`, then run:

```bash
./app.sh restart
```
