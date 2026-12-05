---
title: "Historical upstream: Hermes Bot Mode memory"
authors: [benfrank241]
slug: "2026/08/18/hermes-bot-mode-memory"
date: 2026-08-18T12:00
tags: [memoranexus, hermes, bot-mode, multi-agent, agent-memory, shared-memory]
description: "Historical Hermes Bot Mode and bank-selection example; current integration is unverified and bank selection is not authorization."
image: /img/blog/hermes-bot-mode-memory-brand.png
hide_table_of_contents: true
---

> **Historical upstream material:** This article was adapted from the upstream project. Its performance figures, adoption claims, integrations and hosted features describe their original context and are not verified claims about this MemoraNexus deployment.

> **Historical service notice:** This article describes an upstream hosted offering. MemoraNexus has no configured managed cloud, hosted signup or hosted inference service. Use a server you operate; historical hosted-service and pricing instructions below are not current.


![Historical illustration of Hermes Bot Mode and memory-bank organization; current integration unverified](/img/blog/hermes-bot-mode-memory-brand.svg)

:::note Historical plugin information
The upstream article later described changes to provider plugins. A current MemoraNexus listing, plugin-catalog availability and Hermes compatibility have not been verified; consult the actual client and deployment you use.
:::

The upstream article described Hermes Bot Mode as a way to organize named agents, each with its own role, model, skills and memory settings. It proposed connecting those agents to shared or separate memory banks. This is a historical example, not evidence that the current integration works.

<!-- truncate -->

## TL;DR

- The source described named bots and rooms of two to six bots collaborating.
- Its memory example used one bank per bot, one shared bank per room, or a combination of both.
- A bank ID selects memory; it does **not** authenticate a caller or establish authorization.
- Configure and verify access control separately, including cross-bot and cross-user access.
- No MemoraNexus hosted cloud service or verified current Hermes integration is claimed here.

## What Bot Mode is

The source described a named teammate with its own memory, skills and chat, and a room in which multiple bots could take turns or respond when mentioned. Its historical example used a research bot, a coding bot and an editor bot.

![Historical upstream Hermes new-agent screenshot; current client behavior unverified](/img/blog/hermes-bot-mode-new-agent.png)

The source described Bot Mode and the memory engine as MIT-licensed. Check the licenses and behavior of the versions actually used in your deployment.

## Why memory is the make-or-break

The source argued that agents benefit from retaining useful context between sessions and that teams need to decide what may be shared. These are design goals; a real deployment must test persistence, retrieval and access control.

## Bank selection and access control {#the-bank-is-the-boundary}

A bank can organize which records a recall request searches. A bank ID alone does **not** authenticate the caller, grant authorization or guarantee privacy; those controls must be configured and tested separately.

- **One bank per bot:** Organize each specialist's context separately; privacy still requires access control.
- **One shared bank per room:** Authorized collaborators can use a common memory source when the integration and permissions work.
- **Hybrid:** Combine separately scoped agent banks with a shared team bank, subject to explicit authorization.

## Setup

The upstream guide gave the following historical CLI examples. Provider availability and command behavior for the current Hermes client have not been verified:

```bash
hermes memory setup
hermes memory status
```

The historical desktop example used **Settings → Memory & Context** and an **Applies to** selector. It showed the `default`, `integrations-agent` and `integrations-dev` scopes and an example bank ID of `hermes-desktop`. A selected profile or bank name is not an access-control mechanism.

![Historical Hermes per-agent memory-settings diagram; example scope and bank ID are not authorization](/img/blog/hermes-bot-mode-memory-settings-brand.svg)

The source also discussed `bank_id`, `MEMORANEXUS_BANK_ID`, `pre_llm_call` and `post_llm_call` in its historical provider. Verify actual configuration paths, hooks and provider compatibility before using them. If you operate a server, configure its endpoint and authentication separately.

## Two historical scenarios {#two-setups-worth-copying}

**A solo specialist.** The source proposed a release-notes bot that accumulates relevant history in a separately configured bank.

**A collaborating room.** It also proposed a researcher, coder and reviewer using a shared bank for authorized information. Both are hypothetical scenarios here; actual stored facts and each agent's access and answers require validation.

## Why It Fits

The source connected bot profiles with persistent memory as an architectural idea. Whether a specific Hermes version supports the provider, and whether memory is correctly retained, recalled and protected, must be established by testing the chosen deployment.

---

**Learn more:**

- [Hermes integration](/sdks/integrations/hermes) — background on the historical provider and configuration
- [One Bank or Many? Structuring Agent Memory](/blog/2026/07/16/bank-strategy-agent-memory) — historical bank-organization guidance
- [Building multi-agent systems with shared memory](/guides/2026/04/21/guide-building-multi-agent-systems-with-shared-memory) — design considerations
