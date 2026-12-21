#!/bin/bash

# Guard is outside documentation snippets: these examples may delete fixed resources.
if [ "${MEMORANEXUS_DOCS_DISPOSABLE_SERVER:-}" != "1" ]; then
  printf '%s\n' 'Documentation examples may overwrite or delete data and files. Use a disposable server, database, and working directory; then set MEMORANEXUS_DOCS_DISPOSABLE_SERVER=1.' >&2
  exit 2
fi
# Memories API examples for MemoraNexus CLI — read, list, and curate memory units.
# Run: bash examples/api/memories.sh

set -eo pipefail

# CLI and curl must use the same explicit target and optional HTTP credential.
# A URL in the environment takes precedence over CLI profiles and config files.
MEMORANEXUS_API_URL="${MEMORANEXUS_API_URL:-http://localhost:8888}"
MEMORANEXUS_API_URL="${MEMORANEXUS_API_URL%/}"
export MEMORANEXUS_API_URL
MEMORANEXUS_URL="$MEMORANEXUS_API_URL"
API_AUTH=()
if [[ -n "${MEMORANEXUS_API_KEY:-}" ]]; then
  export MEMORANEXUS_API_KEY
  API_AUTH=(-H "Authorization: Bearer ${MEMORANEXUS_API_KEY}")
else
  # Avoid an empty CLI Bearer header; with an explicit URL it won't fall back to a profile key.
  unset MEMORANEXUS_API_KEY
fi
BANK_ID="memories-demo-bank"

# =============================================================================
# Setup (not shown in docs)
# =============================================================================
memoranexus bank create "$BANK_ID" --name "Memories Demo"
memoranexus memory retain "$BANK_ID" "The assistant visited Paris in 2023."
memoranexus memory retain "$BANK_ID" "The deploy server srv-04 runs PostgreSQL 14."
sleep 3

# =============================================================================
# Doc Examples
# =============================================================================

# [docs:list-memories]
# List active memory units (pass state=invalidated to list the archive)
memoranexus memory list "$BANK_ID"

# Filter to only the invalidated facts (e.g. to review duplicates)
curl "${API_AUTH[@]}" -fsS "$MEMORANEXUS_URL/v1/default/banks/$BANK_ID/memories/list?state=invalidated"
# [/docs:list-memories]

# Pick a raw fact (world/experience) to curate below.
MEMORY_ID=$(memoranexus memory list "$BANK_ID" -o json | python3 -c "import sys,json; items=json.load(sys.stdin).get('items',[]); print(next((u['id'] for u in items if u['fact_type'] in ('world','experience')), ''))")

if [ -n "$MEMORY_ID" ]; then
  # [docs:get-memory]
  # Fetch a single memory unit (metadata, entities, dates, state)
  curl "${API_AUTH[@]}" -fsS "$MEMORANEXUS_URL/v1/default/banks/$BANK_ID/memories/$MEMORY_ID"
  # [/docs:get-memory]

  # [docs:get-memories]
  # Fetch several memory units by ID in one request (up to 100), keyed by ID;
  # IDs that do not exist or that you cannot read come back in "missing"
  memoranexus memory get-many "$BANK_ID" "$MEMORY_ID" -o json
  # [/docs:get-memories]

  # [docs:edit-memory]
  # Correct the fact's text. Re-embeds, drops derived observations/links,
  # may queue graph maintenance and enabled consolidation; check completion.
  curl "${API_AUTH[@]}" -fsS -X PATCH "$MEMORANEXUS_URL/v1/default/banks/$BANK_ID/memories/$MEMORY_ID" \
    -H "Content-Type: application/json" \
    -d '{"text": "The user visited Paris in 2023.", "reason": "wrong subject"}'
  # [/docs:edit-memory]

  # [docs:edit-memory-fields]
  # Correct dates, fact type, and entities in one call. "" clears a field;
  # entities replaces the set ([] detaches all); omit to leave unchanged.
  # resolve_entities false keeps the entity names you wrote from being matched
  # onto a similar entity that already exists.
  curl "${API_AUTH[@]}" -fsS -X PATCH "$MEMORANEXUS_URL/v1/default/banks/$BANK_ID/memories/$MEMORY_ID" \
    -H "Content-Type: application/json" \
    -d '{"occurred_start": "2023-06-01", "fact_type": "experience", "entities": ["Alice", "Paris"], "resolve_entities": false}'
  # [/docs:edit-memory-fields]

  # [docs:invalidate-memory]
  # Soft-retire a fact: removed from recall/consolidation/graph, links pruned,
  # dependent observations and their history may be removed; the fact is archived.
  curl "${API_AUTH[@]}" -fsS -X PATCH "$MEMORANEXUS_URL/v1/default/banks/$BANK_ID/memories/$MEMORY_ID" \
    -H "Content-Type: application/json" \
    -d '{"state": "invalidated", "reason": "server decommissioned 2026-06-01"}'
  # [/docs:invalidate-memory]

  # [docs:restore-memory]
  # Restore a previously invalidated fact.
  curl "${API_AUTH[@]}" -fsS -X PATCH "$MEMORANEXUS_URL/v1/default/banks/$BANK_ID/memories/$MEMORY_ID" \
    -H "Content-Type: application/json" \
    -d '{"state": "valid"}'
  # [/docs:restore-memory]

  # [docs:invalidate-memories]
  # Retire many facts in one call (up to 1000 ids). Each id gets a status:
  # invalidated, already_invalidated, not_found or not_curatable.
  curl -s -X POST "$MEMORANEXUS_URL/v1/default/banks/$BANK_ID/memories/invalidate" \
    -H "Content-Type: application/json" \
    -d "{\"memory_ids\": [\"$MEMORY_ID\"], \"reason\": \"duplicate\"}"
  # [/docs:invalidate-memories]
fi

# An observation (derived) exposes how it evolved as sources arrived.
OBSERVATION_ID=$(memoranexus memory list "$BANK_ID" -o json | python3 -c "import sys,json; items=json.load(sys.stdin).get('items',[]); print(next((u['id'] for u in items if u['fact_type']=='observation'), ''))")
if [ -n "$OBSERVATION_ID" ]; then
  # [docs:observation-history]
  # Get the refresh history of a derived observation
  curl "${API_AUTH[@]}" -fsS "$MEMORANEXUS_URL/v1/default/banks/$BANK_ID/memories/$OBSERVATION_ID/history"
  # [/docs:observation-history]
fi

# =============================================================================
# Cleanup (not shown in docs)
# =============================================================================
curl "${API_AUTH[@]}" -fsS -X DELETE "$MEMORANEXUS_URL/v1/default/banks/$BANK_ID" > /dev/null

echo "memories.sh: All examples passed"
