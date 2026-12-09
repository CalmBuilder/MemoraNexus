> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.

# Admin CLI

The `memoranexus-admin` CLI provides administrative commands for managing your MemoraNexus deployment, including database migrations, backup, and restore operations.

## Installation

The commands below describe the current source tree; the v1.0.0 Release wheel may not include later commands or fixes. From the repository root, install the workspace dependencies from a trusted source and check the CLI:

```bash
uv sync --directory memoranexus-core --inexact
uv run --directory memoranexus-core --no-sync memoranexus-admin --help
```

The remaining examples assume `memoranexus-admin` is on your `PATH`, for example because the workspace virtual environment is active. Do not assume the branded packages have been published to PyPI.

## Running the CLI

Database commands connect **directly to PostgreSQL**, not through the HTTP API; cloud and ChatGPT credential commands are separate. A database role with sufficient privileges is needed, and HTTP authentication or bank-level API permissions do not protect direct database access. Limit access to the CLI, credentials, backups and database.

The entry point loads a discovered `.env` from the current directory or an ancestor with `override=True`: its values can override exported environment variables. Before every command, verify the effective database URL, schema, role, current directory and any discovered `.env`. Migrations can also use `MEMORANEXUS_API_MIGRATION_DATABASE_URL`; ensure it points to the intended database.

- **Default**: `pg0`, the embedded development database (must be run on the host that owns the pg0 data).
- **Production**: set `MEMORANEXUS_API_DATABASE_URL=postgresql://user:pass@host:5432/memoranexus`.

Database administration commands use PostgreSQL-specific operations such as binary `COPY` and `TRUNCATE`; the Oracle path is not supported or verified. Run where the CLI has the intended configuration and database access. `docker exec` starts a new process and does not automatically inherit environment changes made inside the running API process; verify its effective configuration. Container and Kubernetes names below are examples:

```bash
# Bare metal / virtualenv (with the API's env or a .env in the working dir)
memoranexus-admin worker-status

# Docker — exec into the API container
docker exec -it memoranexus-api memoranexus-admin backup /data/backup.zip

# Kubernetes — exec into an API pod
kubectl exec deploy/memoranexus-api -- memoranexus-admin run-db-migration
```

Check each command's `--schema` default. Backup, restore and worker commands default to literal `public`, while several other commands use the configured base schema or all discovered schemas. See [Environment Variables](#environment-variables) below.

## Commands

### run-db-migration

Run database migrations to the latest version. By default this migrates the base schema plus all tenant schemas discovered by the tenant extension. Use `--schema` for targeted migration of one schema. Migrations can change database structure and indexes; back up and verify the target first. If `MEMORANEXUS_API_MIGRATION_DATABASE_URL` is set, migration DDL uses that URL, while post-migration checks use the application database URL: both must refer to the intended database. This CLI migration path is not supported on Oracle.

```bash
memoranexus-admin run-db-migration [OPTIONS]
```

**Options:**

