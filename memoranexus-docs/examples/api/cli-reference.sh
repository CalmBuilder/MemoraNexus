#!/bin/bash

# Guard is outside documentation snippets: these examples may delete fixed resources.
if [ "${MEMORANEXUS_DOCS_DISPOSABLE_SERVER:-}" != "1" ]; then
  printf '%s\n' 'Documentation examples may overwrite or delete data and files. Use a disposable server, database, and working directory; then set MEMORANEXUS_DOCS_DISPOSABLE_SERVER=1.' >&2
  exit 2
fi
# CLI Reference examples for MemoraNexus (docs/sdks/cli.mdx)
# Run: bash examples/api/cli-reference.sh

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Confirmation prompts read stdin; EOF answers "no", so the no-flag
# variants below print "Operation cancelled" instead of blocking.
exec </dev/null

# [docs:cli-example-setup]
# Run once in the same shell session before the examples below.
export MEMORANEXUS_API_URL="${MEMORANEXUS_API_URL:-http://localhost:8888}"
EXAMPLE_RUN_ID="$(python3 -c 'import uuid; print(uuid.uuid4().hex)')"
BANK="cli-reference-$EXAMPLE_RUN_ID"
DEMO_BANK="cli-workflow-$EXAMPLE_RUN_ID"
KNOWLEDGE_BANK="cli-docs-$EXAMPLE_RUN_ID"
printf 'Example banks: %s, %s; knowledge bank: %s\n' "$BANK" "$DEMO_BANK" "$KNOWLEDGE_BANK"
# [/docs:cli-example-setup]

WORK_DIR="$(mktemp -d "${TMPDIR:-/tmp}/memoranexus-cli-work.XXXXXXXX")"
cleanup() {
  case "$WORK_DIR" in
    "${TMPDIR:-/tmp}"/memoranexus-cli-work.*) rm -rf -- "$WORK_DIR" ;;
  esac
}
trap cleanup EXIT

# =============================================================================
# Configuration
# =============================================================================

# These functions supply documentation snippets. The full script deliberately
# does not call them because configure/profile commands change user settings.
configuration_examples() {
  # [docs:cli-configure]
  # Set directly
  export MEMORANEXUS_API_URL="${MEMORANEXUS_API_URL:-http://localhost:8888}"
  memoranexus configure --api-url "$MEMORANEXUS_API_URL"

  # With API key for authentication
  memoranexus configure --api-url "$MEMORANEXUS_API_URL" --api-key your-api-key
  # [/docs:cli-configure]
}

profile_examples() {
  # [docs:cli-profiles]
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
  # [/docs:cli-profiles]
}

# =============================================================================
# Core Commands
# =============================================================================

# [docs:cli-retain]
memoranexus memory retain "$BANK" "Alice works at Google as a software engineer"

# With context
memoranexus memory retain "$BANK" "Bob loves hiking" --context "hobby discussion"

# Queue for background processing
memoranexus memory retain "$BANK" "Meeting notes" --async

# With an event date (ISO 8601 datetime or date)
memoranexus memory retain "$BANK" "Project launched" --timestamp 2024-01-15

# Store without a timestamp (overrides the default of "now")
memoranexus memory retain "$BANK" "Background fact" --timestamp unset
# [/docs:cli-retain]

# Setup for retain-files: sample files and a "conversations" retain strategy
cd "$WORK_DIR"
mkdir -p documents/sub data
echo "Carol leads the platform team." > notes.txt
echo "The API is deployed with Helm." > documents/deploy.md
echo "Staging runs on a single node." > documents/sub/staging.md
echo "Weekly sync: we agreed to ship on Friday." > meeting-notes.txt
echo "Dave maintains the billing service." > data/billing.txt
CURL_AUTH=()
if [[ -n "${MEMORANEXUS_API_KEY:-}" ]]; then
  CURL_AUTH=(-H "Authorization: Bearer $MEMORANEXUS_API_KEY")
fi
curl -sf -X PATCH "$MEMORANEXUS_API_URL/v1/default/banks/$BANK/config" \
  "${CURL_AUTH[@]}" -H "Content-Type: application/json" \
  -d '{"updates": {"retain_strategies": {"conversations": {"retain_extraction_mode": "concise"}}}}' >/dev/null

# [docs:cli-retain-files]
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
# [/docs:cli-retain-files]

# [docs:cli-recall]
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
# [/docs:cli-recall]

# [docs:cli-reflect]
memoranexus memory reflect "$BANK" "What do you know about Alice?"

# With additional context
memoranexus memory reflect "$BANK" "Should I learn Python?" --context "career advice"

# Higher budget for complex questions
memoranexus memory reflect "$BANK" "Summarize my week" --budget high

# Filter by fact type
memoranexus memory reflect "$BANK" "query" \
  --fact-types world,experience \
  --exclude-mental-models
# [/docs:cli-reflect]

# A real memory unit id for history / clear-observations
MEMORY_ID=$(memoranexus memory list "$BANK" -o json | jq -r '.items[0].id')

# [docs:cli-memory-history]
memoranexus memory history "$BANK" "$MEMORY_ID"
# [/docs:cli-memory-history]

# [docs:cli-memory-clear-observations]
memoranexus memory clear-observations "$BANK" "$MEMORY_ID"

# Skip confirmation prompt
memoranexus memory clear-observations "$BANK" "$MEMORY_ID" -y
# [/docs:cli-memory-clear-observations]

