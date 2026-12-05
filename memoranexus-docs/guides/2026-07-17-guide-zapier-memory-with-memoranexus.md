---
title: "Guide: Add Zapier Memory with MemoraNexus"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, zapier, automation, memory]
description: "Add Zapier memory with MemoraNexus using the MemoraNexus Zapier app, so your Zaps can retain, recall, and reflect on long-term memory across 7,000+ apps."
image: /img/guides/guide-zapier-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


![Guide: Add Zapier Memory with MemoraNexus](/img/guides/guide-zapier-memory-with-memoranexus.svg)

If you want **Zapier memory with MemoraNexus**, the setup is the MemoraNexus Zapier app. It adds three actions — Retain, Recall, and Reflect — plus instant triggers that start a Zap when a memory event fires. That gives your Zaps long-term memory instead of leaving every automation stateless, so context can flow between MemoraNexus and the thousands of apps Zapier connects.

This is a good fit for Zapier because Zapier already wires together Gmail, Slack, Sheets, HubSpot, Notion, forms, and thousands more. On their own those Zaps forget everything between runs. With MemoraNexus steps you can store what happens, search prior history before an AI step, get a grounded answer inside the Zap, and even kick off a new Zap the moment a memory operation completes.

This guide walks through connecting your MemoraNexus account in Zapier, using the Retain, Recall, and Reflect actions, wiring up the memory-event triggers, and a quick verification flow so you can confirm memory is actually being used. Keep the [docs home](/) and the [quickstart guide](/developer/api/quickstart) nearby while you work.

<!-- truncate -->

> **Quick answer**
>
> 1. Start a server you operate and configure appropriate access controls. Obtain a token from its operator only if required.
> 2. Connect a reachable server endpoint. Publication and end-to-end compatibility of the native Zapier app have not been verified.
> 3. Use the **Retain** action to store content in a memory bank.
> 4. Use the **Recall** or **Reflect** action to search that bank before an AI step.
> 5. Verify that a later Zap surfaces what an earlier one stored.

## Prerequisites

Before you start, make sure you have:

- A Zapier account
- A reachable MemoraNexus server you operate
- A bearer token from your server operator if your deployment requires authentication

## Step 1: Get a MemoraNexus API key

Start a server you operate. No managed signup or key service is configured; obtain a token from your server operator only if authentication is enabled.

If you self-host and run without authentication, you can skip the key — the connection can be made with a blank key.

## Step 2: Connect MemoraNexus in Zapier

In Zapier, add a MemoraNexus step and connect your account. The connection asks for two fields:

- **API Key** — a bearer token supplied by your server operator if authentication is required.
- **API URL** — a server address reachable from Zapier. Hosted Zapier cannot reach your own computer through `localhost`; configure HTTPS and access controls before exposure.

Once connected, every MemoraNexus step exposes a **Bank** field as a dynamic dropdown. You can pick an existing bank or type a new bank id — banks are created on first use.

## Step 3: Retain content into a bank

The **Retain** action stores content in a memory bank. MemoraNexus extracts facts asynchronously after the call returns.

| Field     | Description                                                           |
| --------- | --------------------------------------------------------------------- |
| Bank      | Memory bank to store in (dynamic dropdown; auto-created on first use) |
| Content   | Free text to retain                                                   |
| Context   | Optional context for the content                                      |
| Tags      | Comma-separated tags                                                  |
| Timestamp | When the content occurred (defaults to now)                           |

A typical use is a trigger that fires on some completed event — a closed ticket, a form submission, a call summary — feeding its text into **Retain** so it becomes part of the bank.

## Step 4: Recall or Reflect before an AI step

To pull context back out, use one of two search actions.

**Recall** searches a bank for memories relevant to a query and returns the matches:

| Field             | Description            |
| ----------------- | ---------------------- |
| Bank              | Memory bank to search  |
| Query             | Natural-language query |
| Budget            | `low` / `mid` / `high` |
| Tags / Tags Match | Optional tag filter    |

