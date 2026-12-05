---
title: "Zapier Persistent Memory: Actions and Triggers"
authors: [benfrank241]
slug: "2026/06/25/zapier-persistent-memory"
date: 2026-06-25T13:00
tags: [memoranexus, zapier, integration, memory, agents, workflows, no-code, tutorial]
description: "The MemoraNexus app for Zapier adds persistent memory to any Zap: Retain, Recall, and Reflect actions, plus triggers that start Zaps from memory events."
image: /img/blog/zapier-persistent-memory-brand.png
hide_table_of_contents: true
---

> **Historical upstream material:** This article was adapted from the upstream project. Its performance figures, adoption claims, integrations and hosted features describe their original context and are not verified claims about this MemoraNexus deployment.

> **Historical service notice:** This article describes an upstream hosted offering. MemoraNexus has no configured managed cloud, hosted signup or hosted inference service. Use a server you operate; historical hosted-service and pricing instructions below are not current.


![Zapier Persistent Memory with MemoraNexus](/img/blog/zapier-persistent-memory-brand.svg)

[Zapier](https://zapier.com) connects the thousands of apps most teams already run on (8,000+ by Zapier's count): Slack, Gmail, HubSpot, Notion, Sheets, Airtable, OpenAI. You wire them together into Zaps, and a trigger in one app sets off actions in others. What no Zap carries is memory. Every run starts from zero, so the workflow that triaged a support ticket this morning has no idea it ran yesterday, and the LLM step in the middle of your Zap only knows what you stuffed into that one prompt.

The MemoraNexus app for Zapier closes that gap, and it does it in both directions. MemoraNexus shows up as **three actions** your Zaps can call (Retain, Recall, Reflect) and **two triggers** that can start a Zap when something happens in your agent memory (historical page unavailable). Memory becomes both a tool your automations use and an event source that sets them off.

<!-- truncate -->

## TL;DR

- No hosted MemoraNexus signup is configured. Use a server you operate and configure its endpoint and any required credentials.
- **Three actions:** Retain (store content), Recall (search a bank), Reflect (an LLM-synthesized, memory-grounded answer).
- The source defines two REST Hook triggers, Retain Completed and Consolidation Completed; the native integration has not been validated online for this release.
- The Bank field is a dynamic dropdown; type a new bank id and it's created on first use.
- Send a bearer token only when your server operator requires one; the default local server has no account authentication.

---

## Why Zapier Zaps Need Persistent Memory

A Zap is stateless by design. A trigger fires, data flows through a few action steps, the run ends, and nothing about it survives to the next run. That's exactly what you want for "new Stripe charge → add a row to Sheets." It's a real limitation for the workflows people increasingly build in Zapier:

- **Customer-facing Zaps** that should treat the same person consistently across runs, not reintroduce themselves every time.
- **AI steps** (the OpenAI or Anthropic action in the middle of a Zap) that would be far better with relevant prior context than with a single hand-written prompt.
- **Operational pipelines** where every run could be informed by every run before it.

Without memory, the LLM step in your Zap knows only what you cram into that one prompt. With memory, it gets a recall of what's relevant to the current input, built up across every prior run. That's the difference between a Zap that repeats and a workflow that compounds.

## What the MemoraNexus Zapier App Adds

The app installs as a single **MemoraNexus** app in Zapier, with actions and triggers you drop into Zaps like any other.

### Actions

**Retain** stores content into a memory bank (`POST /memories`). Put a Retain step anywhere a Zap produces something worth remembering: a closed ticket summary, a call transcript, a form submission. You hand it free text; MemoraNexus's retain pipeline asynchronously extracts structured facts, deduplicates against the bank, and updates the bank's mental models, without blocking the Zap.

**Recall** searches a bank with a natural-language query (`POST /memories/recall`). Put a Recall step before any action that benefits from context, most often right before an LLM step, and feed it the trigger data or the user's current message. It returns the most relevant memories.

**Reflect** goes one step further (`POST /reflect`): instead of raw memories, it returns an LLM-synthesized, memory-grounded answer. Use it when you want a direct answer ("what do we know about this account?") rather than a list of snippets to pass downstream.

| Action | Endpoint | Use it for |
|---|---|---|
| Retain | `POST /memories` | Store content worth remembering |
| Recall | `POST /memories/recall` | Fetch relevant memories before an LLM step |
| Reflect | `POST /reflect` | Get a synthesized, grounded answer |

### Triggers

This is what sets the Zapier app apart from a call-it-as-a-tool integration: MemoraNexus can *start* a Zap. Each trigger subscribes to MemoraNexus's webhook API (`POST /webhooks`) using Zapier's instant REST Hooks, and is torn down cleanly when you turn the Zap off (`DELETE /webhooks/{id}`).

**Historical hosted-service description; not configured for MemoraNexus:** One availability note up front: the webhook API the triggers depend on is an **enterprise feature on MemoraNexus Cloud** and isn't enabled by default; it's available out of the box on self-hosted instances. The three actions above need no special plan.

| Trigger | Event | Fires when |
|---|---|---|
| Retain Completed | `retain.completed` | A retain finishes processing and facts are live in the bank |
| Consolidation Completed | `consolidation.completed` | MemoraNexus consolidates a bank's memories |

So you can build Zaps the other way around: when a retain completes, post the new facts to Slack; when consolidation finishes, kick off a downstream report. The source does not expose `memory_defense.triggered` as a Zapier trigger. Memory stops being only a destination and becomes a source of events.

Every action and trigger has a **Bank** field rendered as a dynamic dropdown (populated from your existing banks). You can also type a new bank id; banks are created on first use.

## Authentication

The app uses API-key auth:

- **API Key**: send a bearer token only if your configured server requires one. A self-hosted server without authentication can leave it blank.
- **Historical hosted-service description; not configured for MemoraNexus:** **API URL**: defaults to MemoraNexus Cloud (`http://localhost:8888`); point it at your own instance (for example `http://localhost:8888`) for self-hosting.

**Historical hosted-service description; not configured for MemoraNexus:** Triggers work self-hosted, where the webhook API is available out of the box. (On MemoraNexus Cloud, webhooks are an enterprise feature and aren't enabled by default.) They rely on your instance making an *outbound* POST to Zapier's webhook URL, which works for any box with outbound internet; only fully air-gapped instances can't. Each trigger registers its webhook with a freshly generated HMAC secret and verifies the `X-MemoraNexus-Signature: sha256=<hmac>` header on every delivery, rejecting any payload whose signature doesn't match.

## A Few Zaps to Build

- **Support that learns.** Trigger on a closed Zendesk or Intercom ticket → Retain the resolution. On the next ticket from that customer, Recall before the LLM drafts a reply.
- **Sales context on tap.** After a Gong or Fireflies call, Retain the transcript. Before the next meeting, Reflect to get a synthesized brief on the account.
- **Memory-driven notifications** (trigger-based, so it needs the webhook API: self-hosted or Cloud enterprise). Use the Retain Completed trigger to post newly learned facts into a Slack channel, so the team sees what the system is learning.
- **Grounded form responses.** A Typeform submission triggers a Recall, an LLM step drafts a personalized reply, and an email action sends it.

## Setup

1. No hosted MemoraNexus signup is configured. Use a server you operate and configure its endpoint and any required credentials.
2. Obtain a token from your server operator only if authentication is required.
3. Configure the reachable server endpoint and any required token. Native Zapier app publication and compatibility have not been verified.
4. Pick a bank from the dropdown (or type a new id), and you're storing and recalling memory inside your Zaps.

## Frequently Asked Questions

**Does Zapier have built-in memory across runs?**
No. Each Zap run is stateless. Persistent memory across runs comes from a memory layer like MemoraNexus wired into the Zap.

**Can a memory event start a Zap?**
The source defines Retain Completed and Consolidation Completed REST Hook triggers. The native integration has not been verified online for this release.

**Does it work with self-hosted MemoraNexus?**
Yes. Set the API URL to your instance; if it runs without auth, leave the API key blank. Triggers work as long as your instance can make outbound requests to Zapier.

**What's the difference between Recall and Reflect?**
Recall returns the most relevant memories for a query; Reflect returns an LLM-synthesized answer grounded in those memories. Use Recall to feed a downstream step, Reflect when you want the answer directly.

## Further reading

- What is agent memory? (historical page unavailable): the foundational concepts behind recall, retention, and memory banks.
- Best AI agent memory systems (historical page unavailable): how the major agent memory frameworks compare.
- [The memory layer every n8n workflow was missing](/blog/2026/05/07/n8n-persistent-memory): the same idea for n8n's workflow engine.
