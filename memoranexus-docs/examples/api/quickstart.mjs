#!/usr/bin/env node
/**
 * Quickstart examples for MemoraNexus API (Node.js)
 * Run: node examples/api/quickstart.mjs
 */

// =============================================================================
// Doc Examples
// =============================================================================

// [docs:quickstart-full]
import { randomUUID } from 'node:crypto';
import { MemoraNexusClient } from 'memoranexus-sdk';

const apiUrl = process.env.MEMORANEXUS_API_URL || 'http://localhost:8888';
const bankId = `quickstart-node-${randomUUID().replaceAll('-', '')}`;
console.log(`Example bank: ${bankId}`);
const client = new MemoraNexusClient({
    baseUrl: apiUrl,
    apiKey: process.env.MEMORANEXUS_API_KEY || undefined,
});
await client.createBank(bankId, { name: 'Quickstart example' });

// Retain: Store information
await client.retain(bankId, 'Alice works at Google as a software engineer');

// Recall: Search memories
await client.recall(bankId, 'What does Alice do?');

// Reflect: Generate response
await client.reflect(bankId, 'Tell me about Alice');
// [/docs:quickstart-full]


console.log(`quickstart.mjs: All examples passed; example bank: ${bankId}`);
