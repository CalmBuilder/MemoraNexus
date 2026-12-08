#!/usr/bin/env python3
"""
Operations API examples for MemoraNexus (async tracking).
Run: python examples/api/operations.py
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

MEMORANEXUS_URL = os.getenv("MEMORANEXUS_API_URL", "http://localhost:8888")

# =============================================================================
# Setup (not shown in docs)
# =============================================================================
client = MemoraNexus(base_url=MEMORANEXUS_URL)


async def main() -> None:
    # Seed a real pending operation so the per-id endpoints below have something
    # to act on. Staying on the async path (aretain_batch + retain_async=True)
    # keeps everything on one event loop — mixing the sync convenience methods
    # with the async operations API breaks the underlying HTTP client.
    seeded = await client.aretain_batch(
        bank_id="my-bank",
        items=[{"content": "Alice joined Google in 2023"}],
        retain_async=True,
    )
    seeded_id = seeded.operation_id

    # [docs:operations-list]
    # List recent operations for a bank (default: 20 most recent).
    result = await client.operations.list_operations("my-bank")
    for op in result.operations:
        print(op.id, op.task_type, op.status)

    # Filter by status and type.
    pending_recompute = await client.operations.list_operations(
        "my-bank", status="pending", type="graph_maintenance"
    )

    # Hide batch_retain parent rows (show only individual child retain jobs).
    flat = await client.operations.list_operations("my-bank", exclude_parents=True)
    # [/docs:operations-list]

    # [docs:operations-get]
    status = await client.operations.get_operation_status("my-bank", seeded_id)
    print(status.status, status.error_message)

    # Include the submission payload (can be large for retain batches).
    detailed = await client.operations.get_operation_status(
        "my-bank", seeded_id, include_payload=True
    )
    # [/docs:operations-get]

    # [docs:operations-cancel]
    # Cancel a pending or processing operation; cancellation is cooperative.
    # Returns 409 if it has already reached a terminal state.
    try:
        await client.operations.cancel_operation("my-bank", seeded_id)
    except Exception:
        # This example suppresses all errors; production code should handle each error.
        pass
    # [/docs:operations-cancel]

    # [docs:operations-retry]
    # Re-queue a failed/cancelled operation, or clear a future pending retry time.
    # A state without eligible retryable work returns 409.
    try:
        await client.operations.retry_operation("my-bank", seeded_id)
    except Exception:
        # This example suppresses all errors; production code should handle each error.
        pass
    # [/docs:operations-retry]

    # [docs:operations-async-retain]
    # Submit a batch asynchronously — the call returns immediately with an
    # operation_id you can poll.
    submission = await client.aretain_batch(
        bank_id="my-bank",
        items=[
            {"content": "Alice joined Google in 2023"},
            {"content": "Bob prefers Python over JavaScript"},
        ],
        retain_async=True,
    )
    op_id = submission.operation_id

    while True:
        s = await client.operations.get_operation_status("my-bank", op_id)
        if s.status in ("completed", "failed", "cancelled"):
            print(f"finished: {s.status}")
            break
        await asyncio.sleep(2)
    # [/docs:operations-async-retain]


asyncio.run(main())
