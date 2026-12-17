#!/usr/bin/env node

// Guard is outside documentation snippets: these examples may delete fixed resources.
if (process.env.MEMORANEXUS_DOCS_DISPOSABLE_SERVER !== '1') {
  console.error("Documentation examples may overwrite or delete data and files. Use a disposable server, database, and working directory; then set MEMORANEXUS_DOCS_DISPOSABLE_SERVER=1.");
  process.exit(2);
}
/**
 * Documents API examples for MemoraNexus (Node.js)
 * Run: node examples/api/documents.mjs
 */
import { MemoraNexusClient, sdk, createClient, createConfig } from 'memoranexus-sdk';

const MEMORANEXUS_URL = process.env.MEMORANEXUS_API_URL || 'http://localhost:8888';

// =============================================================================
// Setup (not shown in docs)
// =============================================================================
const client = new MemoraNexusClient({ baseUrl: MEMORANEXUS_URL });

// =============================================================================
// Doc Examples
// =============================================================================

// [docs:document-retain]
// Retain with document ID
await client.retain('my-bank', 'Alice presented the Q4 roadmap...', {
    document_id: 'meeting-2024-03-15'
});

// Batch retain for a document with different sections
await client.retainBatch('my-bank', [
    { content: 'Item 1: Product launch delayed to Q2', document_id: 'meeting-2024-03-15-section-1' },
    { content: 'Item 2: New hiring targets announced', document_id: 'meeting-2024-03-15-section-2' },
    { content: 'Item 3: Budget approved for ML team', document_id: 'meeting-2024-03-15-section-3' }
]);
// [/docs:document-retain]


// [docs:document-update]
// Original
await client.retain('my-bank', 'Project deadline: March 31', {
    document_id: 'project-plan'
});

// Update
await client.retain('my-bank', 'Project deadline: April 15 (extended)', {
    document_id: 'project-plan'
});
// [/docs:document-update]


// [docs:document-list]
// List all documents
const allDocs = await client.listDocuments('my-bank');
console.log(`Total documents: ${allDocs.total}`);

// Current implementation: search document ID or stored text; verify older versions
const { data: reportDocs } = await sdk.listDocuments({
    client: apiClient,
    path: { bank_id: 'my-bank' },
    query: { q: 'report' }
});

// Filter by tags — only docs tagged with "team-a" (untagged excluded)
const taggedDocs = await client.listDocuments('my-bank', { tags: ['team-a'], tagsMatch: 'any_strict' });

// Combine text search and tags
const { data: filtered } = await sdk.listDocuments({
    client: apiClient,
    path: { bank_id: 'my-bank' },
    query: { q: 'meeting', tags: ['team-a', 'team-b'], tags_match: 'all_strict' }
});

// Compound filter: tagged "team-a" OR "team-b", and NOT "archived"
const grouped = await client.listDocuments('my-bank', {
    tagGroups: [
        { or: [{ tags: ['team-a'] }, { tags: ['team-b'] }] },
        { not: { tags: ['archived'] } },
    ],
});

// Paginate
const page = await client.listDocuments('my-bank', { limit: 20, offset: 40 });
console.log(`Page items: ${page.items.length}`);
// [/docs:document-list]

const apiClient = createClient(createConfig({ baseUrl: MEMORANEXUS_URL }));


// [docs:document-get]
// Get document to expand context from recall results
const { data: doc, error } = await sdk.getDocument({
    client: apiClient,
    path: { bank_id: 'my-bank', document_id: 'meeting-2024-03-15-section-1' }
});

if (error) {
    throw new Error(`Failed to get document: ${JSON.stringify(error)}`);
}

console.log(`Document: ${doc.id}`);
console.log(`Original text: ${doc.original_text}`);
console.log(`Memory count: ${doc.memory_unit_count}`);
console.log(`Created: ${doc.created_at}`);
// [/docs:document-get]