**Reflect** returns a single LLM-synthesized answer grounded in the bank's memories:

| Field  | Description            |
| ------ | ---------------------- |
| Bank   | Memory bank            |
| Query  | Question to answer     |
| Budget | `low` / `mid` / `high` |

Place a **Recall** step before an AI step so the model sees prior history, or use **Reflect** when you want a ready-made grounded answer inside the Zap. For lower-level behavior, read [MemoraNexus's recall API](/developer/api/recall) and [MemoraNexus's retain API](/developer/api/retain).

## Step 5: Trigger Zaps from memory events

The source defines two instant triggers (REST Hooks). Integration compatibility has not been verified, and `memory_defense.triggered` is not exposed as a Zapier trigger:

| Trigger                      | Fires when                                                    |
| ---------------------------- | ------------------------------------------------------------- |
| **Retain Completed**         | An asynchronous retain finishes processing                    |
| **Consolidation Completed**  | Memory consolidation synthesizes observations / mental models |

These let you start a Zap the moment memory work finishes — for example, format the new observations from a **Consolidation Completed** trigger and post them to Slack so the team sees what the agent learned.

## What you get

Together these pieces make memory a first-class part of your automations:

- **Retain** every closed ticket, form submission, or call summary into a memory bank
- **Recall** relevant context before an AI step so the model sees prior history
- **Reflect** to get a synthesized, memory-grounded answer right inside a Zap
- **Trigger** a Zap the moment a memory operation completes

Because the **Bank** field is shared across actions and triggers, everything that reads and writes the same bank draws from the same memory.

## Verify that memory is working

A good test sequence is:

1. build a Zap with a **Retain** step that stores a distinctive piece of content into a test bank
2. run the Zap so the content is retained
3. build a second Zap with a **Recall** (or **Reflect**) step pointed at the same bank
4. query for the earlier content
5. confirm the recalled result surfaces what the first Zap stored

For example, retain a note that a specific customer prefers email over phone, then in a later Zap recall "how does this customer prefer to be contacted?" If the recalled memory surfaces the earlier note, the setup is working.

## Common mistakes

### Using different banks for retain and recall

Retain and recall must point at the same **Bank** to see the same memories. If you type slightly different bank ids, the recall Zap will look empty.

### Testing recall too early

Retain extracts facts asynchronously after the call returns. If you check recall immediately, the content may not be fully processed yet — wait for retain to finish, or trigger off **Retain Completed**.

### Leaving the API URL on Cloud for a self-hosted instance

Point the URL at your own reachable server, and leave the API Key blank only if that deployment runs without authentication.

### Expecting triggers on a fully air-gapped instance

Triggers rely on your MemoraNexus instance making an outbound POST to Zapier's webhook URL. Any instance with outbound internet works; a fully air-gapped one cannot deliver trigger events.

## FAQ

### Do I need MemoraNexus Cloud?

No. A self-hosted MemoraNexus server works too — point the connection's **API URL** at your instance, and leave the **API Key** blank if it runs without auth.

### Which apps can I connect memory to?

Any of the apps Zapier supports. Because the MemoraNexus steps are ordinary Zapier actions and triggers, they compose with the thousands of apps in the Zapier ecosystem.

### What is the difference between Recall and Reflect?

**Recall** returns the memories that match your query. **Reflect** returns a single LLM-synthesized answer grounded in the bank's memories. Use Recall to feed context into your own AI step; use Reflect when you want a ready-made grounded answer.

### How is memory scoped?

Per memory bank. The **Bank** field on every action and trigger selects which bank you read from or write to, and banks are created on first use.

## Next Steps

- Start and secure a server you operate
- Read the [full MemoraNexus docs](/)
- Follow the [quickstart guide](/developer/api/quickstart)
- Review [MemoraNexus's recall API](/developer/api/recall)
- Review [MemoraNexus's retain API](/developer/api/retain)
- Read the [Zapier integration docs](/sdks/integrations/zapier)
