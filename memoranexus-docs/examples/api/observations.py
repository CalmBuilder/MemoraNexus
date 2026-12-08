#!/usr/bin/env python3
"""
Observations (consolidation) examples for MemoraNexus.
Run: python examples/api/observations.py
"""

# Guard is outside documentation snippets: these examples may delete fixed resources.
import os as _docs_example_guard_os
import sys as _docs_example_guard_sys
if _docs_example_guard_os.environ.get('MEMORANEXUS_DOCS_DISPOSABLE_SERVER') != '1':
    print('Documentation examples may overwrite or delete data and files. Use a disposable server, database, and working directory; then set MEMORANEXUS_DOCS_DISPOSABLE_SERVER=1.', file=_docs_example_guard_sys.stderr)
    raise SystemExit(2)
import asyncio
import os

from memoranexus_client import MemoraNexus
from memoranexus_client_api.models.consolidation_request import ConsolidationRequest
from memoranexus_client_api.models.update_document_observation_scopes import UpdateDocumentObservationScopes
from memoranexus_client_api.models.update_document_request import UpdateDocumentRequest

MEMORANEXUS_URL = os.getenv("MEMORANEXUS_API_URL", "http://localhost:8888")
BANK_ID = "observations-demo-bank"


async def main():
    # =========================================================================
    # Setup (not shown in docs)
    # =========================================================================
    client = MemoraNexus(base_url=MEMORANEXUS_URL)
    await client.acreate_bank(bank_id=BANK_ID)
    await client.aretain(bank_id=BANK_ID, content="Alice prefers dark mode.", tags=["user:alice"])
    await client.aretain(bank_id=BANK_ID, content="The engineering team ships on Fridays.", tags=["team:engineering"])
    await client.aretain(
        bank_id=BANK_ID, content="Alice asked for shorter answers.", document_id="session-123", tags=["session:123"]
    )

    # =========================================================================
    # Doc Examples
    # =========================================================================

    # [docs:targeted-consolidation]
    # Consolidate only memories tagged with user:alice
    await client.banks.trigger_consolidation(
        bank_id=BANK_ID,
        consolidation_request=ConsolidationRequest(observation_scopes=[["user:alice"]]),
    )

    # Consolidate memories for alice OR the engineering team
    await client.banks.trigger_consolidation(
        bank_id=BANK_ID,
        consolidation_request=ConsolidationRequest(
            observation_scopes=[["user:alice"], ["team:engineering"]]
        ),
    )
    # [/docs:targeted-consolidation]

    # [docs:change-document-scopes]
    # Move a document retained under its session tag to the shared scope
    await client.documents.update_document(
        bank_id=BANK_ID,
        document_id="session-123",
        update_document_request=UpdateDocumentRequest(
            observation_scopes=UpdateDocumentObservationScopes(actual_instance="shared")
        ),
    )
    # [/docs:change-document-scopes]

    # [docs:clear-observations]
    # Clear all observations for a bank
    await client.banks.clear_observations(bank_id=BANK_ID)
    # [/docs:clear-observations]

    # =========================================================================
    # Cleanup (not shown in docs)
    # =========================================================================
    await client.adelete_bank(bank_id=BANK_ID)
    await client.aclose()
    print("observations.py: All examples passed")


asyncio.run(main())
