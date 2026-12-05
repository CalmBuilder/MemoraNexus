---
title: "Historical upstream OpenBot app workflow"
authors: [benfrank241]
date: 2026-11-12
tags: [openbot, memory, integrations, mcp, historical]
description: "An illustrated historical upstream OpenBot workflow; no current marketplace listing, hosted service or integration is claimed."
image: /img/blog/openbot-marketplace-apps-brand.png
hide_table_of_contents: true
---

> **Historical upstream material:** This article was adapted from the upstream project. Its performance figures, adoption claims, integrations and hosted features describe their original context and are not verified claims about this MemoraNexus deployment.

> **Historical service notice:** This article describes an upstream hosted offering. MemoraNexus has no configured managed cloud, hosted signup or hosted inference service. Use a server you operate; historical hosted-service and pricing instructions below are not current.


import useBaseUrl from '@docusaurus/useBaseUrl';

The upstream article described a memory app in the OpenBot marketplace. This is historical material: a MemoraNexus marketplace listing and OpenBot integration have not been verified.

The article illustrates one historical approach to shared memory across agents.

![Historical marketplace navigation diagram; not a screenshot or a current listing](/img/blog/openbot-marketplace-apps-brand.svg)

<!-- truncate -->

## Persistent agents, forgetful teams

A team of agents that persists between sessions sounds like it should solve the context problem. It mostly does not. The agents come back. What they learned often does not.

Two things leak. A thread compacts as it fills, and the turns that go first are usually the ones where you explained the architecture, the deploy rules and the three things that always break. Separately, what one agent learns stays with that agent, so the teammate you briefed on Monday is not the teammate answering on Thursday. Add a second tool and the split widens again: each keeps its own context, and none of them share.

Persistent agents are only as good as what they remember.

## OpenBot runs the team

The historical article described [OpenBot](https://openbot.run), by Nightly Labs, as a local-first workspace for persistent AI teammates including Claude, Codex, Grok, Gemini, OpenCode, Cursor and Cline. The source described separate workspaces and task queues; current third-party behavior has not been verified here.

That is the hard half. The missing half is a memory that persists with them.

## What the historical listing described

The upstream article described connecting a memory service as an MCP server and using three capabilities. This describes the historical design, not a verified connection in the present project:

- **Retain** new facts and events as it works, rather than only at the end of a session
- **Recall** them by meaning, time and entity, so the right fact surfaces even when the words do not match
- **Reflect** over everything it knows to form mental models

![Historical listing diagram with example recall, retain and reflect prompts; not a screenshot](/img/blog/openbot-memoranexus-listing-brand.svg)

The historical listing included three starter prompts, one for each capability; the diagram above paraphrases those examples.

For example, an agent might be asked to reflect on patterns in recent work. An answer depends on the available memories, retrieval, the model and the actual integration; the example is not a measured result.

The upstream article described per-project or per-person banks, a multi-bank endpoint, `list_banks`, `create_bank`, `get_bank_stats`, an optional `bank_id` and a `default` bank created on first use. Treat these as historical integration details and verify the current server and client behavior before relying on them.

## The part that actually changes your day

The differentiator is not the storage. It is who gets to read it.

The source offered a hypothetical example: one agent is told a deployment rule, and a different agent later asks about it. Sharing the fact would require a working, authorized connection to the same bank.

This example illustrates the goal; it is not evidence that the current OpenBot integration or cross-agent scenario has been tested.

The upstream article described OpenBot memory and an external shared bank as separate stores. The repository contains a historical guidance skill at `memoranexus-docs/static/skills/openbot/memoranexus-memory/SKILL.md`; the skill alone does not establish an integration or enforce access control.

The source associated retained data with its upstream hosted account. MemoraNexus has no configured managed cloud service.

## Historical connection flow

The historical article placed the marketplace button at the bottom of OpenBot’s left rail, under the servers and above help. Its current placement has not been verified:

<img src={useBaseUrl("/img/blog/openbot-marketplace-button.png")} alt="Historical upstream OpenBot marketplace button; current placement unverified" width="44" height="44" />

The historical flow opened **Apps**, browsed the productivity category and selected the upstream memory app. No MemoraNexus listing is asserted here.

The original hosted flow depicted two choices: browser sign-in or an API key.

![Historical connection-choice diagram showing browser sign-in and an API key alternative; not a screenshot](/img/blog/openbot-connect-memoranexus-brand.svg)

In the upstream browser flow, an organization Owner or Admin reviewed a request granting the client access to that organization’s MCP server under the authorized role. The request also disclosed the person’s name and email, and the source advised treating approval with the same care as creating an API key. This is a historical illustration, not a configured MemoraNexus sign-in service.

![Historical MCP authorization diagram with organization, role and profile visibility; not a screenshot](/img/blog/openbot-approve-mcp-brand.svg)

The upstream flow also offered an API key alternative. There is no configured MemoraNexus hosted key-issuance service, and third-party key-storage behavior has not been verified.

The source then illustrated a connected state. The following diagram is conceptual; it does not show a live connection:

![Historical connected-state diagram; not evidence of a current connection](/img/blog/openbot-memoranexus-connected-brand.svg)

The historical article next described enabling the app for selected agents.

The source also described a self-hosted MCP alternative through OpenBot’s custom MCP settings. Consult the [historical integration guide](/blog/2026/10/29/openbot-persistent-memory) and the current server documentation; OpenBot compatibility for this deployment remains unverified.

## Starting with one bank: an example

The source suggested testing shared memory with two agents and one bank. A real test must verify both agents’ access, actual retained facts and the resulting answer in the chosen deployment.

For server configuration and bank-selection rules, see the [MCP server reference](/developer/mcp-server). Verify third-party interoperability separately before adopting the historical workflow.
