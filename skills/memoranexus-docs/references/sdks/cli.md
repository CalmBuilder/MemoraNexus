
# CLI Reference

The MemoraNexus CLI provides command-line access to memory operations and bank management. All commands follow the [OpenAPI specification](../openapi.json), so you can use `--help` on any command to see all available options.

## Installation

The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) provides CLI binaries for Linux and macOS on x86-64 and ARM64, and for Windows on x86-64, with checksum files. You can also build from a repository checkout with the Rust toolchain; this requires access to the Rust dependencies.

```bash
# Run from the repository root with the Rust toolchain installed.
cargo build --release --manifest-path memoranexus-cli/Cargo.toml
```

### Windows (x64)

Download the Windows x86-64 executable and its checksum from the GitHub release, or build the CLI from source with a compatible Rust toolchain.

Configuration and profiles work the same as on Linux and macOS. `memoranexus fs mount` works in the foreground; background mounts (`fs start`, `mount --detach`) are Unix-only. Windows ARM64 is not built.

## Configuration

The configuration and profile commands below modify the current user's CLI
settings when copied into a terminal. Review existing settings first. Running
the full `cli-reference.sh` example does not execute those commands.

Configure the API URL:

```bash
# Set directly
export MEMORANEXUS_API_URL="${MEMORANEXUS_API_URL:-http://localhost:8888}"
memoranexus configure --api-url "$MEMORANEXUS_API_URL"

# With API key for authentication
memoranexus configure --api-url "$MEMORANEXUS_API_URL" --api-key your-api-key
```

You can also run `memoranexus configure` with no flags to be prompted interactively, or use environment variables (highest priority):

```bash
export MEMORANEXUS_API_URL=http://localhost:8888
export MEMORANEXUS_API_KEY=your-api-key
```

### Named Profiles

When you need to switch between multiple MemoraNexus deployments (e.g. local,
staging, production) without constantly rewriting `~/.memoranexus/config`, use
named profiles. Each profile is a TOML file at
`~/.memoranexus/cli-profiles/<name>.toml` and is selected per-invocation with
`-p/--profile` (or by setting `$MEMORANEXUS_PROFILE`).

```bash
# Create a uniquely named example profile
PROFILE="example-$(python3 -c 'import uuid; print(uuid.uuid4().hex)')"
memoranexus profile create "$PROFILE" \
  --api-url "$MEMORANEXUS_API_URL" \
  --api-key example-api-key

# List and inspect profiles
memoranexus profile list
memoranexus profile show "$PROFILE"

# Use a profile for a single command
memoranexus -p "$PROFILE" bank list

# Or make it sticky for the current shell
export MEMORANEXUS_PROFILE="$PROFILE"
memoranexus bank list

# Remove this example profile
memoranexus profile delete "$PROFILE" -y
unset MEMORANEXUS_PROFILE
```

CLI configuration files may contain API keys in plaintext. With a CLI built from current source **including the private-config fix**, Unix creates new configuration directories with permissions at most `0700` and new shared-config or profile files with permissions at most `0600`. When an existing regular, single-link configuration file is saved, its permissions are reduced to at most `0600` before writing; existing directory permissions are not changed. A final configuration directory symlink, credential-file symlink, or hard-linked credential file is rejected on Unix. Existing files are not changed until saved with the fix. Protect the directory and its ownership, including any writable ancestors; these files are not encrypted. Windows uses inherited ACLs and the fix does not create a private ACL. The published GitHub v1.0.0 binaries predate this fix and keep their original behavior.

**Configuration precedence** (highest first):

1. Environment variables (`MEMORANEXUS_API_URL`, `MEMORANEXUS_API_KEY`)
2. Named profile — explicit `-p <name>`, otherwise `$MEMORANEXUS_PROFILE`
3. Shared config file (`~/.memoranexus/config`, written by `memoranexus configure`)
4. Default (`http://localhost:8888`)

When `MEMORANEXUS_API_URL` is set, the CLI selects that address without reading the named profile or shared file, including their keys. Set `MEMORANEXUS_API_KEY` as well if the selected service requires it. With only `MEMORANEXUS_API_KEY` set, it overrides the key from the selected profile or shared file.

