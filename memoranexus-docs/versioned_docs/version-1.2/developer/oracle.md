> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

# Oracle Database

:::warning Historical archive and current corrections
This inherited historical page is not a record of a MemoraNexus release, and the archived versions have not been tested. To avoid misleading or destructive instructions, this reference keeps the original topic and anchors but updates operational guidance against the current repository; the corrections do not establish how the historical versions behaved. Oracle migration and memory operations have not been validated end to end for the current release. Use an isolated environment and a verified backup. See [Oracle limitations](#limitations-vs-postgresql).

The archived installation examples used `pip install "memoranexus-core[oracle]"` and `pip install memoranexus-api oracledb`; package availability and dependencies must be checked. They also proposed `memoranexus-admin run-db-migration`, `memoranexus-api` and `./scripts/dev/stop-oracle.sh`. These are historical references, not instructions to run: the current admin migration path is not an Oracle resize procedure and the stop script removes a container. Review the current guidance below before acting.
:::


MemoraNexus uses PostgreSQL by default and includes an **Oracle Database 23ai**
backend. Select it with `MEMORANEXUS_API_DATABASE_BACKEND` and an Oracle URL.
Retain, Recall and Reflect have Oracle code paths, but their end-to-end behaviour
and parity with PostgreSQL have not been validated for this MemoraNexus release.

This reference describes the driver, an isolated local test setup, connection
configuration and known migration limitations. Validate your own configuration
before relying on it; do not use the test setup as a production deployment.

:::info When to use Oracle
Consider Oracle when your organization already operates it and can validate this
integration. PostgreSQL is the default; see [Storage](./storage). Choose one
backend per deployment.
:::

## Requirements

| Requirement | Details |
|-------------|---------|
| Oracle Database | The backend targets **23ai** (23.4+); [Oracle Database Free](https://www.oracle.com/database/free/) can be used for isolated testing. This release has not been validated end to end. |
| `VECTOR` type | Used for embeddings. Requires the schema to live in an **ASSM tablespace** (see below). |
| Oracle Text | Full-text search uses Oracle Text indexes. The schema user needs the `CTXAPP` role. |
| Driver | [`python-oracledb`](https://python-oracledb.readthedocs.io/) ≥ 2.5.0, running in **thin mode** — pure Python, no Oracle Instant Client required. |

:::warning The schema must use an ASSM tablespace
Oracle's `SYSTEM` tablespace uses *manual* segment space management (MSSM),
which restricts `VECTOR` columns for ordinary schema users. Use a tablespace with
**Automatic Segment Space Management (ASSM)** for the application user. Have a
database administrator review the provisioning example below for your installation.
:::

## Install the driver

The Oracle driver is an optional extra, not part of the default core dependencies.
From a source checkout, use the workspace environment and a trusted dependency source:

```bash
# From the repository root; preserve packages already in the workspace environment
uv sync --directory memoranexus-core --extra oracle --inexact
```

If the driver is missing at startup, MemoraNexus fails with:
`python-oracledb is required for Oracle backend. Install it with: pip install oracledb`.

## Quick start (local Oracle)

The helper script starts an Oracle Free container, attempts to provision a test
user, and prints a connection URL. Its image uses the `latest` tag; its fixed
passwords and port published on host interfaces are for isolated testing only.
Control access to the port. The script does not verify
MemoraNexus's Oracle integration.

Before running it, check that the container name `memoranexus-oracle` is not used
by another workload. The script uses a running container with that name and
removes a stopped one before creating a new one. It does not bind a user-managed
data volume: data is not guaranteed to be reused when the container is replaced.
`--reset` drops the test user and its objects. Never use these helpers with data
you need to keep.

```bash
# Start Oracle Free in Docker and bootstrap the memoranexus_test user
./scripts/dev/start-oracle.sh

# ...prints:
#   export MEMORANEXUS_API_DATABASE_BACKEND=oracle
#   export MEMORANEXUS_API_DATABASE_URL='oracle+oracledb://memoranexus_test:memoranexus_test@localhost:1521/FREEPDB1'

```

The helper polls for readiness up to 120 times, at roughly one-second intervals;
a cold start can take longer and cause the helper to exit. If startup or
provisioning fails, inspect the reported error and container logs; a provisioning
error can have causes other than a database that is still starting. The printed
admin migration command is subject to the limitation in [Run migrations](#4-run-migrations).

`./scripts/dev/stop-oracle.sh` forcibly removes the named container; confirm its
identity and preserve any needed data before using it. It does not perform a
backup.

Once the script prints the connection URL, export the variables it shows. For
clarity, explicitly set the schema to the Oracle user it created:

```bash
export MEMORANEXUS_API_DATABASE_SCHEMA=MEMORANEXUS_TEST
```

Then review [step 3](#3-configure-memoranexus) and the migration limitations
below before starting the API against this isolated database.

## Production setup

### 1. Provision the schema user

The SQL below is a provisioning example for a dedicated pluggable database and
requires privileged access. Have your database administrator review the
tablespace, quota and grants; it has not been validated as a production procedure
for this release. Ordinary application users need an ASSM tablespace for the
`VECTOR` columns:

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

:::note Least privilege
The example grants `CONNECT`, `RESOURCE`, object-creation privileges and
`CTXAPP`. Review the actual grants required for your database and security
policy; this example is not a verified least-privilege policy. Managed services
may require their own provisioning tools for an ASSM tablespace and Oracle Text.
:::

### 2. Build the connection URL

MemoraNexus uses SQLAlchemy-style URLs. The Oracle form is:

```
oracle+oracledb://USER:PASSWORD@HOST:PORT/SERVICE_NAME
```

| Part | Example | Notes |
|------|---------|-------|
| `USER` / `PASSWORD` | `memoranexus` / `s3cret` | The schema user from step 1. URL-encode reserved characters (`@`, `/`, `:`) in the password. |
| `HOST:PORT` | `db.internal:1521` | The listener host and port (Oracle default is `1521`). |
| `SERVICE_NAME` | `FREEPDB1` | The **service name** of your pluggable database (not the SID). `FREEPDB1` for Oracle Free. |

Example:

```
oracle+oracledb://memoranexus:s3cret@db.internal:1521/ORCLPDB1
```

#### Full connect descriptors and TNS aliases

For a full connect descriptor or TNS alias, the URL parser also accepts a `dsn`
query parameter. Whether a particular descriptor or alias resolves depends on
your installed driver and Oracle configuration and has not been validated here:

```
oracle+oracledb://USER:PASSWORD@/?dsn=DESCRIPTOR_OR_TNS_ALIAS
```

The descriptor has to be percent-encoded, like the password. For example, the
Autonomous Database descriptor

```
(description=(retry_count=20)(address=(protocol=tcps)(port=1522)(host=adb.example.com))(connect_data=(service_name=abc_low))(security=(ssl_server_dn_match=yes)))
```

becomes

```bash
export MEMORANEXUS_API_DATABASE_URL="oracle+oracledb://memoranexus:s3cret@/?dsn=$(python3 -c 'import urllib.parse,sys;print(urllib.parse.quote(sys.stdin.read().strip()))' <<< '(description=(retry_count=20)(address=(protocol=tcps)(port=1522)(host=adb.example.com))(connect_data=(service_name=abc_low))(security=(ssl_server_dn_match=yes)))')"
```

:::warning Wallet and TCPS configurations
The current connection code does not explicitly pass a wallet directory or
password to the driver. Wallet-based mTLS and TCPS configurations have not been
verified for this release; do not assume the descriptor example establishes a
working secure connection. Validate the driver's configuration separately.
:::

### 3. Configure MemoraNexus

Point MemoraNexus at Oracle with the backend, URL and, optionally, schema:

```bash
export MEMORANEXUS_API_DATABASE_BACKEND=oracle
export MEMORANEXUS_API_DATABASE_URL='oracle+oracledb://memoranexus:s3cret@db.internal:1521/ORCLPDB1'
export MEMORANEXUS_API_DATABASE_SCHEMA=MEMORANEXUS   # the Oracle user from step 1
```

`MEMORANEXUS_API_DATABASE_BACKEND` defaults to `postgresql`; set it to `oracle` to
select the Oracle backend.

:::warning Check the Oracle schema
`MEMORANEXUS_API_DATABASE_SCHEMA` defaults to `public`. In the API startup
migration path, the Oracle backend maps that exact default to the connecting
user's schema; it is not universally equivalent to an Oracle user named
`PUBLIC`. For clarity, set the intended schema explicitly, for example
`MEMORANEXUS` for an unquoted user. Quoted names are case-sensitive. Check the
behaviour of any other admin or extension path separately.
:::

See [Configuration → Database](./configuration#database) for the full list of
database variables.

### 4. Run migrations

When startup migration is enabled (`MEMORANEXUS_API_RUN_MIGRATIONS_ON_STARTUP=true`),
the API uses the Oracle backend's migration path. This path has not been
validated end to end for this release. Migrations change the database and Oracle
DDL can commit independently; use an isolated database and a verified backup.

Do **not** use `memoranexus-admin run-db-migration` for Oracle in the current
version: its post-migration path invokes PostgreSQL-specific checks. It may
fail after applying some Oracle DDL. The `--embedding-dimension` option follows
the same PostgreSQL-specific path and is not an Oracle resize procedure.

:::warning Check the embedding dimension
The Oracle baseline migration defines the memory and mental-model embedding
columns as `VECTOR(384, FLOAT32)`. The Oracle startup path does not perform the
PostgreSQL dimension reconciliation. A different model dimension can therefore
fail on writes; matching dimensions alone also do not make different models'
vector spaces compatible. Inspect the actual schema and model before use. There
is no verified Oracle dimension migration procedure in this release: back up
data and validate any migration plan separately, without deleting existing data.
:::

### 5. Start the API

```bash
uv run --directory memoranexus-core --no-sync memoranexus-api
```

Start only after reviewing the preceding prerequisites. Startup, migrations and
memory operations must be verified in your own isolated environment; a running
process or database connection alone does not prove the integration works.

## Configuration reference

Oracle-relevant settings, all documented in full on the
[Configuration](./configuration) page:

| Variable | Purpose |
|----------|---------|
| `MEMORANEXUS_API_DATABASE_BACKEND` | `postgresql` (default) or `oracle`. |
| `MEMORANEXUS_API_DATABASE_URL` | `oracle+oracledb://…` connection URL. |
| `MEMORANEXUS_API_DATABASE_SCHEMA` | Schema/user for the tables. The API startup migration path maps the exact default `public` to the connecting user's schema; set the intended schema explicitly when appropriate. |
| `MEMORANEXUS_API_RUN_MIGRATIONS_ON_STARTUP` | Auto-apply migrations when the API boots (default `true`). |

## Limitations vs PostgreSQL

The repository contains Oracle implementations, but equivalence with PostgreSQL
has not been established for this release. Known differences include:

- **Several admin CLI commands are PostgreSQL-specific.** Backup, restore,
  bank export and worker-status use direct asyncpg connections; backup and
  restore also use binary `COPY` and `TRUNCATE`. Bank import uses the memory
  engine, but its Oracle path has not been verified. Do not rely on these
  commands for Oracle. The current `run-db-migration` command also enters
  PostgreSQL-specific post-migration checks; see [Run migrations](#4-run-migrations).
- **No embedded database.** The `pg0` embedded PostgreSQL used for zero-config
  local development has no Oracle equivalent — Oracle always requires a running
  instance (use the [quick-start script](#quick-start-local-oracle) locally).
- **Consolidation reconciliation is skipped.** The similarity-based
  near-duplicate reconciliation pass in consolidation
  (`MEMORANEXUS_API_CONSOLIDATION_DEDUP_THRESHOLD`) is a PostgreSQL-only path;
  consolidation still runs on Oracle, without that extra reconciliation step.
- **Entity resolution uses a different candidate lookup.** The Oracle fuzzy
  path uses `UTL_MATCH.JARO_WINKLER_SIMILARITY`, with a fallback to full lookup
  when unavailable; PostgreSQL uses `pg_trgm`. Ranking and results need not be
  equivalent, so validate matching for your data.

## Troubleshooting

| Symptom | Cause / Fix |
|---------|-------------|
| `python-oracledb is required for Oracle backend` | Install the Oracle extra in the intended environment from a trusted source. |
| `ORA-01435: user does not exist` on migration | Check the actual schema/user name and case. The API startup migration path maps the exact default `public` to the connecting user; other paths can differ. |
| `ORA-51803: Vector dimension count must match` on retain | Compare the actual column and model dimensions. The Oracle baseline uses 384 dimensions; the admin CLI resize path is not verified. Back up and plan a migration before changing data. |
| Migration errors when creating embedding/`VECTOR` columns | Check the schema user's tablespace and permissions with a DBA. Do not recreate or drop an existing user without a separately verified backup and migration plan. |
| Full-text search errors / missing Oracle Text index | Check that Oracle Text is available and ask the DBA to review the schema user's `CTXAPP` role and other required privileges. |
| `ORA-12514` / service not found | Check the listener and the pluggable database **service name** (e.g. `FREEPDB1`); the URL needs the service name rather than a SID. |
| Login works manually but fails from MemoraNexus | Check whether reserved characters in the password are URL-encoded, including `@ / : ?`. |

## See also

- [Storage](./storage) — why PostgreSQL is the default, and how Oracle fits in
- [Configuration](./configuration#database) — all database environment variables
- [Installation](./installation) — packaging and deployment options
- [Admin CLI](./admin-cli) — administrative commands (some require PostgreSQL)
