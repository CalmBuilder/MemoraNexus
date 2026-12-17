#!/bin/bash

# Guard is outside documentation snippets: these examples may delete fixed resources.
if [ "${MEMORANEXUS_DOCS_DISPOSABLE_SERVER:-}" != "1" ]; then
  printf '%s\n' 'Documentation examples may overwrite or delete data and files. Use a disposable server, database, and working directory; then set MEMORANEXUS_DOCS_DISPOSABLE_SERVER=1.' >&2
  exit 2
fi
# Reflect API examples for MemoraNexus CLI
# Run: bash examples/api/reflect.sh

set -e

MEMORANEXUS_URL="${MEMORANEXUS_API_URL:-http://localhost:8888}"

# =============================================================================
# Setup (not shown in docs)
# =============================================================================
memoranexus memory retain my-bank "Alice works at Google as a software engineer"
memoranexus memory retain my-bank "Alice has been working there for 5 years"

# =============================================================================
# Doc Examples
# =============================================================================

# [docs:reflect-basic]
memoranexus memory reflect my-bank "What do you know about Alice?"
# [/docs:reflect-basic]


# [docs:reflect-with-context]
memoranexus memory reflect my-bank "Should I learn Python?" --context "career advice"
# [/docs:reflect-with-context]


# [docs:reflect-with-params]
memoranexus memory reflect my-bank "Summarize my week" --budget high --max-tokens 8192
# [/docs:reflect-with-params]


# [docs:reflect-disposition]
memoranexus bank set-config my-bank \
  --disposition-skepticism 5 \
  --disposition-literalism 4 \
  --disposition-empathy 2
memoranexus memory reflect my-bank "Should I invest in crypto?"
# [/docs:reflect-disposition]


# [docs:reflect-sources]
memoranexus memory reflect my-bank "Tell me about Alice" --include-facts
# [/docs:reflect-sources]


# [docs:reflect-with-tags]
memoranexus memory reflect my-bank "What feedback did the user give?" \
  --tags "user:alice" --tags-match any_strict
# [/docs:reflect-with-tags]


# [docs:reflect-structured-output]
# Use a private temporary directory; the EXIT trap removes only this example file.
(
set -eu
schema_dir="$(mktemp -d)"
trap 'rm -f -- "$schema_dir/schema.json"; rmdir -- "$schema_dir"' EXIT

# Create a JSON schema file inside the temporary directory:
cat > "$schema_dir/schema.json" << 'EOF'
{
  "type": "object",
  "properties": {
    "recommendation": {"type": "string"},
    "confidence": {"type": "string", "enum": ["low", "medium", "high"]},
    "key_factors": {"type": "array", "items": {"type": "string"}}
  },
  "required": ["recommendation", "confidence", "key_factors"]
}
EOF

# Then use the --schema flag:
memoranexus memory reflect hiring-team \
  "Should we hire Alice for the ML team lead position?" \
  --schema "$schema_dir/schema.json"

# The subshell removes its temporary file on exit.
)
# [/docs:reflect-structured-output]


# [docs:reflect-abstain]
# Ask a question that may need no answer: with --abstain an empty text means memory has nothing to say.
memoranexus memory reflect my-bank \
  "Does my change go against a recorded decision about Alice's role? If so, say which, briefly." \
  --context "I am updating the team page to list Alice as a junior engineer." \
  --abstain
# [/docs:reflect-abstain]


# =============================================================================
# Cleanup (not shown in docs)
# =============================================================================
curl -s -X DELETE "${MEMORANEXUS_URL}/v1/default/banks/my-bank" > /dev/null

echo "reflect.sh: All examples passed"
