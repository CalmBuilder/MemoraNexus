
# CLI Reference

The MemoraNexus CLI provides command-line access to memory operations and bank management. All commands follow the [OpenAPI specification](../openapi.json), so you can use `--help` on any command to see all available options.

## Installation

No public CLI installer or binary release is configured for this project. From a repository checkout, build with the Rust toolchain; the command below requires access to the Rust dependencies.

```bash
# Run from the repository root with the Rust toolchain installed.
cargo build --release --manifest-path memoranexus-cli/Cargo.toml
```

### Windows (x64)

A Windows binary has not been published for this fork. Build the CLI from source with a compatible Rust toolchain and validate it in your Windows environment.

Configuration and profiles work the same as on Linux and macOS. `memoranexus fs mount` works in the foreground; background mounts (`fs start`, `mount --detach`) are Unix-only. Windows ARM64 is not built.

## Configuration

Configure the API URL:

```bash
# Set directly
memoranexus configure --api-url http://localhost:8888

# With API key for authentication
memoranexus configure --api-url http://localhost:8888 --api-key your-api-key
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
# Create (or overwrite) a profile
memoranexus profile create prod \
  --api-url http://localhost:8888 \
  --api-key example-api-key

# List and inspect profiles
memoranexus profile list
memoranexus profile show prod

# Use a profile for a single command
memoranexus -p prod bank list

# Or make it sticky for the current shell
export MEMORANEXUS_PROFILE=prod
memoranexus bank list

# Remove a profile
memoranexus profile delete prod -y
```

Profile files are written with `0600` permissions on Unix so the API key is
only readable by the owner.

**Configuration precedence** (highest first):

1. Environment variables (`MEMORANEXUS_API_URL`, `MEMORANEXUS_API_KEY`)
2. Named profile — explicit `-p <name>`, otherwise `$MEMORANEXUS_PROFILE`
3. Shared config file (`~/.memoranexus/config`, written by `memoranexus configure`)
4. Default (`http://localhost:8888`)

`MEMORANEXUS_API_URL` / `MEMORANEXUS_API_KEY` always override profile values, which
makes it safe to use `-p` in scripts while letting CI inject credentials via
environment.

## Core Commands

### Retain (Store Memory)

Store a single memory:

```bash
memoranexus memory retain my-cli-bank "Alice works at Google as a software engineer"

# With context
memoranexus memory retain my-cli-bank "Bob loves hiking" --context "hobby discussion"

# Queue for background processing
memoranexus memory retain my-cli-bank "Meeting notes" --async

# With an event date (ISO 8601 datetime or date)
memoranexus memory retain my-cli-bank "Project launched" --timestamp 2024-01-15

# Store without a timestamp (overrides the default of "now")
memoranexus memory retain my-cli-bank "Background fact" --timestamp unset
```

### Retain Files

Bulk import from files:

```bash
# Single file
memoranexus memory retain-files my-cli-bank notes.txt

# Directory (recursive by default)
memoranexus memory retain-files my-cli-bank ./documents/

# With context
memoranexus memory retain-files my-cli-bank meeting-notes.txt --context "team meeting"

# With a named retain strategy (see retain_strategies in bank config)
memoranexus memory retain-files my-cli-bank ./documents/ --strategy conversations

# Background processing
memoranexus memory retain-files my-cli-bank ./data/ --async
```

### Recall (Search)

Search memories using semantic similarity:

```bash
memoranexus memory recall my-cli-bank "What does Alice do?"

# With options
memoranexus memory recall my-cli-bank "hiking recommendations" \
  --budget high \
  --max-tokens 8192

# Filter by fact type
memoranexus memory recall my-cli-bank "query" --fact-type world,observation

# Filter by tags
memoranexus memory recall my-cli-bank "query" --tags work,project \
  --tags-match all

# Pin results to a specific time
memoranexus memory recall my-cli-bank "query" --query-timestamp "2026-01-15T00:00:00Z"

# Show trace information
memoranexus memory recall my-cli-bank "query" --trace
```

### Reflect (Generate Response)

Generate a response using memories and bank disposition:

```bash
memoranexus memory reflect my-cli-bank "What do you know about Alice?"

# With additional context
memoranexus memory reflect my-cli-bank "Should I learn Python?" --context "career advice"

# Higher budget for complex questions
memoranexus memory reflect my-cli-bank "Summarize my week" --budget high

# Filter by fact type
memoranexus memory reflect my-cli-bank "query" \
  --fact-types world,experience \
  --exclude-mental-models
```

### Memory History

View the observation history for a specific memory unit:

