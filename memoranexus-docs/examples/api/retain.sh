#!/bin/bash

# Guard is outside documentation snippets: these examples may delete fixed resources.
if [ "${MEMORANEXUS_DOCS_DISPOSABLE_SERVER:-}" != "1" ]; then
  printf '%s\n' 'Documentation examples may overwrite or delete data and files. Use a disposable server, database, and working directory; then set MEMORANEXUS_DOCS_DISPOSABLE_SERVER=1.' >&2
  exit 2
fi
# Retain API examples for MemoraNexus CLI
# Run: bash examples/api/retain.sh

set -e

MEMORANEXUS_URL="${MEMORANEXUS_API_URL:-http://localhost:8888}"
# Make the CLI and curl use the same explicitly selected API address.
export MEMORANEXUS_API_URL="$MEMORANEXUS_URL"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# =============================================================================
# Setup (not shown in docs)
# =============================================================================
# Use only the bundled synthetic sample in a private temporary directory.
MN_RETAIN_TMP_DIR="$(mktemp -d)"
readonly MN_RETAIN_TMP_DIR
trap 'rm -rf -- "$MN_RETAIN_TMP_DIR"' EXIT
mkdir -p "$MN_RETAIN_TMP_DIR/documents"
cp "$SCRIPT_DIR/sample.pdf" "$MN_RETAIN_TMP_DIR/documents/report.pdf"
SAMPLE_FILE="$MN_RETAIN_TMP_DIR/documents/report.pdf"
TEST_DOCUMENTS_DIR="$MN_RETAIN_TMP_DIR/documents"
cd "$MN_RETAIN_TMP_DIR"

# =============================================================================
# Doc Examples
# =============================================================================

# [docs:retain-basic]
memoranexus memory retain my-bank "Alice works at Google as a software engineer"
# [/docs:retain-basic]


# [docs:retain-conversation]
# Retain an entire conversation as a single document.
CONVERSATION="Alice (2024-03-15T09:00:00Z): Hi Bob! Did you end up going to the doctor last week?
Bob (2024-03-15T09:01:00Z): Yes, finally. Turns out I have a mild peanut allergy.
Alice (2024-03-15T09:02:00Z): Oh no! Are you okay?
Bob (2024-03-15T09:03:00Z): Yeah, nothing serious. Just need to carry an antihistamine.
Alice (2024-03-15T09:04:00Z): Good to know. We'll avoid peanuts at the team lunch."

memoranexus memory retain my-bank "$CONVERSATION" \
    --context "team chat" \
    --doc-id "chat-2024-03-15-alice-bob"
# [/docs:retain-conversation]


# [docs:retain-with-context]
memoranexus memory retain my-bank "Alice got promoted" \
    --context "career update"
# [/docs:retain-with-context]


# [docs:retain-batch]
# Batch ingestion via individual retain calls (CLI processes items one at a time)
memoranexus memory retain my-bank "Alice works at Google" \
    --context "career" --doc-id "conversation_001_msg_1"
memoranexus memory retain my-bank "Bob is a data scientist at Meta" \
    --context "career" --doc-id "conversation_001_msg_2"
memoranexus memory retain my-bank "Alice and Bob are friends" \
    --context "relationship" --doc-id "conversation_001_msg_3"
# [/docs:retain-batch]


# [docs:retain-async]
memoranexus memory retain my-bank "Meeting notes" --async
# [/docs:retain-async]


# [docs:retain-files]
# Set SAMPLE_FILE to a synthetic file safe to upload.
memoranexus memory retain-files my-bank "$SAMPLE_FILE"

# Set TEST_DOCUMENTS_DIR to a directory containing only test files.
memoranexus memory retain-files my-bank "$TEST_DOCUMENTS_DIR/"

# Alternative: queue that test directory for background processing.
# memoranexus memory retain-files my-bank "$TEST_DOCUMENTS_DIR/" --async
# [/docs:retain-files]


# [docs:retain-files-curl]
# Via HTTP API (multipart/form-data)
curl -X POST "${MEMORANEXUS_URL}/v1/default/banks/my-bank/files/retain" \
    -F "files=@${SAMPLE_FILE};type=application/octet-stream" \
    -F "request={\"files_metadata\": [{\"context\": \"quarterly report\"}]}"
# [/docs:retain-files-curl]


# =============================================================================
# Cleanup (manual; not shown in docs)
# =============================================================================
# Leave the test bank in place; inspect it and remove it manually only when appropriate.

echo "retain.sh: Requests finished; check responses and asynchronous operation status."
