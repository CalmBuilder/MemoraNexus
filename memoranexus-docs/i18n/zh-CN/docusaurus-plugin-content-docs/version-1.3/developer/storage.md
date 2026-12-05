# 存储

MemoraNexus 主要使用 PostgreSQL 存储记忆、关系和检索数据。项目也包含 Oracle AI Database 适配代码；本次项目验收使用的是 PostgreSQL 和 pgvector。

## 为什么选择 PostgreSQL？ {#why-postgresql}

| 能力 | 实现 |
| --- | --- |
| 向量检索 | pgvector 扩展和 HNSW 索引 |
| 全文检索 | PostgreSQL 的 tsvector 和 GIN 索引 |
| 关系数据 | PostgreSQL 原生表 |
| JSON 文档 | 支持索引的 JSONB |
| 图查询 | 递归 CTE |

### 减少系统依赖 {#reduced-system-dependencies}

使用同一数据库可以统一连接、事务、备份和监控。向量扩展和具体检索能力仍取决于服务配置。

### 存储抽象的取舍 {#no-storage-abstraction}

面向 PostgreSQL 的实现减少了部署、测试和运维中的抽象层；其他后端的支持和行为需要分别验证。

### Oracle AI Database {#oracle-ai-database-support}

项目也包含 Oracle AI Database 适配代码；前置条件与差异请参阅 [Oracle 数据库指南](./oracle)。该路径未在此次项目验收中验证。

## 使用项目启动脚本

`./app.sh start` 使用 `pgvector/pgvector:pg17` 镜像启动独立数据库实例，并为其使用单独的数据卷。停止脚本不会删除数据卷。

如需使用现有数据库，设置 `MEMORANEXUS_API_DATABASE_URL`，并确认数据库已经具备 pgvector 支持。服务启动可能执行数据库迁移；建议使用本项目专用数据库。

## 使用 pg0 开发 {#development-with-pg0}

### 什么是 pg0？ {#what-is-pg0}

[pg0](https://github.com/vectorize-io/pg0) 是内嵌 PostgreSQL 的开发方式，包含数据库服务、pgvector 和自动初始化能力。

### 运行行为 {#behavior}

当使用内嵌方式且未配置外部数据库时，pg0 默认使用 5555 端口，初始化数据库，并将数据保存在 `~/.memoranexus/pg0/`。具体行为取决于安装的组件与配置，不等同于 `app.sh` 的独立容器数据库。

### 不同环境 {#environments}

开发环境可使用内嵌数据库；生产环境可通过 `MEMORANEXUS_API_DATABASE_URL` 连接外部 PostgreSQL。请按实际部署核对配置。

## 版本要求 {#requirements}

上游存储说明列出 PostgreSQL 15 或更新版本，以及 pgvector 0.5.0 或更新版本。请根据实际安装方式检查依赖及兼容性。

### 托管数据库 {#tested-managed-services}

历史上游文档列出了 AWS RDS、Google Cloud SQL、Azure Database for PostgreSQL、Supabase 和 Neon。本次项目验收没有逐一验证这些托管服务，使用前请确认扩展支持和连接方式。