```bash
memoranexus memory history my-cli-bank "$MEMORY_ID"
```

### Clear Observations

Remove all observations for a memory unit, keeping the core fact:

```bash
memoranexus memory clear-observations my-cli-bank "$MEMORY_ID"

# Skip confirmation prompt
memoranexus memory clear-observations my-cli-bank "$MEMORY_ID" -y
```

## Bank Management

### List Banks

```bash
memoranexus bank list
```

### View Disposition

```bash
memoranexus bank disposition my-cli-bank
```

### Set Disposition

```bash
memoranexus bank set-disposition my-cli-bank --skepticism 3 --literalism 4 --empathy 5
```

### View Statistics

```bash
memoranexus bank stats my-cli-bank
```

### Set Bank Name

```bash
memoranexus bank name my-cli-bank "My Assistant"
```

### Set Mission

```bash
memoranexus bank mission my-cli-bank "I am a helpful AI assistant interested in technology"
```

### Clear Observations (Bank-wide)

Remove all observations across the entire bank:

```bash
memoranexus bank clear-observations my-cli-bank

# Skip confirmation prompt
memoranexus bank clear-observations my-cli-bank -y
```

### Recover Consolidation

Recover from a failed or stuck consolidation:

```bash
memoranexus bank consolidation-recover my-cli-bank
```

## Document Management

```bash
# List documents
memoranexus document list my-cli-bank

# Get document details
memoranexus document get my-cli-bank "$DOCUMENT_ID"

# Replace a document's tags
memoranexus document update my-cli-bank "$DOCUMENT_ID" --tags project-x,meetings

# Add or remove single tags, keeping the rest
memoranexus document update my-cli-bank "$DOCUMENT_ID" --add-tags team-c --remove-tags meetings

# Delete document and its memories
memoranexus document delete my-cli-bank "$DOCUMENT_ID"
```

## Entity Management

```bash
# List entities
memoranexus entity list my-cli-bank

# Get entity details
memoranexus entity get my-cli-bank "$ENTITY_ID"
```

## Operation Management

Track and manage async operations (retain-files, consolidation, etc.):

```bash
# List operations
memoranexus operation list my-cli-bank

# Get operation status
memoranexus operation get my-cli-bank "$OPERATION_ID"

# Cancel a pending operation
memoranexus operation cancel my-cli-bank "$OPERATION_ID"

# Retry a failed operation
memoranexus operation retry my-cli-bank "$OPERATION_ID"
```

## Webhook Management

Configure event delivery hooks for bank activity:

```bash
# List webhooks
memoranexus webhook list my-cli-bank

# Create a webhook (defaults to consolidation.completed events)
memoranexus webhook create my-cli-bank https://example.com/hook

# Create with specific events and signing secret
memoranexus webhook create my-cli-bank https://example.com/hook \
  --event-types retain.completed,consolidation.completed \
  --secret my-hmac-secret

# Update a webhook
memoranexus webhook update my-cli-bank "$WEBHOOK_ID" --url https://new-url.com

# View delivery history
memoranexus webhook deliveries my-cli-bank "$WEBHOOK_ID"

# Delete a webhook
memoranexus webhook delete my-cli-bank "$WEBHOOK_ID" -y
```

## Pages

Manage a bank's pages — living documents organized in a folder tree. See [Pages](../developer/api/pages.md) for what they are and how they refresh.

```bash
# Show the folder/page tree (pages that have fallen behind are marked stale)
memoranexus pages tree my-cli-bank
```

```bash
# Create a folder, optionally nested under another
memoranexus pages create-folder my-cli-bank "Operations"
```

```bash
memoranexus pages create-folder my-cli-bank "Runbooks" --parent-id "$FOLDER_ID"
```

```bash
# Create a page — content is generated in the background
memoranexus pages create-page my-cli-bank \
  "Deploying the API" \
  "How is the API deployed?" \
  --parent-id "$FOLDER_ID" \
  --tags ops,type:runbook

# Build a page from raw facts instead of the observation-only default
memoranexus pages create-page my-cli-bank "Recent Incidents" \
  "What incidents happened recently?" \
  --fact-types experience,world --mode full
```

```bash
# Read a page as a markdown document
memoranexus pages get-page my-cli-bank "$PAGE_ID"

# Hybrid search (full-text + vector) over whole pages
memoranexus pages search my-cli-bank "how do we deploy" --limit 5

# Rename, move, or reconfigure a node
memoranexus pages update my-cli-bank "$NODE_ID" --name "New name"
memoranexus pages update my-cli-bank "$PAGE_ID" --source-query "New question?"

# Export all pages as a markdown bundle
memoranexus pages export my-cli-bank

# Delete a folder or page and everything under it
memoranexus pages delete my-cli-bank "$NODE_ID" -y
```

