---
title: "Guide: Add Obsidian Memory with MemoraNexus"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, obsidian, knowledge, memory]
description: "Add Obsidian memory with MemoraNexus by syncing your vault into a bank and chatting with an agent grounded on your notes, with every answer citing the note it came from."
image: /img/guides/guide-obsidian-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


![Guide: Add Obsidian Memory with MemoraNexus](/img/guides/guide-obsidian-memory-with-memoranexus.svg)

If you want **Obsidian memory with MemoraNexus**, the setup is the MemoraNexus plugin for Obsidian. It syncs your vault into a MemoraNexus bank and adds a chat panel whose answers are grounded on your notes — and cite them. That gives you an agent that actually knows your vault, instead of a plain text search that can't reason across notes or keep a running synthesis as your vault grows.

This is a good fit for Obsidian because your knowledge already lives there. Sync is one-way, Obsidian → MemoraNexus, so your vault stays canonical. Every answer cites the note it came from so you can fix things at the source, and chat conversations are not stored by default. Edit a note, and MemoraNexus reconverges on the next sync — MemoraNexus never becomes a second source of truth.

This guide walks through installing the plugin, pointing it at your MemoraNexus backend, understanding how vault sync and scoping work, and a quick verification flow so you can confirm chat is grounded on your notes. Keep the [docs home](/) and the [quickstart guide](/developer/api/quickstart) nearby while you work.

<!-- truncate -->

