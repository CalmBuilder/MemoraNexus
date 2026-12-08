#!/bin/bash

# Guard is outside documentation snippets: these examples may delete fixed resources.
if [ "${MEMORANEXUS_DOCS_DISPOSABLE_SERVER:-}" != "1" ]; then
  printf '%s\n' 'Documentation examples may overwrite or delete data and files. Use a disposable server, database, and working directory; then set MEMORANEXUS_DOCS_DISPOSABLE_SERVER=1.' >&2
  exit 2
fi
# Bank Templates API examples for MemoraNexus CLI
# Run: bash examples/api/bank-templates.sh

set -e

MEMORANEXUS_URL="${MEMORANEXUS_API_URL:-http://localhost:8888}"

# The export example writes template.json; keep it out of the directory the run started from
cd "$(mktemp -d)"

# =============================================================================
# Doc Examples
# =============================================================================

# [docs:import-template]
curl -X POST "$MEMORANEXUS_URL/v1/default/banks/my-bank/import" \
  -H "Content-Type: application/json" \
  -d '{
    "version": "1",
    "bank": {
      "retain_mission": "Extract customer issues, resolutions, and sentiment.",
      "enable_observations": true,
      "observations_mission": "Track recurring customer pain points."
    },
    "mental_models": [
      {
        "id": "sentiment-overview",
        "name": "Customer Sentiment Overview",
        "source_query": "What is the overall sentiment trend?",
        "trigger": { "refresh_after_consolidation": true }
      }
    ],
    "directives": [
      {
        "name": "Acknowledge frustration",
        "content": "Always acknowledge frustration before offering solutions.",
        "priority": 10
      }
    ]
  }'
# [/docs:import-template]

# [docs:import-dry-run]
curl -X POST "$MEMORANEXUS_URL/v1/default/banks/my-bank/import?dry_run=true" \
  -H "Content-Type: application/json" \
  -d '{"version": "1", "bank": {"retain_mission": "Dry run test."}}'
# [/docs:import-dry-run]

# [docs:export-template]
curl "$MEMORANEXUS_URL/v1/default/banks/my-bank/export"
# [/docs:export-template]

# [docs:export-reimport]
# Export from source bank
curl "$MEMORANEXUS_URL/v1/default/banks/source-bank/export" > template.json

# Import into a new bank
curl -X POST "$MEMORANEXUS_URL/v1/default/banks/new-bank/import" \
  -H "Content-Type: application/json" \
  -d @template.json
# [/docs:export-reimport]

# [docs:get-schema]
curl "$MEMORANEXUS_URL/v1/bank-template-schema"
# [/docs:get-schema]