# =============================================================================
# Bank Management
# =============================================================================

# [docs:cli-bank-list]
memoranexus bank list
# [/docs:cli-bank-list]

# [docs:cli-bank-disposition]
memoranexus bank disposition "$BANK"
# [/docs:cli-bank-disposition]

# [docs:cli-bank-set-disposition]
memoranexus bank set-disposition "$BANK" --skepticism 3 --literalism 4 --empathy 5
# [/docs:cli-bank-set-disposition]

# [docs:cli-bank-stats]
memoranexus bank stats "$BANK"
# [/docs:cli-bank-stats]

# [docs:cli-bank-name]
memoranexus bank name "$BANK" "My Assistant"
# [/docs:cli-bank-name]

# [docs:cli-bank-mission]
memoranexus bank mission "$BANK" "I am a helpful AI assistant interested in technology"
# [/docs:cli-bank-mission]

# [docs:cli-bank-clear-observations]
memoranexus bank clear-observations "$BANK"

# Skip confirmation prompt
memoranexus bank clear-observations "$BANK" -y
# [/docs:cli-bank-clear-observations]

# [docs:cli-bank-consolidation-recover]
memoranexus bank consolidation-recover "$BANK"
# [/docs:cli-bank-consolidation-recover]

# =============================================================================
# Document Management
# =============================================================================

memoranexus memory retain "$BANK" "Carol is a project manager" --doc-id meeting-2024-01-15 >/dev/null
DOCUMENT_ID="meeting-2024-01-15"

# [docs:cli-documents]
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
# [/docs:cli-documents]

# =============================================================================
# Entity Management
# =============================================================================

ENTITY_ID=$(memoranexus entity list "$BANK" -o json | jq -r '.items[0].id')

# [docs:cli-entities]
# List entities
memoranexus entity list "$BANK"

# Get entity details
memoranexus entity get "$BANK" "$ENTITY_ID"
# [/docs:cli-entities]

# =============================================================================
# Operation Management
# =============================================================================

# A pending async operation to inspect and cancel, then retry
OPERATION_ID=$(memoranexus memory retain "$BANK" "Erin joined the team" --async -o json | jq -r '.operation_id')

# [docs:cli-operations]
# List operations
memoranexus operation list "$BANK"

# Get operation status
memoranexus operation get "$BANK" "$OPERATION_ID"

# Cancel a pending operation
memoranexus operation cancel "$BANK" "$OPERATION_ID"

# Retry a failed operation
memoranexus operation retry "$BANK" "$OPERATION_ID"
# [/docs:cli-operations]

# =============================================================================
# Webhook Management
# =============================================================================

# The reference snippets below can register external webhook URLs. Keep them
# available to copy, but do not invoke them when running the full example.
webhook_examples() {
WEBHOOK_ID=$(memoranexus webhook create "$BANK" https://example.com/setup-hook -o json | jq -r '.id')

# [docs:cli-webhooks]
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
# [/docs:cli-webhooks]
}

# =============================================================================
# Pages
# =============================================================================

# [docs:cli-kb-tree]
# Show the folder/page tree (pages that have fallen behind are marked stale)
memoranexus pages tree "$BANK"
# [/docs:cli-kb-tree]

# [docs:cli-kb-create-folder]
# Create a folder, optionally nested under another
memoranexus pages create-folder "$BANK" "Operations"
# [/docs:cli-kb-create-folder]
FOLDER_ID=$(memoranexus pages tree "$BANK" -o json | jq -r '[.. | objects | select(.kind? == "folder" and .name? == "Operations")][0].id')

# [docs:cli-kb-create-subfolder]
memoranexus pages create-folder "$BANK" "Runbooks" --parent-id "$FOLDER_ID"
# [/docs:cli-kb-create-subfolder]

# [docs:cli-kb-create-page]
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
# [/docs:cli-kb-create-page]
PAGE_ID=$(memoranexus pages tree "$BANK" -o json | jq -r '[.. | objects | select(.kind? == "page" and .name? == "Recent Incidents")][0].id')
NODE_ID="$FOLDER_ID"

# [docs:cli-kb-manage]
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
# [/docs:cli-kb-manage]

# =============================================================================
# Knowledge Banks
# =============================================================================

# Files to ingest (not shown in docs)
mkdir -p "$WORK_DIR/manuals"
cp "$SCRIPT_DIR/sample.pdf" "$WORK_DIR/manuals/x200.pdf"
printf '# X200 warranty\n\nThe warranty lasts two years.\n' > "$WORK_DIR/manuals/warranty.md"
cd "$WORK_DIR"

# [docs:cli-knowledge-banks]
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
# [/docs:cli-knowledge-banks]
cd - > /dev/null

# =============================================================================
# Audit Logs
# =============================================================================

# [docs:cli-audit]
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
# [/docs:cli-audit]

# =============================================================================
# Output Formats
# =============================================================================

# [docs:cli-output]
# Pretty (default)
memoranexus memory recall "$BANK" "query"

# JSON
memoranexus memory recall "$BANK" "query" -o json

# YAML
memoranexus memory recall "$BANK" "query" -o yaml
# [/docs:cli-output]

# =============================================================================
# Example Workflow
# =============================================================================

# [docs:cli-workflow]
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
# [/docs:cli-workflow]

echo "cli-reference.sh: All examples passed"
