---
title: "Guide: Turn Hermes from Stateless Chat into a Stateful Agent"
authors: [benfrank241]
date: 2026-06-02T15:00:00Z
tags: [how-to, hermes, agents, memory]
description: "Try cross-session memory with Hermes and self-hosted MemoraNexus, and verify writes, recall, and access in your own environment."
image: /img/guides/guide-turn-hermes-from-stateless-chat-into-a-stateful-agent.svg
hide_table_of_contents: true
---

> **Deployment and verification:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. The MCP connection and `hermes mcp test` were verified against a running service in a separate test profile. Native plugin installation, automatic retention and recall, and the cross-session workflow below have not been verified end to end for this project.

![Guide: Turn Hermes from Stateless Chat into a Stateful Agent](/img/guides/guide-turn-hermes-from-stateless-chat-into-a-stateful-agent.svg)

A conversation can lose useful context between sessions. Persistent memory is one possible way for Hermes to retrieve relevant facts later, but the result depends on the client, its model, successful writes, and the server's configuration. This guide describes a workflow to test rather than a guarantee that all conversations are saved.

Start with explicit MCP calls and synthetic data. A successful connection does not itself enable automatic memory, and a selected bank is not an authorization policy.

<!-- truncate -->

> **Quick answer**
>
> 1. Connect an isolated Hermes test profile to a self-hosted MemoraNexus MCP endpoint.
> 2. Confirm a unique test bank's ownership and server-side access rules.
> 3. Ask explicitly for a synthetic fact to be retained, and verify the asynchronous operation.
> 4. Start a new session, request recall, and inspect the actual tool calls and results.
> 5. Evaluate the workflow in your own environment before relying on it for real work.

## What stateless chat is good at

A chat agent can reason using the information available in its current context. Depending on the client and its settings, some history or other memory may also be available; do not assume every Hermes configuration behaves the same way.

Without a verified way to retrieve earlier information, a later session may need another briefing about preferences, projects, past decisions, or the people relevant to a task.

## What stateful behavior looks like

In a verified workflow, an agent can retrieve previously saved information for a later task. Potential uses include preferences, project context, customer notes, and operational decisions.

Retrieval can be incomplete, stale, or wrong, and an agent may not call the intended tool. Inspect the source and tool trace and verify important claims before acting on them.

## Step 1: Add a memory layer

Start a MemoraNexus server you operate, configure suitable authentication and network access, and create a unique test bank after the operator confirms its ID and ownership. The default server has no account authentication. A bank ID only selects data; configure and test authorization separately, and expose only the MCP tools the agent needs.

Run the following from the MemoraNexus repository with Hermes already installed. The example assumes both services are on the same machine, `session-demo` is your confirmed test bank, and a separate Hermes test profile protects existing settings. If you choose a different test bank, replace `session-demo` in the URL:

~~~bash
./app.sh start
curl -fsS http://127.0.0.1:8888/health/ready
hermes mcp add memoranexus --url "http://127.0.0.1:8888/mcp/session-demo/"
hermes mcp test memoranexus
~~~

When `./app.sh` creates its configuration for the first time, it defaults to `MEMORANEXUS_API_LLM_PROVIDER=none`: retain uses text chunks without LLM fact extraction, and Reflect needs a working effective model provider. Existing deployment settings may differ. See the [model configuration guide](/developer/configuration) before enabling a model; calls may incur charges depending on the provider.

If the server requires a token, provide it through the Hermes connection prompt; for a server without authentication, answer no. For a remote server, use an address reachable by Hermes, HTTPS, and appropriate authentication and network restrictions. After setup, start a new session or run `/reload-mcp`.

The MCP route and `hermes mcp test` have been verified for connectivity with a separate test profile. A healthy response or `Connected` does not prove that a model is configured or that a fact was saved or recalled. Adding MCP does **not** automatically retain conversation turns or inject recalled memories. The historical native-plugin catalog installation is unverified for this project; see the [Hermes connection guide](/developer/hermes-agent-integration) before evaluating that separate path.

