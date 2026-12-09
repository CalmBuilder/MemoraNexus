> **软件包获取方式：** [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 提供 Python wheel 和源码包。本项目尚未配置可信的公开 PyPI 或 npm 仓库。包管理器示例可能需要自行配置可信软件源，或使用本地构建的产物及其依赖。在受支持的 Linux 系统上，可在源码目录执行 `./app.sh start` 启动服务；各项集成需要分别验证。
>
> **部署说明：** 目前没有配置 MemoraNexus 托管云服务、注册页面、公开软件包仓库或托管推理端点。请使用自行运维的服务和凭据。

# 管理员 CLI {#admin-cli}

`memoranexus-admin` 是管理 MemoraNexus 部署的命令行工具，包含数据库迁移、备份、恢复等操作。本文介绍当前源码中的行为；实际运行前请先确认版本和目标环境。

## 安装 {#installation}

下文描述当前源码树；v1.0.0 Release 中的 wheel 可能不包含后续新增的命令或修复。在仓库根目录，通过可信依赖源安装工作区依赖，并查看 CLI 帮助：

```bash
uv sync --directory memoranexus-core --inexact
uv run --directory memoranexus-core --no-sync memoranexus-admin --help
```

其余示例假定 `memoranexus-admin` 已位于 `PATH` 中，例如工作区虚拟环境已经激活。不要假定品牌软件包已经发布到 PyPI。

## 运行 CLI {#running-the-cli}

数据库管理命令**直接连接 PostgreSQL**，不会通过 HTTP API；云服务和 ChatGPT 凭据命令属于单独的功能。数据库操作需要有足够权限的数据库账号，HTTP 鉴权或 API 中按记忆库设置的权限不能保护直接数据库连接。请限制谁能使用 CLI、凭据、备份文件和数据库。

入口会从当前目录及其上级目录查找 `.env`，并以 `override=True` 加载：其中的值可能覆盖已经导出的环境变量。每次执行前请核对最终生效的数据库地址、schema、账号、工作目录和找到的 `.env`。迁移还可能使用 `MEMORANEXUS_API_MIGRATION_DATABASE_URL`，也必须核实目标。

- **默认值**：`pg0` 内嵌开发数据库，必须在拥有该 pg0 数据的主机上操作。
- **生产环境**：配置 `MEMORANEXUS_API_DATABASE_URL=postgresql://user:pass@host:5432/memoranexus`，并以实际账号和地址替换示例。

数据库管理命令使用二进制 `COPY`、`TRUNCATE` 等 PostgreSQL 专用操作；Oracle 路径不受支持或尚未验证。请在能够使用正确配置并访问目标数据库的位置运行。`docker exec` 启动的是新进程，不会自动继承运行中 API 进程后来修改的环境变量；请核对其最终配置。下面的容器和 Kubernetes 名称仅为示例：

```bash
# Bare metal / virtualenv (with the API's env or a .env in the working dir)
memoranexus-admin worker-status

# Docker — exec into the API container
docker exec -it memoranexus-api memoranexus-admin backup /data/backup.zip

# Kubernetes — exec into an API pod
kubectl exec deploy/memoranexus-api -- memoranexus-admin run-db-migration
```

请逐项检查命令的 `--schema` 默认值：备份、恢复和 worker 命令默认使用字面值 `public`，其他一些命令使用配置的基础 schema 或全部已发现的 schema。见下文[环境变量](#environment-variables)。

## 命令 {#commands}

### run-db-migration {#run-db-migration}

把数据库迁移到当前版本所需的结构。默认迁移基础 schema，以及租户扩展发现的所有租户 schema；使用 `--schema` 可以只迁移指定 schema。迁移可能修改表结构和索引，执行前请备份并确认目标。

如果设置了 `MEMORANEXUS_API_MIGRATION_DATABASE_URL`，迁移 DDL 使用该地址，迁移后的检查使用应用数据库地址；两者都必须指向预期数据库。当前 CLI 迁移路径不支持 Oracle。

```bash
memoranexus-admin run-db-migration [OPTIONS]
```

**选项：**

| 选项 | 说明 | 默认值 |
|------|------|--------|
| `--schema`、`-s` | 要迁移的数据库 schema；省略时迁移基础 schema 和所有发现的租户 schema。 | 所有这些 schema |
| `--embedding-dimension` | 迁移后检查预期维度；空表维度不匹配时可能修改列和索引，有数据的表不匹配时会被拒绝。这不是更换模型后的数据迁移方案。 | 跳过检查 |
| `--skip-extension-reconcile` | 跳过迁移后的向量／全文索引协调。仅在后端没有变化时使用；变更了 `MEMORANEXUS_API_VECTOR_EXTENSION` 或 `MEMORANEXUS_API_TEXT_SEARCH_EXTENSION` 时仍需正常协调。 | 执行协调 |

**示例：**

```bash
# Run migrations on the base schema plus all discovered tenant schemas
memoranexus-admin run-db-migration

# Run migrations on a specific tenant schema
memoranexus-admin run-db-migration --schema tenant_acme
```

:::tip 关闭自动迁移
设置 `MEMORANEXUS_API_RUN_MIGRATIONS_ON_STARTUP=false` 可以关闭 API 启动时的自动迁移，以便在部署流程中单独安排。关闭前请确认已有可执行的迁移方案。
:::

---

### repair-bank {#repair-bank}

检查和修复记忆库的部分派生状态，包括每个 `(bank, fact_type)` 的向量索引覆盖情况，以及引用了已不存在源记忆的观察结果。

记忆库在填充过程中可能创建部分索引。恢复、升级或切换向量扩展后，请检查所需索引是否缺失或无效。如果回退到全局近似索引后再过滤，召回可能更慢，也可能漏掉部分相关结果。

命令会检查缺失或无效索引，并在适用时使用并发索引操作；还可能删除孤立观察结果、重建关键词状态、删除不再符合条件的索引。并发索引操作仍会消耗资源或等待锁，不能保证对线上没有影响。请先验证备份，并从 `--dry-run` 开始。

```bash
memoranexus-admin repair-bank (--bank BANK_ID | --all) [OPTIONS]
```

**选项：**

| 选项 | 说明 | 默认值 |
|------|------|--------|
| `--bank`、`-b` | 要修复的记忆库 ID；与 `--all` 互斥。 | — |
| `--all` | 修复基础 schema 和所有发现的租户 schema 中的记忆库。 | — |
| `--schema`、`-s` | 将范围限制在一个 schema。 | 所有发现的 schema |
| `--dry-run` | 报告将要修复的内容，不创建、删除或清理对象。 | 关闭 |
| `--attachments` | 同时删除文档没有引用的附件；见下文。 | 关闭 |

必须且只能指定 `--bank` 或 `--all` 中的一项。对于只使用全局向量索引的后端，例如 AlloyDB ScaNN，会跳过分库索引修复，但仍会清理下文提到的观察结果。此命令仅用于 PostgreSQL，设计上可以重跑；失败后可能已完成部分操作，也可能影响线上流量。

如果某个记忆库的记忆由自定义存储持有，对它的分库索引步骤不做处理；这一判断按记忆库进行，而不是按整个部署进行。该库在 `memory_units` 中没有自身记录，因此不会为其创建索引，也不会自动删除此前留存的索引。报告可能显示 `0 present, 0 created`，无论旧索引是否还在。需要查看实际索引时，可查询数据库目录：

```sql
SELECT indexname FROM pg_indexes
WHERE schemaname = '<tenant schema>'
  AND tablename = 'memory_units'
  AND indexname LIKE 'idx_mu_emb_%'
  AND strpos(indexdef, $$bank_id = '<bank id>'$$) > 0;
```

去掉最后一个条件可列出该 schema 下所有分库索引。旧索引可能仍增加数据库规划开销；是否删除应由数据库管理员单独评估，不要仅凭本文执行删索引操作。

**孤立观察结果。** 观察结果概括它所依据的事实。删除其中某个源事实时，正常流程也会删除对应观察结果，并将其余源事实重新排队等待整合。旧版本某些删除路径可能遗漏这一步，导致这些观察结果仍出现在召回和反思中，而 `export-bank` 会跳过它们。`repair-bank` 使用正常删除规则清理这些观察结果；幸存事实会在下次整合时重新处理。`--dry-run` 只统计数量。

**观察结果的关键词索引，仅 VectorChord。** 当 `MEMORANEXUS_API_TEXT_SEARCH_EXTENSION=vchord` 时，旧版本在整合改写或合并观察结果后，可能没有更新其关键词索引。命令会根据当前文本重建该记忆库所有观察结果的关键词索引，因为无法仅凭现状区分哪条已经过期。其他全文搜索后端无需执行此步骤。`--dry-run` 只统计数量。

**未引用的附件（`--attachments`）。** API 会先保存记忆写入时提供的图片和文件；如果随后写入失败，附件可能留在存储中并仍可下载。定期维护任务（`MEMORANEXUS_API_ATTACHMENT_SWEEP_INTERVAL_SECONDS`）只检查最近一段窗口；`--attachments` 会按相同规则检查至少一天以前的所有附件。它需要读取有附件的文档，因此是可选操作，也会通过记忆存储读取外部存储中的文档。请先用 `--dry-run` 统计，并在确认范围和备份后决定是否执行删除。

**退出码。** 所有 schema 都处理完成时返回 `0`；索引构建失败或某个 schema 未完整处理时返回 `1`。失败的索引名和跳过的 schema 都会报告。某个 schema 被标为跳过时，它此前的部分记忆库可能已经完成修复；这些修改不会自动撤销。如果共用数据库连接中途断开，命令会停止后续 schema，并报告已完成的部分。

**示例：**

```bash
# See which banks are missing coverage without changing anything
memoranexus-admin repair-bank --all --dry-run

# Repair every bank across all schemas (run once after a restore/upgrade)
memoranexus-admin repair-bank --all

# Repair a single bank
memoranexus-admin repair-bank --bank acme-prod

# After upgrading: count, then delete, attachments failed retains left behind
memoranexus-admin repair-bank --all --attachments --dry-run
memoranexus-admin repair-bank --all --attachments
```

---

### repair-knowledge-bank {#repair-knowledge-bank}

修复知识库的向量索引和文本搜索派生数据，不修改记忆库。知识库已有片段使用的后端与当前配置不一致时，服务可能拒绝启动；此命令会将相关索引和搜索列调整到配置的后端，不会重新计算嵌入向量。请先备份，并在隔离环境验证恢复方案。

停止服务后，使用与服务相同的 `MEMORANEXUS_API_*` 配置执行：

```bash
memoranexus-admin repair-knowledge-bank --all --dry-run
memoranexus-admin repair-knowledge-bank --all
```

`--all` 处理所有知识库，`--schema`／`-s` 可限定 schema；`--dry-run` 只报告计划，不修改数据。该命令仅支持 PostgreSQL，可以重复运行。

---

### reembed {#reembed}

使用指定嵌入模型，重新计算 PostgreSQL 的 `memory_units` 和 `mental_models` 向量。仅支持 PostgreSQL；它不会迁移知识库片段向量或外部存储持有的向量。执行前请备份并验证恢复方案；远程嵌入模型调用可能产生费用。

即使维度相同，不同模型生成的向量也可能互不兼容。写入保护使用提供方、模型名和维度识别模型；同一标识下的模型权重、服务端行为或前缀发生变化时，保护机制可能无法察觉。请核对完整模型配置和迁移范围，不要只凭保护机制判断向量兼容。

```bash
# 仅展示命令格式；请先查看命令帮助，再替换占位符。
# memoranexus-admin reembed --schema <name> | --all-schemas [OPTIONS]
```

| 选项 | 说明 | 默认值 |
|------|------|--------|
| `--schema`、`-s` | 要重建向量的 schema，与 `--all-schemas` 互斥。 | — |
| `--all-schemas` | 依次处理基础 schema 和所有发现的租户 schema。 | — |
| `--batch-size` | 每批嵌入并写入的行数。 | `256` |
| `--concurrency` | 同时发送给嵌入模型的批次数；数据库侧仍使用单连接。 | `4` |
| `--sleep` | 每批之间暂停的秒数，用于降低数据库负载。 | `0` |
| `--finish` | 所有服务都切换到新模型后，移除写入保护。 | — |

#### 操作步骤 {#procedure}

1. **在运行命令的位置配置新模型。** 为 `memoranexus-admin` 配置新的 `MEMORANEXUS_API_EMBEDDINGS_*` 和正确的 `MEMORANEXUS_API_DATABASE_URL`。此时原服务继续使用旧模型；仍须检查 `.env` 覆盖规则。

2. **重建向量。**

   ```bash
   memoranexus-admin reembed --all-schemas
   ```

   填充期间会删除旧向量索引，召回可能变慢。大部分填充过程可以继续写入，但索引 DDL 和最终切换可能等待锁或中断服务。成功后，每个 schema 会报告 `swapped`。

3. **将所有 API 服务和 worker 重启到新模型。** 从某个 schema 切换完成到旧服务重启之前：
   - 旧模型服务上需要存储向量的写入会被保护机制拒绝；HTTP 返回 `503` 和 `Retry-After`，后台任务会等待并重试。
   - 旧服务上的召回可能因维度不同返回 `503`，或在维度相同但模型不同的情况下返回质量较差的结果。

   因此应及时完成切换，并核查所有服务实际使用的模型；不要只看重启是否成功。

4. **移除保护。** 确认没有服务继续使用旧模型后执行：

   ```bash
   memoranexus-admin reembed --all-schemas --finish
   ```

#### 对数据库做了什么 {#what-it-does-to-the-database}

对每个 schema 的 `memory_units` 和 `mental_models` 表，命令会：

1. 为新模型增加第二个向量列；增加列本身不复制整张表。
2. 删除旧向量索引，减少批量更新时的索引维护开销。
3. 分小批次将重新计算的向量写入新列；期间被服务更新的行会在后续处理。
4. 在新列上并发创建向量索引（`CREATE INDEX CONCURRENTLY`）。
5. 获取表锁，在锁内处理剩余行，然后通过 DDL 切换列。模型调用和 DDL 可能延长持锁时间或阻塞其他操作。之后保护机制会拒绝模型标识不一致的向量写入；`--finish` 用于移除保护。

并发写入或重试可能导致同一行被多次计算。`--batch-size`、`--sleep` 和 `--concurrency` 会影响负载和模型调用量，应在测试提供方、费用和数据库容量后设置。

#### 中途停止怎么办 {#if-it-stops-halfway}

可以重新运行相同命令继续处理。已经完成切换的 schema 会报告 `already swapped` 并跳过。如果使用不同于中断前的模型再次运行，当前 schema 的填充会从头开始；完成切换后，必须先执行 `reembed --finish` 才能开始另一个模型的重建。

如果自定义记忆存储持有记忆，命令会拒绝运行；应在该存储中自行规划重建向量。

---

### rename-bank {#rename-bank}

:::tip 可先考虑使用别名
重命名提交后，旧 ID 就不再指向该记忆库，因此需要停止该库的客户端。如果只是希望逐步把调用方迁移到新 ID，可以使用[记忆库别名](./api/memory-banks#aliases)：在迁移期间，两个 ID 可以指向同一个库，无需改写所有行。

如果必须让旧 ID 真正消失，才考虑 `rename-bank`；别名本身不会移除原 ID。
:::

直接修改记忆库 ID，保留记忆、文档、实体、心智模型和页面的内容；不会重新抽取事实、重新计算向量或调用 LLM。

```bash
memoranexus-admin rename-bank --from OLD_ID --to NEW_ID [OPTIONS]
```

**选项：**

| 选项 | 说明 | 默认值 |
|------|------|--------|
| `--from` | 当前记忆库 ID。 | — |
| `--to` | 新记忆库 ID，不能已经存在。 | — |
| `--schema`、`-s` | 记忆库所在的 schema。 | 配置的基础 schema |
| `--dry-run` | 报告行变更并回滚行迁移事务；约束 DDL 仍会在独立事务中执行。 | 关闭 |

**执行前：**

- **停止该库的客户端。** 提交后继续访问旧 ID 的请求可能得到 404；如果客户端会按需创建库，还可能在旧 ID 下新建一个空库。重新启动前，把客户端和绑定该库的 API key 指向新 ID。
- **等待该库的操作完成。** 当仍有 `pending` 或 `processing` 操作时，命令会拒绝重命名。

文件存储键包含记忆库 ID。行迁移后，文档附件和上传原件会复制到新 ID 的键下，数据库记录会更新，旧前缀随后被清理。旧前缀下遗留的导出或导入归档也会被清除，其下载链接将失效；需要时应重新生成。以后删除新记忆库时，也会清理其文件。

行迁移使用一个事务，但准备和恢复外键的可延迟属性使用独立 DDL 事务和表锁，`--dry-run` 也如此。进程崩溃或清理失败可能使约束保留为 `DEFERRABLE INITIALLY IMMEDIATE`；请检查警告并联系数据库管理员。行迁移提交后，文件复制和索引重建分别进行，后续失败不会回滚重命名。缺失文件、复制失败或索引重建失败都需要人工排查；锁和负载也可能影响其他业务。API 服务还可能在缓存过期前继续使用旧 ID。仅支持 PostgreSQL，且会拒绝由自定义记忆存储持有的库。

**示例：**

```bash
# Preview row changes; constraint DDL and table locks still occur
memoranexus-admin rename-bank --from acme --to acme-prod --dry-run

memoranexus-admin rename-bank --from acme --to acme-prod
```

---

### backup {#backup}

将选定 PostgreSQL schema 中已注册的核心表和扩展表备份为 ZIP。它不会备份 S3 或其他外部文件存储中的文件字节，也不会备份外部记忆存储持有的记忆；这些内容需要单独备份并验证。

```bash
memoranexus-admin backup OUTPUT [OPTIONS]
```

**参数：**

| 参数 | 说明 |
|------|------|
| `OUTPUT` | 输出文件路径。若后缀不是 `.zip`，会替换为 `.zip`；已有同名输出文件会被覆盖。 |

**选项：**

| 选项 | 说明 | 默认值 |
|------|------|--------|
| `--schema`、`-s` | 要备份的数据库 schema。 | `public` |

**示例：**

```bash
# Backup to a file
memoranexus-admin backup /backups/memoranexus-2024-01-15.zip

# Backup a specific tenant schema
memoranexus-admin backup /backups/tenant-acme.zip --schema tenant_acme
```

已注册的数据库表包括：

- 记忆库和配置。
- 文档与分块。
- 实体及其关系。
- 记忆单元，包括事实、经验和观察结果。
- 实体共现与记忆关系。
- 心智模型和指令。
- Webhook 及数据库中的文件存储表。
- 已注册的内部操作表，例如异步任务、审计日志和维护队列；这不等于完整数据库或外部存储备份。

:::note 一致性和输出文件
已注册的 PostgreSQL 表在同一个 `REPEATABLE READ` 事务中读取；外部对象存储和自定义记忆存储不在这个快照内。ZIP 会直接以写入模式打开，因此即使备份后来失败，已有输出文件也可能已经被截断。请选择新的输出路径并验证归档。
:::

---

### restore {#restore}

将备份中的已注册表恢复到 PostgreSQL schema。**这会替换这些表中的现有数据，并使用 `TRUNCATE ... CASCADE`；其他引用这些表的表，包括其他 schema 中的表，也可能被级联清空。** 请先停止受影响的写入，并确认另有可恢复的备份。

```bash
memoranexus-admin restore INPUT [OPTIONS]
```

**参数：**

| 参数 | 说明 |
|------|------|
| `INPUT` | 输入备份文件（`.zip`）。 |

**选项：**

| 选项 | 说明 | 默认值 |
|------|------|--------|
| `--schema`、`-s` | 要恢复到的数据库 schema。 | `public` |
| `--yes`、`-y` | 跳过确认提示。 | `false` |

**示例：**

```bash
# Restore with confirmation prompt
memoranexus-admin restore /backups/memoranexus-2024-01-15.zip

# Restore without confirmation (for scripts)
memoranexus-admin restore /backups/memoranexus-2024-01-15.zip --yes

# Restore to a specific tenant schema
memoranexus-admin restore /backups/tenant-acme.zip --schema tenant_acme --yes
```

:::warning 数据会被覆盖或级联清空
命令会在截断事务开始前检查归档版本和列兼容性；备份中存在、目标中不存在的列会被丢弃并提示。已注册但归档中缺失的表仍会被截断，随后保持为空。表数据变更处于事务中，但外部文件或记忆存储不会因此恢复。执行前请与数据库管理员核对外键级联范围、备份和服务影响。
:::

---

### decommission-worker {#decommission-worker}

将选定 schema 中由某个 worker 持有的 `processing` 任务改回 `pending`，让其他 worker 可以领取。请先停止或隔离该 worker；若它仍在运行，释放任务可能导致同一工作被并发执行。

```bash
memoranexus-admin decommission-worker WORKER_ID [OPTIONS]
```

**参数：**

| 参数 | 说明 |
|------|------|
| `WORKER_ID` | 要下线的 worker ID。 |

**选项：**

| 选项 | 说明 | 默认值 |
|------|------|--------|
| `--schema`、`-s` | 数据库 schema。 | `public` |
| `--yes`、`-y` | 跳过确认提示。 | `false` |

**示例：**

```bash
# After stopping the workers being removed, release any remaining claims
memoranexus-admin decommission-worker memoranexus-worker-4
memoranexus-admin decommission-worker memoranexus-worker-3

# Release tasks from a crashed worker
memoranexus-admin decommission-worker worker-2

# For a specific tenant schema
memoranexus-admin decommission-worker worker-1 --schema tenant_acme
```

**适用情况：**

- 缩容时，在指定 worker 副本停止后处理残留任务。
- 维护时，在指定 worker 已下线后处理残留任务。
- worker 崩溃或确认失去响应后，恢复其未完成任务。

:::tip 查找 Worker ID
Worker ID 默认使用主机名；Kubernetes StatefulSet 中通常是 Pod 名，例如 `memoranexus-worker-0`。也可通过 `MEMORANEXUS_API_WORKER_ID` 或 `--worker-id` 设置自定义 ID。
:::

---

### decommission-workers {#decommission-workers}

把选定 schema 中所有 worker 当前处于 `processing` 的任务改回 `pending`。仅在多个 worker 已崩溃或下线、且无法确定具体 ID 等情况下考虑使用。

```bash
memoranexus-admin decommission-workers [OPTIONS]
```

**选项：**

| 选项 | 说明 | 默认值 |
|------|------|--------|
| `--schema`、`-s` | 数据库 schema。 | `public` |
| `--yes`、`-y` | 跳过确认提示。 | `false` |

**示例：**

```bash
# Release all processing tasks across all workers (with confirmation)
memoranexus-admin decommission-workers

# Skip the confirmation prompt (useful in scripts)
memoranexus-admin decommission-workers --yes

# Release tasks in a specific tenant schema
memoranexus-admin decommission-workers --schema tenant_acme
```

**适用情况：**

- 多个 worker 已崩溃，且无法确定具体的 worker ID。
- 基础设施故障后，需要恢复多个已下线 worker 的任务。
- 已核对所有受影响的处理任务，并停止或隔离相关 worker 后，执行计划内恢复。

:::warning 会影响所有正在处理的任务
命令会释放选定 schema 中**每一条**正在处理的任务，包括健康 worker 持有的任务。请先停止或隔离受影响的 worker，避免重复执行；知道具体 ID 时，优先对已确认停止的 worker 使用 `decommission-worker <WORKER_ID>`。
:::

---

### worker-status {#worker-status}

按 worker 显示当前处于 `processing` 的任务，包括操作类型、记忆库、执行时长和上次更新时间，可用于排查待处理任务。

```bash
memoranexus-admin worker-status [OPTIONS]
```

**选项：**

| 选项 | 说明 | 默认值 |
|------|------|--------|
| `--schema`、`-s` | 数据库 schema。 | `public` |

**示例：**

```bash
# Show all processing tasks across all workers
memoranexus-admin worker-status

# Show processing tasks for a specific tenant schema
memoranexus-admin worker-status --schema tenant_acme
```

可以在下线 worker 前检查任务，也可以排查队列为何不再下降。如果某个任务的 `last_update_ago` 持续增长，需要结合 worker 状态和日志调查；单凭这一指标不能认定 worker 已死亡。

---

### export-bank {#export-bank}

将一个记忆库导出为可迁移 ZIP，包含提取后的文档内容、事实、观察结果、库配置、心智模型、指令、Webhook 和被引用的附件字节。嵌入向量不包含在归档中，导入时会重新计算。原始上传文件、记忆库别名及关联知识库的内容不包含在归档中，需要单独规划并验证。仅支持 PostgreSQL。

```bash
# 仅展示命令格式；请先查看命令帮助，再替换占位符。
# memoranexus-admin export-bank --bank <BANK_ID> --output <FILE.zip> [OPTIONS]
```

**选项：**

| 选项 | 说明 | 默认值 |
|------|------|--------|
| `--bank`、`-b` | 要导出的记忆库 ID。 | 必填 |
| `--output`、`-o` | ZIP 输出路径。 | 必填 |
| `--schema`、`-s` | 记忆库所在 schema。 | 基础 schema |
| `--include-history` | 同时导出 `audit_log`、`llm_requests` 等运行历史。 | `false` |

**示例：**

```bash
memoranexus-admin export-bank --bank my-bank --output my-bank.zip

# include operational history
memoranexus-admin export-bank --bank my-bank --output my-bank.zip --include-history
```

数据库读取不会为整个记忆库建立单一一致性快照；用于迁移时请先停止该库的写入。导出会先写临时文件，并在成功时替换 `--output` 指定的已有文件；请选择新路径并验证归档。存储字节已经丢失的附件会被跳过并记录警告，因此退出成功也不代表所有文件齐全。

如果目标 schema 不存在该记忆库，命令会显示所查 schema 和数据库，不写入归档并以退出码 `1` 结束。因此错误的库 ID 或数据库不会被误当成成功的空备份。

---

### import-bank {#import-bank}

将 `export-bank` 生成的整库归档导入**当前**实例。事实使用目标环境配置的嵌入模型重新计算向量，并重建关系和索引；恢复事实时不会执行 LLM 事实抽取。

此命令先以迁移功能开启的状态初始化记忆引擎，然后才设置请求的导入 schema。导入前可能迁移配置的基础 schema 和发现的租户 schema，也可能探测已配置的 LLM 连接；远程嵌入调用可能产生费用。导入分阶段进行，失败时可能留下部分导入的库。恢复的状态不会触发 Webhook，也不会重新执行整合。支持的数据库路径为 PostgreSQL。

```bash
# 仅展示命令格式；请先查看命令帮助，再替换占位符。
# memoranexus-admin import-bank --archive <FILE.zip> [OPTIONS]
```

**选项：**

| 选项 | 说明 | 默认值 |
|------|------|--------|
| `--archive`、`-a` | `export-bank` 生成的 ZIP 路径。 | 必填 |
| `--schema`、`-s` | 目标 schema。 | 基础 schema |
| `--target-bank` | 指定目标记忆库 ID。 | 归档中的源 ID |
| `--include-history` | 归档中存在历史记录时，同时恢复。 | `false` |

**示例：**

```bash
memoranexus-admin import-bank --archive my-bank.zip
```

请针对配置了**目标**嵌入模型、向量扩展和全文搜索后端的实例运行；重新计算使用目标配置。

:::warning 目标记忆库不能已经存在
导入恢复的是**整个记忆库**，不是合并；目标 ID 已存在时会拒绝导入。请使用新的 `--target-bank`，不要把删除已有记忆库当成自动处理办法。若导入失败，请检查是否留下部分恢复的库，并按单独审核过的恢复方案处理。
:::

---

### cloud {#cloud}

当前没有配置 MemoraNexus Cloud 服务。相关命令需要明确配置兼容的云端地址，默认无法登录；本地凭据存储不会修改数据库。

```bash
memoranexus-admin cloud login [OPTIONS]
memoranexus-admin cloud status
memoranexus-admin cloud logout
```

兼容服务及其推理端点需要分别配置和验证；仅保存凭据不会让服务自动可用。显式设置的 `MEMORANEXUS_API_DECISION_MODEL_API_KEY` 优先于保存的密钥。

**命令：**

| 命令 | 说明 |
|------|------|
| `login` | 在浏览器中登录并保存密钥；也可使用 `--from-file` 导入另一台机器保存的 `credentials.json`。 |
| `status` | 显示组织和密钥的后 4 位。 |
| `logout` | 删除本地保存的凭据；不会撤销远端密钥。 |

**选项和变量：**

| 选项／变量 | 说明 | 默认值 |
|------------|------|--------|
| `--home` | 凭据目录，需要放在子命令之前。 | `~/.memoranexus/cloud` |
| `--no-browser` | `login`：打印登录链接，不打开浏览器。 | `false` |
| `--port` | `login`：本机 `127.0.0.1` 回调端口。 | 自动选择空闲端口 |
| `MEMORANEXUS_CLOUD_URL` | 兼容云服务地址的环境变量；不存在 `--cloud-url` 选项。 | 未设置 |
| `--from-file` | `login`：复制另一台有浏览器的机器生成的 `credentials.json`。 | — |

**示例：**

```bash
# Check local credential status
memoranexus-admin cloud status
```

---

## 将记忆库迁移到新实例 {#migrating-a-bank-to-a-new-instance}

变更嵌入模型或搜索后端时，可以使用独立目标实例迁移记忆库，同时保留源实例以备回滚。上文的 `reembed` 是兼容 PostgreSQL 记忆和心智模型向量的另一种原地处理方式，但有其服务和数据范围限制，也不会迁移知识库片段。正式切换前，请使用有代表性的隔离数据验证后端变更、备份和迁移方案。

`export-bank`／`import-bank` 会携带提取后的文档内容、事实、观察结果、库配置、心智模型、指令、Webhook 和被引用附件，但不包含原始上传文件、记忆库别名或关联知识库的内容；目标实例会重新计算嵌入向量。请单独规划并验证这些未包含内容的保留方式。

**蓝绿迁移步骤：**

1. 使用新的空数据库启动**新实例**，配置目标嵌入模型、向量扩展和全文搜索后端。
2. 在维护窗口停止向源记忆库写入，并执行 `memoranexus-admin backup`，同时单独备份其未覆盖的外部数据。
3. 从源实例导出，再导入目标实例：

   ```bash
   # on the source instance:
   memoranexus-admin export-bank --bank my-bank --output my-bank.zip
   # on the target instance (configured with the new settings):
   memoranexus-admin import-bank --archive my-bank.zip
   ```

4. 在目标实例运行有代表性的召回查询并比较结果，同时核查需要保留的文件、别名及关联知识库。
5. 验证后切换流量。在不再需要回滚之前保留旧实例，并为切换后产生的写入准备单独方案。

:::note 为什么可以使用新实例
同一 schema 中的嵌入列维度由多个库共享，因此如果只想把其中一个库迁移到不同维度，需要一个兼容的独立目标。这个蓝绿方案在切换前保留源实例，但回滚仍要协调切换后产生的写入，并验证源实例仍然可用。
:::

---

## 恢复卡住或遗留的操作 {#recovering-stuck-or-zombie-operations}

“僵尸操作”指认领它的 worker 已经不存在，但任务仍停留在 `processing` 状态。容器重启后 worker 身份变化只是可能原因之一，不能直接据此下结论；重置任务前，请检查 worker 状态、日志和任务持续时间。

**如何排查：**

```bash
# Inspect processing tasks; confirm worker health separately
memoranexus-admin worker-status

# Bank-level counters; pending_consolidation that never decreases is the usual symptom
curl -s "http://localhost:8888/v1/default/banks/YOUR_BANK_ID/stats"
```

**如何恢复：**

```bash
# After confirming the worker has stopped, replace OLD_WORKER_ID with its ID:
memoranexus-admin decommission-worker OLD_WORKER_ID

# You don't know — release every processing task across the fleet:
memoranexus-admin decommission-workers
```

两个命令都会将选定 schema 中的 `processing` 记录改回 `pending`。请先停止或隔离对应的原 worker，避免同一工作被并发执行。如果部署要求鉴权，HTTP 示例还需要携带相应认证信息。

**如何降低再次发生的概率：**

为每个 worker 设置稳定且彼此不同的 `MEMORANEXUS_API_WORKER_ID`，使身份能够跨重启保留：

- **Docker：** 传入 `-e MEMORANEXUS_API_WORKER_ID=memoranexus-prod`；多个副本需要使用各自的 ID。
- **Kubernetes（Helm）：** chart 中的 StatefulSet 自动使用 Pod 名。
- **物理机／pip：** 对每个 worker 进程传入 `--worker-id <name>` 或设置环境变量。

参见[安装：Docker](./installation#docker)和[配置：分布式 Worker](./configuration)。

---

## 环境变量 {#environment-variables}

管理员 CLI 使用与 API 相同的环境变量配置机制；请特别注意上文所述 `.env` 可能覆盖进程环境。

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `MEMORANEXUS_API_DATABASE_URL` | PostgreSQL 连接地址。 | `pg0`（内嵌） |
| `MEMORANEXUS_API_DATABASE_SCHEMA` | 使用基础 schema 的命令所读取的 schema；部分命令固定默认 `public`。 | `public` |
| `MEMORANEXUS_API_MIGRATION_DATABASE_URL` | 迁移 DDL 使用的可选直连地址；应确认它连接的是预期数据库。 | 未设置 |

**示例：**

```bash
# Use a specific database
export MEMORANEXUS_API_DATABASE_URL=postgresql://user:pass@localhost:5432/memoranexus
memoranexus-admin backup /backups/mybackup.zip
```
