#!/bin/bash
# CLI Reference examples for MemoraNexus (docs/sdks/cli.mdx)
# Run: bash examples/api/cli-reference.sh

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Confirmation prompts read stdin; EOF answers "no", so the no-flag
# variants below print "Operation cancelled" instead of blocking.
exec </dev/null

export MEMORANEXUS_API_URL="${MEMORANEXUS_API_URL:-http://localhost:8888}"
BANK="my-cli-bank"
DEMO_BANK="cli-demo"

# The configure/profile examples write ~/.memoranexus — point HOME at a temp dir
# so running this script never touches the real user config.
REAL_HOME="$HOME"
export HOME="$(mktemp -d)"
WORK_DIR="$(mktemp -d)"
cleanup() {
  memoranexus bank delete "$BANK" -y >/dev/null 2>&1 || true
  memoranexus bank delete "$DEMO_BANK" -y >/dev/null 2>&1 || true
  memoranexus kb delete my-docs -y >/dev/null 2>&1 || true
  rm -rf "$HOME" "$WORK_DIR"
  export HOME="$REAL_HOME"
}
trap cleanup EXIT

# Start from a clean bank
memoranexus bank delete "$BANK" -y >/dev/null 2>&1 || true
memoranexus bank delete "$DEMO_BANK" -y >/dev/null 2>&1 || true
memoranexus kb delete my-docs -y >/dev/null 2>&1 || true

# =============================================================================
# Configuration
# =============================================================================

# [docs:cli-configure]
# Set directly
memoranexus configure --api-url http://localhost:8888

# With API key for authentication
memoranexus configure --api-url http://localhost:8888 --api-key your-api-key
# [/docs:cli-configure]

# [docs:cli-profiles]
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
# [/docs:cli-profiles]
unset MEMORANEXUS_PROFILE

# =============================================================================
# Core Commands
# =============================================================================

# [docs:cli-retain]
memoranexus memory retain my-cli-bank "Alice works at Google as a software engineer"

# With context
memoranexus memory retain my-cli-bank "Bob loves hiking" --context "hobby discussion"

# Queue for background processing
memoranexus memory retain my-cli-bank "Meeting notes" --async

# With an event date (ISO 8601 datetime or date)
memoranexus memory retain my-cli-bank "Project launched" --timestamp 2024-01-15

# Store without a timestamp (overrides the default of "now")
memoranexus memory retain my-cli-bank "Background fact" --timestamp unset
# [/docs:cli-retain]

# Setup for retain-files: sample files and a "conversations" retain strategy
cd "$WORK_DIR"
mkdir -p documents/sub data
echo "Carol leads the platform team." > notes.txt
echo "The API is deployed with Helm." > documents/deploy.md
echo "Staging runs on a single node." > documents/sub/staging.md
echo "Weekly sync: we agreed to ship on Friday." > meeting-notes.txt
echo "Dave maintains the billing service." > data/billing.txt
curl -sf -X PATCH "$MEMORANEXUS_API_URL/v1/default/banks/$BANK/config" \
  -H "Content-Type: application/json" \
  -d '{"updates": {"retain_strategies": {"conversations": {"retain_extraction_mode": "concise"}}}}' >/dev/null

# [docs:cli-retain-files]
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
# [/docs:cli-retain-files]

# [docs:cli-recall]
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
# [/docs:cli-recall]

# [docs:cli-reflect]
memoranexus memory reflect my-cli-bank "What do you know about Alice?"

# With additional context
memoranexus memory reflect my-cli-bank "Should I learn Python?" --context "career advice"

# Higher budget for complex questions
memoranexus memory reflect my-cli-bank "Summarize my week" --budget high

# Filter by fact type
memoranexus memory reflect my-cli-bank "query" \
  --fact-types world,experience \
  --exclude-mental-models
# [/docs:cli-reflect]

# A real memory unit id for history / clear-observations
MEMORY_ID=$(memoranexus memory list "$BANK" -o json | jq -r '.items[0].id')

# [docs:cli-memory-history]
memoranexus memory history my-cli-bank "$MEMORY_ID"
# [/docs:cli-memory-history]

# [docs:cli-memory-clear-observations]
memoranexus memory clear-observations my-cli-bank "$MEMORY_ID"

# Skip confirmation prompt
memoranexus memory clear-observations my-cli-bank "$MEMORY_ID" -y
# [/docs:cli-memory-clear-observations]

# =============================================================================
# Bank Management
# =============================================================================

# [docs:cli-bank-list]
memoranexus bank list
# [/docs:cli-bank-list]

