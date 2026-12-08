> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.

# MemoraNexus for Obsidian

Give your [Obsidian](https://obsidian.md) vault an AI agent that actually knows your notes, powered by [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus).

The plugin syncs your vault into a MemoraNexus memory bank and adds a chat panel whose answers are **grounded on your notes — and cite them**.

## Source of truth stays in Obsidian

A hard rule of this plugin: **MemoraNexus is never a second source of truth.**

- Sync is **one-way**: Obsidian → MemoraNexus. Your vault is canonical.
- Every chat answer **cites the note it came from**, so you fix things at the source.
- Chat conversations are **not stored by default** (toggle in settings).
- Edit a note and MemoraNexus reconverges on the next sync.

## What it does

- **Incremental vault sync** — each note becomes a MemoraNexus document. Edits upsert, deletes remove. A content hash skips unchanged notes.
- **Implicit scoping** — every note is auto-tagged on ingest with its **vault**, **folder** (and sub-folders), and **created/updated dates**. At recall time, filter by any combination via MemoraNexus's `tag_groups`. Vault tags organize queries within a shared bank; they do not enforce access permissions.
- **Same data from UI and API** — the Obsidian chat panel and your external automations (n8n, Hermes, etc.) hit the same bank with the same tags, so they see exactly the same scoped view.
- **Grounded chat** — a side panel that answers questions over your notes via MemoraNexus `reflect`. Each answer lists the **notes retrieved** (click to open) and a **reasoning** disclosure showing what each step queried. Scope a question with the **vault / folder** dropdowns above the ask bar, start a fresh thread with **New chat**, and flip on **Debug logging** to see the exact `reflect` request + retrieved notes in the console.
- **Manual or automatic** — sync on every edit, or run _Sync vault now_ on demand.
- **Always-visible sync status** — a live indicator in the status bar (and the chat header) shows how many notes are synced, when the last sync ran, and any pending edits — e.g. `MemoraNexus ✓ 412 notes · 2m ago`. A refresh button beside it (which spins while syncing) triggers a sync on click, so nothing happens invisibly.

### Scoping

| Dimension            | Tag(s)                               | Example recall filter    |
| -------------------- | ------------------------------------ | ------------------------ |
| Vault                | `vault:<name>`                       | only the Work vault      |
| Folder (+ ancestors) | `folder:Work`, `folder:Work/Clients` | everything under `Work/` |
| Date                 | `created:2026-03`, `updated:2026-06` | notes updated this month |

Your own frontmatter `tags`/`aliases` are carried through too.

Bank IDs and tags select or filter memory; neither provides authentication or authorization. Configure and test access control separately when sharing a server or bank.

## Installation

No official plugin distribution repository or package has been configured. The source lives in `memoranexus-integrations/obsidian/`; build it from that directory and install the resulting plugin files into your vault following Obsidian's manual plugin procedure. Verify the build and installation in your own environment.

Run the MemoraNexus server from the repository root with `./app.sh start` and set the plugin API URL to the address of that server. The default local endpoint is `http://localhost:8888`. Reflect requires a configured language model.


## Configuration

Open **Settings → MemoraNexus**:

| Setting                   | Default                 | Description                                                                                                       |
| ------------------------- | ----------------------- | ----------------------------------------------------------------------------------------------------------------- |
| API URL                   | `http://localhost:8888` | MemoraNexus server (use `http://localhost:8888` for self-hosted)                                                  |
| API key                   | —                       | API key if required by your server; stored in the vault's plugin configuration                                    |
| Bank name                 | `obsidian`              | Default shared bank; `vault:` tags filter results but do not enforce permissions                                  |
| Include / exclude folders | —                       | Limit which notes sync                                                                                            |
| Exclude tags              | —                       | Notes whose frontmatter `tags` include one of these (e.g. `private`) never sync; already-synced ones are removed  |
| Retain strategy           | bank default            | Named retain strategy on the bank for every note; a note's frontmatter `memoranexus_retain_strategy` overrides it |
| Sync on edit              | on                      | Re-ingest notes automatically as you edit                                                                         |
| Observation consolidation | server default          | Optional named observation scope for newly ingested content                                                       |
| Date facts by             | creation time           | Last-edit time dates facts by frontmatter `updated`/`modified`, else the file's modified time                     |
| Default chat depth        | low                     | Reflect budget for chat answers                                                                                   |
| Remember conversations    | **off**                 | When on, chat turns are stored in MemoraNexus (creates memory outside your vault)                                 |
| Prefix document IDs       | on                      | Vault-prefixes ids so shared-bank vaults don't collide; turn off only for a single-vault setup                    |

## Commands

- **Sync vault now** — full reconcile (ingest changed notes, prune deleted ones).
- **Ingest current note** — force-sync the active note.
- **Open chat** — open the grounded chat panel.

## Headless / CLI ingestion (no desktop app)

Running your vault on an always-on headless server (kept current on disk by Obsidian Sync)? The same ingestion runs without the Obsidian app, via the `memoranexus-obsidian-sync` CLI shipped in this package. It drives the **same sync engine** as the plugin, so it produces identical document ids, scope tags, and prune-ownership — a vault can be synced from a server and later opened interactively elsewhere without the two ingesters fighting or duplicating documents.

```bash
npm install -g @memoranexus/obsidian

# one-shot reconcile (cron-friendly)
memoranexus-obsidian-sync reconcile \
  --vault ~/Vaults/Brain --bank my-vault \
  --api-url http://localhost:8888 --api-token YOUR_API_TOKEN

# or keep it running and sync changes live
memoranexus-obsidian-sync reconcile --vault ~/Vaults/Brain --bank my-vault --watch
```

`--api-url` / `--api-token` fall back to `MEMORANEXUS_API_URL` / `MEMORANEXUS_API_TOKEN`. Other flags: `--include <folder>` / `--exclude <folder>` (repeatable), `--exclude-tag <tag>` (repeatable; keep notes with this frontmatter tag out of the bank and remove them if already synced), `--retain-strategy <name>` (named retain strategy for every note; a note's `memoranexus_retain_strategy` frontmatter overrides it), `--vault-name <name>` (defaults to the vault dir name), `--prefix-doc-id` (prefix document ids with the vault name for multi-vault banks), `--observation-scopes <combined|shared|per_tag|all_combinations>`, `--timestamp-from <created|updated>` (date facts by the note's creation time, the default, or its last edit — frontmatter `updated`/`modified`, else file mtime; use `updated` for notes you keep editing), `--index <file>`, and `--help`.

Observation consolidation is optional. When unset, the integration omits `observation_scopes` and preserves the MemoraNexus server's default. Source tags are still retained for filtering and provenance in every mode. Changing this setting affects new ingestion work; it does not automatically move existing memories or observations into the new scope, so historical scope migration requires deliberate document reingestion.

The sync index (the CLI's equivalent of the plugin's `data.json`) defaults to a **per-target** file under `~/.memoranexus/obsidian/` — `<vault>-<bank>-<fingerprint>.json`, deliberately **outside** the vault so Obsidian Sync never propagates it. The index is bound to the destination it was built against (API origin, bank, vault path, and the `--vault-name`/`--prefix-doc-id` document-id namespace); pointing a saved index at a different bank or API — whether via the default path or an explicit `--index` — **fails closed** with an actionable message rather than silently skipping files or mis-attributing deletes to a bank it never wrote to. Changing `--include`/`--exclude` on the _same_ destination is fine (it reuses the index and prunes newly-excluded notes it owns there).

> **Running the CLI and the plugin against the same bank + vault?** Keep their config identical (`--include`/`--exclude`, `--vault-name`, `--prefix-doc-id`, `--observation-scopes`, `--exclude-tag`, `--retain-strategy`, and `--timestamp-from` matching the plugin's settings). They each keep their own index, and a reconcile prunes only what its own index tracks — so mismatched folder/id scope on the two frontends could let one prune documents the other owns, while mismatched observation scope would produce inconsistent consolidation and a mismatched timestamp source would date the same note differently depending on which frontend synced it last.

## How it works

```
note created / edited ──▶ retain(documentId = note path)     (upsert; replaces prior version)
note renamed         ──▶ deleteDocument(old) + retain(new)
note deleted         ──▶ deleteDocument(path)
"Sync vault now"     ──▶ reconcile: ingest drifted notes, prune orphans

chat turn            ──▶ reflect(question) over the whole bank
                         └─ answer + citations (→ source notes) + reasoning
```

A local index (note path → content hash + mtime) means only changed notes are re-ingested.

## Development

```bash
npm install
npm run lint     # tsc --noEmit
npm test         # vitest
npm run build    # esbuild → main.js
```

To try it in a real vault, copy `main.js`, `manifest.json`, and `styles.css` into
`<vault>/.obsidian/plugins/memoranexus/` and enable the plugin.

## Distribution & maintainers

The source is maintained in this repository. A separate plugin distribution repository, published package and release destination have not been configured. Choose and review those destinations before publishing; do not assume an automatic mirror or a BRAT installation address exists.
