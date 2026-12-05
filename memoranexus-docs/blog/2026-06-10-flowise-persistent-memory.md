---
title: "Flowise Persistent Memory: Drop-In Tool Nodes for Any Chatflow"
authors: [benfrank241]
slug: "2026/06/10/flowise-persistent-memory"
date: 2026-06-10T12:00
tags: [flowise, memory, persistent-memory, memoranexus, agents, langchain, tutorial]
description: "Add persistent long-term memory to any Flowise chatflow or agent with MemoraNexus. Three Tool nodes (Retain, Recall, Reflect) drop straight into a Conversational Agent and share one MemoraNexus API credential."
image: /img/blog/flowise-persistent-memory-brand.png
hide_table_of_contents: true
---

> **Package availability:** MemoraNexus-branded packages are not currently published. Package-manager installation commands on this page are historical examples and should not be run until a trusted release is configured. Use the source in this repository; on supported Linux systems, start the server from the repository root with `./app.sh start`. Individual integrations require separate validation.

> **Historical upstream material:** This article was adapted from the upstream project. Its performance figures, adoption claims, integrations and hosted features describe their original context and are not verified claims about this MemoraNexus deployment.

> **Historical service notice:** This article describes an upstream hosted offering. MemoraNexus has no configured managed cloud, hosted signup or hosted inference service. Use a server you operate; historical hosted-service and pricing instructions below are not current.


![Flowise Persistent Memory with MemoraNexus](/img/blog/flowise-persistent-memory-brand.svg)

