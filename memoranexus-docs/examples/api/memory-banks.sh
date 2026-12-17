#!/bin/bash

# Guard is outside documentation snippets: these examples may delete fixed resources.
if [ "${MEMORANEXUS_DOCS_DISPOSABLE_SERVER:-}" != "1" ]; then
  printf '%s\n' 'Documentation examples may overwrite or delete data and files. Use a disposable server, database, and working directory; then set MEMORANEXUS_DOCS_DISPOSABLE_SERVER=1.' >&2
  exit 2
fi
# Memory Banks API examples for MemoraNexus CLI
# Run: bash examples/api/memory-banks.sh

set -e

MEMORANEXUS_URL="${MEMORANEXUS_API_URL:-http://localhost:8888}"

# =============================================================================
# Doc Examples
# =============================================================================

# [docs:create-bank]
memoranexus bank create my-bank
# [/docs:create-bank]

# [docs:bank-with-disposition]
memoranexus bank create architect-bank \
  --mission "You're a senior software architect - keep track of system designs, technology decisions, and architectural patterns. Prefer simplicity over cutting-edge." \
  --skepticism 4 \
  --literalism 4 \
  --empathy 2
# [/docs:bank-with-disposition]

# [docs:bank-background]
memoranexus bank create my-bank \
  --mission "I am a research assistant specializing in machine learning."
# [/docs:bank-background]

# [docs:bank-mission]
memoranexus bank create my-bank \
  --mission "You're a senior software architect - keep track of system designs, technology decisions, and architectural patterns."
# [/docs:bank-mission]

# [docs:bank-support-agent]
memoranexus bank create support-bank
memoranexus bank set-config support-bank \
  --observations-mission "I am a customer support agent. Track customer preferences, recurring issues, and resolution history."
# [/docs:bank-support-agent]

# [docs:update-bank-config]
memoranexus bank set-config my-bank \
  --retain-mission "Always include technical decisions, API design choices, and architectural trade-offs. Ignore meeting logistics and social exchanges." \
  --retain-extraction-mode verbose \
  --observations-mission "Observations are stable facts about people and projects. Always include preferences, skills, and recurring patterns. Ignore one-off events." \
  --disposition-skepticism 4 \
  --disposition-literalism 4 \
  --disposition-empathy 2
# [/docs:update-bank-config]

# [docs:get-bank-config]
# Returns resolved config (server defaults merged with bank overrides)
memoranexus bank config my-bank

# Show only bank-specific overrides
memoranexus bank config my-bank --overrides-only
# [/docs:get-bank-config]

# [docs:reset-bank-config]
# Remove all bank-level overrides, reverting to server defaults
memoranexus bank reset-config my-bank -y
# [/docs:reset-bank-config]

# [docs:prompts-preview]
curl --fail-with-body -X POST "$MEMORANEXUS_URL/v1/default/banks/my-bank/prompts/preview" \
  -H "Content-Type: application/json" \
  -d '{"operation": "retain"}'
# [/docs:prompts-preview]
echo

# -----------------------------------------------------------------------------
# Transfer setup (not shown in docs): a source bank with two documents.
# Chunks mode stores text verbatim, so no LLM call is needed.
# -----------------------------------------------------------------------------
API_KEY="${MEMORANEXUS_API_KEY:-}"
TRANSFER_BANKS="transfer-bank transfer-bank-copy transfer-other-bank transfer-bank-clone"
for bank_id in $TRANSFER_BANKS; do
  curl -s -X DELETE "${MEMORANEXUS_URL}/v1/default/banks/${bank_id}" > /dev/null
done
memoranexus bank create transfer-bank > /dev/null
memoranexus bank set-config transfer-bank --retain-extraction-mode chunks > /dev/null
curl -sf -X POST "$MEMORANEXUS_URL/v1/default/banks/transfer-bank/memories" \
  -H "Content-Type: application/json" \
  -d '{"items": [{"content": "Alice leads the payments team.", "document_id": "doc-1"},
                 {"content": "Bob moved to the Berlin office.", "document_id": "doc-2"}]}' > /dev/null
memoranexus bank create transfer-other-bank > /dev/null

# Wait for an operation to finish; fail loudly if it does not complete.
wait_op() {
  for _ in $(seq 1 120); do
    status=$(curl -s "$MEMORANEXUS_URL/v1/default/banks/$1/operations/$2" | jq -r .status)
    case "$status" in
      completed) return 0 ;;
      failed|cancelled) echo "operation $2 $status" >&2; return 1 ;;
    esac
    sleep 1
  done
  echo "operation $2 timed out" >&2
  return 1
}

