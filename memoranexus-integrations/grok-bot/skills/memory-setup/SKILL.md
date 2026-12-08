---
name: memory-setup
description: Set up and check MemoraNexus long-term memory for this Bot. Use the first time a Bot uses MemoraNexus, when the user asks to connect or check memory, or whenever a MemoraNexus tool call fails.
---

# Set up MemoraNexus memory

MemoraNexus stores memory in **banks**. The example convention uses `grok-bot::<bot-name>` for one Bot, `cursor::<project-name>` for one Cursor workspace, and `grok-bot::shared` for shared notes. These names do not create private access boundaries.

## Steps

1. Call `list_banks`. Parse the result and stop on any `error`; an empty `banks` array in an error is not proof that a bank is absent. Use `limit` and `offset` to inspect pages through the returned `total`. This lists only banks visible to the caller; changing data can also affect pagination. Absence from the list does not prove an ID is free or owned by you.
2. Ask the operator to assign or confirm a stable, unique private bank ID and confirm ownership and access. Lowercasing a name and replacing spaces with hyphens is only an example, not a uniqueness check: "Sales Researcher" and "sales-researcher" collide, as can identically named Cursor folders. Never use `grok-bot::shared` as the private bank, including when a Bot is named "shared". For a new bank, the ID must be nonempty, at most 192 UTF-8 bytes, contain no control characters or `/`, and not start with `_`. Existing legacy banks may have different IDs.
3. If this Bot's bank already exists, do not read or write it until the operator confirms its ownership and configured permissions. If it is not visible, ask the operator to verify namespace uniqueness and authorize creation; do not assume absence proves it is unused. When explicitly authorized, call `create_bank` with its required `bank_id` only: passing `name` or `mission` can change an existing bank. This tool is create-or-get, not an atomic ownership proof; if ownership or isolation remains uncertain, stop rather than use the bank.
4. If `grok-bot::shared` is not visible, the operator must verify its intended ownership, unique namespace and access controls before the server authorizes creation. Only after explicit approval, call `create_bank` with `bank_id` `grok-bot::shared` alone. The ID may already exist outside the visible listing or be created concurrently; a successful create-or-get does not prove ownership. Do not use the shared bank until the operator confirms it is appropriate and permissions are enforced.
5. With authorization, call `list_mental_models` on `grok-bot::shared` and inspect every page using `limit`, `offset` and `total`. Stop on `error`; do not treat an empty error result as absence. If an "About the user" model is found or a previous attempt may have partially succeeded, ask the operator to inspect it rather than blindly create or retry. If none is visible, coordinate with the operator to avoid concurrent duplicates before an authorized `create_mental_model` with that name and the source query "Who is this user: their work, current projects, the people they mention most, and their stated preferences".
6. A successful `create_mental_model` returns an `operation_id` while content generation runs asynchronously; `status` `created` does not mean it is finished. Inspect errors and use `get_operation` with `operation_id` and `bank_id` `grok-bot::shared` to check completion or failure before `get_mental_model`. A failed submission can leave an empty model: inspect existing models before retrying. Check the returned outcome and content; completed work does not guarantee a useful summary. By default this create tool does not enable refresh after consolidation, so subsequent updates require an explicitly configured trigger or an authorized manual refresh. Model calls can incur costs depending on deployment.
7. Tell the user which banks were confirmed and which setup steps succeeded or failed. Never assume list visibility proves authorization or uniqueness.

## Rules

- Bank names, tags, and instructions do not enforce isolation. The operator must configure server-side authentication, authorization and tool permissions; access only banks allowed for this user.

- Never call `delete_bank`, `clear_memories`, `invalidate_memory`, `delete_document` or `delete_mental_model`. If something should be deleted, tell the user and let them do it.
- Never store passwords, one-time codes, API keys, card or account numbers.