[Flowise](https://flowiseai.com) is the visual chatflow builder for LangChain. You drag chat models, tools, and agents onto a canvas, connect them, and ship a working assistant without writing the orchestration code. What you can't ship by default is an agent that remembers anything from one session to the next; Flowise chatflows are stateless across runs.

This post is a walkthrough of the new MemoraNexus integration for Flowise. It adds three Tool nodes (Retain, Recall, Reflect) that any chatflow can attach to an agent, sharing one credential and using the same memory bank you'd use from any other MemoraNexus integration.

## TL;DR

<!-- truncate -->

- Three new Tool nodes appear in Flowise under **Tools**: **MemoraNexus Retain**, **MemoraNexus Recall**, **MemoraNexus Reflect**.
- All three return a LangChain `DynamicStructuredTool`, so they slot into any Flowise Conversational Agent, Tool Agent, or custom flow that accepts tools.
- One shared **MemoraNexus API** credential covers all three nodes; configure once, reuse everywhere.
- No hosted MemoraNexus signup is configured. Use a server you operate and configure its endpoint and any required credentials.
- The memory bank is a regular MemoraNexus bank: the same one you'd write to from Claude Code, Cline, Codex, or a direct API call. Memory crosses tools.

## Why Flowise Needs Persistent Memory

Flowise gives non-developers (and developers in a hurry) a real path to a working agent without writing orchestration. Drag a `ChatOpenAI`, drop in a `Conversational Agent`, attach a `Calculator` tool, hit deploy. It works.

What it doesn't do is remember the user. The agent's working memory is the current conversation. Close the chat window and the next session starts from zero. The `BufferMemory` and `ConversationSummaryMemory` nodes in Flowise help within a session, but they don't survive across them and they don't extract or distill anything from the transcript.

For most production use cases this is the limit you hit first. A support agent that re-asks for the account number every visit. A coding assistant that re-relearns the project's conventions every reload. An onboarding flow that forgets where the user left off. You either build the memory layer yourself (Postgres, embeddings, retrieval logic, deduplication) or you don't ship the feature.

MemoraNexus's Flowise nodes give you the second path: drop in a tool, point it at a memory bank, done.

## How It Works

The integration adds three nodes under Flowise's **Tools** category:

| Node | What it does |
| --- | --- |
| **MemoraNexus Retain** | Store free-text content in a memory bank. MemoraNexus extracts structured facts asynchronously after the call returns. |
| **MemoraNexus Recall** | Search a bank for memories relevant to a natural-language query. Returns ranked results. |
| **MemoraNexus Reflect** | Get an LLM-synthesized answer over the bank ("what do we know about X?"). |

Each node, when initialized, returns a LangChain `DynamicStructuredTool` (from `@langchain/core/tools`) with a typed Zod schema. That's important: it means an agent can call the tool with the right shape, and Flowise can wire it into any agent socket that accepts a LangChain tool: Conversational Agent, Tool Agent, OpenAI Function Agent, all of them.

The tool names the LLM sees are `memoranexus_retain`, `memoranexus_recall`, and `memoranexus_reflect`. The agent decides when to call them based on the tool's description and the user's request.

## The Three Tools In Detail

### MemoraNexus Retain

Stores a piece of content into a memory bank. MemoraNexus's extractor pulls structured facts out of it after the call returns, so the tool itself completes quickly.

**Tool input schema** (the agent fills these in):

```ts
{
  bankId: string,            // which bank to write to
  content: string,           // free-text to store
  tags?: string[],           // optional tags for filtering on recall
}
```

**Node configuration** (set in the Flowise UI):

| Field | Description |
| --- | --- |
| Default Bank ID | The bank to retain into when the agent doesn't pass one. Banks are created on first use. |

If neither the agent nor the node provides a `bankId`, the tool returns a clear error string rather than silently writing to the wrong place.

### MemoraNexus Recall

Searches a memory bank for content relevant to a query.

**Tool input schema:**

```ts
{
  bankId: string,
  query: string,                    // natural language
  budget?: "low" | "mid" | "high",  // search depth (default: mid)
  maxTokens?: number,               // cap on total recall size
  tags?: string[],                  // filter by tags
}
```

**Node configuration:**

| Field | Description |
| --- | --- |
| Default Bank ID | Searched when the agent doesn't pass one. |
| Default Budget | `low` / `mid` / `high`. Default `mid`. Higher values search more memories at higher cost. |

The result is a ranked set of memories serialized as JSON, which the agent reads back as context for its next response.

### MemoraNexus Reflect

Asks MemoraNexus to synthesize an answer from the bank using an LLM, rather than returning raw memories.

**Tool input schema:**

```ts
{
  bankId: string,
  query: string,
  budget?: "low" | "mid" | "high",  // default: mid
}
```

**Node configuration:**

| Field | Description |
| --- | --- |
| Default Bank ID | Reflected on when the agent doesn't pass one. |
| Default Budget | `low` / `mid` / `high`. Default `mid`. |

Reflect is the right tool when the agent needs a summary rather than raw facts. "What does this user prefer?" "What architectural decisions did we make on this project?" The bank does the legwork; the agent gets a synthesized paragraph instead of having to read and combine raw memories itself.

## Setup

Configure a MemoraNexus server URL and any credentials required by that server.

1. No hosted MemoraNexus signup is configured. Use a server you operate and configure its endpoint and any required credentials.
2. Obtain a bearer token from your server operator only if authentication is required.
3. **In Flowise**, open **Credentials** → **Add Credential** → **MemoraNexus API**:
   - **API URL**: an address reachable from Flowise; `http://localhost:8888` is only a local example.
   - **API Key**: an operator-provided token only if authentication is required.
4. Save the credential. All three tool nodes pick it up from the same `memoranexusApi` name.

That's the whole connection step. From here the credential is reusable across every chatflow you build.

## Installation

A note on how the nodes get into your Flowise instance. Flowise distributes node packages from inside its own monorepo (`FlowiseAI/Flowise` under `packages/components/`), not from npm. The shortest path today is to run a local Flowise build with the MemoraNexus source files copied in:

```bash
git clone https://github.com/FlowiseAI/Flowise.git
cd Flowise

# Copy the three MemoraNexus tool nodes
cp -r /path/to/memoranexus/memoranexus-integrations/flowise/nodes/tools/MemoraNexus* \
  packages/components/nodes/tools/

# Copy the shared credential class
cp /path/to/memoranexus/memoranexus-integrations/flowise/credentials/MemoraNexusApi.credential.ts \
  packages/components/credentials/

# Add the MemoraNexus client to the components package
cd packages/components && pnpm add memoranexus-sdk
cd ../.. && pnpm install && pnpm build
pnpm start  # opens http://localhost:3000
```

Once Flowise starts, the three nodes show up in the **Tools** category and the **MemoraNexus API** credential type is available under **Credentials**.

## Example Chatflow: A Conversational Support Agent

The minimal flow that exercises all three nodes:

```
ChatOpenAI ─┐
            │
            ▼
  Conversational Agent ──► (output to chat)
    ├── tools: MemoraNexus Recall   (Default Bank ID: user-{{sessionId}})
    ├── tools: MemoraNexus Retain   (Default Bank ID: user-{{sessionId}})
    └── tools: MemoraNexus Reflect  (Default Bank ID: user-{{sessionId}})
```

1. Drop a **ChatOpenAI** (or any chat model) on the canvas.
2. Drop a **Conversational Agent** and connect the chat model.
3. Drop the three MemoraNexus tool nodes. Attach all three to the agent's `tools` input. Pick the **MemoraNexus API** credential on each one.
4. Set **Default Bank ID** to something session-scoped, e.g. `user-{{sessionId}}`. The agent can still pass a different `bankId` per call, but the node provides this fallback.
5. Deploy and send a message.

With this setup the agent learns, over the course of a few sessions, to:

- Call **Recall** before answering to ground the response in past conversations
- Call **Retain** after meaningful exchanges (decisions made, preferences revealed, problems solved)
- Call **Reflect** when the user asks open-ended questions like "what have we talked about?"

It doesn't take prompt engineering to get this behavior; the tool descriptions are explicit about when each one should fire, and the underlying agent prompts handle the routing. If you want tighter control, you can set the `Conversational Agent`'s system message to nudge the order explicitly ("Always check recall before answering").

## Tradeoffs

**Retain is asynchronous.** The retain call returns when the content lands in the bank, not when the extractor finishes. Facts become recallable within seconds, but a recall fired immediately after a retain may not yet see what you just stored. For chat-style flows this is fine; the next user turn happens after extraction completes. For automated scripts that retain-then-recall in the same run, add a short delay or use Reflect (which doesn't depend on extraction having finished).

**One bank ID per flow turn is the right default.** Multiple tools can use different banks within a single agent run, but most production flows do better with one bank per user (or per project, or per tenant) consistently. Treat `Default Bank ID` as the routing key for the conversation.

**Cloud vs self-hosted.** Cloud removes a lot of moving parts: extraction runs server-side, you don't have to thread an LLM key into the Flowise environment, and memory follows the bank rather than the machine. Self-hosting works the same way once you point the credential's API URL at your instance, but you become the one keeping `memoranexus-api` running.

## Recap

| | Flowise default | With MemoraNexus Tool nodes |
| --- | --- | --- |
| Cross-session memory | None | Persistent, per bank |
| Memory setup | Buffer/summary nodes only | One credential + three tool nodes |
| Fact extraction | None | Async on every retain |
| Cross-bank synthesis | Not available | `Reflect` returns LLM-synthesized answers |
| Bank routing | n/a | Default per node, overridable per call |
| Cross-tool sharing | n/a | Same bank readable from Claude Code, Cline, MCP, API |

## Next Steps

- No hosted MemoraNexus signup is configured. Use a server you operate and configure its endpoint and any required credentials.
- **Integration docs:** [Flowise + MemoraNexus](/sdks/integrations/flowise)
- **Source:** [`CalmBuilder/MemoraNexus/memoranexus-integrations/flowise`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/flowise)
- **MemoraNexus API reference:** [API quickstart](/developer/api/quickstart)
