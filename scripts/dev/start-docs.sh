#!/bin/bash

# Start the MemoraNexus documentation server
# This script starts a local Docusaurus development server for the documentation

set -e

# Get the project root directory
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$PROJECT_ROOT" || exit 1

# The current MemoraNexus release and upstream historical docs are both shown.
DOCS_BIND_HOST="${MEMORANEXUS_DOCS_HOST:-0.0.0.0}"
DOCS_BIND_PORT="${MEMORANEXUS_DOCS_PORT:-3000}"

# Docusaurus development mode builds one locale at a time. Build and serve the
# complete site when both Chinese and English must be available together.
if [ "${1:-}" = "--serve" ]; then
    shift
    echo "Building the Chinese and English documentation site..."
    npm run build -w memoranexus-docs
    echo "Serving both languages on $DOCS_BIND_HOST:$DOCS_BIND_PORT"
    exec npm run serve -w memoranexus-docs -- --no-open --host "$DOCS_BIND_HOST" --port "$DOCS_BIND_PORT" "$@"
fi

# Light mode (default): pages compile only when first opened and there are no
# source maps (plugins/dev-light) — about 1 GB instead of ~3.6 GB.
# Pass --full to compile every page up front, as `docusaurus build` does.
if [ "$1" = "--full" ]; then
    shift
else
    export DOCS_LIGHT=true
fi

echo "Starting documentation server..."
echo ""
echo "Starting Docusaurus development server..."
echo "Development mode serves one language at a time; use --serve for both languages."
if [ "$DOCS_BIND_HOST" = "0.0.0.0" ]; then
    echo "Documentation: http://127.0.0.1:$DOCS_BIND_PORT (or http://<host-ip>:$DOCS_BIND_PORT)"
else
    echo "Documentation: http://$DOCS_BIND_HOST:$DOCS_BIND_PORT"
fi
echo "Listening on $DOCS_BIND_HOST:$DOCS_BIND_PORT"
echo "MemoraNexus 1.0.0 docs and upstream archives are available."
echo ""
npm run start -w memoranexus-docs -- --no-open --host "$DOCS_BIND_HOST" --port "$DOCS_BIND_PORT" "$@"
