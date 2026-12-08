#!/bin/bash

# Guard is outside documentation snippets: these examples may delete fixed resources.
if [ "${MEMORANEXUS_DOCS_DISPOSABLE_SERVER:-}" != "1" ]; then
  printf '%s\n' 'Documentation examples may overwrite or delete data and files. Use a disposable server, database, and working directory; then set MEMORANEXUS_DOCS_DISPOSABLE_SERVER=1.' >&2
  exit 2
fi
# Main Methods overview examples for MemoraNexus CLI
# Run: bash examples/api/main-methods.sh

set -e

MEMORANEXUS_URL="${MEMORANEXUS_API_URL:-http://localhost:8888}"
BANK_ID="main-methods-sh-demo-bank"

# =============================================================================
# Setup (not shown in docs)
# =============================================================================
WORKDIR=$(mktemp -d)
cd "$WORKDIR"
mkdir docs
echo "Alice: I finished the ML pipeline review. Bob: Great, let's ship it." > conversation.txt
echo "The team uses GitHub for code reviews." > docs/process.txt

# =============================================================================
# Doc Examples
# =============================================================================

# [docs:main-retain]
# Store a single fact
memoranexus memory retain "$BANK_ID" "Alice joined Google in March 2024 as a Senior ML Engineer"

# Store from a file
memoranexus memory retain-files "$BANK_ID" conversation.txt --context "Daily standup"

# Store multiple files
memoranexus memory retain-files "$BANK_ID" docs/
# [/docs:main-retain]

# [docs:main-recall]
# Basic search
memoranexus memory recall "$BANK_ID" "What does Alice do at Google?"

# Search with options
memoranexus memory recall "$BANK_ID" "What happened last spring?" \
    --budget high \
    --max-tokens 8192 \
    --fact-type world,experience

# Verbose output
memoranexus memory recall "$BANK_ID" "Tell me about Alice" -v
# [/docs:main-recall]

# [docs:main-reflect]
# Basic reflect
memoranexus memory reflect "$BANK_ID" "Should we adopt TypeScript for our backend?"

# With higher reasoning budget
memoranexus memory reflect "$BANK_ID" "Analyze our tech stack" --budget high
# [/docs:main-reflect]

# =============================================================================
# Cleanup (not shown in docs)
# =============================================================================
rm -rf "$WORKDIR"
curl -s -X DELETE "${MEMORANEXUS_URL}/v1/default/banks/${BANK_ID}" > /dev/null

echo "main-methods.sh: All examples passed"