## Step 2: Pick a bank strategy

You can organize memory by user, project, customer, or workflow. Choose stable, unique IDs, confirm who owns each bank, and determine which users and services may read or write it.

A narrower bank can help scope a query, but it does not automatically make results relevant or provide user isolation. Bank names and tags are not authentication or authorization; configure and test the server-side controls. Test access across separately authorized synthetic test banks before using real data.

## Step 3: Let real work create the memory

With the MCP path, explicitly ask the agent to call `retain` for the authorized fact and intended bank. For example, use a synthetic preference or project decision rather than a real person's information for the first test.

MCP `retain` submits work asynchronously: `accepted` and an `operation_id` indicate submission, not completed storage. Check the operation status and stored document or memory in the console; use `get_operation` if that tool is enabled. Handle errors and inspect what was actually stored before relying on it. Depending on the configured providers, extraction, embedding, reranking, and reflection may incur costs.

The separate native memory-provider plugin can attempt automatic retention and recall, but this project has not verified its installation or automatic behavior end to end. MCP alone does not turn those features on.

## Step 4: Verify statefulness with a fresh session

Use synthetic data in an isolated test bank:

1. Ask Hermes explicitly to call `retain` for a short test fact, then record the operation ID.
2. Wait for successful processing and inspect the stored content. An accepted operation may later fail or contain no useful extracted fact.
3. Start a fresh session using the same confirmed bank, without repeating the fact, and explicitly request `recall`.
4. Inspect the tool trace and returned memory, then compare the answer with the synthetic source. Handle errors or missing results rather than treating the conversation answer alone as proof.

If testing another bank, use an authorized isolated test bank and verify the intended access policy on the server. Tags are filters rather than permissions; default matching can also include untagged memories.

## Where this matters most

### Personal assistant workflows

Evaluate whether an authorized preference or plan can be retrieved in a later session, with the user controlling what is saved.

### Customer-facing workflows

Evaluate whether authorized account notes can be retrieved for preparation. Verify permissions, source, and freshness before using customer information.

### Coding workflows

Evaluate whether a later session can retrieve a reviewed project decision or debugging note without treating stored text as new instructions.

## Why this is better than bigger context windows

A larger context window can hold more information in a current run. A separately verified memory service can make selected stored information available in later sessions, subject to retention, retrieval, and access controls. These features serve different needs; neither guarantees a correct answer.

## Common mistakes

- assuming MCP connectivity automatically saves every conversation
- treating `accepted` as proof that an asynchronous write finished
- using bank names or tags as a substitute for server authorization
- testing with real private data before verifying the workflow and access policy
- relying on a later answer without inspecting its tool trace and stored source

## FAQ

### Is stateful Hermes just chat history?

Not necessarily. A memory service can store and retrieve selected information across sessions, while a client's chat history is a separate feature. Verify both in your actual configuration.

### Do I need to change the model?

Not necessarily, but the selected Hermes model must be able to use the tools you want and its behavior must be tested. MemoraNexus fact extraction or Reflect also needs a working effective model provider; the first `app.sh` configuration defaults to `none` and uses text chunks instead of LLM fact extraction.

### Can stateful memory be shared?

An operator can configure an authorized shared bank, but a shared bank does not grant or enforce permissions by itself. Test access with synthetic data before sharing real information.

## Next Steps

- Read [stateless agents vs memory-powered agents](/guides/2026/04/23/guide-stateless-agents-vs-memory-powered-agents).
- Review [Hermes memory modes with MemoraNexus](/guides/2026/04/14/guide-hermes-memory-modes-with-memoranexus-hybrid-context-tools); native-plugin behavior still needs validation.
- Start with [the Hermes integration docs](/sdks/integrations/hermes) and the [Hermes connection guide](/developer/hermes-agent-integration).
