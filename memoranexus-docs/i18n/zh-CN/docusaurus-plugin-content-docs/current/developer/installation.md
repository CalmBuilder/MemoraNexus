# 安装与启动

本页介绍当前仓库中已验证的 Linux 源码启动方式。其他系统、容器镜像和集成方式的历史说明仍可在英文文档中查看，但不代表本项目已发布对应软件包。

## 支持的平台 {#supported-platforms}

本次 `app.sh` 验收在 Linux 上进行。上游也提供 macOS 和 Windows 的其他部署方式，但这些方式尚未作为本项目的验收结果。

### Intel Mac {#intel-macs}

Intel Mac 对本地模型和 Python 版本有额外限制，请参考英文原文及实际模型依赖。

## 准备环境 {#prerequisites}

- Linux、Python 3.11、Node.js 与 npm。
- [uv](https://docs.astral.sh/uv/)。
- Docker 和 Docker Compose；首次启动可能需要联网获取依赖及本地向量模型。

### 硬件 {#hardware}

内存和 CPU 需求取决于所选向量模型、重排序模型及数据量；请根据实际负载评估。

### 从仓库启动 {#install}

从项目仓库根目录执行：

```bash
./app.sh start
```

脚本会创建本机配置文件 `.env.memoranexus`，并使用 `pgvector/pgvector:pg17` 启动本项目独立的 PostgreSQL 实例。首次创建配置文件后，可按需修改端口、数据库连接和大模型服务。

官网、托管云服务、软件包仓库和容器镜像仓库尚未配置。其他部署方式需要使用自行构建的产物，不应假设已有公开镜像或安装包。

## 查看和管理服务 {#control-plane}

```bash
./app.sh status
./app.sh logs api
./app.sh restart
./app.sh restart db
./app.sh stop
```

`restart` 重启 API 和管理界面，保留正在运行的数据库；要单独重启项目托管的数据库，请执行 `restart db`。修改托管数据库自身配置后也需要单独重启数据库；外部数据库由其运维方式管理。重启失败时，脚本尝试恢复原进程配置，仍使用当前源码和依赖，不会回退它们的版本。`stop` 停止服务但保留数据库卷。日志还可使用 `./app.sh logs console` 或 `./app.sh logs db` 查看。

默认 API 端口为 `8888`，管理界面端口为 `9999`。在运行主机本机访问时，分别使用 `http://127.0.0.1:8888/docs` 和 `http://127.0.0.1:9999`；从其他设备访问时，请使用实际主机地址和网络配置。

## 配置数据库与模型

### PostgreSQL {#postgresql}

项目可使用现有 PostgreSQL 数据库，连接地址通过 `MEMORANEXUS_API_DATABASE_URL` 配置；目标数据库必须支持 pgvector。启动时会执行数据库迁移，建议为本项目准备独立数据库。

### 大模型服务 {#llm-provider}

首次启动默认不配置大模型。要启用事实提取和反思，请在 `.env.memoranexus` 中设置提供方、模型和凭据；OpenAI 兼容接口还需要对应的服务地址。配置完成后执行 `./app.sh restart`。

:::caution 安全与费用
大模型请求可能产生费用，请选择合适的模型和输出长度。配置文件包含密钥时，不要将其提交到 Git。记忆库或标签筛选不代替身份认证与授权。
:::

更多选项请参阅[配置](/developer/configuration)和[模型](/developer/models)；这些参考页可能暂时显示英文。

## 其他部署方式

以下条目保留历史文档的链接位置。除已说明的 Linux `app.sh` 方式外，不能视为本次已经验证。

### Docker {#docker}

仓库包含 Docker 配置；目前没有配置公开镜像仓库，请自行构建镜像。

### 本地构建的镜像 {#locally-built-images}

镜像名称和地址需指向自己构建并控制的产物。

### Helm 与 Kubernetes {#helm--kubernetes}

仓库包含 `helm/memoranexus` chart；安装前需配置自行构建的镜像。

### 独立工作进程 {#distributed-workers}

分离工作进程时，应为每个工作进程配置稳定标识，并验证故障恢复。

### 直接安装 Python 包 {#bare-metal-pip}

公开软件包仓库尚未配置。源码构建及其他历史安装方法请查阅英文原文。

### 内嵌数据库 {#run-with-embedded-database}

项目保留内嵌数据库开发方式；`app.sh` 默认使用独立 PostgreSQL 容器。

### 外部 PostgreSQL {#run-with-external-postgresql}

通过 `MEMORANEXUS_API_DATABASE_URL` 配置专用数据库，确认其支持 pgvector。

### 命令行选项 {#cli-options}

命令行工具及其输出保持英文。可使用工具的 `--help` 查看可用参数。

### 更多选项 {#options}

服务配置项请参阅[配置](/developer/configuration)。

### 示例 {#examples}

参阅 [API 快速入门](/developer/api/quickstart)。

### Windows {#windows}

Windows 部署保留在历史英文文档中，本次未验证。

### Windows 上使用外部 PostgreSQL {#using-external-postgresql-optional}

请参阅历史英文说明，并在使用前验证本机数据库连接。

### Windows 与中国大陆网络 {#windows--china-network-notes}

依赖和模型下载受实际网络环境影响，可按配置指定可用下载源。

### 在 Python 应用中嵌入 {#embedded-in-a-python-application}

项目保留嵌入式接口；请参阅客户端文档及英文原文。

### 后续步骤 {#next-steps}

完成启动后，可进入[API 快速入门](/developer/api/quickstart)。
