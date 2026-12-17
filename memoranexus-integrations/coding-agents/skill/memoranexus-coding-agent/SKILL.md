---
name: memoranexus-coding-agent
description: Everyday use of this machine's MemoraNexus coding-agent memory — the plugin behind the 🧠 banner. Use when the user says "store/remember this in memoranexus", asks what the memory or its pages are, or a memory needs correcting. For installing, configuring or debugging the plugin, use memoranexus-coding-agent-setup instead.
---

<!-- GENERATED from README.md (its skill:begin regions) + skill-src/preamble.md.
     Edit those, then run: npm run skill:build -->

# MemoraNexus Coding-Agent Memory

This machine runs the `memoranexus-coding-agents` plugin: long-term project memory for coding
sessions, backed by a MemoraNexus server. You (the agent) are already wired into it — this skill
explains what happens automatically and which tools you have. Installing, updating, configuration and
diagnosing problems live in the `memoranexus-coding-agent-setup` skill.

## What happens automatically (no action needed)

- **Per-repo memory bank**: each repository resolves to a bank (shown in the session banner:
  `↳ memory bank “coding-agent::<repo>”`). Worktrees share the main repo's bank.
- **Ingestion builds itself**: on first open, the bank is seeded from recent commit messages and a
  read-only codebase survey; every session start, a background engine tops it up (new commits, new
  conversations) and keeps 5 pages current. There is NO ingest command to run.
- **Live session** (`autoInject: "thoughts"`, Claude Code and Codex): nothing is injected up front; MemoraNexus
  follows the session live and sends a short note only when memory records a decision the
  request or the work touches. Treat its notes as project requirements.
- **Session synthesis** (the default): the first prompt of a session triggers one deep memory
  synthesis (`reflect`) injected into context. `autoInject` switches the source: `pages` (page
  search hits), `recall` (recalled observations), `thoughts` (the live session), or `none` (nothing
  injected; the agent searches the pages first and reflects only when they are too shallow).
- **Write-back**: the session transcript is retained into the bank automatically at session end
  (per-turn on opencode; on Claude Code and Codex with a server that has sessions, the MemoraNexus
  session saves it each turn). The user never needs to "save" a conversation.
- **Prime Agent 0.10+ is the exception**: it has no hooks, so nothing is injected. Call
  `memoranexus_reflect` yourself first (`await mcp.call_tool("memoranexus", "memoranexus_reflect", …)`, with the server name your
  install chose if it is not `memoranexus`);
  that call also starts the server that saves the session.

## Storing things deliberately

When the user says "store this in memoranexus" / "remember this":

- The **current conversation** is captured automatically at session end — say so; no tool needed.
- An **external document, notes, or durable findings** → `memoranexus_ingest_document(title, content)`.
- A **new feature/initiative being started** → `memoranexus_capture_initiative(title, summary)`,
  right after the plan is agreed and before code is written.
- A **plan that materially changed** (goal, scope, or rationale — including mid-implementation) →
  call `memoranexus_capture_initiative` again with `page_id` set to that initiative's page
  id, summarising the _current_ intent. Same page, updated plan — never a second page. Trivial
  course-corrections don't count.

If those two tools are not in your tool list, writing is turned off for this setup
(`writeTools: false`): don't try to call them, and tell the user that only the conversation itself
is saved.

## Retrieving

- `memoranexus_search_pages(query)` — FIRST STOP for project questions (components,
  conventions, past decisions, initiatives). Server-side hybrid search, fast.
- `memoranexus_read_page(page_id)` / `memoranexus_list_pages` — read pages fully.
- `memoranexus_reflect(query)` — deep reasoning over the whole memory for WHY questions and exact
  decided values; slower (seconds), use deliberately.
- Credit visibly whenever memory informs an answer: start that part with
  `🧠 From MemoraNexus memory (<page>): …` — and never credit memory that didn't contribute.

## Correcting wrong or stale memory

If you verify that something MemoraNexus served is wrong or outdated (the code, git, or an external
source contradicts it), FIX THE RECORD — don't just ignore it. Call
`memoranexus_ingest_document` with:

- **title**: `Correction: <topic>` (e.g. `Correction: retry policy 4xx set`)
- **content**: (1) what memory claimed, (2) what is verifiably true now, (3) the evidence you
  checked (file/commit/output). Quote exact values verbatim.

Newer facts supersede older ones in retrieval, so one clear correction permanently outranks the
stale memory. Do this whenever you catch a wrong injected memory, a stale page claim, or
an outdated decision — silent disregard leaves the trap armed for the next session.
