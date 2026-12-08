---
name: memory-retain
description: Save what was learned to MemoraNexus long-term memory. Use when a task finishes, when the user states a fact, decision or preference, and when you discover something a later run or another Bot would need.
---

# Save what was learned

Memory is only useful if the next run can find it. Save the outcome and the reason, not a transcript.

## Steps

Save information only when its content scope and destination bank are authorized by the current user and server operator. In particular, do not write user facts to a shared bank solely because they are about the user; confirm sharing is authorized. Tags do not grant permissions.

1. Decide where it belongs using the private `bank_id` confirmed by the operator through `memory-setup`. If it cannot be confirmed, stop and ask rather than deriving it from a Bot or folder name. Write to `grok-bot::shared` only after its identity, the user's sharing intent and the destination's access controls are confirmed and authorized.
2. Write a short, self-contained note that makes sense with no other context: what happened or was decided, who decided it, when, and why. "On 3 Oct the user chose Vendor B over Vendor A because A has no EU data residency" beats "user picked B".
3. Call `retain` with that note as `content`, and `tags` of `source:grok-bot` and `bot:<bot-name>`.

## Rules

- One note per distinct fact or decision. Do not paste whole conversations or tool output.
- Never store passwords, one-time codes, API keys, card or account numbers, or health measurements.
- Never write to banks that belong to the user's other tools.
