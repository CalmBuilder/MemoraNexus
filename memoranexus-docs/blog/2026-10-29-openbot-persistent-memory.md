---
title: "Historical upstream example: shared memory with OpenBot"
authors: [benfrank241]
date: 2026-10-29
tags: [openbot, memory, integrations, mcp, tutorial]
description: "A historical shared-memory example for OpenBot agents; current integration and marketplace availability are unverified."
image: /img/blog/openbot-persistent-memory-brand.png
hide_table_of_contents: true
---

> **Historical upstream material:** This article was adapted from the upstream project. Its performance figures, adoption claims, integrations and hosted features describe their original context and are not verified claims about this MemoraNexus deployment.

> **Historical service notice:** This article describes an upstream hosted offering. MemoraNexus has no configured managed cloud, hosted signup or hosted inference service. Use a server you operate; historical hosted-service and pricing instructions below are not current.


![Historical shared-memory illustration; current OpenBot integration unverified](/img/blog/openbot-persistent-memory-brand.svg)

The upstream article described [OpenBot](https://openbot.run) as a local-first workspace for agents such as Claude, Codex, Grok, Gemini, OpenCode, Cursor and Cline. Current third-party behavior and compatibility have not been verified here.

The source proposed external shared memory to complement an agent’s thread and built-in memory. This is a historical design example, not proof that the current integration works.

<!-- truncate -->

## Historical proposal

- The upstream article described a marketplace app and a custom MCP connection; a MemoraNexus marketplace listing is not verified.
- It described `recall`, `retain`, `sync_retain`, `reflect` and additional memory tools; available tools depend on the actual server and client.
- The intended design stores memory outside the thread so it can persist across compaction and restarts.
- Authorized agents could use a shared bank; cross-agent behavior in OpenBot has not been tested for this project.
- The source depicted hosted sign-in or a custom MCP URL and header; there is no configured MemoraNexus hosted sign-in.
- No hosted MemoraNexus signup is configured. Use a server you operate and configure its endpoint and any required credentials.

---

## The problem: OpenBot memory lives and dies with the thread

An OpenBot agent survives a restart. The thread it was working in does not survive itself.

Every thread compacts as it fills. The early turns get summarized away to make room, and the early turns are usually where you explained the architecture, the deploy rules and the three things that always break. Start a new thread and you start cold.

The second half is worse, because it does not look like a problem. Agents can message each other, but what one learns stays with that one. You tell Codex your test conventions. Claude has never heard of them. You end up briefing each teammate separately, which is the overhead a team of agents was supposed to remove.

The source described built-in `remember` and `search_memories` tools with small per-agent stores. It cited a historical tracker report ([#2463](https://github.com/nightly-labs/openbot/issues/2463)) of 177 memories across 17 agents, with 15 contradicted and 31 stale; these are upstream-reported figures, not measurements of this project.

---

## The historical shared-memory design over MCP

[MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) is an open-source long-term memory engine for agents. It extracts facts from conversations, retrieves them semantically, and can reason over an entire store rather than fetching the nearest few chunks. Memory is organized into **banks**.

The historical design connected an OpenBot agent to a memory service over MCP and described the following tools. Verify the actual server and client before relying on this behavior:

- **`recall`** to search memory semantically, across every thread that bank has seen
- **`retain`** and **`sync_retain`** to write facts back, from any thread
- **`reflect`** to synthesize an answer over the whole bank instead of a handful of retrieved snippets

A bank can be a shared destination when multiple agents have working, authorized connections to it. Sharing the bank name alone does not establish permissions or prove a successful integration.

The source distinguished the MCP connection from an optional memory-guidance skill at `memoranexus-docs/static/skills/openbot/memoranexus-memory/SKILL.md`. Whether an agent loads or follows the skill depends on its environment; the skill does not enforce authorization.

---

## Historical setup examples: current integration unverified

The later upstream article depicted an app listing, browser sign-in and an API key alternative. MemoraNexus has no configured hosted signup or verified OpenBot listing; see the [historical OpenBot app workflow](/blog/2026/11/12/memoranexus-openbot-app).

The upstream listing was described as using a multi-bank endpoint where clients name a bank on each call, with `default` as a fallback. This is a historical integration detail and is not a claim that a current marketplace listing exists.

The original custom MCP example used a bank-specific URL and an optional authorization header. The actual URL and authentication requirements depend on your server and client configuration:

```
URL:    http://localhost:8888/mcp/<bank>/
Header: Authorization: Bearer <your-token>  # only if your server requires it
```

The source described adding the connection at the OpenBot server level and enabling the skill for selected agents. Current access and tool visibility need verification.

No hosted MemoraNexus signup is configured. Start a server you operate and configure its endpoint and any required credentials.

```bash
./app.sh start
```

Use the MCP endpoint and authentication settings appropriate to your own server; verify them with your client.

---

## The historical walkthrough

The upstream example suggested telling one agent a project rule:

> We only deploy on Fridays after the staging smoke test passes. Remember that.

The source then suggested retaining it, closing the thread and asking a different agent in a **fresh thread**:

> When are we allowed to deploy?

The expected outcome was for the second agent to recall the rule and the smoke-test condition. This outcome is illustrative and has not been verified with OpenBot in this deployment.

A real acceptance test would check the stored fact, both agents’ authorization and the second agent’s actual answer.

---

## The described lifecycle

The source described the following intended lifecycle; actual tool visibility, persistence and recall depend on the deployment and must be verified:

1. **The agent connects.** OpenBot opens an MCP connection to the bank in your URL, and MemoraNexus's tools appear in that agent's tool list alongside its built-in ones.
2. **The agent recalls.** A `recall` query searches the whole bank, not the current thread, and the matches come back as tool output in the live context window.
3. **The agent retains.** `retain` is asynchronous: it returns immediately while extraction and consolidation run in the background. `sync_retain` blocks until the memory is stored and immediately recallable, which is what you want for read-after-write.
4. **The thread compacts.** The facts are in the bank rather than the thread, so compaction costs you the turns and not the knowledge.
5. **A second agent connects.** Same URL, same bank, and its first `recall` returns what the first agent wrote.

The intended distinction is that a bank stores memory separately from a thread’s context. Persistence and access still depend on the configured server and its storage.

---

## Scoping memory with banks

The source used a `<bank>` URL segment to select a memory bank. A bank selector alone does not authenticate a caller or establish access control.

- **One bank per project** can group project conventions, decisions and gotchas for authorized teammates.
- **One bank per team** suits context that outlives any single project, like review standards or release process.
- **One bank per agent** can organize separate agent contexts; isolation requires configured and verified authorization.

In the historical bank-specific URL example, selecting another bank required changing the server entry. Check current endpoint and authorization behavior in the actual deployment.

The historical marketplace example described a multi-bank connection and a `default` fallback. Neither a current listing nor its behavior has been verified for MemoraNexus.

---

## Pitfalls and edge cases

**Cold start.** A new bank is empty, and the first thread has nothing to recall. Memory accumulates from the second thread onward, so judge this on day three rather than minute one.

**Read-after-write.** Because `retain` is asynchronous, a fact you retain and then immediately query in the same turn may not be searchable yet. Use `sync_retain` when the agent needs to read back what it just wrote.

**Recall spends context.** Recalled memories arrive as tool output and consume tokens from the same window that compaction is already pressuring. More recall is not automatically better.

**A shared bank can share mistakes too.** An incorrect retained fact may be returned to other authorized agents. Review important memories and protect shared resources with appropriate access controls.

---

## The historical design: two memory stores

The source described two separate sets of memory tools: the agent’s built-in tools and the external MCP tools. Whether both are visible depends on the actual client connection.

The historical memory skill provides guidance on tool choice. Agents may still choose different tools, and the skill is not an access-control mechanism.

The source referenced [upstream issue #3682](https://github.com/nightly-labs/openbot/issues/3682) requesting a pluggable memory provider. Its current status has not been checked here.

---

## Next steps

- No hosted MemoraNexus signup is configured. Use a server you operate and configure its endpoint and any required credentials.
- Review your self-hosted MCP configuration and separately verify OpenBot compatibility; no current marketplace listing is asserted.
- Review the historical MemoraNexus Memory skill if testing compatible agents; a skill does not enforce access control.
- Read the [OpenBot integration reference](/sdks/integrations/openbot) for the full tool list and self-hosting detail
- If testing a compatible setup, verify actual stored facts, authorized access and the second agent’s answer.