# [docs:document-export]
# 1. Submit the export (whole bank; add ?document_id=… to scope it)
OPERATION_ID=$(curl -sf -X POST -H "Authorization: Bearer $API_KEY" \
  "$MEMORANEXUS_URL/v1/default/banks/transfer-bank/document-transfer/export" | jq -r .operation_id)
# -> {"operation_id": "…", "status": "pending"}

# 2. Poll until completed
until [ "$(curl -s -H "Authorization: Bearer $API_KEY" \
  "$MEMORANEXUS_URL/v1/default/banks/transfer-bank/operations/$OPERATION_ID" | jq -r .status)" = completed ]; do
  sleep 1
done
STORAGE_KEY=$(curl -s -H "Authorization: Bearer $API_KEY" \
  "$MEMORANEXUS_URL/v1/default/banks/transfer-bank/operations/$OPERATION_ID" | jq -r '.result_metadata.storage_key | @uri')
# -> {"status":"completed","result_metadata":{
#      "download_url":"/v1/default/files/download/banks/transfer-bank/exports/…/transfer.zip",
#      "storage_key":"banks/transfer-bank/exports/…/transfer.zip","byte_size":12345,"filename":"transfer-bank-documents.zip"}}

# 3. Download the archive through the API (works with any file storage backend;
#    download_url is a direct presigned link instead when storage is S3/GCS/Azure)
curl -sf -H "Authorization: Bearer $API_KEY" \
  "$MEMORANEXUS_URL/v1/default/files/download/$STORAGE_KEY" -o transfer-bank-documents.zip
# [/docs:document-export]
unzip -tq transfer-bank-documents.zip > /dev/null

# [docs:document-import]
OPERATION_ID=$(curl -sf -H "Authorization: Bearer $API_KEY" -F "file=@transfer-bank-documents.zip" \
  "$MEMORANEXUS_URL/v1/default/banks/transfer-other-bank/document-transfer?on_conflict=replace" | jq -r .operation_id)
# -> {"operation_id": "…", "status": "pending"}

curl --fail-with-body -H "Authorization: Bearer $API_KEY" \
  "$MEMORANEXUS_URL/v1/default/banks/transfer-other-bank/operations/$OPERATION_ID"
# -> {"status":"completed","result_metadata":{"documents_imported":3,"facts_imported":42,"observations_imported":5,...}}
# [/docs:document-import]
echo
wait_op transfer-other-bank "$OPERATION_ID"

# [docs:transfer-export]
# Whole bank, memories + config, no history
curl --fail-with-body -X POST -H "Authorization: Bearer $API_KEY" \
  "$MEMORANEXUS_URL/v1/default/banks/transfer-bank/transfer/export"

# Just the memories
curl --fail-with-body -X POST -H "Authorization: Bearer $API_KEY" \
  "$MEMORANEXUS_URL/v1/default/banks/transfer-bank/transfer/export?include_bank_config=false"

# Specific documents (a document subset carries no bank-level sections)
curl --fail-with-body -X POST -H "Authorization: Bearer $API_KEY" \
  "$MEMORANEXUS_URL/v1/default/banks/transfer-bank/transfer/export?document_id=doc-1&document_id=doc-2&include_bank_config=false"
# [/docs:transfer-export]
echo

# Build the whole-bank archive the import examples use (not shown in docs):
# export, poll, download.
OPERATION_ID=$(curl -s -X POST "$MEMORANEXUS_URL/v1/default/banks/transfer-bank/transfer/export" | jq -r .operation_id)
wait_op transfer-bank "$OPERATION_ID"
STORAGE_KEY=$(curl -s "$MEMORANEXUS_URL/v1/default/banks/transfer-bank/operations/$OPERATION_ID" | jq -r '.result_metadata.storage_key | @uri')
curl -sf "$MEMORANEXUS_URL/v1/default/files/download/$STORAGE_KEY" -o transfer-bank.zip

# Split runbook, step 3: export a document subset, then download it (not shown: the export call).
SOURCE=transfer-bank
OPERATION_ID=$(curl -s -X POST -H "Authorization: Bearer $API_KEY" \
  "$MEMORANEXUS_URL/v1/default/banks/$SOURCE/transfer/export?document_id=doc-1&include_bank_config=false" \
  | jq -r .operation_id)
wait_op "$SOURCE" "$OPERATION_ID"
# [docs:bank-split-download]
curl -s -H "Authorization: Bearer $API_KEY" \
  "$MEMORANEXUS_URL/v1/default/banks/$SOURCE/operations/$OPERATION_ID" | jq .status

STORAGE_KEY=$(curl -s -H "Authorization: Bearer $API_KEY" \
  "$MEMORANEXUS_URL/v1/default/banks/$SOURCE/operations/$OPERATION_ID" \
  | jq -r '.result_metadata.storage_key | @uri')
