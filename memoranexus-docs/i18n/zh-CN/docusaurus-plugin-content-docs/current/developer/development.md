---
sidebar_position: 7
---

# 开发指南 {#development-guide}

本文介绍如何建立本地开发环境或复现 MemoraNexus 问题。除非另有说明，命令均在仓库根目录执行。

## 前置条件 {#prerequisites}

- Python 3.11 或更新版本，以及 [uv](https://docs.astral.sh/uv/)。
- 使用项目管理的 PostgreSQL／pgvector 时需要 Docker 和 Docker Compose；也可配置已有的兼容 PostgreSQL 服务。
- 管理界面需要 Node.js 和 npm。
- 事实提取和 Reflect 需要配置 LLM 服务。`app.sh` 默认使用 `none`，只支持文本分块，不启用 LLM 事实提取或反思。

## 本地开发环境 {#local-development-setup}

### 1. 克隆仓库 {#1-clone-the-repository}

```bash
git clone https://github.com/CalmBuilder/MemoraNexus.git memoranexus
cd memoranexus
```

### 2. 安装依赖 {#2-install-dependencies}

手动准备 Python 工作区：

```bash
uv sync
```

也可以通过 `./scripts/dev/setup.sh --help` 查看开发环境初始化选项。`app.sh start` 会按需安装其所需依赖并构建生产模式的管理界面。

### 3. 启动 PostgreSQL {#3-start-postgresql}

如果使用项目管理的 PostgreSQL／pgvector 容器，可以先初始化配置并只启动数据库：

```bash
./app.sh start db
```

首次执行会创建 `.env.memoranexus`。如果使用已有 PostgreSQL／pgvector 服务，请在 `.env.memoranexus` 配置 `MEMORANEXUS_API_DATABASE_URL`，并自行管理外部数据库；`app.sh` 不接管它。

### 4. 配置环境 {#4-configure-environment}

使用 `app.sh` 时，请编辑 `.env.memoranexus`，配置 `MEMORANEXUS_API_LLM_PROVIDER`、模型名称以及服务商需要的凭据或地址。不要提交配置文件或公开凭据。服务商为 `none` 时不会启用 LLM 事实提取和 Reflect。

单独的开发入口 `./scripts/dev/start-api.sh` 读取的是 `.env`，而非 `.env.memoranexus`。如果尚无 `.env`，可以从示例创建，同时避免覆盖已有文件：

```bash
if [ ! -e .env ]; then cp .env.example .env; fi
```

按开发入口所需编辑 `.env`，包括数据库地址和模型配置；两份文件用于不同启动方式。

### 5. 启动 API 服务 {#5-start-the-api-server}

使用项目启动器启动 API 和生产模式管理界面：

```bash
./app.sh start
```

默认监听 `0.0.0.0`；本机 API 地址为 `http://127.0.0.1:8888`，管理界面为 `http://127.0.0.1:9999/dashboard`。其他主机能否访问还取决于网络与防火墙配置。查看状态：

```bash
./app.sh status
```

单独开发时也可使用 `./scripts/dev/start-api.sh`、`./scripts/dev/start-control-plane.sh` 或 `./scripts/dev/start.sh`；它们使用上面说明的开发配置。

## 运行测试 {#running-tests}

下面的专项示例测试使用替身，不调用付费模型：

```bash
python3 -m unittest discover -s scripts/tests -p 'test_python_sdk_example.py'
```

其他测试可能需要 PostgreSQL、服务商配置、下载外部文件或调用模型。扩大测试范围前，请先检查相应测试并准备隔离环境。

## 代码生成 {#code-generation}

### 重新生成 API 客户端 {#regenerate-api-clients}

生成器会更新 SDK 生成文件，可能替换已有生成结果；运行前请检查本地改动和所需工具：

```bash
./scripts/generate-clients.sh
```

脚本生成 Python、TypeScript、Go 客户端；Rust 客户端在其构建时生成。Python 和 TypeScript 客户端分别位于 `memoranexus-clients/python/`、`memoranexus-clients/typescript/`。

### 导出 OpenAPI Schema {#export-openapi-schema}

该命令更新文档站使用的生成接口描述：

```bash
./scripts/generate-openapi.sh
```

## 项目结构 {#project-structure}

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

## 贡献 {#contributing}

MemoraNexus 不接受团队外部的拉取请求。报告问题或提出功能建议，请[提交 issue](https://github.com/CalmBuilder/MemoraNexus/issues/new/choose)；具体说明参见 [CONTRIBUTING.md](https://github.com/CalmBuilder/MemoraNexus/blob/main/CONTRIBUTING.md)。

## 故障排查 {#troubleshooting}

### 数据库连接问题 {#database-connection-issues}

如果使用项目管理的数据库，可查看状态：

```bash
./app.sh status db
```

如果使用外部数据库，请通过自己的数据库管理工具检查服务和 `MEMORANEXUS_API_DATABASE_URL`；不要将凭据粘贴到公开日志中。

### ML 模型下载 {#ml-model-download}

首次使用已配置的本地向量模型或重排模型时，可能需要下载模型。实际目录取决于服务商配置；`app.sh` 在未设置 `HF_HOME` 时默认使用 `.memoranexus/huggingface`。

### 端口冲突 {#port-conflicts}

如果端口被占用，请在 `.env.memoranexus` 修改 `MEMORANEXUS_API_PORT` 或 `MEMORANEXUS_CONSOLE_PORT`，然后运行：

```bash
./app.sh restart
```
