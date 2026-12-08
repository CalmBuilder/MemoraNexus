#!/usr/bin/env node

// Guard is outside documentation snippets: these examples may delete fixed resources.
if (process.env.MEMORANEXUS_DOCS_DISPOSABLE_SERVER !== '1') {
  console.error("Documentation examples may overwrite or delete data and files. Use a disposable server, database, and working directory; then set MEMORANEXUS_DOCS_DISPOSABLE_SERVER=1.");
  process.exit(2);
}
/**
 * Operations API examples for MemoraNexus (Node.js)
 * Run: node examples/api/operations.mjs
 */
import { MemoraNexusClient, sdk, createClient, createConfig } from 'memoranexus-sdk';

const MEMORANEXUS_URL = process.env.MEMORANEXUS_API_URL || 'http://localhost:8888';

// =============================================================================
// Setup (not shown in docs)
// =============================================================================
const client = new MemoraNexusClient({ baseUrl: MEMORANEXUS_URL });
const apiClient = createClient(createConfig({ baseUrl: MEMORANEXUS_URL }));

// Make sure the bank exists: listing operations for a bank nobody created is a 404 (#4442).
// memory-banks.mjs runs before this file and deletes 'my-bank' in its cleanup, so this file
// cannot assume an earlier example left one behind.
await client.createBank('my-bank', {});

// =============================================================================
// Doc Examples
// =============================================================================

// [docs:operations-list]
// List recent operations for a bank (default: 20 most recent).
const { data: recent } = await sdk.listOperations({
    client: apiClient,
    path: { bank_id: 'my-bank' },
});
for (const op of recent.operations) {
    console.log(op.id, op.task_type, op.status);
}

// Filter by status and type.
const { data: pendingRecompute } = await sdk.listOperations({
    client: apiClient,
    path: { bank_id: 'my-bank' },
    query: { status: 'pending', type: 'graph_maintenance' },
});

// Hide batch_retain parent rows (show only individual child retain jobs).
const { data: flat } = await sdk.listOperations({
    client: apiClient,
    path: { bank_id: 'my-bank' },
    query: { exclude_parents: true },
});
// [/docs:operations-list]


// [docs:operations-get]
const { data: status } = await sdk.getOperationStatus({
    client: apiClient,
    path: { bank_id: 'my-bank', operation_id: '550e8400-e29b-41d4-a716-446655440000' },
});
console.log(status.status, status.error_message);

// Include the submission payload (can be large for retain batches).
const { data: detailed } = await sdk.getOperationStatus({
    client: apiClient,
    path: { bank_id: 'my-bank', operation_id: '550e8400-e29b-41d4-a716-446655440000' },
    query: { include_payload: true },
});
// [/docs:operations-get]


// [docs:operations-cancel]
// Cancel a pending or processing operation; cancellation is cooperative.
// Returns 409 if it has already reached a terminal state.
await sdk.cancelOperation({
    client: apiClient,
    path: { bank_id: 'my-bank', operation_id: '550e8400-e29b-41d4-a716-446655440000' },
});
// [/docs:operations-cancel]


// [docs:operations-retry]
// Re-queue a failed/cancelled operation, or clear a future pending retry time.
// A state without eligible retryable work returns 409.
await sdk.retryOperation({
    client: apiClient,
    path: { bank_id: 'my-bank', operation_id: '550e8400-e29b-41d4-a716-446655440000' },
});
// [/docs:operations-retry]


// [docs:operations-async-retain]
// Submit a large batch asynchronously — the call returns immediately with an
// operation_id you can poll.
const submission = await client.retainBatch('my-bank', [
    { content: 'Alice joined Google in 2023' },
    { content: 'Bob prefers Python over JavaScript' },
], { async: true });
const operationId = submission.operation_id;

while (true) {
    const { data: s } = await sdk.getOperationStatus({
        client: apiClient,
        path: { bank_id: 'my-bank', operation_id: operationId },
    });
    if (['completed', 'failed', 'cancelled'].includes(s.status)) {
        console.log(`finished: ${s.status}`);
        break;
    }
    await new Promise((r) => setTimeout(r, 2000));
}
// [/docs:operations-async-retain]