> **Quick answer**
>
> 1. Install the plugin via [BRAT](https://github.com/TfTHacker/obsidian42-brat) from the repo `DISTRIBUTION_SOURCE_NOT_CONFIGURED`, then enable it under **Settings → Community plugins**.
> 2. Open **Settings → MemoraNexus** and set the **API URL** and **API key** (Cloud), or point the API URL at your self-hosted server.
> 3. Run **Sync vault now** to ingest your notes as MemoraNexus documents.
> 4. Open the chat panel and ask a question — answers come back grounded, with citations.
> 5. Verify that an answer cites the note the fact actually lives in.

## Prerequisites

Before you start, make sure you have:

- Obsidian installed with an existing vault
- [BRAT](https://github.com/TfTHacker/obsidian42-brat) available to install beta plugins
- A reachable MemoraNexus server you operate

## Step 1: Install the plugin

While the plugin is in beta, install it via [BRAT](https://github.com/TfTHacker/obsidian42-brat). Add the repository `DISTRIBUTION_SOURCE_NOT_CONFIGURED` (distribution source not configured) — the dedicated plugin repo BRAT installs from — then enable it under **Settings → Community plugins**.

If you prefer to self-host MemoraNexus rather than use Cloud, run a local server:

```bash
pip install memoranexus-all
export MEMORANEXUS_API_LLM_API_KEY=your-openai-key
memoranexus-api
```

## Step 2: Point the plugin at MemoraNexus

Open **Settings → MemoraNexus** and configure the connection:

| Setting                   | Default                              | Description                                                                     |
| ------------------------- | ------------------------------------ | ------------------------------------------------------------------------------- |
| API URL                   | `http://localhost:8888` | MemoraNexus server (use `http://localhost:8888` for self-hosted)                  |
| API key                   | —                                    | MemoraNexus Cloud API key                                                         |
| Bank name                 | `obsidian`                           | Shared bank for all vaults (separated by `vault:` tags)                         |
| Include / exclude folders | —                                    | Limit which notes sync                                                          |
| Sync on edit              | on                                   | Re-ingest notes automatically as you edit                                       |
| Default chat depth        | low                                  | Reflect budget for chat answers                                                 |
| Remember conversations    | **off**                              | When on, chat turns are stored in MemoraNexus (creates memory outside your vault) |

For MemoraNexus Cloud, leave the API URL at its default and paste your API key. For a self-hosted server, set the API URL to `http://localhost:8888` (or wherever your server runs).

## Step 3: Sync your vault

Run the **Sync vault now** command to do a full reconcile — it ingests changed notes and prunes deleted ones. Two other commands are available:

- **Sync vault now** — full reconcile (ingest changed notes, prune deleted ones).
- **Ingest current note** — force-sync the active note.
- **Open chat** — open the grounded chat panel.

With **Sync on edit** left on, notes are re-ingested automatically as you edit, so you rarely need to sync by hand.

## How the plugin uses memory

The plugin works at the two points Obsidian exposes: your notes and a chat panel.

- **Sync (vault → MemoraNexus):** each note becomes a MemoraNexus document. Edits upsert, deletes remove, and a content hash means unchanged notes are skipped. A local index of note path to content hash means only changed notes are re-ingested.
- **Grounded chat (over the bank):** the side panel answers questions over your notes via Reflect, with collapsible citations you can click to open the source note, and a reasoning disclosure showing what each step queried.

Because sync is one-way, your vault stays the source of truth. Every answer cites its source note so you fix things at the source, and chat conversations are not stored by default — edit a note and MemoraNexus reconverges on the next sync.

For lower-level behavior, read [MemoraNexus's recall API](/developer/api/recall) and [MemoraNexus's retain API](/developer/api/retain).

## Implicit scoping

Every note is auto-tagged on ingest with its **vault**, **folder** (and sub-folders), and **created/updated dates**. You never think about scope until you recall — then filter by any combination via MemoraNexus's `tag_groups`. Multiple vaults share one bank and stay separable by their `vault:` tag.

Recall and reflect, from the UI or an API call, can filter by any combination of:

| Dimension            | Tag(s)                               |
| -------------------- | ------------------------------------ |
| Vault                | `vault:<name>`                       |
| Folder (+ ancestors) | `folder:Work`, `folder:Work/Clients` |
| Date                 | `created:2026-03`, `updated:2026-06` |

Your own frontmatter `tags` and `aliases` are carried through too. Because the chat panel and your external automations hit the same bank with the same tags, they see the same scoped view.

## Verify that memory is working

A good test sequence is:

1. run **Sync vault now** so your notes are ingested
2. open the chat panel
3. ask a question whose answer lives in a specific note
4. check that the answer comes back grounded and lists the note it used
5. click the citation to confirm it opens the correct source note

For example:

- ask about a decision or convention recorded in one of your notes
- confirm the cited note is the one that actually contains it

If the answer surfaces the fact and cites the right note, the setup is working.

## Common mistakes

### Expecting a two-way sync

Sync is one-way, Obsidian → MemoraNexus. Your vault is canonical, so fix things by editing the note, not in MemoraNexus.

### Not syncing before you chat

The chat panel answers over what has been ingested. Run **Sync vault now** (or leave **Sync on edit** on) so the bank reflects your current notes.

### Expecting stored conversations by default

**Remember conversations** is off by default. Turn it on only if you want chat turns stored in MemoraNexus — that creates memory outside your vault.

### Assuming vaults are isolated banks

Multiple vaults share one bank by default and stay separable by their `vault:` tag. Filter by `vault:<name>` when you want a single vault's view.

## FAQ

### Do I need MemoraNexus Cloud?

No. A self-hosted MemoraNexus server works too — install with `pip install memoranexus-all`, run `memoranexus-api`, and point the plugin's API URL at it (for example `http://localhost:8888`).

### Does MemoraNexus become a second copy of my notes?

No. Sync is one-way and your vault stays the source of truth. Every answer cites its note so you fix things at the source, and MemoraNexus reconverges on the next sync.

### How is my vault scoped?

Every note is auto-tagged with its vault, folder (and ancestors), and created/updated dates, so you can filter recall and reflect by any combination.

### Are my chat conversations stored?

Not by default. **Remember conversations** is off unless you turn it on.

## Next Steps

- Start and secure a server you operate
- Read the [full MemoraNexus docs](/)
- Follow the [quickstart guide](/developer/api/quickstart)
- Review [MemoraNexus's recall API](/developer/api/recall)
- Review [MemoraNexus's retain API](/developer/api/retain)
- Read the [Obsidian integration docs](/sdks/integrations/obsidian)
