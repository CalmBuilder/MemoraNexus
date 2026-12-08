#!/usr/bin/env python3
"""
Configuration examples for MemoraNexus (per-call retain strategies).
Run: python examples/api/configuration.py
"""

# Guard is outside documentation snippets: these examples may delete fixed resources.
import os as _docs_example_guard_os
import sys as _docs_example_guard_sys
if _docs_example_guard_os.environ.get('MEMORANEXUS_DOCS_DISPOSABLE_SERVER') != '1':
    print('Documentation examples may overwrite or delete data and files. Use a disposable server, database, and working directory; then set MEMORANEXUS_DOCS_DISPOSABLE_SERVER=1.', file=_docs_example_guard_sys.stderr)
    raise SystemExit(2)
import os

from memoranexus_client import MemoraNexus

MEMORANEXUS_URL = os.getenv("MEMORANEXUS_API_URL", "http://localhost:8888")

# =============================================================================
# Setup (not shown in docs)
# =============================================================================
client = MemoraNexus(base_url=MEMORANEXUS_URL)
bank_id = "strategy-demo-bank"
client.create_bank(bank_id=bank_id)
client.update_bank_config(
    bank_id,
    retain_default_strategy="conversations",
    retain_strategies={
        "conversations": {
            "retain_extraction_mode": "concise",
            "retain_chunk_size": 3000,
            "retain_structured_chunk_size": 12000,
        },
        "documents": {
            "retain_extraction_mode": "chunks",
            "retain_chunk_size": 800,
            "entity_labels": None,
            "entities_allow_free_form": False,
        },
    },
)

# =============================================================================
# Doc Examples
# =============================================================================

# [docs:retain-strategy]
# Uses default strategy ("conversations")
client.retain_batch(bank_id, items=[{"content": "Alice joined the team today"}])

# Explicitly use document strategy
client.retain_batch(bank_id, items=[{"content": "...document text...", "strategy": "documents"}])
# [/docs:retain-strategy]

# =============================================================================
# Cleanup (not shown in docs)
# =============================================================================
client.delete_bank(bank_id)
client.close()

print("configuration.py: All examples passed")