| Option | Description | Default |
|--------|-------------|---------|
| `--schema`, `-s` | Database schema to run migrations on. If omitted, migrate the base schema plus all discovered tenant schemas. | All schemas |
| `--embedding-dimension` | Check the expected dimension after migrations; empty mismatched tables may have columns and indexes changed, while populated mismatched tables are refused. This is not a model-data migration. | Skipped |
| `--skip-extension-reconcile` | Skip the post-migration vector / text-search index reconcile (it only does work when `MEMORANEXUS_API_VECTOR_EXTENSION` / `MEMORANEXUS_API_TEXT_SEARCH_EXTENSION` differs from a schema's existing indexes). Makes a no-change re-migration across many tenant schemas much faster; only use when the backend is unchanged. | Reconcile runs |

**Examples:**

```bash
# Run migrations on the base schema plus all discovered tenant schemas
memoranexus-admin run-db-migration

# Run migrations on a specific tenant schema
memoranexus-admin run-db-migration --schema tenant_acme
```

:::tip Disabling Auto-Migrations
To disable automatic migrations on API startup, set `MEMORANEXUS_API_RUN_MIGRATIONS_ON_STARTUP=false`. This is useful when you want to run migrations as a separate step in your deployment pipeline.
:::

---

### repair-bank

Verify and repair a bank's derived state: its per-`(bank, fact_type)` vector index coverage, and observations whose source memories no longer exist.

Partial indexes may be created as a bank is populated. After a restore, upgrade or vector-extension change, inspect whether required indexes are missing or invalid. A fallback to a global approximate index and post-filter can be slower or return fewer relevant results.

The command detects missing or invalid coverage and uses concurrent index operations where applicable. It can also remove orphan observations, rebuild keyword state and drop indexes that no longer qualify. Concurrent index operations still consume resources and can wait on locks; do not assume zero impact. Plan and test against a verified backup, beginning with `--dry-run`.

```bash
memoranexus-admin repair-bank (--bank BANK_ID | --all) [OPTIONS]
```

**Options:**

| Option | Description | Default |
|--------|-------------|---------|
| `--bank`, `-b` | Bank id to repair. Mutually exclusive with `--all`. | — |
| `--all` | Repair every bank in the base schema and all discovered tenant schemas. | — |
| `--schema`, `-s` | Limit to a single schema. | All schemas |
| `--dry-run` | Report what would be repaired without creating, dropping or deleting anything. | Off |
| `--attachments` | Also delete attachments their document does not reference, left by retains that failed. See below. | Off |

Exactly one of `--bank` or `--all` is required. Index repair is skipped for backends that use a single global vector index (AlloyDB ScaNN); the observation cleanup below still runs. PostgreSQL only. It is designed to be re-runnable, but partial work can remain after failure and it can affect live traffic.

The per-bank index step is a no-op for a bank whose memories a custom store owns,
decided per bank rather than per deployment: such a bank has no rows in `memory_units`, so it
is owed no per-bank index and nothing is built for it. Nothing is dropped either — a
bank that carries indexes from before it moved to the store keeps them, because
shedding them is an operator decision with its own timing, not something a repair
does on your behalf. A store-owned bank therefore reports `0 present, 0 created`
whether or not it still carries indexes; to see what one actually carries, query
the catalog for that bank's own partial indexes:

```sql
SELECT indexname FROM pg_indexes
WHERE schemaname = '<tenant schema>'
  AND tablename = 'memory_units'
  AND indexname LIKE 'idx_mu_emb_%'
  AND strpos(indexdef, $$bank_id = '<bank id>'$$) > 0;
```

Drop the last condition to list every per-bank index in the schema instead.

Those indexes are empty, and Postgres plans against every index on a relation, so on
a deployment with many store-owned banks they are charged to every other query that
touches `memory_units`. Have a database administrator evaluate any proposed index removal separately; do not drop indexes solely on this description.

**Orphan observations.** An observation summarises the facts it was built from, so when one of those facts is deleted the observation is deleted too, and its other source facts are queued for consolidation again. Older releases missed this on some delete paths, leaving observations behind that cite facts that no longer exist. They keep showing up in recall and reflect, and `export-bank` skips them. `repair-bank` removes them using the same rule a normal delete uses. The surviving facts are consolidated again on the bank's next consolidation run. Use `--dry-run` to only count them.

**Observation keyword index (VectorChord only).** With `MEMORANEXUS_API_TEXT_SEARCH_EXTENSION=vchord`, older releases did not update an observation's keyword index when consolidation rewrote or merged its text, so keyword recall kept matching the old wording. `repair-bank` rebuilds the keyword index of every observation in the bank from its current text. A stale one cannot be told apart from an up-to-date one, so all of them are rebuilt. Other text-search backends have nothing to rebuild here. Use `--dry-run` to only count them.

**Unreferenced attachments (`--attachments`).** The API stores a retain's images and files before the retain runs. When the retain then fails, the document is never written (or, for an update, keeps its old text), and those attachments stay behind and remain downloadable. A daily maintenance job (`MEMORANEXUS_API_ATTACHMENT_SWEEP_INTERVAL_SECONDS`) deletes them, but it only checks the past week. `--attachments` applies the same rule to every attachment a day or more old, however old — run it once after upgrading to collect what leaked before the job existed. It reads every document that has an attachment, so it is opt-in. Documents are read through the memories store, so banks whose documents live outside SQL are covered. Use `--dry-run` to only count them.

**Exit code.** `0` when every schema was reconciled. `1` when an index failed to build
(the names are printed, and a re-run retries them), or when a schema was not fully
reconciled — for example because the memories store could not say which banks it
owns. The command does not guess there, because guessing would rebuild the very
indexes described above.

A schema is named as skipped whether it failed before its first bank or partway
through, so it may already have had some banks reconciled; when it got that far the
per-schema line says how many, and those builds are not undone. Both the failed-index names and the
skipped schemas are reported before the command exits, so one never hides the other.
If the database connection itself is lost mid-sweep, the run stops there rather than
repeating the same error for every remaining schema, and still reports what it did.

**Examples:**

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

### repair-knowledge-bank

Repair the knowledge banks' derived state. Memory banks are not touched: see [`repair-bank`](#repair-bank).

**Backends.** Knowledge banks use the configured `MEMORANEXUS_API_VECTOR_EXTENSION` and `MEMORANEXUS_API_TEXT_SEARCH_EXTENSION`. When stored passages sit on another backend, the server refuses to start. This can happen after a backend switch or when an older deployment has indexes on a different backend. This command moves the passages onto the configured backends. Vector indexes of another type are dropped and every bank's index is built again on the configured backend (ScaNN waits until a table holds enough rows, as it does at startup). The text-search column and index are rebuilt from the passage text. Nothing is re-embedded.

Run it with the server stopped and the same `MEMORANEXUS_API_*` settings the server uses, then start the server:

```bash
memoranexus-admin repair-knowledge-bank --all [OPTIONS]
```

**Options:**

| Option | Description | Default |
|--------|-------------|---------|
| `--all` | Repair every knowledge bank in the base schema and all discovered tenant schemas. Required: every knowledge bank shares the same tables. | — |
| `--schema`, `-s` | Limit to a single schema. | All schemas |
| `--dry-run` | Report what would be repaired without changing anything. | Off |

PostgreSQL only. It is idempotent: a second run finds nothing to do.

---

### reembed

Re-embed the PostgreSQL `memory_units` and `mental_models` vectors with a configured embedding model. PostgreSQL only. This does not migrate knowledge-bank passage vectors or vectors owned by an external store. Back up and validate a recovery plan first; remote embedding calls may incur charges.

Different models can produce incompatible vectors even at the same dimension. The guard identifies a model by provider, model name and dimension; it may not detect changed model weights, endpoint behaviour or prefixes under the same identifier. Verify the complete model configuration and the scope of the migration; do not assume the guard alone proves vector compatibility.

```bash
# Syntax only: replace placeholders after reviewing the command help.
# memoranexus-admin reembed --schema <name> | --all-schemas [OPTIONS]
```

| Option | Description | Default |
|--------|-------------|---------|
| `--schema`, `-s` | Schema to re-embed. Mutually exclusive with `--all-schemas`. | — |
| `--all-schemas` | The base schema plus every tenant schema, one after the other. | — |
| `--batch-size` | Rows embedded and written per transaction. | `256` |
| `--concurrency` | Batches sent to the embedding model at the same time. Raise it for a remote model; Postgres still sees a single connection. | `4` |
| `--sleep` | Seconds to pause after each batch, to go easy on Postgres. | `0` |
| `--finish` | Last step: lift the write guard once every server runs the new model. | — |

#### Procedure

1. **Configure the new model where you run the command.** Set the new `MEMORANEXUS_API_EMBEDDINGS_*` variables in the environment of `memoranexus-admin`, plus the usual `MEMORANEXUS_API_DATABASE_URL`. Leave the servers alone: they keep running on the old model.

2. **Re-embed.**

   ```bash
   memoranexus-admin reembed --all-schemas
   ```

   The process drops old vector indexes during the fill, which can slow recall. Writes can continue during much of the fill, but index DDL and the final swap can wait on locks or interrupt service. When successful, each schema reports `swapped`.

3. **Restart every API server and worker with the new model.** From the moment a schema is swapped until a server restarts:
   - writes that store a vector are refused on servers still on the old model. HTTP answers `503` with `Retry-After`; background tasks wait and retry on their own, without using up their retries.
   - recall on those servers answers `503` (different dimension) or returns poor results (same dimension).

   So restart soon after the command ends. Verify that each restarted server is healthy and using the intended complete model configuration.

4. **Lift the guard**, once no server runs the old model:

   ```bash
   memoranexus-admin reembed --all-schemas --finish
   ```

#### What it does to the database

Per schema, on the `memory_units` and `mental_models` tables:

1. Adds a second vector column for the new model. This only changes the catalog: the table is not copied.
2. Drops the old vector indexes, so the bulk update doesn't pay for maintaining them.
3. Re-embeds every row into the new column in small batches, each its own transaction. A row a server changes meanwhile is picked up again by a later pass.
4. Builds the vector indexes on the new column (`CREATE INDEX CONCURRENTLY`).
5. Takes a table lock, embeds the remaining rows while holding it, then runs column DDL and swaps the columns. The model call and DDL can extend the lock or block other operations. A guard then refuses vector writes whose model identifier differs; `--finish` removes it.

Concurrent writes or retries can require rows to be embedded again. `--batch-size`, `--sleep`, and `--concurrency` affect load and model calls; choose them after testing the provider, cost and database capacity.

#### If it stops halfway

Run the same command again: it continues where it stopped. A schema that is already swapped is reported `already swapped` and left alone. Running it with a different model than the interrupted run starts that schema's fill over. After the swap, a run with a different model is refused until you run `reembed --finish`.

A deployment where a custom memories store owns the memories must re-embed inside that store; the command refuses to run there.

---

### rename-bank

:::tip Consider an alias instead

A rename requires stopping the bank's clients, because the old id stops working the moment it commits. If what you want is to move callers onto a new id, **[bank aliases](./api/memory-banks.md#aliases)** can provide both ids without renaming the bank's rows; verify client authorization and cache propagation.

Reach for `rename-bank` when the old id must genuinely stop existing — an alias never removes one.

:::

Change a bank's id in place. Every memory, document, entity, mental model and page is kept exactly as it is. Nothing is re-extracted or re-embedded, and no LLM calls are made.

```bash
memoranexus-admin rename-bank --from OLD_ID --to NEW_ID [OPTIONS]
```

**Options:**

| Option | Description | Default |
|--------|-------------|---------|
| `--from` | Current bank id. | — |
| `--to` | New bank id. Must not already exist. | — |
| `--schema`, `-s` | Schema the bank lives in. | Configured base schema |
| `--dry-run` | Report row changes and roll back the row-move transaction; constraint DDL still runs in separate transactions. | Off |

**Before you run it:**

- **Stop the bank's clients.** Anything still calling the old id gets a 404, or, if it creates banks on demand, silently starts a new, empty bank under the old id. Point every client, and any API key scoped to the bank, at the new id before restarting them.
- **Let the bank's operations finish.** The command refuses while the bank has pending or processing operations.

A file's storage key spells the bank id, so after the rows move the bank's stored files — document attachments and uploaded originals — are copied to keys under the new id, their rows repointed, and the old id's prefix cleared. That last step also removes any export or import archive left under the old id: their download links stop working at the rename, and the operation can produce them again. Deleting the bank afterwards removes its files with it.

The row move uses a transaction, but preparing and restoring foreign-key deferrability uses separate DDL transactions and table locks, including for `--dry-run`. A crash or failed cleanup can leave constraints `DEFERRABLE INITIALLY IMMEDIATE`; inspect warnings and involve a DBA. After the row move commits, files are copied and indexes rebuilt separately: a later failure does not roll back the rename. Missing bytes, file-copy failures or failed index rebuilds require operator investigation. Other traffic can be affected by locks or load. API servers may cache the old id until the bank-info cache expires. PostgreSQL only; banks owned by a custom memories store are refused.

**Examples:**

```bash
# Preview row changes; constraint DDL and table locks still occur
memoranexus-admin rename-bank --from acme --to acme-prod --dry-run

memoranexus-admin rename-bank --from acme --to acme-prod
```

---

### backup

Back up the selected PostgreSQL schema's registered core and extension tables to a ZIP file. This does not back up bytes in S3 or another external file store, or memories held by an external store. Back up and validate those separately.

```bash
memoranexus-admin backup OUTPUT [OPTIONS]
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `OUTPUT` | Output path; a suffix other than `.zip` is replaced with `.zip`. An existing output file is overwritten. |

**Options:**

| Option | Description | Default |
|--------|-------------|---------|
| `--schema`, `-s` | Database schema to backup | `public` |

**Examples:**

```bash
# Backup to a file
memoranexus-admin backup /backups/memoranexus-2024-01-15.zip

# Backup a specific tenant schema
memoranexus-admin backup /backups/tenant-acme.zip --schema tenant_acme
```

The backup includes:
- Memory banks and their configuration
- Documents and chunks
- Entities and their relationships
- Memory units (facts, experiences, observations)
- Entity cooccurrences and memory links
- Mental models and directives
- Webhooks and file storage
- Registered internal operational tables, such as async operations, audit log and maintenance queues; this is not a full database or external-storage backup

:::note Consistency
The registered PostgreSQL tables are read in one `REPEATABLE READ` transaction. External object stores and custom memories stores are outside that snapshot. The ZIP is opened for writing directly, so an existing output may be truncated even if the backup later fails; choose a new path and verify the archive.
:::

---

### restore

Restore registered tables from a backup into a PostgreSQL schema. **This replaces existing data in those tables and uses `TRUNCATE ... CASCADE`, which can also clear referencing tables, including in another schema.** Stop affected writers and verify a separate recoverable backup before proceeding.

```bash
memoranexus-admin restore INPUT [OPTIONS]
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `INPUT` | Input backup file (.zip) |

**Options:**

| Option | Description | Default |
|--------|-------------|---------|
| `--schema`, `-s` | Database schema to restore to | `public` |
| `--yes`, `-y` | Skip confirmation prompt | `false` |

**Examples:**

```bash
# Restore with confirmation prompt
memoranexus-admin restore /backups/memoranexus-2024-01-15.zip

# Restore without confirmation (for scripts)
memoranexus-admin restore /backups/memoranexus-2024-01-15.zip --yes

# Restore to a specific tenant schema
memoranexus-admin restore /backups/tenant-acme.zip --schema tenant_acme --yes
```

:::warning Data Loss
The restore checks archive version and column compatibility before opening the truncation transaction. Backup columns absent from the target are discarded with a message; registered tables absent from the archive are still truncated and left empty. The table changes are transactional, but external file or memory stores are not restored. Review foreign-key cascades, backups, and service impact with a DBA first.
:::

---

### decommission-worker

Reset this worker's `processing` tasks in the selected schema to `pending` so another worker can claim them. Stop or isolate the worker first; releasing a task while the original worker still runs can cause duplicate concurrent work.

```bash
memoranexus-admin decommission-worker WORKER_ID [OPTIONS]
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `WORKER_ID` | ID of the worker to decommission |

**Options:**

| Option | Description | Default |
|--------|-------------|---------|
| `--schema`, `-s` | Database schema | `public` |
| `--yes`, `-y` | Skip confirmation prompt | `false` |

**Examples:**

```bash
# After stopping the workers being removed, release any remaining claims
memoranexus-admin decommission-worker memoranexus-worker-4
memoranexus-admin decommission-worker memoranexus-worker-3

# Release tasks from a crashed worker
memoranexus-admin decommission-worker worker-2

# For a specific tenant schema
memoranexus-admin decommission-worker worker-1 --schema tenant_acme
```

**When to Use:**

- **Scaling down**: After the selected worker replicas have stopped
- **Maintenance**: After taking the selected worker offline
- **Crash recovery**: If a worker crashed while processing tasks
- **Stuck worker**: When a worker is unresponsive

:::tip Finding Worker IDs
Worker IDs default to the hostname. In Kubernetes StatefulSets, this is the pod name (e.g., `memoranexus-worker-0`). You can also set a custom ID with `MEMORANEXUS_API_WORKER_ID` or `--worker-id`.
:::


### decommission-workers

Release all currently-processing tasks from every worker, resetting them from "processing" back to "pending" status. Use this when one or more workers have crashed or been removed without graceful shutdown and you don't know which worker IDs to target.

```bash
memoranexus-admin decommission-workers [OPTIONS]
```

**Options:**

| Option | Description | Default |
|--------|-------------|---------|
| `--schema`, `-s` | Database schema | `public` |
| `--yes`, `-y` | Skip confirmation prompt | `false` |

**Examples:**

```bash
# Release all processing tasks across all workers (with confirmation)
memoranexus-admin decommission-workers

# Skip the confirmation prompt (useful in scripts)
memoranexus-admin decommission-workers --yes

# Release tasks in a specific tenant schema
memoranexus-admin decommission-workers --schema tenant_acme
```

**When to Use:**

- **Unknown dead workers**: Multiple workers crashed and you do not know their IDs
- **Fleet-wide recovery**: After an infrastructure event where many workers went down
- **Planned recovery**: Only after reviewing all affected processing tasks and stopping or isolating their workers

:::warning Disruptive
This releases **every** processing task in the selected schema, including tasks owned by healthy workers. Stop or isolate affected workers first to avoid duplicate work, and prefer `decommission-worker <WORKER_ID>` for a confirmed stopped worker.
:::

---

### worker-status

Show all currently-processing tasks grouped by worker, including operation type, bank, how long each task has been running, and when it was last updated. Useful for identifying orphaned tasks before decommissioning.

```bash
memoranexus-admin worker-status [OPTIONS]
```

**Options:**

| Option | Description | Default |
|--------|-------------|---------|
| `--schema`, `-s` | Database schema | `public` |

**Examples:**

```bash
# Show all processing tasks across all workers
memoranexus-admin worker-status

# Show processing tasks for a specific tenant schema
memoranexus-admin worker-status --schema tenant_acme
```

**When to Use:**

- **Before decommissioning**: Inspect which workers have stale tasks and how long they have been stuck
- **Debugging throughput**: Diagnose why the queue is not draining (are tasks stuck in processing?)
- **Worker health check**: Investigate workers whose `last_update_ago` keeps growing; this alone does not prove a worker is dead.

---

### export-bank

Export a memory bank to a portable ZIP archive, including document content, facts, observations, bank configuration, mental models, directives, webhooks and referenced attachment bytes. Embeddings are regenerated on import. The archive does not carry original document upload bytes, bank aliases or linked knowledge-bank contents; plan and verify those separately. PostgreSQL only.

```bash
# Syntax only: replace placeholders after reviewing the command help.
# memoranexus-admin export-bank --bank <BANK_ID> --output <FILE.zip> [OPTIONS]
```

**Options:**

| Option | Description | Default |
|--------|-------------|---------|
| `--bank`, `-b` | Bank id to export. | (required) |
| `--output`, `-o` | Path to write the `.zip` archive. | (required) |
| `--schema`, `-s` | Schema the bank lives in. | base schema |
| `--include-history` | Also export operational history (`audit_log`, `llm_requests`). | `false` |

**Examples:**

```bash
memoranexus-admin export-bank --bank my-bank --output my-bank.zip

# include operational history
memoranexus-admin export-bank --bank my-bank --output my-bank.zip --include-history
```

The database reads do not create a single consistent snapshot across the whole bank. Quiesce bank writes for a migration. Export also writes a temporary file and, on success, replaces an existing file at `--output`; choose a fresh path and verify the archive. An attachment whose stored bytes are missing is omitted with a warning, so a successful exit alone does not prove all files are present.

If the bank does not exist in the target schema, the command prints the schema and database it looked in, writes no archive, and exits with code 1. That makes `export-bank && <migration step>` safe: a mistyped bank id or the wrong database stops the migration instead of leaving an empty backup.

---

### import-bank

Restore a whole-bank archive (produced by `export-bank`) into **this** instance. Facts are re-embedded with the configured target model and links/indexes are rebuilt; no LLM fact extraction is performed for the restored facts. The command initializes a memory engine with migrations enabled before setting the requested import schema. It can migrate the configured base and discovered tenant schemas before import and may probe configured LLM connections; remote embeddings can incur charges. The import runs in stages, so a failure may leave a partially restored bank. It does not fire webhooks or re-run consolidation for the imported state. PostgreSQL is the supported path.

```bash
# Syntax only: replace placeholders after reviewing the command help.
# memoranexus-admin import-bank --archive <FILE.zip> [OPTIONS]
```

**Options:**

| Option | Description | Default |
|--------|-------------|---------|
| `--archive`, `-a` | Path to the `.zip` produced by `export-bank`. | (required) |
| `--schema`, `-s` | Target schema. | base schema |
| `--target-bank` | Override the bank id (defaults to the archive's source bank). | source bank |
| `--include-history` | Also restore history if present in the archive. | `false` |

**Examples:**

```bash
memoranexus-admin import-bank --archive my-bank.zip
```

Run this against an instance configured with the **target** embedding model / vector extension / text-search backend — that's what re-embedding uses.

:::warning Target bank must not exist
Import restores a **whole bank**, not a merge. If the target id already exists, import is refused. Choose a fresh `--target-bank`; never delete an existing bank as an automatic workaround. If import fails, inspect any partially restored bank and use a separately reviewed recovery plan.
:::

---

### cloud

No MemoraNexus Cloud service is configured. These commands require an explicitly configured compatible cloud endpoint; login is unavailable by default. Credential storage does not touch the database.

```bash
memoranexus-admin cloud login [OPTIONS]
memoranexus-admin cloud status
memoranexus-admin cloud logout
```

A compatible service and its inference endpoint would need to be configured and verified separately; saving a credential alone does not make one available. An explicitly configured `MEMORANEXUS_API_DECISION_MODEL_API_KEY` takes precedence over a saved key.

**Commands:**

| Command | Description |
|---------|-------------|
| `login` | Sign in in a browser and save the key. With `--from-file`, install a `credentials.json` saved on another machine instead. |
| `status` | Show the organization and the key's last 4 characters. |
| `logout` | Delete the local saved credential; this does not revoke the remote key. |

**Options:**

| Option / variable | Description | Default |
|-------------------|-------------|---------|
| `--home` | Credential directory (put it before the command). | `~/.memoranexus/cloud` |
| `--no-browser` | `login`: print the sign-in link instead of opening it. | `false` |
| `--port` | `login`: port of the local callback on `127.0.0.1`. | a free one |
| `MEMORANEXUS_CLOUD_URL` | Environment variable for a compatible cloud endpoint; there is no `--cloud-url` option. | Unset |
| `--from-file` | `login`: copy a `credentials.json` made on a machine with a browser. | - |

**Examples:**

```bash
# Check local credential status
memoranexus-admin cloud status
```

---

## Migrating a bank to a new instance

A separate target instance is one way to migrate a bank when changing embedding models or search backends while keeping the source available for rollback. `reembed` above is another in-place option for compatible PostgreSQL memory and mental-model vectors, with its own service and data limits; it does not migrate knowledge-bank passages. Validate any backend change, backup and migration plan on representative isolated data before cutover.

`export-bank` / `import-bank` carry extracted document content, facts, observations, bank config, mental models, directives, webhooks and referenced attachments, but not original uploads, bank aliases or linked knowledge-bank contents. The target regenerates embeddings. Plan how to preserve and validate the omitted items separately.

**Blue-green runbook:**

1. Stand up a **new instance** on a fresh database, configured with the new embedding model / vector extension / text-search backend.
2. Quiesce writes to the source bank (maintenance window) and run `memoranexus-admin backup` for safety.
3. Export from the source, then import into the target:
   ```bash
   # on the source instance:
   memoranexus-admin export-bank --bank my-bank --output my-bank.zip
   # on the target instance (configured with the new settings):
   memoranexus-admin import-bank --archive my-bank.zip
   ```
4. Verify on the target: run representative recall queries and compare results.
5. Cut traffic over after validation. Keep the old instance and a separate plan for writes made after cutover until rollback is no longer needed.

:::note Why a new instance, not in-place
The embedding column dimension is shared across a schema, so independently migrating one bank to a different dimension requires a compatible separate target. This blue-green procedure leaves the source untouched until cutover, but rollback still requires coordinating subsequent writes and verifying the source remains usable.
:::

---

## Recovering stuck or zombie operations

A "zombie" operation is one left in `processing` after its worker is gone. Worker identity changes across container restarts are one possible cause, not a diagnosis. Check worker state, logs and task age before resetting claims.

**How to spot them:**

```bash
# Inspect processing tasks; confirm worker health separately
memoranexus-admin worker-status

# Bank-level counters; pending_consolidation that never decreases is the usual symptom
curl -s "http://localhost:8888/v1/default/banks/YOUR_BANK_ID/stats"
```

**How to recover:**

```bash
# After confirming the worker has stopped, replace OLD_WORKER_ID with its ID:
memoranexus-admin decommission-worker OLD_WORKER_ID

# You don't know — release every processing task across the fleet:
memoranexus-admin decommission-workers
```

Both commands reset `processing` rows to `pending` in the selected schema. Stop or isolate the affected original workers first; otherwise the same work may execute concurrently. Add authentication to the HTTP example when your deployment requires it.

**How to prevent it:**

Set `MEMORANEXUS_API_WORKER_ID` to a stable value so worker identity survives restarts:

- **Docker**: pass `-e MEMORANEXUS_API_WORKER_ID=memoranexus-prod` (or per-replica names if running multiple containers)
- **Kubernetes (Helm)**: the chart's StatefulSet uses the pod name automatically — no extra config needed
- **Bare metal / pip**: pass `--worker-id <name>` or set the env var per process

See [Installation - Docker](./installation.md#docker) and [Configuration - Distributed Workers](./configuration.md#distributed-workers).

---

## Environment Variables

The admin CLI uses the same environment variables as the API service. The most important one is:

| Variable | Description | Default |
|----------|-------------|---------|
| `MEMORANEXUS_API_DATABASE_URL` | PostgreSQL connection string | `pg0` (embedded) |
| `MEMORANEXUS_API_DATABASE_SCHEMA` | Base schema for commands that use it; some commands instead default to literal `public`. | `public` |
| `MEMORANEXUS_API_MIGRATION_DATABASE_URL` | Optional direct connection used by migration DDL. Ensure it reaches the intended database. | Unset |

**Example:**

```bash
# Use a specific database
export MEMORANEXUS_API_DATABASE_URL=postgresql://user:pass@localhost:5432/memoranexus
memoranexus-admin backup /backups/mybackup.zip
```
