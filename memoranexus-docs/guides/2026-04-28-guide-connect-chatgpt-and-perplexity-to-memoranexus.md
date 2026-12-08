---
title: "Connect ChatGPT and Perplexity to MemoraNexus Memory"
authors: [benfrank241]
date: 2026-04-28T14:00:00Z
tags: [integrations, chatgpt, perplexity, guide]
description: "Understand the address, authentication, and testing prerequisites for connecting MCP clients to MemoraNexus."
image: /img/guides/guide-connect-chatgpt-and-perplexity-to-memoranexus-brand.svg
hide_table_of_contents: true
---

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


![Connect ChatGPT and Perplexity to MemoraNexus Memory](/img/guides/guide-connect-chatgpt-and-perplexity-to-memoranexus-brand.svg)

Clients that support remote MCP may connect to a MemoraNexus server you operate and use its memory tools. Check [the ChatGPT integration guide](/sdks/integrations/chatgpt), [the Perplexity integration guide](/sdks/integrations/perplexity), [the MCP server docs](/developer/mcp-server), and [the docs home](/) as you configure your deployment. Connector availability and authentication depend on the client and your account.

<!-- truncate -->

## The quick answer

- Cloud clients cannot reach `localhost` on your computer. Provide an accessible secure endpoint or a supported secure tunnel.
- MCP can be open by default; configure access control before exposing it. OAuth requires separate setup and is not automatically provided by this project.
- Tool invocation depends on the client and model. Start with disposable test banks; share a bank only when the users are authorized to share its contents.

## What changed in the docs

The [ChatGPT](/sdks/integrations/chatgpt) and [Perplexity](/sdks/integrations/perplexity) pages describe MCP connection patterns. Check their instructions against the current client and your own deployment.

That matters because these integrations are only half finished if the connector exists but the model never calls it. The new docs make that explicit: wire up the connector first, then teach the tool when to retain and when to recall.

## Connect ChatGPT first

The following endpoint is for a local test on the machine running MemoraNexus:

```text
http://localhost:8888/mcp/default/
```

`default` is the bank ID. This localhost URL is not a hosted endpoint and cannot be reached directly by a cloud client. Follow [OpenAI's current custom MCP instructions](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt) to provide an accessible endpoint or supported tunnel and whichever authentication you actually configured.

Use a disposable bank to save a test fact and retrieve it in a new conversation. Check the actual tool calls and returned content before connecting real data.

## Connect Perplexity second

If your Perplexity account supports custom remote connectors, check its current setup and authentication requirements. Availability may vary with the account and client version.

Provide your actual accessible MCP endpoint and configure the required authentication. This project does not automatically provide an OAuth server. You can ask the assistant to retain useful findings and recall prior context, but tool use depends on the client and model.

Perplexity is strongest when it combines current web search with what you already learned in earlier research sessions. That is the piece MemoraNexus adds.

## Decide whether you want separate or shared memory

There are two sane starting points:

1. **Separate banks** for ChatGPT and Perplexity, which is simpler and reduces accidental mixing.
2. **A shared bank** when the two tools are working on the same project and should build on the same research, decisions, and constraints.

If you are unsure, start separate. Then move to a shared setup once you have a concrete reason. A bank ID selects a resource; it does not authenticate or authorize its user. See [the MCP server docs](/developer/mcp-server) and [the Perplexity guide](/sdks/integrations/perplexity).

## Troubleshooting the first connection

The most common misses are boring, but they are also fixable:

- The connector exists, but the model never calls it. This is usually a custom instructions problem.
- Authentication succeeds, but tool calls return empty results. Check the selected bank, its contents and tag filters.
- One tool works and the other does not. Compare the actual URLs, bank IDs and access permissions configured for each client.
- The connector option is missing. Check whether your account and workspace support it.

Treat the setup as three separate checks: connector added, configured authentication accepted, and tool behavior validated in a real conversation.

## FAQ

### Do I need API keys inside ChatGPT or Perplexity?

It depends on the authentication configured for your deployment and supported by the client. OAuth is not automatically configured.

### Should I enable automatic retention immediately?

First verify writing and recall with a disposable test bank, then decide whether to ask the assistant to retain information proactively. Prefer durable facts, decisions, and findings; the client and model decide whether to call the tools.

### Which tool should I wire up first?

Start with the one you use more often. ChatGPT is usually the better first setup for reasoning workflows, while Perplexity is a strong second step for research heavy work.

## Next Steps

- MemoraNexus Cloud (managed service not configured)
- [the ChatGPT integration guide](/sdks/integrations/chatgpt)
- [the Perplexity integration guide](/sdks/integrations/perplexity)
- [the MCP server docs](/developer/mcp-server)
- [the docs home](/)
