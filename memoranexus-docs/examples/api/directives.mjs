#!/usr/bin/env node

// Guard is outside documentation snippets: these examples may delete fixed resources.
if (process.env.MEMORANEXUS_DOCS_DISPOSABLE_SERVER !== '1') {
  console.error("Documentation examples may overwrite or delete data and files. Use a disposable server, database, and working directory; then set MEMORANEXUS_DOCS_DISPOSABLE_SERVER=1.");
  process.exit(2);
}
/**
 * Directives API examples for MemoraNexus (Node.js)
 * Run: node examples/api/directives.mjs
 */
import { MemoraNexusClient } from 'memoranexus-sdk';

const MEMORANEXUS_URL = process.env.MEMORANEXUS_API_URL || 'http://localhost:8888';
const BANK_ID = 'directives-example-bank';

// =============================================================================
// Setup (not shown in docs)
// =============================================================================
const client = new MemoraNexusClient({ baseUrl: MEMORANEXUS_URL });
await client.createBank(BANK_ID, { name: 'Test Bank' });

// =============================================================================
// Doc Examples
// =============================================================================

// [docs:create-directive]
// Create a directive (hard rule for reflect)
const directive = await client.createDirective(
    BANK_ID,
    'Formal Language',
    'Always respond in formal English, avoiding slang and colloquialisms.'
);

console.log(`Created directive: ${directive.id}`);
// [/docs:create-directive]

const directiveId = directive.id;

// [docs:list-directives]
// List all directives in a bank
const directives = await client.listDirectives(BANK_ID);

for (const d of directives.items) {
    console.log(`- ${d.name}: ${d.content.slice(0, 50)}...`);
}
// [/docs:list-directives]

// [docs:update-directive]
// Update a directive (e.g., disable without deleting)
const updated = await client.updateDirective(BANK_ID, directiveId, {
    isActive: false
});

console.log(`Directive active: ${updated.is_active}`);
// [/docs:update-directive]

// [docs:delete-directive]
// Delete a directive
await client.deleteDirective(BANK_ID, directiveId);
// [/docs:delete-directive]

// =============================================================================
// Cleanup (not shown in docs)
// =============================================================================
await client.deleteBank(BANK_ID);

console.log('directives.mjs: All examples passed');
