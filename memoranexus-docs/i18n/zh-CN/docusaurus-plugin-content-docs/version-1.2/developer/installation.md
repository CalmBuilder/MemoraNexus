> **包可用性：** 目前未发布 MemoraNexus 品牌包。本页上的包管理器安装命令仅为历史示例，在配置了可信版本之前请勿运行。请使用本仓库中的源代码；在受支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

# 安装

MemoraNexus 可根据您的基础设施和需求以多种方式部署。

:::note 当前可用性
未配置任何 MemoraNexus 托管云、托管注册、公共包注册表或公共镜像注册表。这些版本化的说明仅具历史参考意义；请使用您自行运营的服务器和工件。
:::

## 支持的平台

MemoraNexus 可在 **Linux**、**macOS** 和 **Windows** 上运行：

| 平台 | Docker | Bare Metal (pip) | Embedded DB (pg0) | 备注 |
|----------|--------|------------------|--------------------|-------|
| **Linux** (x86_64, ARM64) | ✅ | ✅ | ✅ | 完全支持，推荐用于生产环境 |
| **macOS** (Apple Silicon / arm64) | ✅ | ✅ | ✅ | 完全支持 |
| **macOS** (Intel / x86_64) | ✅ | ⚠️ 仅限 slim | ✅ | 使用 `memoranexus-all-slim` / `memoranexus-core`。完整捆绑包的本地 ML 模型（PyTorch, MLX）未发布 Intel-Mac 的 wheel 文件，因此 `pip install memoranexus-all` 会静默回退到数月前的版本。将 slim 捆绑包与托管嵌入/重排序提供程序或进程内 ONNX 后端配合使用 — 参见 [Intel Macs](#intel-macs)。 |
| **Windows** (x86_64) | ✅ | ✅ | ✅ | 完全支持 — 有关外部 PostgreSQL 选项，请参见 [Windows setup](#windows) |

所有平台均支持用于开发的嵌入式数据库 (pg0)。在 Windows 上，您还可以使用外部 PostgreSQL 安装 — 请参阅 [Windows](#windows) 部分获取分步指南。

### Intel Macs

PyTorch 在 2.2.2 之后不再发布 Intel-Mac (x86_64) 构建，而 MemoraNexus 需要更新的版本，因此完整的 `memoranexus-api` / `memoranexus-all` 包 — 以及 `memoranexus-embed` 的默认 `uvx memoranexus-api` 守护进程 — 无法在此安装。请改用 slim 包配合进程内 ONNX 模型。它们不需要 PyTorch，但仍可在您的机器上运行嵌入器和重排序器。

ONNX Runtime 最后一个 Intel-Mac 构建 (1.23.2) 支持 Python 3.10–3.13，因此 **请使用 Python 3.13 或更低版本**。在 Python 3.14 上，仅托管提供程序（OpenAI、Cohere、TEI 等）可用。

```bash
python3.13 -m venv ~/.memoranexus/venv
~/.memoranexus/venv/bin/pip install "memoranexus-core[local-onnx,embedded-db]" flashrank memoranexus-embed

export MEMORANEXUS_API_EMBEDDINGS_PROVIDER=onnx       # downloads intfloat/multilingual-e5-small on first start
export MEMORANEXUS_API_RERANKER_PROVIDER=flashrank     # ONNX cross-encoder, no PyTorch

~/.memoranexus/venv/bin/memoranexus-api                  # or: ~/.memoranexus/venv/bin/memoranexus-embed ...
```

当两个提供程序都设置为非 `local` 值时，`memoranexus-embed` 将启动与其并排安装的 `memoranexus-api`，而不是回退到 `uvx memoranexus-api`。

---

## 前置条件

### PostgreSQL

MemoraNexus 需要带有向量扩展以进行相似度搜索的 PostgreSQL 14+ 版本。支持的扩展包括：

- **pgvector**（默认）
- **pgvectorscale**
- **vchord**
- **scann** (AlloyDB)

使用 `MEMORANEXUS_API_VECTOR_EXTENSION` 配置要使用的扩展。详细信息请参见 [Configuration](./configuration)。

**默认情况下**，MemoraNexus 使用 **pg0** — 一个在您的机器上本地运行的嵌入式 PostgreSQL。这对于开发很方便，但 **不推荐用于生产环境**。

**对于生产环境**，请使用具有其中一个支持向量扩展的外部 PostgreSQL：
- **Supabase** — 内置 pgvector 的托管 PostgreSQL
- **Neon** — 带有 pgvector 的服务端点 PostgreSQL
- **Azure Database for PostgreSQL** — 支持 pgvector 和 pgvectorscale
- **Google AlloyDB** / **AlloyDB Omni** — 支持 pgvector 和 ScaNN
- **AWS RDS** / **Cloud SQL** — 启用了 pgvector 扩展
- **Self-hosted** — 带有您首选向量扩展的 PostgreSQL 14+

### LLM 提供商

您需要一个 LLM API 密钥用于事实提取、实体解析和答案生成。有关支持的提供商、模型建议和配置，请参见 [Models](./models)。

### 硬件

MemoraNexus 旨在在商用硬件上运行。其资源占用主要取决于使用的是 **full** 镜像（捆绑了本地嵌入和重排序模型）还是 **slim** 镜像（将这些任务委托给外部提供商）。

| 组件 | 最小 RAM | 推荐 RAM | 备注 |
|-----------|-------------|-----------------|-------|
| **API — Full image** | 1.5 GB | 2 GB | 将本地 BGE 嵌入器（约 130 MB）和 MiniLM 交叉编码器（约 90 MB）加载到内存中，加上 PyTorch/ONNX 运行时区域。空闲 RSS 稳定在 0.8–1.0 GB 左右；负载下预计为 1.2–1.5 GB。 |
| **API — Slim image** | 512 MB | 1 GB | 无本地模型。稳态 RSS 主要由 Python 运行时和数据库连接主导。需要 [外部嵌入和重排序提供商](./configuration#embeddings)（例如 TEI、OpenAI、Cohere）。 |
| **Control Plane (UI)** | 128 MB | 256 MB | Next.js 进程，轻量级。 |
| **Worker** (如果分离) | 与 API 镜像变体相同 | 与 API 镜像变体相同 | Worker 加载与 API 服务器相同的模型。 |
| **PostgreSQL** | 512 MB | 1 GB+ | 随记忆和索引的数量扩展。 |

:::tip 减少资源占用
Full image 的大部分内存来自捆绑的嵌入和重排序模型及其 PyTorch/ONNX 运行时。要将部署缩小到几百 MB 的 RAM，请切换到 **slim** 镜像并配置 [外部嵌入和重排序提供商](./configuration#embeddings)。
:::

CPU vs GPU：仅 CPU 的 2 vCPUs 足以满足开发和基本工作负载。对于生产流量，本地重排序器（cross-encoder）是主要瓶颈，通常受益于 GPU 以保持 recall 延迟合理；或者，将重排序卸载到专用 GPU 硬件上的 [外部重排序提供商](./configuration#embeddings)（例如 TEI、Cohere）。

---

## Docker

**最佳适用场景**：快速入门、开发、小型部署

在一个容器中运行所有内容，包括嵌入式 PostgreSQL：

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

:::note 数据持久化：命名卷 vs. 主机绑定挂载
容器以非 root 用户（UID 1000）运行。上述 `memoranexus-data` **命名卷** 是推荐的 — Docker 创建它并由容器用户拥有，因此无需额外设置即可工作。

如果您改为绑定挂载 **主机目录**（`-v $HOME/.memoranexus-docker:/home/memoranexus/.pg0`），则该目录必须归 UID 1000 所有，否则嵌入式数据库将以 `Permission denied` 失败启动：

```bash
sudo chown -R 1000:1000 $HOME/.memoranexus-docker
```

**不要** 使用 `--user` 以不同的 UID 运行镜像来规避此问题。镜像仅定义了 `memoranexus` 用户（UID 1000），因此任何其他 UID 都没有 `/etc/passwd` 条目，并且启动会在按 ID 查找运行用户的库中崩溃：

```
KeyError: 'getpwuid(): uid not found: 1042'
```

以 UID 1000（默认值）运行并将目录 chown 匹配是使用主机绑定挂载的支持方式。如果您无法 chown 目录 — 例如在使用固定 `uid=` 挂载的 NAS 共享上 — 请改用命名卷。
:::

所有发布的镜像均 [使用 Cosign 签名](/) — 验证是可选的。

:::tip 在生产环境中设置稳定的 `MEMORANEXUS_API_WORKER_ID`
Worker 使用容器主机名作为其身份，Docker 默认将其设置为容器 ID。该值每次重启都会更改，因此当容器宕机时正在处理的任务会停留在旧 ID 下，新容器无法将其识别为自己的。

将 `MEMORANEXUS_API_WORKER_ID` 设置为稳定值（例如，`-e MEMORANEXUS_API_WORKER_ID=memoranexus-prod`），以便 worker 在重启之间保持相同的身份。即使对于单容器部署也推荐这样做。此外，给予容器时间以在关闭时交还其任务：它最多需要 60 秒，而 Docker 默认在 10 秒后杀死它。这就是为什么上面的命令传递了 `--stop-timeout 75`（在 Compose 中为 `stop_grace_period: 75s`）。有关诊断和恢复命令，请参见 [Admin CLI - Recovering stuck operations](./admin-cli#recovering-stuck-or-zombie-operations)。
:::

### Docker 镜像变体

| 变体 | 大小 (AMD64) | 大小 (ARM64) | 何时使用 |
|---------|--------------|--------------|-------------|
| **Full** (`latest`) | ~4.5 GB (~2.2 GB 下载) | ~4.4 GB (~2.1 GB 下载) | 默认。嵌入和重排在镜像内运行，知识银行的 EmbeddingGemma 2 模型（约 1.5 GB）已捆绑，因此可离线工作；LLM 始终是外部的，包括用于本地推理。 |
| **Slim** (`latest-slim`) | ~1.4 GB (~600 MB 下载) | ~1.4 GB (~570 MB 下载) | 当您已经依赖外部服务进行嵌入和重排时使用（OpenAI、Cohere、TEI）。镜像显著更小，部署更快。需要 [外部提供商](./configuration#embeddings)。 |

大小为拉取后的磁盘大小；下载量为压缩大小。slim 镜像对应于 [`memoranexus-core`](/) pip 包。有关外部提供商选项，请参见 [Configuration](./configuration#embeddings)。

这两个镜像均未捆绑 llama.cpp，因此 Docker 中不可用内置的 `llamacpp` 提供商。要在本地运行推理，请在 MemoraNexus 旁边启动 llama.cpp（或 Ollama、LM Studio、vLLM），并将 `MEMORANEXUS_API_LLM_BASE_URL` 指向它 — 参见 [`docker/docker-compose/local-llm/`](https://github.com/CalmBuilder/MemoraNexus/tree/main/docker/docker-compose/local-llm) 获取可用的 compose 文件。

### NVIDIA GPU 加速 (CUDA)

要在 NVIDIA GPU 上运行进程内本地嵌入和重排序模型，请使用 [`docker/docker-compose/cuda/`](https://github.com/CalmBuilder/MemoraNexus/tree/main/docker/docker-compose/cuda) 中的配方构建自定义 CUDA 启用镜像：

```bash
docker compose -f docker/docker-compose/cuda/docker-compose.yaml up --build
```

该配方将进程内 PyTorch 升级到 CUDA 12.6，并通过 NVIDIA Container Toolkit 配置 GPU 直通。请在将要运行它的机器上构建它 — 模拟跨架构镜像无法访问 GPU。

CUDA 运行时是附加的：基础镜像的 CPU PyTorch wheel 保留在较低层中，因此 CUDA 库在 Full 镜像之上增加了 **几 GB 的磁盘空间**。这就是为什么不发布 CUDA 镜像的原因 — 只有当您实际拥有 GPU 使用时，付出这个代价才是值得的。

有关先决条件、手动构建步骤和验证，请参见 [`docker/docker-compose/cuda/README.md`](https://github.com/CalmBuilder/MemoraNexus/tree/main/docker/docker-compose/cuda)。

### 在自定义镜像中捆绑自定义模型

:::tip 使用非默认本地模型的生产部署
如果您使用非默认的本地嵌入器或重排序器，请在构建时将模型烘焙到自定义镜像中，而不是启用 Helm `modelCache` PVC。参见 [`docker/docker-compose/custom-models/`](https://github.com/CalmBuilder/MemoraNexus/tree/main/docker/docker-compose/custom-models) 获取可运行的示例。
:::

### 可用标签

未配置任何 MemoraNexus 镜像注册表或发布标签。请在本地构建和验证任何所需的镜像；上面的示例使用本地标签 `memoranexus:local`。

### 验证镜像签名

未配置项目镜像签名标识或注册表。对您构建或获取的镜像应用您组织的验证流程。

---

## Helm / Kubernetes

**最佳适用场景**：生产部署、自动扩展、云环境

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

**要求**：
- Kubernetes 集群 (GKE, EKS, AKS 或自托管)
- Helm 3.8+

### 分布式 Workers

对于高吞吐量部署，启用专用的 worker pod 以独立扩展任务处理：

```bash
helm install memoranexus oci://${MEMORANEXUS_IMAGE_REGISTRY}/charts/memoranexus \
  --set worker.enabled=true \
  --set worker.replicaCount=3
```

图表将 workers 部署为 StatefulSet，因此每个 pod 获得一个稳定的名称（例如 `memoranexus-worker-0`），worker 将其用作其 `MEMORANEXUS_API_WORKER_ID`。被 pod 认领的任务在重启后被识别为其 own。如果您将图表替换为普通的 Deployment，请为每个副本显式设置 `MEMORANEXUS_API_WORKER_ID` — 否则主机名是随机生成的，先前认领的任务将成为孤儿。有关诊断，请参见 [Admin CLI - Recovering stuck operations](./admin-cli#recovering-stuck-or-zombie-operations)。

有关配置细节和架构，请参见 [Services - Worker Service](./services#worker-service)。

有关所有图表选项，请参见 [Helm chart values.yaml](https://github.com/CalmBuilder/MemoraNexus/tree/main/helm/memoranexus/values.yaml)。

---

## Bare Metal (pip)

**最佳适用场景**：在主机上作为独立服务运行 MemoraNexus。

### 安装

```bash
pip install memoranexus-api        # Full — works out of the box
pip install memoranexus-core   # Slim — requires external services for embeddings, reranking, and the database
```

使用 `memoranexus-core` 时，您必须为所有模型操作配置外部提供商。详细信息请参见 [Configuration](./configuration#embeddings)。

### 使用嵌入式数据库运行

对于开发和测试，MemoraNexus 可以与嵌入式 PostgreSQL (pg0) 一起运行：

```bash
export MEMORANEXUS_API_LLM_PROVIDER=groq
export MEMORANEXUS_API_LLM_API_KEY=gsk_xxxxxxxxxxxx

memoranexus-api
```

这将在 `~/.memoranexus/data/` 中创建数据库，并在 http://localhost:8888. 上启动 API

### 使用外部 PostgreSQL 运行

对于生产环境，连接到您自己的 PostgreSQL 实例：

```bash
export MEMORANEXUS_API_DATABASE_URL=postgresql://user:pass@localhost:5432/memoranexus
export MEMORANEXUS_API_LLM_PROVIDER=groq
export MEMORANEXUS_API_LLM_API_KEY=gsk_xxxxxxxxxxxx

memoranexus-api
```

**注意**：数据库必须存在并启用 pgvector（`CREATE EXTENSION vector;`）。

### CLI 选项

```bash
memoranexus-api --port 9000          # Custom port (default: 8888)
memoranexus-api --host 127.0.0.1     # Bind to localhost only
memoranexus-api --workers 4          # Multiple worker processes
memoranexus-api --log-level debug    # Verbose logging
```

### Control Plane

Control Plane (Web UI) 可以使用 npx 独立运行：

```bash
npx memoranexus-console --api-url http://localhost:8888
```

这将连接到您正在运行的 API 服务器，并提供用于管理记忆银行、探索实体和测试查询的可视化界面。

#### 选项

| 选项 | 环境变量 | 默认值 | 描述 |
|--------|---------------------|---------|-------|
| `-p, --port` | `PORT` | 9999 | 监听端口 |
| `-H, --hostname` | `HOSTNAME` | 0.0.0.0 | 绑定的主机名 |
| `-a, --api-url` | `MEMORANEXUS_CP_DATAPLANE_API_URL` | http://localhost:8888 | MemoraNexus API URL |
| | `MEMORANEXUS_CP_ACCESS_KEY` | *(无)* | 保护 Control Plane UI 的访问密钥。设置后，用户必须输入此密钥才能登录。 |

#### 示例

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

**最佳适用场景**：在 Windows 上原生运行 MemoraNexus 而无需 Docker

MemoraNexus 开箱即用地支持带有嵌入式数据库 (pg0) 的 Windows — 只需安装并运行：

```powershell
pip install memoranexus-api

set MEMORANEXUS_API_LLM_PROVIDER=openai
set MEMORANEXUS_API_LLM_API_KEY=sk-xxx
set MEMORANEXUS_API_LLM_MODEL=gpt-4o-mini

memoranexus-api
```

### 使用外部 PostgreSQL (可选)

如果您更喜欢使用自己的 PostgreSQL 实例而不是嵌入式数据库：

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

然后运行指向您数据库的 MemoraNexus：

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
如果您为嵌入和重排配置了外部提供商，您也可以使用 slim 包（`pip install memoranexus-core`）。详细信息请参见 [Configuration](./configuration#embeddings)。
:::

### Windows + 中国网络注意事项

如果您在中国网络限制下的 Windows 上运行：

1. DeepSeek 适用于 `MEMORANEXUS_API_LLM_PROVIDER`，但 DeepSeek 不提供嵌入端点。
2. 使用本地嵌入（在受限网络中推荐用于隐私和可靠性）。
3. 在启动 MemoraNexus 之前设置 `HF_ENDPOINT=https://hf-mirror.com`，以便 Hugging Face 模型下载使用可在中国访问的镜像。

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

`HF_ENDPOINT` 变量由 Hugging Face 工具（`huggingface_hub`）使用，而不是由 MemoraNexus 本身使用。

---

## 嵌入到 Python 应用程序中

**最佳适用场景**：在没有运行单独服务器进程的情况下，从 Python 中以编程方式使用 MemoraNexus。

```bash
pip install memoranexus-all        # Full — works out of the box (Linux, Windows, Apple Silicon Macs)
pip install memoranexus-all-slim   # Slim — requires external services for embeddings, reranking, and the database
```

在 Intel (x86_64) Mac 上，安装 `memoranexus-all-slim` — 参见 [Supported Platforms](/)。

`memoranexus-all` 支持两种嵌入模式：

**In-process** (`MemoraNexusServer`)：服务器在应用程序内的后台线程中运行。当您想要最紧密的集成并且已经在管理自己的进程生命周期时最佳。

```python
from memoranexus import MemoraNexusServer, MemoraNexusClient

with MemoraNexusServer(llm_provider="openai", llm_api_key="sk-xxx") as server:
    client = MemoraNexusClient(base_url=server.url)
    client.retain(bank_id="alice", content="Alice prefers concise answers.")
    results = client.recall(bank_id="alice", query="How should I respond to Alice?")
```

**Managed subprocess** (`MemoraNexusEmbedded`)：服务器作为后台守护进程进程运行，在多个 Python 进程或会话之间共享。守护进程在首次使用时启动，直到停止为止。

```python
from memoranexus import MemoraNexusEmbedded

client = MemoraNexusEmbedded(llm_provider="openai", llm_api_key="sk-xxx")
client.retain(bank_id="alice", content="Alice prefers concise answers.")
results = client.recall(bank_id="alice", query="How should I respond to Alice?")
```

有关完整的 API 引用，请参见 [Python SDK](../sdks/python.mdx)。

---

## 下一步

- [Configuration](./configuration.mdx) — 环境变量和设置
- [Models](./models.mdx) — ML 模型和提供商
- [Monitoring](./monitoring.md) — 指标和可观测性
