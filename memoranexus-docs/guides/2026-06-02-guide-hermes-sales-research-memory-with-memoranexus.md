---
title: "Guide: Use Hermes for Sales Research with Persistent Memory"
authors: [benfrank241]
date: 2026-06-02T15:00:00Z
tags: [how-to, hermes, sales, memory]
description: "Try self-hosted MemoraNexus with Hermes MCP for sales research, and verify memory operations and access controls in your own environment."
image: /img/guides/guide-hermes-sales-research-memory-with-memoranexus.svg
hide_table_of_contents: true
---

> **Deployment and verification:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. The MCP connection and `hermes mcp test` have been verified against a running service in a separate test profile. Native plugin installation, automatic retain/recall, and the sales workflow below have not been verified end to end. Use a server and credentials you operate.

![Guide: Use Hermes for Sales Research with Persistent Memory](/img/guides/guide-hermes-sales-research-memory-with-memoranexus.svg)

For **sales research**, a memory service can help an agent retrieve account notes, stakeholder context, objections, and prior decisions across sessions. This guide describes a workflow to test with Hermes and self-hosted MemoraNexus; it does not establish that the agent will always save or retrieve the right information.

Use explicit MCP tool requests first, inspect their results, and verify the actual memories. A bank can organize an account's data, but its name or selection is not an access-control policy.

<!-- truncate -->

> **Quick answer**
>
> 1. Connect a separate Hermes test profile to a self-hosted MemoraNexus MCP endpoint.
> 2. Choose and authorize a stable test bank and confirm its ownership.
> 3. Ask Hermes explicitly to retain synthetic research notes, then check processing.
> 4. Start a later session, request recall, and check the tool trace and returned facts.
> 5. Verify server-side authentication and access before using real sales information.

## Why memory matters for sales research

Account research can accumulate over time from a company website, a 10-K, public profiles, meeting notes, and team handoffs. A memory workflow can make relevant information easier to find later, including:

- which teams a buyer cares about
- tools the account already uses
- objections raised in a previous conversation
- an initiative or deadline behind a decision
- a competitor mentioned in the deal

Treat retrieved information as a starting point: verify its source, date, and relevance before using it in a customer-facing decision.

## Step 1: Connect Hermes to MemoraNexus

Start a server you operate, configure network access and authentication appropriate to the deployment, and create a unique test bank after confirming that its ID is unused and authorized. The default server has no account authentication; a bank ID alone does not restrict access. Choose only the MCP tools the agent should be allowed to use and enforce permissions on the server.

Run the following from the MemoraNexus repository with Hermes already installed. It assumes Hermes and MemoraNexus run on the same machine, `sales-demo` is your confirmed test bank, and you are using a separate Hermes test profile so existing settings are not overwritten. If you choose a different test bank, replace `sales-demo` in the URL:

~~~bash
./app.sh start
curl -fsS http://127.0.0.1:8888/health/ready
hermes mcp add memoranexus --url "http://127.0.0.1:8888/mcp/sales-demo/"
hermes mcp test memoranexus
~~~

When `./app.sh` creates its configuration for the first time, it defaults to `MEMORANEXUS_API_LLM_PROVIDER=none`: retain uses text chunks without LLM fact extraction, and Reflect needs a working effective model provider. Existing deployment settings may differ. See the [model configuration guide](/developer/configuration) before enabling a model; calls may incur charges depending on the provider.

For a server without authentication, answer no to the connection prompt. If your server requires a token, enter the operator-provided token through the prompt. For a remote server use a reachable address, HTTPS and appropriate authentication and network restrictions. Readiness and `Connected` show service and MCP connectivity; they do not prove a model is configured, a fact was saved, or a sales workflow will succeed. Start a new session or run `/reload-mcp` after configuring the connection.

The MCP route and `hermes mcp test` were verified with a separate test profile against a running service. That test does not prove that a model will select tools correctly. Adding MCP also does **not** enable automatic conversation retention or recall. The historical native-provider catalog installation has not been validated for this project; see the [Hermes connection guide](/developer/hermes-agent-integration) before evaluating that separate path.

## Step 2: Pick the right bank strategy

One bank per account is one possible way to organize research. Illustrative IDs include:

- sales-acme
- sales-globex
- sales-initech

