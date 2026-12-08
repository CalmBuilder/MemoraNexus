#!/bin/bash
# Quickstart examples for MemoraNexus CLI
# Run: bash examples/api/quickstart.sh

set -e

# =============================================================================
# Doc Examples
# =============================================================================

# [docs:quickstart-full]
export MEMORANEXUS_API_URL="${MEMORANEXUS_API_URL:-http://localhost:8888}"
BANK_ID="quickstart-cli-$(python3 -c 'import uuid; print(uuid.uuid4().hex)')"
echo "Example bank: $BANK_ID"
memoranexus bank create "$BANK_ID" --name "Quickstart example"

# Retain: Store information
memoranexus memory retain "$BANK_ID" "Alice works at Google as a software engineer"

# Recall: Search memories
memoranexus memory recall "$BANK_ID" "What does Alice do?"

# Reflect: Generate response
memoranexus memory reflect "$BANK_ID" "Tell me about Alice"
# [/docs:quickstart-full]


echo "quickstart.sh: All examples passed; example bank: $BANK_ID"