curl -sf -H "Authorization: Bearer $API_KEY" \
  "$MEMORANEXUS_URL/v1/default/files/download/$STORAGE_KEY" -o split.zip
# [/docs:bank-split-download]
unzip -tq split.zip > /dev/null

# [docs:transfer-import]
# Restore a bank under a new id
curl --fail-with-body -H "Authorization: Bearer $API_KEY" -F "file=@transfer-bank.zip" \
  "$MEMORANEXUS_URL/v1/default/banks/transfer-bank/transfer/import?target_bank_id=transfer-bank-copy"

# Merge an archive's documents into an existing bank
curl --fail-with-body -H "Authorization: Bearer $API_KEY" -F "file=@transfer-bank.zip" \
  "$MEMORANEXUS_URL/v1/default/banks/transfer-other-bank/transfer/import?mode=merge&document_conflict=replace"
# [/docs:transfer-import]
echo

# Wait for both imports (the restore is recorded against the source bank).
for op in $(curl -s "$MEMORANEXUS_URL/v1/default/banks/transfer-bank/operations?limit=50" \
    | jq -r '.operations[] | select(.status=="pending" or .status=="processing") | .id'); do
  wait_op transfer-bank "$op"
done
for op in $(curl -s "$MEMORANEXUS_URL/v1/default/banks/transfer-other-bank/operations?limit=50" \
    | jq -r '.operations[] | select(.status=="pending" or .status=="processing") | .id'); do
  wait_op transfer-other-bank "$op"
done
curl -sf "$MEMORANEXUS_URL/v1/default/banks/transfer-bank-copy/documents" | jq -e '.total == 2' > /dev/null

# [docs:clone-bank]
curl --fail-with-body -X POST -H "Authorization: Bearer $API_KEY" \
  "$MEMORANEXUS_URL/v1/default/banks/transfer-bank/clone?target_bank_id=transfer-bank-clone"
# -> {"operation_id": "…", "status": "pending"}
# [/docs:clone-bank]
echo
for op in $(curl -s "$MEMORANEXUS_URL/v1/default/banks/transfer-bank/operations?limit=50" \
    | jq -r '.operations[] | select(.status=="pending" or .status=="processing") | .id'); do
  wait_op transfer-bank "$op"
done
curl -sf "$MEMORANEXUS_URL/v1/default/banks/transfer-bank-clone/documents" | jq -e '.total == 2' > /dev/null

# [docs:transfer-import-external]
# Keep all example files inside a new private temporary directory.
(
set -eu
work_dir="$(mktemp -d)"
work_dir="$(cd "$work_dir" && pwd -P)"
trap 'rm -rf -- "$work_dir"' EXIT
mkdir -p "$work_dir/external/documents"
echo '{"schema_version": 1, "source_bank_id": "external"}' > "$work_dir/external/manifest.json"
cat > "$work_dir/external/documents/session-2026-09-22.json" <<'JSON'
{
  "id": "session-2026-09-22",
  "original_text": "Full original session text...",
  "chunks": [{"chunk_index": 0, "chunk_text": "Caller-defined source region..."}],
  "facts": [{
    "text": "The user prefers lightweight local speech recognition models.",
    "fact_type": "experience",
    "chunk_index": 0,
    "mentioned_at": "2026-09-22T18:34:00Z",
    "entities": ["Parakeet"]
  }]
}
JSON
(cd "$work_dir/external" && zip -qr "$work_dir/import.zip" manifest.json documents)

# Use an exclusive disposable target; skip is not an atomic concurrent-write lock.
curl --fail-with-body -H "Authorization: Bearer $API_KEY" -F "file=@$work_dir/import.zip" \
  "$MEMORANEXUS_URL/v1/default/banks/transfer-other-bank/transfer/import?mode=merge&document_conflict=skip"
)
# [/docs:transfer-import-external]
echo
for op in $(curl -s "$MEMORANEXUS_URL/v1/default/banks/transfer-other-bank/operations?limit=50" \
    | jq -r '.operations[] | select(.status=="pending" or .status=="processing") | .id'); do
  wait_op transfer-other-bank "$op"
done
curl -sf "$MEMORANEXUS_URL/v1/default/banks/transfer-other-bank/documents/session-2026-09-22" \
  | jq -e '.memory_unit_count == 1' > /dev/null

rm -f transfer-bank.zip transfer-bank-documents.zip split.zip

# =============================================================================
# Cleanup (not shown in docs)
# =============================================================================
for bank_id in my-bank architect-bank support-bank $TRANSFER_BANKS; do
  curl -s -X DELETE "${MEMORANEXUS_URL}/v1/default/banks/${bank_id}" > /dev/null
done

echo "memory-banks.sh: All examples passed"
