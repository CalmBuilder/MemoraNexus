---
sidebar_position: 7
---

# 开发指南 {#development-guide}

> **历史文档：**本页保留了文档版本 1.0–1.3 共用的一份早期开发指南快照，不代表这些步骤一定适用于某个历史发行版或当前代码。部分命令和路径已经变化；对现有环境执行旧示例前必须先核对。当前环境的配置步骤请查看[当前开发指南](/developer/development)。

原指南介绍了为参与 MemoraNexus 开发而准备本地环境的方法。下面区分历史说明和当前仓库中的实际情况。

## 前置条件 {#prerequisites}

历史快照列出了 Python 3.11 或更新版本、[uv](https://docs.astral.sh/uv/)、Docker 和 Docker Compose，以及大模型服务凭据或 Ollama、GitHub Copilot 等本地／订阅型服务。具体要求取决于代码版本和使用的功能；安装依赖或产生费用前，请核对当前指南和所选服务商。

## 本地开发环境 {#local-development-setup}

### 1. 克隆仓库 {#1-clone-the-repository}

原指南的克隆示例为：

```bash
git clone https://github.com/CalmBuilder/MemoraNexus.git memoranexus
cd memoranexus
```

这会检出仓库的默认分支，不一定对应本页的历史文档版本。请自行选择并核实需要的代码版本。

### 2. 安装依赖 {#2-install-dependencies}

历史示例在仓库根目录使用 `uv sync`。该命令可能改变本地环境并下载依赖；运行前请核对所选代码版本的工作区配置。当前环境的设置请查看当前指南。

### 3. 启动 PostgreSQL {#3-start-postgresql}

历史快照使用 `cd docker && docker-compose up -d postgres`。该命令没有指定当前仓库中的 `docker/memoranexus-compose.yaml`，而当前文件需要明确提供数据库变量。当前项目管理的数据库默认映射到宿主机端口 `55434`，不是历史示例中的 `5432`。

请先确认要使用的 PostgreSQL／pgvector 实例及其现有数据和配置。另行启动服务前，请查阅当前开发指南，了解项目管理的数据库和复用外部数据库的方式。

### 4. 配置环境 {#4-configure-environment}

历史指南建议无条件执行 `cp .env.example .env`。**不要对已有 `.env` 直接执行：这可能覆盖原有配置。** 创建或修改文件前，请先检查目标并保留现有设置。

旧示例假定数据库位于本机 `5432` 端口，并以 Groq、`llama-3.1-70b-versatile` 和占位密钥演示模型配置。这些只是历史示例，不能视为当前凭据、地址、模型可用性或价格。不要把密钥粘贴到文档或公开日志中。

对于当前仓库，`app.sh` 使用 `.env.memoranexus`，而 `scripts/dev/start-api.sh` 读取 `.env`。请先确认实际使用的启动入口和数据库，并参考当前指南。`app.sh` 首次生成配置时默认使用 `none`，即写入按文本分块，不启用大模型事实提取；Reflect 需要实际生效的可用模型。

### 5. 启动 API 服务 {#5-start-the-api-server}

历史命令 `./scripts/start-server.sh --env local` 在当前仓库中不存在。原指南以 `http://localhost:8888` 为示例地址；实际监听地址和端口取决于配置，端口也可能已经被占用。当前启动命令请查看当前开发指南。

## 运行测试 {#running-tests}

历史快照建议运行 `uv run pytest`、指定 `tests/test_retrieval.py`，或使用 `uv run pytest -v`；其中指定的测试路径在当前代码中不存在。更大范围的测试可能需要数据库、外部下载、服务商凭据或付费模型调用。运行前请阅读相应测试并准备隔离环境。

在当前仓库中，下面的 SDK 示例专项测试使用替身，不调用模型：

```bash
python3 -m unittest discover -s scripts/tests -p 'test_python_sdk_example.py'
```

## 代码生成 {#code-generation}

### 重新生成 API 客户端 {#regenerate-api-clients}

历史指南使用 `./scripts/generate-clients.sh` 生成 Python 和 TypeScript 客户端。当前仓库仍有同名脚本，但它会删除或重新生成部分生成代码和 Rust 构建产物，也可能下载工具或镜像。运行前请检查脚本并保护本地改动；当前生成范围请查看当前开发指南。

### 导出 OpenAPI Schema {#export-openapi-schema}

历史命令 `./scripts/export-openapi.sh` 在当前仓库中不存在。当前的 `./scripts/generate-openapi.sh` 会更新文档站使用的生成接口描述；运行前请检查影响并保护本地改动。

## 项目结构 {#project-structure}

下面是历史结构示意，不代表当前仓库布局：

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

当前实现位于 `memoranexus-core/memoranexus_api/`；其余当前目录请查看当前开发指南。

## 贡献 {#contributing}

指南说明 MemoraNexus 不接受团队外部的拉取请求。报告问题或提出功能建议，请[提交 issue](https://github.com/CalmBuilder/MemoraNexus/issues/new/choose)；当前规则参见 [CONTRIBUTING.md](https://github.com/CalmBuilder/MemoraNexus/blob/main/CONTRIBUTING.md)。

## 故障排查 {#troubleshooting}

### 数据库连接问题 {#database-connection-issues}

历史快照使用 `docker-compose ps` 和带固定示例凭据、`5432` 端口的 `psql` 地址。不要假设这些值适用于已有数据库。对当前部署，应核对实际选用的数据库及连接设置，避免公开凭据；具体方式请参考当前开发指南。

### ML 模型下载 {#ml-model-download}

历史指南描述首次运行时下载嵌入和重排序模型，并缓存到 `~/.cache/huggingface/`。实际是否下载以及保存位置取决于服务商和配置；当前 `app.sh` 在 `HF_HOME` 未设置时默认使用 `.memoranexus/huggingface`。

### 端口冲突 {#port-conflicts}

旧的端口更改示例依赖已经不存在的 `./scripts/start-server.sh`。更改端口或重启服务前，请确认端口属于哪个进程，以及当前启动方式使用哪份配置。当前端口设置请查阅当前开发指南。