### Prepare the examples

Run this setup once in the same shell session before the examples below. It
selects the API address, creates unique example resource names, and prints them.
The full example script does not automatically delete these banks; inspect the
printed IDs before any manual cleanup. Python 3 is needed to generate the IDs.

```bash
# Run once in the same shell session before the examples below.
export MEMORANEXUS_API_URL="${MEMORANEXUS_API_URL:-http://localhost:8888}"
EXAMPLE_RUN_ID="$(python3 -c 'import uuid; print(uuid.uuid4().hex)')"
BANK="cli-reference-$EXAMPLE_RUN_ID"
DEMO_BANK="cli-workflow-$EXAMPLE_RUN_ID"
KNOWLEDGE_BANK="cli-docs-$EXAMPLE_RUN_ID"
printf 'Example banks: %s, %s; knowledge bank: %s\n' "$BANK" "$DEMO_BANK" "$KNOWLEDGE_BANK"
```

### Request Timeout

The CLI gives up on a request after 120 seconds. A retain or reflect against a busy
LLM can take longer; raise the limit with `MEMORANEXUS_TIMEOUT` (seconds), or with a
`timeout` line in the profile or `~/.memoranexus/config`. The environment variable wins.

```bash
export MEMORANEXUS_TIMEOUT=600
```

```toml
# ~/.memoranexus/config or ~/.memoranexus/cli-profiles/<name>.toml
api_url = "http://localhost:8888"
timeout = 600
```

## Core Commands

### Retain (Store Memory)

Store a single memory:

```bash
memoranexus memory retain "$BANK" "Alice works at Google as a software engineer"

# With context
memoranexus memory retain "$BANK" "Bob loves hiking" --context "hobby discussion"

# Queue for background processing
memoranexus memory retain "$BANK" "Meeting notes" --async

# With an event date (ISO 8601 datetime or date)
memoranexus memory retain "$BANK" "Project launched" --timestamp 2024-01-15

# Store without a timestamp (overrides the default of "now")
memoranexus memory retain "$BANK" "Background fact" --timestamp unset
```

### Retain Files

Bulk import from files:

```bash
# Single file
memoranexus memory retain-files "$BANK" notes.txt

# Directory (recursive by default)
memoranexus memory retain-files "$BANK" ./documents/

# With context
memoranexus memory retain-files "$BANK" meeting-notes.txt --context "team meeting"

# With a named retain strategy (see retain_strategies in bank config)
memoranexus memory retain-files "$BANK" ./documents/ --strategy conversations

# Background processing
memoranexus memory retain-files "$BANK" ./data/ --async
```

### Recall (Search)

Search memories using semantic similarity:

```bash
memoranexus memory recall "$BANK" "What does Alice do?"

# With options
memoranexus memory recall "$BANK" "hiking recommendations" \
  --budget high \
  --max-tokens 8192

# Filter by fact type
memoranexus memory recall "$BANK" "query" --fact-type world,observation

# Filter by tags
memoranexus memory recall "$BANK" "query" --tags work,project \
  --tags-match all

# Pin results to a specific time
memoranexus memory recall "$BANK" "query" --query-timestamp "2026-01-15T00:00:00Z"

# Show trace information
memoranexus memory recall "$BANK" "query" --trace
```

### Reflect (Generate Response)

Generate a response using memories and bank disposition:

```bash
memoranexus memory reflect "$BANK" "What do you know about Alice?"

# With additional context
memoranexus memory reflect "$BANK" "Should I learn Python?" --context "career advice"

# Higher budget for complex questions
memoranexus memory reflect "$BANK" "Summarize my week" --budget high

# Filter by fact type
memoranexus memory reflect "$BANK" "query" \
  --fact-types world,experience \
  --exclude-mental-models
```

### Memory History

View the observation history for a specific memory unit:

```bash
memoranexus memory history "$BANK" "$MEMORY_ID"
```

### Clear Observations

