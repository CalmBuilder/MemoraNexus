> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

# Installation

MemoraNexus can be deployed in several ways depending on your infrastructure and requirements.

:::note Current availability
No MemoraNexus managed cloud, hosted signup, public package registry or public image registry is configured. These versioned instructions are historical; use a server and artifacts you operate.
:::

## Supported Platforms

MemoraNexus runs on **Linux**, **macOS**, and **Windows**:

| Platform | Docker | Bare Metal (pip) | Embedded DB (pg0) | Notes |
|----------|--------|------------------|--------------------|-------|
| **Linux** (x86_64, ARM64) | ✅ | ✅ | ✅ | Fully supported, recommended for production |
| **macOS** (Apple Silicon / arm64) | ✅ | ✅ | ✅ | Fully supported |
| **macOS** (Intel / x86_64) | ✅ | ⚠️ slim only | ✅ | Use `memoranexus-all-slim` / `memoranexus-core`. The full bundle's local ML models (PyTorch, MLX) publish no Intel-Mac wheels, so `pip install memoranexus-all` silently backtracks to a months-old release. Pair the slim bundle with a hosted embeddings/reranker provider or the in-process ONNX backend — see [Intel Macs](#intel-macs). |
| **Windows** (x86_64) | ✅ | ✅ | ✅ | Fully supported — see [Windows setup](#windows) for external PostgreSQL option |

All platforms support the embedded database (pg0) for development. On Windows, you can also use an external PostgreSQL installation — see the [Windows](#windows) section for a step-by-step guide.

### Intel Macs

PyTorch publishes no Intel-Mac (x86_64) builds after 2.2.2, and MemoraNexus needs a newer one, so the full `memoranexus-api` / `memoranexus-all` packages — and `memoranexus-embed`'s default `uvx memoranexus-api` daemon — cannot install there. Use the slim package with the in-process ONNX models instead. They need no PyTorch and still run the embedder and reranker on your machine.

ONNX Runtime's last Intel-Mac build (1.23.2) supports Python 3.10–3.13, so **use Python 3.13 or older**. On Python 3.14 only hosted providers (OpenAI, Cohere, TEI, …) work.

```bash
python3.13 -m venv ~/.memoranexus/venv
~/.memoranexus/venv/bin/pip install "memoranexus-core[local-onnx,embedded-db]" flashrank memoranexus-embed

export MEMORANEXUS_API_EMBEDDINGS_PROVIDER=onnx       # downloads intfloat/multilingual-e5-small on first start
export MEMORANEXUS_API_RERANKER_PROVIDER=flashrank     # ONNX cross-encoder, no PyTorch

~/.memoranexus/venv/bin/memoranexus-api                  # or: ~/.memoranexus/venv/bin/memoranexus-embed ...
```

With both providers set to non-`local` values, `memoranexus-embed` starts the `memoranexus-api` installed next to it instead of falling back to `uvx memoranexus-api`.

---

## Prerequisites

### PostgreSQL

MemoraNexus requires PostgreSQL 14+ with a vector extension for similarity search. The supported extensions are:

- **pgvector** (default)
- **pgvectorscale**
- **vchord**
- **scann** (AlloyDB)

Configure which one to use with `MEMORANEXUS_API_VECTOR_EXTENSION`. See [Configuration](./configuration) for details.

**By default**, MemoraNexus uses **pg0** — an embedded PostgreSQL that runs locally on your machine. This is convenient for development but **not recommended for production**.

**For production**, use an external PostgreSQL with one of the supported vector extensions:
- **Supabase** — Managed PostgreSQL with pgvector built-in
- **Neon** — Serverless PostgreSQL with pgvector
- **Azure Database for PostgreSQL** — With pgvector and pgvectorscale support
- **Google AlloyDB** / **AlloyDB Omni** — With pgvector and ScaNN support
- **AWS RDS** / **Cloud SQL** — With pgvector extension enabled
- **Self-hosted** — PostgreSQL 14+ with your preferred vector extension

### LLM Provider

You need an LLM API key for fact extraction, entity resolution, and answer generation. See [Models](./models) for supported providers, model recommendations, and configuration.

### Hardware

MemoraNexus is designed to run on commodity hardware. The footprint depends mainly on whether the **full** image (which bundles local embedding and reranker models) or the **slim** image (which delegates those to external providers) is used.

| Component | Minimum RAM | Recommended RAM | Notes |
|-----------|-------------|-----------------|-------|
| **API — Full image** | 1.5 GB | 2 GB | Loads local BGE embedder (~130 MB) and MiniLM cross-encoder (~90 MB) into memory, plus PyTorch/ONNX runtime arenas. Idle RSS settles around 0.8–1.0 GB; expect 1.2–1.5 GB under load. |
| **API — Slim image** | 512 MB | 1 GB | No local models. Steady-state RSS is dominated by Python runtime and DB connections. Requires [external embedding and reranker providers](./configuration#embeddings) (e.g. TEI, OpenAI, Cohere). |
| **Control Plane (UI)** | 128 MB | 256 MB | Next.js process, lightweight. |
| **Worker** (if separated) | Same as API image variant | Same as API image variant | Workers load the same models as the API server. |
| **PostgreSQL** | 512 MB | 1 GB+ | Scales with the number of memories and indexes. |

:::tip Reducing the footprint
The bulk of the full image's memory comes from the bundled embedding and reranker models and their PyTorch/ONNX runtimes. To shrink the deployment to a few hundred MB of RAM, switch to the **slim** image and configure [external embedding and reranker providers](./configuration#embeddings).
:::

CPU vs GPU: 2 vCPUs on CPU-only is fine for development and basic workloads. For production traffic, the local reranker (cross-encoder) is the main bottleneck and typically benefits from a GPU to keep recall latency reasonable; alternatively, offload reranking to an [external reranker provider](./configuration#embeddings) (e.g. TEI, Cohere) on dedicated GPU hardware.

---

## Docker

**Best for**: Quick start, development, small deployments

Run everything in one container with embedded PostgreSQL:

```bash
export OPENAI_API_KEY=sk-xxx

# Requires a locally built memoranexus:local image; no public image is configured.
docker run -it --pull never --name memoranexus --restart unless-stopped --shm-size=1g --stop-timeout 75 \
  -p 8888:8888 -p 9999:9999 \
  -e MEMORANEXUS_API_LLM_API_KEY=$OPENAI_API_KEY \
  -v memoranexus-data:/home/memoranexus/.pg0 \
  memoranexus:local
```

- **API Server**: http://localhost:8888
- **Control Plane** (Web UI): http://localhost:9999

:::note Persisting data: named volume vs. host bind mount
The container runs as a non-root user (UID 1000). The `memoranexus-data` **named volume** above is recommended — Docker creates it owned by the container user, so it works with no extra setup.

If you instead bind-mount a **host directory** (`-v $HOME/.memoranexus-docker:/home/memoranexus/.pg0`), that directory must be owned by UID 1000, or the embedded database fails to start with `Permission denied`:

```bash
sudo chown -R 1000:1000 $HOME/.memoranexus-docker
```

Do **not** run the image under a different UID with `--user` to work around this. The image only defines the `memoranexus` user (UID 1000), so any other UID has no `/etc/passwd` entry, and startup crashes in a library that looks the running user up by ID:

```
KeyError: 'getpwuid(): uid not found: 1042'
```

Running as UID 1000 (the default) with the directory chowned to match is the supported way to use a host bind mount. If you cannot chown the directory — for example on a NAS share mounted with a fixed `uid=` — use a named volume instead.
:::

All published images are [signed with Cosign](/) — verification is optional.

:::tip Set a stable `MEMORANEXUS_API_WORKER_ID` in production
The worker uses the container hostname as its identity, which Docker sets to the container ID by default. That value changes on every restart, so any task that was being processed when the container went down stays parked under the old ID with no way for the new container to recognize it as its own.

Set `MEMORANEXUS_API_WORKER_ID` to a stable value (e.g., `-e MEMORANEXUS_API_WORKER_ID=memoranexus-prod`) so the worker keeps the same identity across restarts. This is recommended even for single-container deployments. Also give the container time to hand its tasks back on shutdown: it needs up to 60 seconds, and Docker kills it after 10 by default. That is why the command above passes `--stop-timeout 75` (in Compose, `stop_grace_period: 75s`). For diagnosis and recovery commands, see [Admin CLI - Recovering stuck operations](./admin-cli#recovering-stuck-or-zombie-operations).
:::

### Docker Image Variants

| Variant | Size (AMD64) | Size (ARM64) | When to use |
|---------|--------------|--------------|-------------|
| **Full** (`latest`) | ~4.5 GB (~2.2 GB download) | ~4.4 GB (~2.1 GB download) | Default. Embeddings and reranking run in the image, and the knowledge banks' EmbeddingGemma 2 model (~1.5 GB) is bundled so they work offline; the LLM is always external, including for local inference. |
| **Slim** (`latest-slim`) | ~1.4 GB (~600 MB download) | ~1.4 GB (~570 MB download) | Use when you already rely on external services for embeddings and reranking (OpenAI, Cohere, TEI). Significantly smaller image, faster deploys. Requires [external providers](./configuration#embeddings). |

Sizes are on disk once pulled; the download is the compressed size. The slim image corresponds to the [`memoranexus-core`](/) pip package. See [Configuration](./configuration#embeddings) for external provider options.

Neither image bundles llama.cpp, so the built-in `llamacpp` provider is not available in Docker. To run inference locally, start llama.cpp (or Ollama, LM Studio, vLLM) alongside MemoraNexus and point `MEMORANEXUS_API_LLM_BASE_URL` at it — see [`docker/docker-compose/local-llm/`](https://github.com/CalmBuilder/MemoraNexus/tree/main/docker/docker-compose/local-llm) for a working compose file.

### NVIDIA GPU Acceleration (CUDA)

To run in-process local embedding and reranker models on an NVIDIA GPU, build a custom CUDA-enabled image using the recipe in [`docker/docker-compose/cuda/`](https://github.com/CalmBuilder/MemoraNexus/tree/main/docker/docker-compose/cuda):

```bash
docker compose -f docker/docker-compose/cuda/docker-compose.yaml up --build
```

The recipe upgrades in-process PyTorch to CUDA 12.6 and configures GPU passthrough via the NVIDIA Container Toolkit. Build it on the machine that will run it — an emulated cross-architecture image cannot reach the GPU.

The CUDA runtime is additive: the base image's CPU PyTorch wheel stays in the lower layers, so the CUDA libraries add **a few GB on disk** on top of the Full image. This is why no CUDA image is published — the cost is only worth paying when you actually have a GPU to use.

See [`docker/docker-compose/cuda/README.md`](https://github.com/CalmBuilder/MemoraNexus/tree/main/docker/docker-compose/cuda) for prerequisites, manual build steps, and verification.

### Bundling Custom Models in a Custom Image

:::tip Production deployments with non-default local models
If you use a non-default local embedder or reranker, bake the models into a custom image at build time rather than enabling the Helm `modelCache` PVC. See [`docker/docker-compose/custom-models/`](https://github.com/CalmBuilder/MemoraNexus/tree/main/docker/docker-compose/custom-models) for a runnable example.
:::

### Available Tags

No MemoraNexus image registry or release tags are configured. Build and validate any required image locally; the example above uses the local tag `memoranexus:local`.

### Verifying image signatures

No project image-signing identity or registry is configured. Apply your organization's verification process to images you build or obtain.

---

## Helm / Kubernetes

**Best for**: Production deployments, auto-scaling, cloud environments

```bash
# Install with built-in PostgreSQL
helm install memoranexus oci://${MEMORANEXUS_IMAGE_REGISTRY}/charts/memoranexus \
  --set api.llm.provider=groq \
  --set api.llm.apiKey=gsk_xxxxxxxxxxxx \
  --set postgresql.enabled=true

# Or use external PostgreSQL
helm install memoranexus oci://${MEMORANEXUS_IMAGE_REGISTRY}/charts/memoranexus \
  --set api.llm.provider=groq \
  --set api.llm.apiKey=gsk_xxxxxxxxxxxx \
  --set postgresql.enabled=false \
  --set api.database.url=postgresql://user:pass@postgres.example.com:5432/memoranexus

# Install a specific version
helm install memoranexus oci://${MEMORANEXUS_IMAGE_REGISTRY}/charts/memoranexus --version 0.1.3

# Upgrade to latest
helm upgrade memoranexus oci://${MEMORANEXUS_IMAGE_REGISTRY}/charts/memoranexus
```

**Requirements**:
- Kubernetes cluster (GKE, EKS, AKS, or self-hosted)
- Helm 3.8+

### Distributed Workers

For high-throughput deployments, enable dedicated worker pods to scale task processing independently:

```bash
helm install memoranexus oci://${MEMORANEXUS_IMAGE_REGISTRY}/charts/memoranexus \
  --set worker.enabled=true \
  --set worker.replicaCount=3
```

The chart deploys workers as a StatefulSet, so each pod gets a stable name (e.g. `memoranexus-worker-0`) that the worker uses as its `MEMORANEXUS_API_WORKER_ID`. Tasks claimed by a pod are recognized as its own across restarts. If you swap the chart for a plain Deployment, set `MEMORANEXUS_API_WORKER_ID` explicitly per replica — otherwise hostnames are randomized and previously-claimed tasks become orphaned. See [Admin CLI - Recovering stuck operations](./admin-cli#recovering-stuck-or-zombie-operations) for diagnosis.

See [Services - Worker Service](./services#worker-service) for configuration details and architecture.

See the [Helm chart values.yaml](https://github.com/CalmBuilder/MemoraNexus/tree/main/helm/memoranexus/values.yaml) for all chart options.

---

## Bare Metal (pip)

**Best for**: Running MemoraNexus as a standalone service on a host machine.

### Install

```bash
pip install memoranexus-api        # Full — works out of the box
pip install memoranexus-core   # Slim — requires external services for embeddings, reranking, and the database
```

When using `memoranexus-core`, you must configure external providers for all model operations. See [Configuration](./configuration#embeddings) for details.

### Run with Embedded Database

For development and testing, MemoraNexus can run with an embedded PostgreSQL (pg0):

```bash
export MEMORANEXUS_API_LLM_PROVIDER=groq
export MEMORANEXUS_API_LLM_API_KEY=gsk_xxxxxxxxxxxx

memoranexus-api
```

This creates a database in `~/.memoranexus/data/` and starts the API on http://localhost:8888.

### Run with External PostgreSQL

For production, connect to your own PostgreSQL instance:

```bash
export MEMORANEXUS_API_DATABASE_URL=postgresql://user:pass@localhost:5432/memoranexus
export MEMORANEXUS_API_LLM_PROVIDER=groq
export MEMORANEXUS_API_LLM_API_KEY=gsk_xxxxxxxxxxxx

memoranexus-api
```

**Note**: The database must exist and have pgvector enabled (`CREATE EXTENSION vector;`).

### CLI Options

```bash
memoranexus-api --port 9000          # Custom port (default: 8888)
memoranexus-api --host 127.0.0.1     # Bind to localhost only
memoranexus-api --workers 4          # Multiple worker processes
memoranexus-api --log-level debug    # Verbose logging
```

### Control Plane

The Control Plane (Web UI) can be run standalone using npx:

```bash
npx memoranexus-console --api-url http://localhost:8888
```

This connects to your running API server and provides a visual interface for managing memory banks, exploring entities, and testing queries.

#### Options

| Option | Environment Variable | Default | Description |
|--------|---------------------|---------|-------------|
| `-p, --port` | `PORT` | 9999 | Port to listen on |
| `-H, --hostname` | `HOSTNAME` | 0.0.0.0 | Hostname to bind to |
| `-a, --api-url` | `MEMORANEXUS_CP_DATAPLANE_API_URL` | http://localhost:8888 | MemoraNexus API URL |
| | `MEMORANEXUS_CP_ACCESS_KEY` | *(none)* | Access key to protect the Control Plane UI. When set, users must enter this key to log in. |

#### Examples

```bash
# From the repository root, build the console once before running these examples.
# Stop any console development server before building.
npm run build -w memoranexus-console

# Run on a custom port against your local API
node memoranexus-console/bin/cli.js --port 9999 --api-url http://127.0.0.1:8888

# Or set the API URL via an environment variable
MEMORANEXUS_CP_DATAPLANE_API_URL=http://127.0.0.1:8888 node memoranexus-console/bin/cli.js

# To make the UI reachable from the network, bind to all interfaces
node memoranexus-console/bin/cli.js --hostname 0.0.0.0 --port 9999 --api-url http://127.0.0.1:8888
```

---

## Windows

**Best for**: Running MemoraNexus natively on Windows without Docker

MemoraNexus works on Windows with the embedded database (pg0) out of the box — just install and run:

```powershell
pip install memoranexus-api

set MEMORANEXUS_API_LLM_PROVIDER=openai
set MEMORANEXUS_API_LLM_API_KEY=sk-xxx
set MEMORANEXUS_API_LLM_MODEL=gpt-4o-mini

memoranexus-api
```

### Using External PostgreSQL (optional)

If you prefer to use your own PostgreSQL instance instead of the embedded database:

```powershell
# Install PostgreSQL
winget install PostgreSQL.PostgreSQL.17

# Build pgvector (requires Visual Studio Build Tools)
git clone https://github.com/pgvector/pgvector.git
cd pgvector

# Open "x64 Native Tools Command Prompt for VS" and run:
set PGROOT=C:\Program Files\PostgreSQL\17
nmake /F Makefile.win
nmake /F Makefile.win install

# Create the database and enable the vector extension
psql -U postgres -c "CREATE DATABASE memoranexus;"
psql -U postgres -d memoranexus -c "CREATE EXTENSION vector;"
```

Then run MemoraNexus pointing to your database:

```powershell
pip install memoranexus-api

set MEMORANEXUS_API_DATABASE_URL=postgresql://postgres@localhost:5432/memoranexus
set MEMORANEXUS_API_LLM_PROVIDER=openai
set MEMORANEXUS_API_LLM_API_KEY=sk-xxx
set MEMORANEXUS_API_LLM_MODEL=gpt-4o-mini

memoranexus-api
```

- **API Server**: http://localhost:8888

:::tip
You can also use the slim package (`pip install memoranexus-core`) if you configure external providers for embeddings and reranking. See [Configuration](./configuration#embeddings) for details.
:::

### Windows + China Network Notes

If you are running on Windows behind China network restrictions:

1. DeepSeek works well for `MEMORANEXUS_API_LLM_PROVIDER`, but DeepSeek does not provide an embeddings endpoint.
2. Use local embeddings (recommended for privacy and reliability in restricted networks).
3. Set `HF_ENDPOINT=https://hf-mirror.com` before starting MemoraNexus so Hugging Face model downloads use a China-accessible mirror.

```powershell
set HF_ENDPOINT=https://hf-mirror.com

set MEMORANEXUS_API_LLM_PROVIDER=deepseek
set MEMORANEXUS_API_LLM_API_KEY=sk-your-deepseek-key
set MEMORANEXUS_API_LLM_MODEL=deepseek-v4-flash
set MEMORANEXUS_API_LLM_BASE_URL=https://api.deepseek.com

set MEMORANEXUS_API_EMBEDDINGS_PROVIDER=local
set MEMORANEXUS_API_EMBEDDINGS_LOCAL_MODEL=BAAI/bge-small-en-v1.5

set MEMORANEXUS_API_RERANKER_PROVIDER=flashrank

memoranexus-api
```

The `HF_ENDPOINT` variable is used by Hugging Face tooling (`huggingface_hub`), not by MemoraNexus itself.

---

## Embedded in a Python Application

**Best for**: Using MemoraNexus programmatically from Python without running a separate server process.

```bash
pip install memoranexus-all        # Full — works out of the box (Linux, Windows, Apple Silicon Macs)
pip install memoranexus-all-slim   # Slim — requires external services for embeddings, reranking, and the database
```

On Intel (x86_64) Macs, install `memoranexus-all-slim` — see [Supported Platforms](/).

`memoranexus-all` supports two modes of embedding:

**In-process** (`MemoraNexusServer`): the server runs in a background thread inside your application. Best when you want the tightest integration and are already managing your own process lifecycle.

```python
from memoranexus import MemoraNexusServer, MemoraNexusClient

with MemoraNexusServer(llm_provider="openai", llm_api_key="sk-xxx") as server:
    client = MemoraNexusClient(base_url=server.url)
    client.retain(bank_id="alice", content="Alice prefers concise answers.")
    results = client.recall(bank_id="alice", query="How should I respond to Alice?")
```

**Managed subprocess** (`MemoraNexusEmbedded`): the server runs as a background daemon process, shared across multiple Python processes or sessions. The daemon starts on first use and runs until it is stopped.

```python
from memoranexus import MemoraNexusEmbedded

client = MemoraNexusEmbedded(llm_provider="openai", llm_api_key="sk-xxx")
client.retain(bank_id="alice", content="Alice prefers concise answers.")
results = client.recall(bank_id="alice", query="How should I respond to Alice?")
```

See the [Python SDK](/1.2/sdks/python) for the full API reference.

---

## Next Steps

- [Configuration](./configuration.mdx) — Environment variables and settings
- [Models](./models.mdx) — ML models and providers
- [Monitoring](./monitoring.md) — Metrics and observability