// [docs:document-history]
// What each retain, fact edit and consolidation did to this document, newest first
const { data: history, error: historyError } = await sdk.getDocumentHistory({
    client: apiClient,
    path: { bank_id: 'my-bank', document_id: 'meeting-2024-03-15-section-1' },
    query: { limit: 50 }
});

if (historyError) {
    throw new Error(`Failed to get document history: ${JSON.stringify(historyError)}`);
}

for (const event of history.items) {
    console.log(`${event.created_at} ${event.kind}: removed ${event.observations_removed.ids.join(', ')}`);
}
// [/docs:document-history]


// [docs:document-update-tags]
// Fix tags on a document retained with the wrong scope
const { data: updateResult, error: updateError } = await sdk.updateDocument({
    client: apiClient,
    path: { bank_id: 'my-bank', document_id: 'meeting-2024-03-15-section-1' },
    body: { tags: ['team-a', 'team-b'] }
});

if (updateError) {
    throw new Error(`Failed to update tags: ${JSON.stringify(updateError)}`);
}

console.log(`Updated: ${updateResult.success}`);

// Remove all document tags; access still depends on authorization and tag matching
await sdk.updateDocument({
    client: apiClient,
    path: { bank_id: 'my-bank', document_id: 'meeting-2024-03-15-section-1' },
    body: { tags: [] }
});
// [/docs:document-update-tags]

// Start from two tags so the partial update below has one to remove and one to keep.
await sdk.updateDocument({
    client: apiClient,
    path: { bank_id: 'my-bank', document_id: 'meeting-2024-03-15-section-1' },
    body: { tags: ['team-a', 'team-b'] }
});


// [docs:document-update-tags-partial]
// Add one tag and remove another; every other tag stays
const { error: partialError } = await sdk.updateDocument({
    client: apiClient,
    path: { bank_id: 'my-bank', document_id: 'meeting-2024-03-15-section-1' },
    body: { add_tags: ['team-c'], remove_tags: ['team-a'] }
});

if (partialError) {
    throw new Error(`Failed to update tags: ${JSON.stringify(partialError)}`);
}
// [/docs:document-update-tags-partial]

const { data: partialDoc } = await sdk.getDocument({
    client: apiClient,
    path: { bank_id: 'my-bank', document_id: 'meeting-2024-03-15-section-1' }
});
if (JSON.stringify(partialDoc.tags) !== JSON.stringify(['team-b', 'team-c'])) {
    throw new Error(`Expected ["team-b","team-c"] after the partial update, got ${JSON.stringify(partialDoc.tags)}`);
}


// [docs:document-delete]
// Delete document and all its memories
const { data: deleteResult } = await sdk.deleteDocument({
    client: apiClient,
    path: { bank_id: 'my-bank', document_id: 'meeting-2024-03-15-section-1' }
});

console.log(`Deleted ${deleteResult.memory_units_deleted} memories`);
// [/docs:document-delete]


// [docs:document-bulk-delete]
// Preview: what deleting every "meeting-2024-03-15-section-*" document would remove
const { data: preview } = await sdk.deleteDocuments({
    client: apiClient,
    path: { bank_id: 'my-bank' },
    body: { id_prefix: 'meeting-2024-03-15-section-', dry_run: true }
});
console.log(`Would delete ${preview.counts.documents} documents, ${preview.counts.memory_units} memories`);

// Run it as one background operation
const { data: bulk } = await sdk.deleteDocuments({
    client: apiClient,
    path: { bank_id: 'my-bank' },
    body: { id_prefix: 'meeting-2024-03-15-section-' }
});
console.log(`Deleting in operation ${bulk.operation_id}`);
// [/docs:document-bulk-delete]

if (preview.counts.documents !== 2) {
    throw new Error(`expected 2 documents, got ${preview.counts.documents}`);
}


// =============================================================================
// Cleanup (not shown in docs)
// =============================================================================
await fetch(`${MEMORANEXUS_URL}/v1/default/banks/my-bank`, { method: 'DELETE' });

console.log('documents.mjs: All examples passed');