Remove all observations for a memory unit, keeping the core fact:

```bash
memoranexus memory clear-observations "$BANK" "$MEMORY_ID"

# Skip confirmation prompt
memoranexus memory clear-observations "$BANK" "$MEMORY_ID" -y
```

## Bank Management

### List Banks

```bash
memoranexus bank list
```

### View Disposition

```bash
memoranexus bank disposition "$BANK"
```

### Set Disposition

```bash
memoranexus bank set-disposition "$BANK" --skepticism 3 --literalism 4 --empathy 5
```

### View Statistics

```bash
memoranexus bank stats "$BANK"
```

### Set Bank Name

```bash
memoranexus bank name "$BANK" "My Assistant"
```

### Set Mission

```bash
memoranexus bank mission "$BANK" "I am a helpful AI assistant interested in technology"
```

### Clear Observations (Bank-wide)

Remove all observations across the entire bank:

```bash
memoranexus bank clear-observations "$BANK"

# Skip confirmation prompt
memoranexus bank clear-observations "$BANK" -y
```

### Recover Consolidation

Recover from a failed or stuck consolidation:

```bash
memoranexus bank consolidation-recover "$BANK"
```

## Document Management

```bash
# List documents
memoranexus document list "$BANK"

# Get document details
memoranexus document get "$BANK" "$DOCUMENT_ID"

# Replace a document's tags
memoranexus document update "$BANK" "$DOCUMENT_ID" --tags project-x,meetings

# Add or remove single tags, keeping the rest
memoranexus document update "$BANK" "$DOCUMENT_ID" --add-tags team-c --remove-tags meetings

# Delete document and its memories
memoranexus document delete "$BANK" "$DOCUMENT_ID"
```

## Entity Management

```bash
# List entities
memoranexus entity list "$BANK"

# Get entity details
memoranexus entity get "$BANK" "$ENTITY_ID"
```

## Operation Management

Track and manage async operations (retain-files, consolidation, etc.):

```bash
# List operations
memoranexus operation list "$BANK"

# Get operation status
memoranexus operation get "$BANK" "$OPERATION_ID"

# Cancel a pending operation
memoranexus operation cancel "$BANK" "$OPERATION_ID"

# Retry a failed operation
memoranexus operation retry "$BANK" "$OPERATION_ID"
```

## Webhook Management

Configure event delivery hooks for bank activity:

```bash
# List webhooks
memoranexus webhook list "$BANK"

# Create a webhook (defaults to consolidation.completed events)
memoranexus webhook create "$BANK" https://example.com/hook

# Create with specific events and signing secret
memoranexus webhook create "$BANK" https://example.com/hook \
  --event-types retain.completed,consolidation.completed \
  --secret my-hmac-secret

# Update a webhook
memoranexus webhook update "$BANK" "$WEBHOOK_ID" --url https://new-url.com

# View delivery history
memoranexus webhook deliveries "$BANK" "$WEBHOOK_ID"

# Delete a webhook
memoranexus webhook delete "$BANK" "$WEBHOOK_ID" -y
```

## Pages

Manage a bank's pages — living documents organized in a folder tree. See [Pages](../developer/api/pages.md) for what they are and how they refresh.

```bash
# Show the folder/page tree (pages that have fallen behind are marked stale)
memoranexus pages tree "$BANK"
```

```bash
# Create a folder, optionally nested under another
memoranexus pages create-folder "$BANK" "Operations"
```

```bash
memoranexus pages create-folder "$BANK" "Runbooks" --parent-id "$FOLDER_ID"
```

```bash
# Create a page — content is generated in the background
memoranexus pages create-page "$BANK" \
  "Deploying the API" \
  "How is the API deployed?" \
  --parent-id "$FOLDER_ID" \
  --tags ops,type:runbook

# Build a page from raw facts instead of the observation-only default
memoranexus pages create-page "$BANK" "Recent Incidents" \
  "What incidents happened recently?" \
  --fact-types experience,world --mode full
```

