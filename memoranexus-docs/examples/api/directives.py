#!/usr/bin/env python3
"""
Directives API examples for MemoraNexus.
Run: python examples/api/directives.py
"""

# Guard is outside documentation snippets: these examples may delete fixed resources.
import os as _docs_example_guard_os
import sys as _docs_example_guard_sys
if _docs_example_guard_os.environ.get('MEMORANEXUS_DOCS_DISPOSABLE_SERVER') != '1':
    print('Documentation examples may overwrite or delete data and files. Use a disposable server, database, and working directory; then set MEMORANEXUS_DOCS_DISPOSABLE_SERVER=1.', file=_docs_example_guard_sys.stderr)
    raise SystemExit(2)
import os

MEMORANEXUS_URL = os.getenv("MEMORANEXUS_API_URL", "http://localhost:8888")
BANK_ID = "directives-example-bank"

# =============================================================================
# Setup (not shown in docs)
# =============================================================================
from memoranexus_client import MemoraNexus

client = MemoraNexus(base_url=MEMORANEXUS_URL)

# Create a test bank
client.create_bank(bank_id=BANK_ID, name="Test Bank")

# =============================================================================
# Doc Examples
# =============================================================================

# [docs:create-directive]
# Create a directive (hard rule for reflect)
directive = client.create_directive(
    bank_id=BANK_ID,
    name="Formal Language",
    content="Always respond in formal English, avoiding slang and colloquialisms."
)

print(f"Created directive: {directive.id}")
# [/docs:create-directive]

directive_id = directive.id

# [docs:list-directives]
# List all directives in a bank
directives = client.list_directives(bank_id=BANK_ID)

for d in directives.items:
    print(f"- {d.name}: {d.content[:50]}...")
# [/docs:list-directives]

# [docs:update-directive]
# Update a directive (e.g., disable without deleting)
updated = client.update_directive(
    bank_id=BANK_ID,
    directive_id=directive_id,
    is_active=False
)

print(f"Directive active: {updated.is_active}")
# [/docs:update-directive]

# [docs:delete-directive]
# Delete a directive
client.delete_directive(
    bank_id=BANK_ID,
    directive_id=directive_id
)
# [/docs:delete-directive]

# =============================================================================
# Cleanup (not shown in docs)
# =============================================================================
client.delete_bank(bank_id=BANK_ID)

print("directives.py: All examples passed")
