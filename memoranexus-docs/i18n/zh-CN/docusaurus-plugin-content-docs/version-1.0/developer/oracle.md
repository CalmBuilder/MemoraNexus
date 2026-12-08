> **软件包获取方式：** [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 提供 Python wheel 和源码包。本项目尚未配置可信的公开 PyPI 或 npm 仓库。使用包管理器示例时，可能需要自行配置可信软件源，或使用本地构建的产物及其依赖。在受支持的 Linux 系统上，可在源码目录执行 `./app.sh start` 启动服务；各项集成需要分别验证。

# Oracle 数据库 {#oracle-database}

:::warning 历史归档与当前勘误
本页是继承的历史资料，并非 MemoraNexus 发行记录；历史版本尚未实测。为避免过时或可能破坏数据的操作，本文保留原主题和锚点，并依据当前仓库修订操作说明；这些勘误不能证明历史版本的实际行为。当前版本的 Oracle 迁移和记忆操作也尚未完成端到端验证。请使用隔离环境并先确认备份可用，参见 [Oracle 的限制](#limitations-vs-postgresql)。

历史安装示例曾使用 `pip install "memoranexus-core[oracle]"` 和 `pip install memoranexus-api oracledb`，需要另行确认软件包和依赖是否可用；还曾给出 `memoranexus-admin run-db-migration`、`memoranexus-api` 和 `./scripts/dev/stop-oracle.sh`。以上仅是历史记录，不能直接照做：当前管理员迁移路径不是 Oracle 调整维度的方案，停止脚本会移除容器。请先阅读下文当前说明。
:::


MemoraNexus 默认使用 PostgreSQL，也包含 **Oracle Database 23ai** 后端。可以使用 `MEMORANEXUS_API_DATABASE_BACKEND` 和 Oracle 连接地址选择该后端。Retain（记忆写入）、Recall（记忆召回）和 Reflect（认知反思）都有对应的 Oracle 代码路径，但本版本尚未对其端到端行为及其与 PostgreSQL 的一致性完成验证。

本文介绍驱动、隔离的本地测试环境、连接配置和已知的迁移限制。正式依赖这些能力前，请先验证自己的配置；不要把测试环境当作生产部署。

:::info 什么时候适合使用 Oracle
如果你的组织已经运维 Oracle，并且有条件验证此集成，可以考虑使用它。PostgreSQL 是默认选项，参见[存储](./storage)。每次部署选择一种数据库后端。
:::

## 环境要求 {#requirements}

| 要求 | 说明 |
|------|------|
| Oracle Database | 后端面向 **23ai**（23.4 及以上）；可以在隔离环境中使用 [Oracle Database Free](https://www.oracle.com/database/free/) 测试。本版本尚未完成端到端验证。 |
| `VECTOR` 类型 | 用于存储嵌入向量。schema 需要位于 **ASSM 表空间**中，见下文。 |
| Oracle Text | 全文搜索使用 Oracle Text 索引。schema 用户需要 `CTXAPP` 角色。 |
| 驱动 | [`python-oracledb`](https://python-oracledb.readthedocs.io/) ≥ 2.5.0，使用 **thin 模式**；这是纯 Python 模式，不需要 Oracle Instant Client。 |

:::warning schema 必须使用 ASSM 表空间
Oracle 的 `SYSTEM` 表空间使用手动段空间管理（MSSM），这会限制普通 schema 用户使用 `VECTOR` 列。请为应用用户使用启用了**自动段空间管理（ASSM）**的表空间，并让数据库管理员根据实际环境审核下方的创建示例。
:::

## 安装驱动 {#install-the-driver}

Oracle 驱动是可选依赖，不包含在默认的核心依赖中。从源码目录安装时，请使用工作区环境及可信依赖源：

```bash
# From the repository root; preserve packages already in the workspace environment
uv sync --directory memoranexus-core --extra oracle --inexact
```

如果启动时缺少驱动，MemoraNexus 会报错：
`python-oracledb is required for Oracle backend. Install it with: pip install oracledb`。

## 本地 Oracle 快速体验 {#quick-start-local-oracle}

辅助脚本会启动 Oracle Free 容器、尝试创建测试用户并输出连接地址。镜像使用 `latest` 标签；固定密码和发布到宿主机网络接口的端口仅供隔离测试使用，请控制端口访问。脚本本身不会验证 MemoraNexus 的 Oracle 集成是否正常。

运行前，确认容器名 `memoranexus-oracle` 没有被其他业务使用。脚本会直接使用同名的运行中容器；如果同名容器已停止，脚本会先将其移除再新建。脚本没有绑定由用户管理的数据卷，因此更换容器时不能保证继续使用原数据。`--reset` 会删除测试用户及其对象。不要对需要保留数据的环境使用这些辅助脚本。

```bash
# Start Oracle Free in Docker and bootstrap the memoranexus_test user
./scripts/dev/start-oracle.sh

# ...prints:
#   export MEMORANEXUS_API_DATABASE_BACKEND=oracle
#   export MEMORANEXUS_API_DATABASE_URL='oracle+oracledb://memoranexus_test:memoranexus_test@localhost:1521/FREEPDB1'

```

脚本以大约一秒为间隔，最多轮询 120 次检查数据库是否就绪；冷启动可能更久，此时脚本会退出。启动或创建用户失败时，请检查报错和容器日志；用户创建失败也可能有数据库尚未就绪之外的原因。脚本输出的管理员迁移命令受[运行迁移](#4-run-migrations)中所述限制。

`./scripts/dev/stop-oracle.sh` 会强制移除同名容器；使用前请确认容器身份并妥善保存需要的数据。该脚本不会进行备份。

脚本输出连接地址后，可以导出它显示的环境变量。为清晰起见，显式将 schema 设置为它创建的 Oracle 用户：

```bash
export MEMORANEXUS_API_DATABASE_SCHEMA=MEMORANEXUS_TEST
```

针对这个隔离数据库启动 API 之前，请先阅读[第 3 步](#3-configure-memoranexus)和下文的迁移限制。

## 生产环境配置 {#production-setup}

### 1. 创建 schema 用户 {#1-provision-the-schema-user}

下面的 SQL 是在专用可插拔数据库中创建用户的示例，需要特权账号。本版本尚未验证它是否适合作为生产环境的实施步骤，请数据库管理员审核表空间、配额和授权。普通应用用户需要在 ASSM 表空间中创建 `VECTOR` 列：

```sql
-- ASSM tablespace (required for VECTOR columns). Size to your data volume.
CREATE BIGFILE TABLESPACE memoranexus_ts
    DATAFILE 'memoranexus_ts.dbf' SIZE 2G AUTOEXTEND ON NEXT 500M MAXSIZE UNLIMITED
    EXTENT MANAGEMENT LOCAL
    SEGMENT SPACE MANAGEMENT AUTO;

-- Dedicated schema user
CREATE USER memoranexus IDENTIFIED BY "<strong-password>"
    DEFAULT TABLESPACE memoranexus_ts
    TEMPORARY TABLESPACE temp
    QUOTA UNLIMITED ON memoranexus_ts;

-- Object privileges MemoraNexus's migrations need
GRANT CONNECT, RESOURCE, CREATE TABLE, CREATE SEQUENCE, CREATE VIEW, CREATE PROCEDURE TO memoranexus;

-- Oracle Text (full-text search indexes)
GRANT CTXAPP TO memoranexus;
```

:::note 最小权限
示例授予了 `CONNECT`、`RESOURCE`、创建对象的权限和 `CTXAPP`。请按照数据库配置和安全策略核查实际所需权限；该示例不是经过验证的最小权限方案。托管服务可能需要使用自己的工具创建 ASSM 表空间和配置 Oracle Text。
:::

### 2. 构造连接地址 {#2-build-the-connection-url}

MemoraNexus 使用 SQLAlchemy 风格的连接地址。Oracle 的格式如下：

```
oracle+oracledb://USER:PASSWORD@HOST:PORT/SERVICE_NAME
```

| 部分 | 示例 | 说明 |
|------|------|------|
| `USER` / `PASSWORD` | `memoranexus` / `s3cret` | 第 1 步创建的 schema 用户。密码中的保留字符（如 `@`、`/`、`:`）需要进行 URL 编码。 |
| `HOST:PORT` | `db.internal:1521` | 监听器的主机和端口，Oracle 默认端口为 `1521`。 |
| `SERVICE_NAME` | `FREEPDB1` | 可插拔数据库的**服务名**，不是 SID。Oracle Free 的示例值为 `FREEPDB1`。 |

例如：

```
oracle+oracledb://memoranexus:s3cret@db.internal:1521/ORCLPDB1
```

#### 完整连接描述符与 TNS 别名 {#full-connect-descriptors-and-tns-aliases}

对于完整连接描述符或 TNS 别名，URL 解析器还接受 `dsn` 查询参数。具体的描述符或别名能否解析，取决于已安装的驱动和 Oracle 配置；此处尚未验证：

```
oracle+oracledb://USER:PASSWORD@/?dsn=DESCRIPTOR_OR_TNS_ALIAS
```

连接描述符和密码一样需要进行百分号编码。例如，下面的 Autonomous Database 描述符：

```
(description=(retry_count=20)(address=(protocol=tcps)(port=1522)(host=adb.example.com))(connect_data=(service_name=abc_low))(security=(ssl_server_dn_match=yes)))
```

可以写成：

```bash
export MEMORANEXUS_API_DATABASE_URL="oracle+oracledb://memoranexus:s3cret@/?dsn=$(python3 -c 'import urllib.parse,sys;print(urllib.parse.quote(sys.stdin.read().strip()))' <<< '(description=(retry_count=20)(address=(protocol=tcps)(port=1522)(host=adb.example.com))(connect_data=(service_name=abc_low))(security=(ssl_server_dn_match=yes)))')"
```

:::warning Wallet 与 TCPS 配置
当前连接代码不会显式向驱动传入 wallet 目录或密码。本版本尚未验证基于 wallet 的 mTLS 和 TCPS 配置；不要假定此描述符示例就能建立可用的安全连接。请单独验证驱动配置。
:::

### 3. 配置 MemoraNexus {#3-configure-memoranexus}

通过数据库后端、连接地址及可选的 schema 配置，将 MemoraNexus 指向 Oracle：

```bash
export MEMORANEXUS_API_DATABASE_BACKEND=oracle
export MEMORANEXUS_API_DATABASE_URL='oracle+oracledb://memoranexus:s3cret@db.internal:1521/ORCLPDB1'
export MEMORANEXUS_API_DATABASE_SCHEMA=MEMORANEXUS   # the Oracle user from step 1
```

`MEMORANEXUS_API_DATABASE_BACKEND` 默认为 `postgresql`；要选择 Oracle 后端，请将其设为 `oracle`。

:::warning 检查 Oracle schema
`MEMORANEXUS_API_DATABASE_SCHEMA` 默认为 `public`。在 API 启动迁移路径中，Oracle 后端会把这个精确默认值映射为连接用户自己的 schema，并非一律对应名为 `PUBLIC` 的 Oracle 用户。为避免歧义，请按需显式设置目标 schema，例如为未使用双引号创建的用户设置 `MEMORANEXUS`。带双引号的名称区分大小写。其他管理员或扩展路径需要单独检查其行为。
:::

完整的数据库变量列表见[配置 → 数据库](./configuration#database)。

### 4. 运行迁移 {#4-run-migrations}

启用启动迁移（`MEMORANEXUS_API_RUN_MIGRATIONS_ON_STARTUP=true`）时，API 会使用 Oracle 后端的迁移路径。本版本尚未对该路径完成端到端验证。迁移会修改数据库，Oracle DDL 可能独立提交；请使用隔离数据库，并事先确认备份可用。

当前版本**不要对 Oracle 使用** `memoranexus-admin run-db-migration`：迁移后的流程会执行 PostgreSQL 专用检查，可能在已执行部分 Oracle DDL 后失败。`--embedding-dimension` 选项也会进入 PostgreSQL 专用路径，不能用于调整 Oracle 向量维度。

:::warning 检查嵌入向量维度
Oracle 基线迁移将记忆和心智模型的嵌入列定义为 `VECTOR(384, FLOAT32)`。Oracle 启动路径不会执行 PostgreSQL 的维度协调逻辑，因此其他维度的模型可能导致写入失败。即使维度相同，不同模型的向量空间也不一定兼容。使用前请检查实际 schema 和模型。本版本没有经过验证的 Oracle 维度迁移方案：请先备份数据，再单独验证迁移计划，不要删除现有数据。
:::

### 5. 启动 API {#5-start-the-api}

```bash
uv run --directory memoranexus-core --no-sync memoranexus-api
```

请在检查前述条件后再启动。启动、迁移和记忆操作都需要在自己的隔离环境中验证；仅有进程运行或数据库连接成功，并不能证明集成已经可用。

## 配置参考 {#configuration-reference}

下表列出与 Oracle 有关的设置，完整说明见[配置](./configuration)页面：

| 变量 | 作用 |
|------|------|
| `MEMORANEXUS_API_DATABASE_BACKEND` | `postgresql`（默认）或 `oracle`。 |
| `MEMORANEXUS_API_DATABASE_URL` | `oracle+oracledb://…` 格式的连接地址。 |
| `MEMORANEXUS_API_DATABASE_SCHEMA` | 数据表所属的 schema／用户。API 启动迁移路径会把精确默认值 `public` 映射到连接用户自己的 schema；有需要时请显式设置目标 schema。 |
| `MEMORANEXUS_API_RUN_MIGRATIONS_ON_STARTUP` | API 启动时是否自动执行迁移，默认为 `true`。 |

## 与 PostgreSQL 的差异 {#limitations-vs-postgresql}

仓库包含 Oracle 实现，但本版本尚未证明其行为与 PostgreSQL 等价。已知差异包括：

- **部分管理员 CLI 命令依赖 PostgreSQL。** 备份、恢复、记忆库导出和工作进程状态使用直接的 asyncpg 连接；备份和恢复还使用二进制 `COPY` 和 `TRUNCATE`。记忆库导入使用记忆引擎，但其 Oracle 路径尚未验证。请勿依赖这些命令操作 Oracle。当前的 `run-db-migration` 命令也会进入 PostgreSQL 专用的迁移后检查，见[运行迁移](#4-run-migrations)。
- **没有内嵌数据库。** 零配置本地开发所用的 `pg0` 是内嵌 PostgreSQL，没有对应的内嵌 Oracle；使用 Oracle 时必须先有运行中的实例（本地可参考[快速体验脚本](#quick-start-local-oracle)）。
- **跳过整合阶段的相似内容协调。** 整合过程中基于相似度的近重复内容协调步骤（`MEMORANEXUS_API_CONSOLIDATION_DEDUP_THRESHOLD`）仅用于 PostgreSQL；Oracle 仍会执行整合，但没有这个额外步骤。
- **实体解析使用不同的候选查找方式。** Oracle 的模糊查找路径使用 `UTL_MATCH.JARO_WINKLER_SIMILARITY`；不可用时会回退到全量查找。PostgreSQL 使用 `pg_trgm`。两者的排序和结果不一定相同，请使用自己的数据验证匹配效果。

## 常见问题 {#troubleshooting}

| 现象 | 排查方法 |
|------|----------|
| `python-oracledb is required for Oracle backend` | 在目标环境中，从可信来源安装 Oracle 可选依赖。 |
| 迁移时出现 `ORA-01435: user does not exist` | 检查实际 schema／用户名及大小写。API 启动迁移路径会把精确默认值 `public` 映射为连接用户；其他路径可能不同。 |
| 写入记忆时出现 `ORA-51803: Vector dimension count must match` | 比较实际列维度与模型维度。Oracle 基线使用 384 维；管理员 CLI 的调整维度路径未经 Oracle 验证。更改数据前请先备份并规划迁移。 |
| 创建嵌入／`VECTOR` 列时出现迁移错误 | 与数据库管理员一起检查 schema 用户的表空间和权限。没有单独验证的备份和迁移计划时，不要重建或删除现有用户。 |
| 全文搜索报错／缺少 Oracle Text 索引 | 检查 Oracle Text 是否可用，并请数据库管理员审核 schema 用户的 `CTXAPP` 角色和其他所需权限。 |
| `ORA-12514`／找不到服务 | 检查监听器和可插拔数据库的**服务名**（例如 `FREEPDB1`）；连接地址需要服务名，而非 SID。 |
| 手动登录成功，但 MemoraNexus 登录失败 | 检查密码中的保留字符是否经过 URL 编码，包括 `@ / : ?`。 |

## 相关文档 {#see-also}

- [存储](./storage)：为什么默认使用 PostgreSQL，以及 Oracle 的定位
- [配置](./configuration#database)：所有数据库环境变量
- [安装](./installation)：软件包和部署方式
- [管理员 CLI](./admin-cli)：管理命令（部分命令依赖 PostgreSQL）