```bash
# Read a page as a markdown document
memoranexus pages get-page "$BANK" "$PAGE_ID"

# Hybrid search (full-text + vector) over whole pages
memoranexus pages search "$BANK" "how do we deploy" --limit 5

# Rename, move, or reconfigure a node
memoranexus pages update "$BANK" "$NODE_ID" --name "New name"
memoranexus pages update "$BANK" "$PAGE_ID" --source-query "New question?"

# Export all pages as a markdown bundle
memoranexus pages export "$BANK"

# Delete a folder or page and everything under it
memoranexus pages delete "$BANK" "$NODE_ID" -y
```

> **💡 Tip**
>
`memoranexus fs mount --bank <bank_id>` mirrors the same pages onto disk as
real markdown files, kept current by a background refresh loop — handy when you'd
rather use `grep`, `rg`, or your editor than the commands above.
> **⚠️ File-system mount credentials**
>
With a CLI built from the current source **including the endpoint-binding fix**, `fs` reuses a saved mount token or profile key automatically only when that source's API URL matches the selected URL after removing trailing slashes. An explicit `--token` takes priority. A saved token with a missing or different saved URL is not inherited; if neither the saved nor baseline credential matches the selected URL, provide an appropriate token. Protect any token you supply from shell history and other users.

The mount configuration `.memoranexus-fs/config.json` may contain the token **in plaintext**. On Unix, a newly created control directory and config file have permissions at most `0700` and `0600`; when an existing regular config is saved, its permissions are reduced to at most `0600` before writing. Existing directory permissions are not changed. Secure the mount directory and its owners; this does not protect an untrusted writable parent. On Windows, permissions depend on the directory ACL; the source change does not set a private ACL.

The published GitHub v1.0.0 binaries predate these `fs` protections; installing that release does not add them. Existing configuration files are not changed until saved by a CLI containing the fix.
## Knowledge Banks

Store files and texts as they are and search their passages by meaning, with no memory extraction. See [Knowledge Banks](../developer/knowledge-banks.md) for how ingest and search work, and the [API page](../developer/api/knowledge-banks.md) for every field.

```bash
# Create a knowledge bank, then upload files or whole folders into it.
# A file's document id is its path (manuals/x200.pdf -> manuals_x200.pdf),
# so uploading it again replaces it; --wait returns once it is searchable.
memoranexus kb create "$KNOWLEDGE_BANK"
memoranexus kb ingest "$KNOWLEDGE_BANK" manuals --tags x200 --wait

# Ingest a text (returns once it is searchable); `-` reads it from stdin
memoranexus kb ingest-text "$KNOWLEDGE_BANK" "Return an X200 within 30 days." --document-id returns
echo "Refunds take five days." | memoranexus kb ingest-text "$KNOWLEDGE_BANK" - --document-id refunds

# Search by meaning, with filters
memoranexus kb search "$KNOWLEDGE_BANK" "how long is the warranty?"
memoranexus kb search "$KNOWLEDGE_BANK" "warranty" --tags x200 --media-types text --max-tokens 1024

# Browse documents and tags
memoranexus kb get "$KNOWLEDGE_BANK"
memoranexus kb list-documents "$KNOWLEDGE_BANK" --status ready
memoranexus kb get-document "$KNOWLEDGE_BANK" manuals_warranty.md
memoranexus kb list-tags "$KNOWLEDGE_BANK"

# Download an original file, or one passage's page image or clip
memoranexus kb download "$KNOWLEDGE_BANK" manuals_x200.pdf --out x200-copy.pdf
memoranexus kb passage-media "$KNOWLEDGE_BANK" manuals_x200.pdf 0 --out page-1.png

# Background ingests, like a memory bank's operations
memoranexus kb operation list "$KNOWLEDGE_BANK"

# How files are split: show, override, reset
memoranexus kb config "$KNOWLEDGE_BANK"
memoranexus kb set-config "$KNOWLEDGE_BANK" --set text_passage_tokens=256 --unset pdf_bands
memoranexus kb reset-config "$KNOWLEDGE_BANK" -y

# Let a memory bank's recall and reflect search it
memoranexus bank set-config "$BANK" --knowledge-banks "$KNOWLEDGE_BANK"

# Delete the example document. To remove the whole example knowledge bank,
# check its printed ID, then run this command explicitly:
memoranexus kb delete-document "$KNOWLEDGE_BANK" refunds
# memoranexus kb delete "$KNOWLEDGE_BANK" -y
```

