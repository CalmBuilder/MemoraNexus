#!/usr/bin/env python3
"""
Bank Templates API examples for MemoraNexus.
Run: python examples/api/bank-templates.py
"""

# Guard is outside documentation snippets: these examples may delete fixed resources.
import os as _docs_example_guard_os
import sys as _docs_example_guard_sys
if _docs_example_guard_os.environ.get('MEMORANEXUS_DOCS_DISPOSABLE_SERVER') != '1':
    print('Documentation examples may overwrite or delete data and files. Use a disposable server, database, and working directory; then set MEMORANEXUS_DOCS_DISPOSABLE_SERVER=1.', file=_docs_example_guard_sys.stderr)
    raise SystemExit(2)
import json
import os

import requests

MEMORANEXUS_URL = os.getenv("MEMORANEXUS_API_URL", "http://localhost:8888")

# =============================================================================
# Doc Examples
# =============================================================================

# [docs:import-template]
template = {
    "version": "1",
    "bank": {
        "retain_mission": "Extract customer issues, resolutions, and sentiment.",
        "enable_observations": True,
        "observations_mission": "Track recurring customer pain points.",
    },
    "mental_models": [
        {
            "id": "sentiment-overview",
            "name": "Customer Sentiment Overview",
            "source_query": "What is the overall sentiment trend?",
            "trigger": {"refresh_after_consolidation": True},
        }
    ],
    "directives": [
        {
            "name": "Acknowledge frustration",
            "content": "Always acknowledge frustration before offering solutions.",
            "priority": 10,
        }
    ],
}

response = requests.post(
    f"{MEMORANEXUS_URL}/v1/default/banks/my-bank/import",
    json=template,
)
result = response.json()
print(f"Config applied: {result['config_applied']}")
print(f"Mental models created: {result['mental_models_created']}")
print(f"Directives created: {result['directives_created']}")
# [/docs:import-template]


# [docs:import-dry-run]
response = requests.post(
    f"{MEMORANEXUS_URL}/v1/default/banks/my-bank/import",
    params={"dry_run": "true"},
    json=template,
)
result = response.json()
print(f"Dry run: {result['dry_run']}")
print(f"Would apply config: {result['config_applied']}")
# [/docs:import-dry-run]


# [docs:export-template]
response = requests.get(
    f"{MEMORANEXUS_URL}/v1/default/banks/my-bank/export"
)
exported = response.json()
print(json.dumps(exported, indent=2))
# [/docs:export-template]


# [docs:export-reimport]
# Export from source bank
response = requests.get(
    f"{MEMORANEXUS_URL}/v1/default/banks/source-bank/export"
)
exported = response.json()

# Import into a new bank
response = requests.post(
    f"{MEMORANEXUS_URL}/v1/default/banks/new-bank/import",
    json=exported,
)
# [/docs:export-reimport]


# [docs:get-schema]
response = requests.get(
    f"{MEMORANEXUS_URL}/v1/bank-template-schema"
)
schema = response.json()
print(json.dumps(schema, indent=2))
# [/docs:get-schema]
