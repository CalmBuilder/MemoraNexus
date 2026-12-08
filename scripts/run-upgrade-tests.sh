#!/bin/bash
#
# Run upgrade tests locally
#
# Usage:
#   ./scripts/run-upgrade-tests.sh
#
# Environment variables:
#   MEMORANEXUS_API_LLM_PROVIDER - LLM provider (default: groq)
#   MEMORANEXUS_API_LLM_API_KEY  - LLM API key (or GROQ_API_KEY)
#   MEMORANEXUS_API_LLM_MODEL    - LLM model
#

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

echo "=== Running MemoraNexus Upgrade Tests ==="
echo ""

# Check for LLM API key
if [ -z "${MEMORANEXUS_API_LLM_API_KEY:-}" ] && [ -z "${GROQ_API_KEY:-}" ]; then
    echo "Warning: No LLM API key found. Set MEMORANEXUS_API_LLM_API_KEY or GROQ_API_KEY"
fi

# Load .env if present
if [ -f "$ROOT_DIR/.env" ]; then
    echo "Loading .env file..."
    set -a
    source "$ROOT_DIR/.env"
    set +a
fi

cd "$ROOT_DIR/memoranexus-dev"

# Run tests
echo "Running upgrade tests..."
uv run pytest upgrade_tests/ -v "$@"