`kb search` also takes `--image PATH` and `--video PATH` (alone or with a text query) when the server has a multimodal knowledge embedder, plus `--budget`, `--tags-match`, `--tag-groups`, `--document-ids`, `--no-rerank` and `--trace`. Downloads write to `--out PATH`, or to stdout with `--out -`.

## Audit Logs

Inspect the audit trail for a bank:

```bash
# List audit entries
memoranexus audit list "$BANK"

# Filter by action and transport
memoranexus audit list "$BANK" --action recall --transport mcp

# Filter by date range
memoranexus audit list "$BANK" \
  --start-date "2026-04-01T00:00:00Z" \
  --end-date "2026-04-10T00:00:00Z"

# Pagination
memoranexus audit list "$BANK" --limit 50 --offset 100
```

The list shows each entry without its request and response, which can be large. To see them, pass an entry's id from the list to `memoranexus audit get <bank_id> <log_id>`.

## Output Formats

```bash
# Pretty (default)
memoranexus memory recall "$BANK" "query"

# JSON
memoranexus memory recall "$BANK" "query" -o json

# YAML
memoranexus memory recall "$BANK" "query" -o yaml
```

## Global Options

| Flag | Description |
|------|-------------|
| `-v, --verbose` | Show detailed output including request/response |
| `-o, --output <format>` | Output format: pretty, json, yaml |
| `-p, --profile <name>` | Use a named profile (see [Named Profiles](#named-profiles)) |
| `--help` | Show help |
| `--version` | Show version |

## Control Plane UI

To run the console from a source checkout, start it with `./app.sh start`.
The CLI also offers a command that relies on a separately available npm package:

```bash
memoranexus ui
```

When its package is available, this runs the Control Plane locally on port 9999 using the API URL from your configuration. The UI provides:

- **Memory bank management** — Browse and manage all your banks
- **Entity explorer** — Visualize the knowledge graph
- **Query testing** — Interactive recall and reflect testing
- **Operation history** — View ingestion and processing logs

> **💡 Tip**
>
The UI command requires Node.js and a trusted registry containing `memoranexus-console`.
No public npm registry is configured for this project, so use `./app.sh start`
unless you have separately made that package available.
## Interactive Explorer

Launch the TUI explorer for visual navigation of your memory banks:

```bash
memoranexus explore
```

The explorer provides an interactive terminal interface to:

- **Browse memory banks** — View all banks and their statistics
- **Search memories** — Run recall queries with real-time results
- **Inspect memory details** — Open a memory to view its text, metadata, entities, and full JSON fields
- **Inspect entities** — Explore the knowledge graph and entity relationships
- **View facts** — Browse world facts, experiences, and observations
- **Navigate documents** — See source documents and their extracted memories

### Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `↑/↓` | Navigate items |
| `Enter` | Select item / view details |
| `Tab` | Switch panels |
| `/` | Search |
| `q` | Quit |

{/* Screenshot placeholder: explore command TUI */}

## Example Workflow

```bash
# Use the same API URL for the current shell without changing CLI config.
export MEMORANEXUS_API_URL="${MEMORANEXUS_API_URL:-http://localhost:8888}"

# Store some memories
memoranexus memory retain "$DEMO_BANK" "Alice works at Google"
memoranexus memory retain "$DEMO_BANK" "Bob is a data scientist"
memoranexus memory retain "$DEMO_BANK" "Alice and Bob are colleagues"

# Search memories
memoranexus memory recall "$DEMO_BANK" "Who works with Alice?"

# Generate a response
memoranexus memory reflect "$DEMO_BANK" "What do you know about the team?"

# Check bank disposition
memoranexus bank disposition "$DEMO_BANK"
```