# [docs:cli-bank-disposition]
memoranexus bank disposition my-cli-bank
# [/docs:cli-bank-disposition]

# [docs:cli-bank-set-disposition]
memoranexus bank set-disposition my-cli-bank --skepticism 3 --literalism 4 --empathy 5
# [/docs:cli-bank-set-disposition]

# [docs:cli-bank-stats]
memoranexus bank stats my-cli-bank
# [/docs:cli-bank-stats]

# [docs:cli-bank-name]
memoranexus bank name my-cli-bank "My Assistant"
# [/docs:cli-bank-name]

# [docs:cli-bank-mission]
memoranexus bank mission my-cli-bank "I am a helpful AI assistant interested in technology"
# [/docs:cli-bank-mission]

# [docs:cli-bank-clear-observations]
memoranexus bank clear-observations my-cli-bank

# Skip confirmation prompt
memoranexus bank clear-observations my-cli-bank -y
# [/docs:cli-bank-clear-observations]

# [docs:cli-bank-consolidation-recover]
memoranexus bank consolidation-recover my-cli-bank
# [/docs:cli-bank-consolidation-recover]

# =============================================================================
# Document Management
# =============================================================================

memoranexus memory retain "$BANK" "Carol is a project manager" --doc-id meeting-2024-01-15 >/dev/null
DOCUMENT_ID="meeting-2024-01-15"

# [docs:cli-documents]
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
# [/docs:cli-documents]

# =============================================================================
# Entity Management
# =============================================================================

ENTITY_ID=$(memoranexus entity list "$BANK" -o json | jq -r '.items[0].id')

# [docs:cli-entities]
# List entities
memoranexus entity list my-cli-bank

# Get entity details
memoranexus entity get my-cli-bank "$ENTITY_ID"
# [/docs:cli-entities]

# =============================================================================
# Operation Management
# =============================================================================

# A pending async operation to inspect and cancel, then retry
OPERATION_ID=$(memoranexus memory retain "$BANK" "Erin joined the team" --async -o json | jq -r '.operation_id')

# [docs:cli-operations]
# List operations
memoranexus operation list my-cli-bank

# Get operation status
memoranexus operation get my-cli-bank "$OPERATION_ID"

# Cancel a pending operation
memoranexus operation cancel my-cli-bank "$OPERATION_ID"

# Retry a failed operation
memoranexus operation retry my-cli-bank "$OPERATION_ID"
# [/docs:cli-operations]

# =============================================================================
# Webhook Management
# =============================================================================

WEBHOOK_ID=$(memoranexus webhook create "$BANK" https://example.com/setup-hook -o json | jq -r '.id')

# [docs:cli-webhooks]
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
# [/docs:cli-webhooks]

# =============================================================================
# Pages
# =============================================================================

# [docs:cli-kb-tree]
# Show the folder/page tree (pages that have fallen behind are marked stale)
memoranexus pages tree my-cli-bank
# [/docs:cli-kb-tree]

# [docs:cli-kb-create-folder]
# Create a folder, optionally nested under another
memoranexus pages create-folder my-cli-bank "Operations"
# [/docs:cli-kb-create-folder]
FOLDER_ID=$(memoranexus pages tree "$BANK" -o json | jq -r '[.. | objects | select(.kind? == "folder" and .name? == "Operations")][0].id')

# [docs:cli-kb-create-subfolder]
memoranexus pages create-folder my-cli-bank "Runbooks" --parent-id "$FOLDER_ID"
# [/docs:cli-kb-create-subfolder]

# [docs:cli-kb-create-page]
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
# [/docs:cli-kb-create-page]
PAGE_ID=$(memoranexus pages tree "$BANK" -o json | jq -r '[.. | objects | select(.kind? == "page" and .name? == "Recent Incidents")][0].id')
NODE_ID="$FOLDER_ID"

# [docs:cli-kb-manage]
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
# [/docs:cli-knowledge-banks]
cd - > /dev/null

# =============================================================================
# Audit Logs
# =============================================================================

# [docs:cli-audit]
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
# [/docs:cli-audit]

# =============================================================================
# Output Formats
# =============================================================================

# [docs:cli-output]
# Pretty (default)
memoranexus memory recall my-cli-bank "query"

# JSON
memoranexus memory recall my-cli-bank "query" -o json

# YAML
memoranexus memory recall my-cli-bank "query" -o yaml
# [/docs:cli-output]

# =============================================================================
# Example Workflow
# =============================================================================

# [docs:cli-workflow]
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
# [/docs:cli-workflow]

echo "cli-reference.sh: All examples passed"