> **💡 Tip**
>
`memoranexus fs mount --bank <bank_id>` mirrors the same pages onto disk as
real markdown files, kept current by a background refresh loop — handy when you'd
rather use `grep`, `rg`, or your editor than the commands above.
## Knowledge Banks

Store files and texts as they are and search their passages by meaning, with no memory extraction. See [Knowledge Banks](../developer/knowledge-banks.md) for how ingest and search work, and the [API page](../developer/api/knowledge-banks.md) for every field.

```bash
# Create a knowledge bank, then upload files or whole folders into it.
# A file's document id is its path (manuals/x200.pdf -> manuals_x200.pdf),
# so uploading it again replaces it; --wait returns once it is searchable.
memoranexus kb create my-docs
memoranexus kb ingest my-docs manuals --tags x200 --wait

# Ingest a text (returns once it is searchable); `-` reads it from stdin
memoranexus kb ingest-text my-docs "Return an X200 within 30 days." --document-id returns
echo "Refunds take five days." | memoranexus kb ingest-text my-docs - --document-id refunds

# Search by meaning, with filters
memoranexus kb search my-docs "how long is the warranty?"
memoranexus kb search my-docs "warranty" --tags x200 --media-types text --max-tokens 1024

# Browse documents and tags
memoranexus kb get my-docs
memoranexus kb list-documents my-docs --status ready
memoranexus kb get-document my-docs manuals_warranty.md
memoranexus kb list-tags my-docs

# Download an original file, or one passage's page image or clip
memoranexus kb download my-docs manuals_x200.pdf --out x200-copy.pdf
memoranexus kb passage-media my-docs manuals_x200.pdf 0 --out page-1.png

# Background ingests, like a memory bank's operations
memoranexus kb operation list my-docs

# How files are split: show, override, reset
memoranexus kb config my-docs
memoranexus kb set-config my-docs --set text_passage_tokens=256 --unset pdf_bands
memoranexus kb reset-config my-docs -y

# Let a memory bank's recall and reflect search it
memoranexus bank set-config my-cli-bank --knowledge-banks my-docs

# Delete a document, or the whole bank
memoranexus kb delete-document my-docs refunds
memoranexus kb delete my-docs -y
```

`kb search` also takes `--image PATH` and `--video PATH` (alone or with a text query) when the server has a multimodal knowledge embedder, plus `--budget`, `--tags-match`, `--tag-groups`, `--document-ids`, `--no-rerank` and `--trace`. Downloads write to `--out PATH`, or to stdout with `--out -`.

## Audit Logs

Inspect the audit trail for a bank:

```bash
# List audit entries
memoranexus audit list my-cli-bank

# Filter by action and transport
memoranexus audit list my-cli-bank --action recall --transport mcp

# Filter by date range
memoranexus audit list my-cli-bank \
  --start-date "2026-04-01T00:00:00Z" \
  --end-date "2026-04-10T00:00:00Z"

# Pagination
memoranexus audit list my-cli-bank --limit 50 --offset 100
```

The list shows each entry without its request and response, which can be large. To see them, pass an entry's id from the list to `memoranexus audit get <bank_id> <log_id>`.

## Output Formats

```bash
# Pretty (default)
memoranexus memory recall my-cli-bank "query"

# JSON
memoranexus memory recall my-cli-bank "query" -o json

# YAML
memoranexus memory recall my-cli-bank "query" -o yaml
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

Launch the web-based Control Plane UI directly from the CLI:

```bash
memoranexus ui
```

This runs the Control Plane locally on port 9999 using the API URL from your configuration. The UI provides:

- **Memory bank management** — Browse and manage all your banks
- **Entity explorer** — Visualize the knowledge graph
- **Query testing** — Interactive recall and reflect testing
- **Operation history** — View ingestion and processing logs

> **💡 Tip**
>
The UI command requires Node.js to be installed. It automatically downloads and runs the `memoranexus-console` package via npx.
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
# Configure API URL
memoranexus configure --api-url http://localhost:8888

# Store some memories
memoranexus memory retain cli-demo "Alice works at Google"
memoranexus memory retain cli-demo "Bob is a data scientist"
memoranexus memory retain cli-demo "Alice and Bob are colleagues"

# Search memories
memoranexus memory recall cli-demo "Who works with Alice?"

# Generate a response
memoranexus memory reflect cli-demo "What do you know about the team?"

# Check bank disposition
memoranexus bank disposition cli-demo
```
