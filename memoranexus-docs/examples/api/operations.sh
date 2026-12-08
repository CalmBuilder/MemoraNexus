#!/bin/bash

# Guard is outside documentation snippets: these examples may delete fixed resources.
if [ "${MEMORANEXUS_DOCS_DISPOSABLE_SERVER:-}" != "1" ]; then
  printf '%s\n' 'Documentation examples may overwrite or delete data and files. Use a disposable server, database, and working directory; then set MEMORANEXUS_DOCS_DISPOSABLE_SERVER=1.' >&2
  exit 2
fi
# Operations API examples for MemoraNexus CLI
# Run: bash examples/api/operations.sh

set -e

BANK_ID="my-bank"

# =============================================================================
# Setup (not shown in docs)
# =============================================================================
# Submit an async retain so we have a real pending operation_id to exercise
# get / cancel below.
OPERATION_ID=$(
  memoranexus memory retain "$BANK_ID" "setup-1 for ops examples" --async -o json \
    | jq -r '.operation_id'
)


# =============================================================================
# Doc Examples
# =============================================================================

# [docs:operations-list]
memoranexus operation list my-bank
# [/docs:operations-list]


# [docs:operations-get]
memoranexus operation get my-bank "$OPERATION_ID"
# [/docs:operations-get]


# [docs:operations-cancel]
memoranexus operation cancel my-bank "$OPERATION_ID"
# [/docs:operations-cancel]


# Setup for retry: create another op and cancel it so it's in a retryable state.
OPERATION_ID=$(
  memoranexus memory retain "$BANK_ID" "setup-2 for retry example" --async -o json \
    | jq -r '.operation_id'
)
memoranexus operation cancel "$BANK_ID" "$OPERATION_ID" >/dev/null


# [docs:operations-retry]
memoranexus operation retry my-bank "$OPERATION_ID"
# [/docs:operations-retry]


# [docs:operations-async-retain]
# Submit an async retain and capture the operation_id from the JSON response.
OPERATION_ID=$(
  memoranexus memory retain my-bank "Alice joined Google in 2023" --async -o json \
    | jq -r '.operation_id'
)

# Poll until the worker finishes — completed/failed/cancelled are all terminal.
while true; do
  STATUS=$(memoranexus operation get my-bank "$OPERATION_ID" -o json | jq -r '.status')
  if [ "$STATUS" = "completed" ] || [ "$STATUS" = "failed" ] || [ "$STATUS" = "cancelled" ]; then
    echo "finished: $STATUS"
    break
  fi
  sleep 2
done
# [/docs:operations-async-retain]
