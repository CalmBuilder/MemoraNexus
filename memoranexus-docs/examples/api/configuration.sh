#!/bin/bash

# Guard is outside documentation snippets: these examples may delete fixed resources.
if [ "${MEMORANEXUS_DOCS_DISPOSABLE_SERVER:-}" != "1" ]; then
  printf '%s\n' 'Documentation examples may overwrite or delete data and files. Use a disposable server, database, and working directory; then set MEMORANEXUS_DOCS_DISPOSABLE_SERVER=1.' >&2
  exit 2
fi
# Configuration examples for MemoraNexus (bank config over HTTP)
# Run: bash examples/api/configuration.sh

set -e

MEMORANEXUS_API_URL="${MEMORANEXUS_API_URL:-http://localhost:8888}"

MEMORANEXUS_API_URL="${MEMORANEXUS_API_URL:-http://localhost:8888}"
# Supply MEMORANEXUS_API_KEY when the HTTP API requires Bearer authentication.
API_AUTH=()
if [[ -n "${MEMORANEXUS_API_KEY:-}" ]]; then
  API_AUTH=(-H "Authorization: Bearer ${MEMORANEXUS_API_KEY}")
fi

# =============================================================================
# Doc Examples
# =============================================================================

# [docs:plain-retrieval-bank]
MEMORANEXUS_API_URL="${MEMORANEXUS_API_URL:-http://localhost:8888}"
# Supply MEMORANEXUS_API_KEY when the HTTP API requires Bearer authentication.
API_AUTH=()
if [[ -n "${MEMORANEXUS_API_KEY:-}" ]]; then
  API_AUTH=(-H "Authorization: Bearer ${MEMORANEXUS_API_KEY}")
fi
curl "${API_AUTH[@]}" -X PUT "$MEMORANEXUS_API_URL/v1/default/banks/plain-retrieval-bank" \
  -H "Content-Type: application/json" \
  -d '{
    "retain_extraction_mode": "chunks",
    "enable_observations": false,
    "enable_temporal_retrieval": false,
    "enable_graph_retrieval": false,
    "enable_reranking": false
  }'
# [/docs:plain-retrieval-bank]
echo

curl "${API_AUTH[@]}" -sf "$MEMORANEXUS_API_URL/v1/default/banks/plain-retrieval-bank/config" \
  | jq -e '.overrides.retain_extraction_mode == "chunks" and .overrides.enable_reranking == false' > /dev/null

# [docs:mcp-tools-per-bank]
MEMORANEXUS_API_URL="${MEMORANEXUS_API_URL:-http://localhost:8888}"
# Supply MEMORANEXUS_API_KEY when the HTTP API requires Bearer authentication.
API_AUTH=()
if [[ -n "${MEMORANEXUS_API_KEY:-}" ]]; then
  API_AUTH=(-H "Authorization: Bearer ${MEMORANEXUS_API_KEY}")
fi
# Restrict a specific bank to read-only MCP access
curl "${API_AUTH[@]}" -X PATCH "${MEMORANEXUS_API_URL:-http://localhost:8888}/v1/default/banks/config-demo-bank/config" \
  -H "Content-Type: application/json" \
  -d '{"updates": {"mcp_enabled_tools": ["recall"]}}'
# [/docs:mcp-tools-per-bank]
echo

curl "${API_AUTH[@]}" -sf "$MEMORANEXUS_API_URL/v1/default/banks/config-demo-bank/config" \
  | jq -e '.overrides.mcp_enabled_tools == ["recall"]' > /dev/null

# [docs:mcp-server-instructions-per-bank]
MEMORANEXUS_API_URL="${MEMORANEXUS_API_URL:-http://localhost:8888}"
# Supply MEMORANEXUS_API_KEY when the HTTP API requires Bearer authentication.
API_AUTH=()
if [[ -n "${MEMORANEXUS_API_KEY:-}" ]]; then
  API_AUTH=(-H "Authorization: Bearer ${MEMORANEXUS_API_KEY}")
fi
# Tell every MCP client that connects to this bank how to use it
curl "${API_AUTH[@]}" -X PATCH "${MEMORANEXUS_API_URL:-http://localhost:8888}/v1/default/banks/config-demo-bank/config" \
  -H "Content-Type: application/json" \
  -d '{"updates": {"mcp_server_instructions": "Read the document house-rules before anything else. Save new facts with the tag inbox."}}'
# [/docs:mcp-server-instructions-per-bank]
echo

# A client connecting to the bank's endpoint receives the text in its initialize response.
# The legacy static MCP token may differ from the HTTP API key. Set the
# optional MEMORANEXUS_MCP_TOKEN to that token; otherwise reuse the API key.
MCP_AUTH=()
MCP_TOKEN="${MEMORANEXUS_MCP_TOKEN:-${MEMORANEXUS_API_KEY:-}}"
if [[ -n "$MCP_TOKEN" ]]; then
  MCP_AUTH=(-H "Authorization: Bearer ${MCP_TOKEN}")
fi
curl "${MCP_AUTH[@]}" -sf -X POST "$MEMORANEXUS_API_URL/mcp/config-demo-bank/" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "docs-example", "version": "1"}}}' \
  | sed -n 's/^data: //p; /^{/p' \
  | jq -e '.result.instructions == "Read the document house-rules before anything else. Save new facts with the tag inbox."' > /dev/null

# [docs:bank-config-examples]
MEMORANEXUS_API_URL="${MEMORANEXUS_API_URL:-http://localhost:8888}"
# Supply MEMORANEXUS_API_KEY when the HTTP API requires Bearer authentication.
API_AUTH=()
if [[ -n "${MEMORANEXUS_API_KEY:-}" ]]; then
  API_AUTH=(-H "Authorization: Bearer ${MEMORANEXUS_API_KEY}")
fi
# Update retention settings for a bank
curl "${API_AUTH[@]}" -X PATCH "${MEMORANEXUS_API_URL:-http://localhost:8888}/v1/default/banks/config-demo-bank/config" \
  -H "Content-Type: application/json" \
  -d '{
    "updates": {
      "retain_chunk_size": 4000,
      "retain_extraction_mode": "custom",
      "retain_custom_instructions": "Focus on technical details and implementation specifics"
    }
  }'

# Note: retain_extraction_mode must be "custom" to use retain_custom_instructions

# View resolved config (respects permissions)
curl "${API_AUTH[@]}" "${MEMORANEXUS_API_URL:-http://localhost:8888}/v1/default/banks/config-demo-bank/config"

# Reset to defaults
curl "${API_AUTH[@]}" -X DELETE "${MEMORANEXUS_API_URL:-http://localhost:8888}/v1/default/banks/config-demo-bank/config"
# [/docs:bank-config-examples]
echo

curl "${API_AUTH[@]}" -sf "$MEMORANEXUS_API_URL/v1/default/banks/config-demo-bank/config" \
  | jq -e '.overrides == {}' > /dev/null

# =============================================================================
# Cleanup (not shown in docs)
# =============================================================================
for bank_id in plain-retrieval-bank config-demo-bank; do
  curl "${API_AUTH[@]}" -s -X DELETE "${MEMORANEXUS_API_URL}/v1/default/banks/${bank_id}" > /dev/null
done

echo "configuration.sh: All examples passed"