An account team may instead choose an authorized portfolio bank when shared context is useful. Confirm IDs are unique and stable, and check which people and services may read or write each bank. Separate banks can help scope retrieval but do not by themselves authenticate users or enforce authorization. Test the actual permissions in an isolated environment, including attempts to access a second test bank authorized for that check.

## Step 3: Decide what should become memory

Start with synthetic data in an isolated test bank. In an approved business workflow, short, dated notes with a source and the decision context can be more useful than an unreviewed transcript. Examples of synthetic facts include:

- “The VP of Operations may be the champion.”
- “The renewal date is in October.”
- “Security review is the main blocker.”
- “The current stack includes Salesforce, Snowflake, and Zendesk.”
- “The buyer responded better to the compliance angle than to the automation angle.”

Before sending real sales information to any model or service, follow the access and data-handling rules for your deployment. Extraction, embedding, reranking, and reflection may incur charges depending on configuration.

## Step 4: Use Hermes in the highest leverage moments

### Account prep before a call

After a verified write, ask for a recall and inspect the tool trace. For example:

~~~text
What do we already know about this account, and what should I ask on today's call?
~~~

Check which bank was queried and whether the returned stakeholder notes, prior objections, and questions are accurate and current. The agent may fail to call a tool or may omit a relevant fact.

### Research between calls

When an authorized user decides a new fact is worth keeping, explicitly ask Hermes to call `retain` on the intended bank. MCP retain is asynchronous: an `accepted` response and `operation_id` mean the work was submitted, not that the memory is ready. Inspect the operation status and stored content in the console, or use `get_operation` when that MCP tool is enabled.

### Handoffs between teammates

An authorized team can evaluate a shared bank for handoffs. Verify each person's access and the completeness and freshness of the retrieved notes; a shared bank does not itself grant or restrict access. Human review remains necessary before acting on a handoff.

## Step 5: Verify recall is helping, not hurting

Use an isolated test bank and synthetic account facts:

1. Explicitly request a `retain` call for a short fact and inspect the returned operation ID.
2. Wait for the operation to finish successfully; inspect the actual stored document or memory and handle errors.
3. In a new session, explicitly request `recall` for the same bank and inspect the tool trace and returned facts.
4. Compare the result with the synthetic source. For a second account, use a separately authorized test bank and verify the intended access policy on the server.

If recall is noisy or empty, check the selected bank, completed write, query, and configured extraction mode. Narrower banks may help organize retrieval, but they do not guarantee relevance or security. Tags are filters, not permissions; default matching can also include untagged memories.

## What this workflow is good at

Potential uses to evaluate include:

- account research revisited over time
- multi-touch outreach and follow-up
- handoffs within authorized deal teams
- technical-sales preparation across calls
- founder-led discovery, follow-up, and proposal work

The value depends on the quality of the stored material and on verified behavior in your own environment. A one-off lead that is never revisited may benefit less.

## Common mistakes

- **Assuming bank names enforce permissions** — configure and test server-side authentication and authorization
- **Assuming MCP saves every conversation automatically** — request and verify the actual tool calls
- **Saving raw notes without context** — retain concise, sourced facts and decisions that the user is authorized to share
- **Changing bank IDs without a migration plan** — stable IDs help the workflow find the intended data
- **Expecting memory to replace a CRM** — it can assist research and preparation, but it is not the system of record

## FAQ

### Should I use one bank per rep or per account?

Choose based on retrieval scope and the permissions your team can enforce. An account-specific bank can reduce unrelated context; it does not by itself isolate users.

### Can a sales engineer and AE share the same bank?

They can evaluate a shared bank if the operator has authorized both users and configured the necessary controls. Confirm behavior with a separate test before using customer information.

### Does this replace Salesforce or HubSpot?

No. A verified memory workflow can complement a CRM during research and preparation; it does not replace the system of record.

## Next Steps

- Start with [the Hermes integration docs](/sdks/integrations/hermes) and the [Hermes connection guide](/developer/hermes-agent-integration).
- Read [single bank vs multi-bank with MemoraNexus](/guides/2026/04/16/comparison-single-bank-vs-multi-bank-memoranexus); verify the access controls in your own deployment.
- If multiple devices or teammates need access, configure a server you operate and explicitly test its network and authorization rules.
