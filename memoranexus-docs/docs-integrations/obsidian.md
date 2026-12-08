---
sidebar_position: 34
title: "Obsidian Long-Term Memory with MemoraNexus | Integration"
description: "Sync your Obsidian vault into MemoraNexus and chat with an agent grounded on your notes. Your vault stays the source of truth — every answer cites the note it came from."
---

> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


> **API token examples:** Replace `YOUR_API_TOKEN` with a token from your deployment operator only when authentication is required. The default local server has no account authentication.

# Obsidian

Give your [Obsidian](https://obsidian.md) vault an agent that actually knows your notes, powered by [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). The plugin syncs your vault into a MemoraNexus bank and adds a chat panel whose answers are grounded on your notes — and cite them.

[View Changelog →](/changelog/integrations/obsidian)

## Why this matters

Obsidian is where your knowledge lives. Vector-search plugins can find related notes, but they can't reason across them, remember what you asked, or keep a running synthesis as your vault grows. MemoraNexus adds that layer:

- **Recall** is faster and more accurate than text search.
- **Reflect** reasons over your whole vault to answer a question, and shows the notes it used.
- **Mental models** (on the roadmap) keep living summaries of your vault that refresh as you write.

## Source of truth stays in Obsidian

A hard rule of this integration: **MemoraNexus never becomes a second source of truth.** Sync is one-way (Obsidian → MemoraNexus), every answer cites the note it came from so you can **fix things at the source**, and chat conversations are **not** stored by default. Edit a note, and MemoraNexus reconverges on the next sync.

## What it does

- **Incremental vault sync** — notes are retained as MemoraNexus documents. Edits upsert, deletes remove. A content hash means unchanged notes are skipped.
- **Implicit scoping** — every note is auto-tagged on ingest with its **vault**, **folder** (and sub-folders), and **created/updated dates**. You never think about scope until you recall — then filter by any combination via MemoraNexus's `tag_groups`. Multiple vaults share one bank and stay separable by their `vault:` tag.
- **Same data from UI and API** — the Obsidian chat panel and your automations (n8n, Hermes, …) hit the same bank with the same tags, so they see the same scoped view.
- **Grounded chat** — a side panel that answers questions over your notes via Reflect, with collapsible **citations** (click to open the source note) and a **reasoning** disclosure.
- **Manual or automatic** — sync on every edit, or run _Sync vault now_ on demand.

### Scoping

Recall/reflect (from the UI or an API call) can filter by any combination of:

| Dimension            | Tag(s)                               |
| -------------------- | ------------------------------------ |
| Vault                | `vault:<name>`                       |
| Folder (+ ancestors) | `folder:Work`, `folder:Work/Clients` |
| Date                 | `created:2026-03`, `updated:2026-06` |

Your own frontmatter `tags`/`aliases` are carried through too.

## Installation

No official plugin distribution repository or package has been configured. The source lives in `memoranexus-integrations/obsidian/`; build it from that directory and install the resulting plugin files into your vault following Obsidian's manual plugin procedure. Verify the build and installation in your own environment.

Run the MemoraNexus server from the repository root with `./app.sh start` and set the plugin API URL to the address of that server. The default local endpoint is `http://localhost:8888`. Reflect requires a configured language model.


## Configuration

Open **Settings → MemoraNexus**:

| Setting                   | Default                              | Description                                                                     |
| ------------------------- | ------------------------------------ | ------------------------------------------------------------------------------- |
| API URL                   | `http://localhost:8888` | MemoraNexus server (use `http://localhost:8888` for self-hosted)                  |
| API key                   | —                                    | Bearer token if the server requires one                                                         |
| Bank name                 | `obsidian`                           | Shared bank for all vaults; `vault:` tags filter data and do not enforce authorization |
| Include / exclude folders | —                                    | Limit which notes sync                                                          |
| Exclude tags | — | Notes whose frontmatter `tags` include one of these (e.g. `private`) never sync; already-synced ones are removed |
| Retain strategy | bank default | Named retain strategy on the bank for every note; a note's frontmatter `memoranexus_retain_strategy` overrides it |
| Sync on edit              | on                                   | Re-ingest notes automatically as you edit                                       |
| Date facts by             | creation time                        | Last-edit time dates facts by frontmatter `updated`/`modified`, else file mtime |
| Default chat depth        | low                                  | Reflect budget for chat answers                                                 |
| Remember conversations    | **off**                              | When on, chat turns are stored in MemoraNexus (creates memory outside your vault) |

## Commands

- **Sync vault now** — full reconcile (ingest changed notes, prune deleted ones).
- **Ingest current note** — force-sync the active note.
- **Open chat** — open the grounded chat panel.

## Headless / CLI ingestion (no desktop app)

Running your vault on an always-on server (kept current on disk by Obsidian Sync)? The same ingestion runs without the Obsidian app via the `memoranexus-obsidian-sync` CLI, shipped in the same package. It drives the **same sync engine** as the plugin, so it produces identical document ids, scope tags, and prune-ownership — a vault can be synced from a server and later opened interactively elsewhere without the two ingesters fighting or duplicating documents.

```bash
npm install -g @memoranexus/obsidian

# one-shot reconcile (cron-friendly)
memoranexus-obsidian-sync reconcile \
  --vault ~/Vaults/Brain --bank my-vault \
  --api-url http://localhost:8888 --api-token YOUR_API_TOKEN

# or keep it running and sync changes live
memoranexus-obsidian-sync reconcile --vault ~/Vaults/Brain --bank my-vault --watch
```

`--api-url` / `--api-token` fall back to `MEMORANEXUS_API_URL` / `MEMORANEXUS_API_TOKEN`. Other flags: `--include` / `--exclude` (repeatable), `--exclude-tag <tag>` (repeatable; keep notes with this frontmatter tag out of the bank, removing them if already synced), `--retain-strategy <name>` (default retain strategy; a note's `memoranexus_retain_strategy` frontmatter overrides it), `--vault-name`, `--prefix-doc-id`, `--timestamp-from <created|updated>` (date facts by the note's creation time, the default, or its last edit — use `updated` for notes you keep editing), and `--index`.

The sync index (the CLI's equivalent of the plugin's `data.json`) defaults to `~/.memoranexus/obsidian/<vault>.json` — deliberately **outside** the vault so Obsidian Sync never propagates it. If you run the CLI and the plugin against the same bank and vault, keep their scope settings identical (include/exclude folders and tags, vault name, `prefix-doc-id`): each keeps its own index and a reconcile prunes only what its own index tracks, so mismatched scope could let one delete documents the other owns.
