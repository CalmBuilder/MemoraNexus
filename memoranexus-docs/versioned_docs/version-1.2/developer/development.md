---
sidebar_position: 7
---

# Development Guide

Guide to setting up a local development environment for contributing to MemoraNexus.

## Prerequisites

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) - Fast Python package manager
- Docker and Docker Compose
- An LLM provider credential, or a local/subscription-backed provider such as Ollama or GitHub Copilot

## Local Development Setup

### 1. Clone the Repository

```bash
git clone https://github.com/CalmBuilder/MemoraNexus.git memoranexus
cd memoranexus
```

### 2. Install Dependencies

```bash
uv sync
```

### 3. Start PostgreSQL

Start only the database via Docker:

```bash
cd docker && docker-compose up -d postgres
```

### 4. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` with your LLM API key:

```bash
# Database (connects to Docker postgres)
MEMORANEXUS_API_DATABASE_URL=postgresql://memoranexus:memoranexus_dev@localhost:5432/memoranexus

# LLM Provider (choose one)
MEMORANEXUS_API_LLM_PROVIDER=groq
MEMORANEXUS_API_LLM_API_KEY=gsk_xxxxxxxxxxxx
MEMORANEXUS_API_LLM_MODEL=llama-3.1-70b-versatile
```

### 5. Start the API Server

```bash
./scripts/start-server.sh --env local
```

The server will be available at http://localhost:8888.

## Running Tests

```bash
# Run all tests
uv run pytest

# Run specific test file
uv run pytest tests/test_retrieval.py

# Run with verbose output
uv run pytest -v
```

## Code Generation

### Regenerate API Clients

When you modify the OpenAPI spec, regenerate the clients:

```bash
./scripts/generate-clients.sh
```

This generates:
- Python client in `memoranexus-clients/python/`
- TypeScript client in `memoranexus-clients/typescript/`

### Export OpenAPI Schema

```bash
./scripts/export-openapi.sh
```

## Project Structure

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

## Contributing

MemoraNexus does not accept pull requests from outside the team. To report a bug or
ask for a feature, [open an issue](https://github.com/CalmBuilder/MemoraNexus/issues/new/choose).
See [CONTRIBUTING.md](https://github.com/CalmBuilder/MemoraNexus/blob/main/CONTRIBUTING.md)
for details.

## Troubleshooting

### Database Connection Issues

Ensure PostgreSQL is running:

```bash
docker-compose ps
```

Check database connectivity:

```bash
psql postgresql://memoranexus:memoranexus_dev@localhost:5432/memoranexus
```

### ML Model Download

On first run, MemoraNexus downloads embedding and reranking models. This may take a few minutes. Models are cached in `~/.cache/huggingface/`.

### Port Conflicts

If port 8888 is in use:

```bash
MEMORANEXUS_API_PORT=8889 ./scripts/start-server.sh --env local
```
