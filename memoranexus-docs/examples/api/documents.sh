#!/bin/bash

# Guard is outside documentation snippets: these examples may delete fixed resources.
if [ "${MEMORANEXUS_DOCS_DISPOSABLE_SERVER:-}" != "1" ]; then
  printf '%s\n' 'Documentation examples may overwrite or delete data and files. Use a disposable server, database, and working directory; then set MEMORANEXUS_DOCS_DISPOSABLE_SERVER=1.' >&2
  exit 2
fi
# Documents API examples for MemoraNexus CLI
# Run: bash examples/api/documents.sh

set -e

MEMORANEXUS_URL="${MEMORANEXUS_API_URL:-http://localhost:8888}"
BANK_ID="documents-sh-demo-bank"

# =============================================================================
# Setup (not shown in docs)
# =============================================================================
WORKDIR=$(mktemp -d)
cd "$WORKDIR"
mkdir docs
echo "Alice presented the Q4 roadmap to the whole team." > docs/meeting-notes.txt

# =============================================================================
# Doc Examples
# =============================================================================

# [docs:document-retain]
# Retain content with document ID
memoranexus memory retain "$BANK_ID" "Meeting notes content..." --doc-id notes-2024-03-15

# Batch retain from files
memoranexus memory retain-files "$BANK_ID" docs/
# [/docs:document-retain]

# [docs:document-update]
# Original
memoranexus memory retain "$BANK_ID" "Project deadline: March 31" --doc-id project-plan

# Update
memoranexus memory retain "$BANK_ID" "Project deadline: April 15 (extended)" --doc-id project-plan
# [/docs:document-update]

# [docs:document-get]
memoranexus document get "$BANK_ID" notes-2024-03-15
# [/docs:document-get]

# [docs:document-history]
# What each retain, fact edit and consolidation did to this document, newest first
memoranexus document history "$BANK_ID" notes-2024-03-15 --limit 50
# [/docs:document-history]

# [docs:document-update-tags]
# Replace tags with new values (comma-separated)
memoranexus document update "$BANK_ID" notes-2024-03-15 --tags team-a,team-b

# Remove all document tags; access still depends on authorization and tag matching
memoranexus document update "$BANK_ID" notes-2024-03-15 --tags ""
# [/docs:document-update-tags]

# The empty value must clear the set, not store one "" tag.
TAGS=$(curl -sf "${MEMORANEXUS_URL}/v1/default/banks/${BANK_ID}/documents/notes-2024-03-15" | jq -c '.tags')
[ "$TAGS" = "[]" ] || { echo "expected no tags, got $TAGS"; exit 1; }

# Start from two tags so the partial update below has one to remove and one to keep.
memoranexus document update "$BANK_ID" notes-2024-03-15 --tags team-a,team-b

# [docs:document-update-tags-partial]
# Add one tag and remove another; every other tag stays
memoranexus document update "$BANK_ID" notes-2024-03-15 --add-tags team-c --remove-tags team-a
# [/docs:document-update-tags-partial]

TAGS=$(curl -sf "${MEMORANEXUS_URL}/v1/default/banks/${BANK_ID}/documents/notes-2024-03-15" | jq -c '.tags')
[ "$TAGS" = '["team-b","team-c"]' ] || { echo "expected [\"team-b\",\"team-c\"], got $TAGS"; exit 1; }

# [docs:document-list]
# List all documents
memoranexus document list "$BANK_ID"

# Current implementation: search document ID or stored text; verify older versions
memoranexus document list "$BANK_ID" --query notes

# Filter by tags (untagged documents are left out)
memoranexus document list "$BANK_ID" --tags team-a

# Compound filter: tagged team-a OR team-b, and NOT archived
memoranexus document list "$BANK_ID" \
  --tag-groups '[{"or":[{"tags":["team-a"]},{"tags":["team-b"]}]},{"not":{"tags":["archived"]}}]'
# [/docs:document-list]

# [docs:document-delete]
memoranexus document delete "$BANK_ID" notes-2024-03-15
# [/docs:document-delete]

# [docs:document-bulk-delete]
# Preview what deleting every "notes-" document would remove
memoranexus document delete-many "$BANK_ID" --id-prefix notes- --dry-run

# Run it as one background operation
memoranexus document delete-many "$BANK_ID" --id-prefix notes-
# [/docs:document-bulk-delete]

# =============================================================================
# Cleanup (not shown in docs)
# =============================================================================
rm -rf "$WORKDIR"
curl -s -X DELETE "${MEMORANEXUS_URL}/v1/default/banks/${BANK_ID}" > /dev/null

echo "documents.sh: All examples passed"
