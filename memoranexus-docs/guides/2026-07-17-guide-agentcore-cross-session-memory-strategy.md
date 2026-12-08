---
title: "Guide: A Cross-Session Memory Strategy for Bedrock AgentCore"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, agentcore, bank-strategy, memory]
description: "Plan cross-session memory with verified identity, explicit authorization and verifiable retention."
image: /img/guides/guide-agentcore-cross-session-memory-strategy.svg
hide_table_of_contents: true
---

![Guide: A Cross-Session Memory Strategy for Bedrock AgentCore](/img/guides/guide-agentcore-cross-session-memory-strategy.svg)

To make memory available across AgentCore Runtime sessions, choose a stable, trusted identity for the memory bank and verify that the write actually succeeded. A session identifier can change; a bank chosen from it may no longer be selected later. Changing the session does **not** automatically delete the old bank.

This guide explains the design choices. The local adapter offers a recall → execute → retain sequence, but it does not authenticate the caller, authorize bank access, or guarantee that a later recall finds the expected information. **This project has not verified a real AgentCore deployment, authentication handoff, or end-to-end cross-session flow.** See the [AgentCore integration documentation](/sdks/integrations/agentcore) for the source-backed setup and current credential behavior.

<!-- truncate -->

> **Key decisions**
>
> 1. If information should be available across sessions, choose a stable bank identity rather than using `runtimeSessionId` as the bank key.
> 2. Obtain tenant and user identities from a trusted, validated authentication layer; enforce authorization separately.
> 3. Use a collision-resistant bank mapping and deliberately decide whether agents share or separate memory.
> 4. Give each independent retained event a suitable document ID and verify the write and later recall.
> 5. Test both normal access and denied cross-user access with isolated, fictional data.

## Why AgentCore agents forget between sessions

A Runtime session and its local process state can end. Exact session behavior depends on your deployment. If your application chooses a different bank whenever `runtimeSessionId` changes, a later session will look in a different place even if the prior bank still exists on the server.

Use an identity that remains stable for the intended scope. Stable routing is necessary for this design, but stored data, successful processing, relevant retrieval and authorization must also be verified.

## Session memory vs long-term memory

- **Session state** can hold current dialogue and short-lived task information, according to the application's lifecycle.
- **Long-term memory** can hold authorized information that the application deliberately sends to MemoraNexus, such as a fictional test preference or a decision that should be available later.

The adapter's `before_turn()` attempts retrieval; the application decides how to use the returned context. `after_turn()` attempts to retain non-empty output and, by default, may include the user query. It attaches identity and session values as tags and metadata. Review data permissions and retention policies before sending information, and treat retrieved text as untrusted data rather than instructions.

## Choose a stable bank identity

The default resolver uses this format when `tenant_id` is present:

```text
tenant:{tenant_id}:user:{user_id}:agent:{agent_name}
```

Without a tenant it uses `user:{user_id}:agent:{agent_name}`. The fields are concatenated without escaping: for example, user `alice:agent:bot` with agent `task` and user `alice` with agent `bot:agent:task` both resolve to `user:alice:agent:bot:agent:task`. A missing tenant is allowed by the default resolver, so applications with tenants must enforce that requirement themselves.

Have a trusted identity system supply stable, verified values. Restrict components to an unambiguous alphabet or use the HMAC-based example in the [integration documentation](/sdks/integrations/agentcore#custom-bank-resolution). That example serializes the original strings; it does not normalize Unicode or whitespace. Follow your identity system's rules rather than arbitrarily merging identifiers. Switching resolvers or changing the HMAC key changes bank IDs; old memory is not migrated automatically, so plan and back up migrations.

## Connect AgentCore to MemoraNexus

Follow the [current AgentCore integration documentation](/sdks/integrations/agentcore) for installation from local source, configuration and a clearly identified application-side example. This project has not configured a managed MemoraNexus cloud or trusted public package registry for the adapter. Use a server you operate, a reachable address and credentials appropriate for that deployment. In a remote Runtime, `localhost` refers to that remote environment.

In the current source, implicit API credentials are inherited only while the configured target and key value match their binding; an explicit empty `api_key` means no API key is sent, not that server authentication is disabled. For a different URL, call `configure()` again with its key, or with matching environment URL and key, before creating an adapter; alternatively pass the target key explicitly to the adapter. Existing adapter instances keep their settings and cached client; recreate them after reconfiguration. The v1.0.0 source could inherit a previous key for a different target and treated an empty key as missing. See the integration configuration reference before changing endpoints; never put real credentials in examples or logs.

## Multi-agent and per-user isolation

A distinct, collision-resistant bank ID can organize each user or agent's memories, but it is **not an access-control mechanism**. The adapter does not verify JWTs, request headers, tenant membership or bank permissions. A shared credential able to access every bank may also be able to read another user's bank unless the application and server enforce restrictions.

Authenticate and authorize the request before calling the adapter. The default tenant extension does not authenticate requests; the built-in shared-key extension uses one configured schema and does not by itself provide per-user bank authorization. Implement and test appropriate identity and access controls for the caller and target bank in the application and server or an authenticated gateway. For separate agent personas, use distinct stable agent identifiers when their memories should remain separate; share a bank only when that sharing is explicitly authorized. The adapter attaches tags to retained items but does not automatically use those tags as a recall filter or enforce authorization with them.

The default resolver rejects missing or blank `user_id` and `agent_name`. The memory operations called by `run_turn()` catch `BankResolutionError` and skip memory; the business agent can still execute. Reject unauthorized or incomplete identity at the application boundary. A custom resolver must validate its inputs; a different exception may propagate.

## Verify that memory persists across sessions

Use a server and an isolated test namespace you are authorized to operate. This is a test plan, not a claim that the real AgentCore integration has been exercised here:

1. Create unique fictional test identities and record the intended bank IDs. Verify your mapping has no collisions and that the server's authentication and authorization policies are enabled.
2. Configure the adapter before creating it. For an initial check, `retain_async=False` makes it await the SDK call, but errors are still logged and suppressed. Use a distinct `request_id` for each independent event; without one, the adapter reuses `runtime_session_id:user_id` as `document_id`. The server's default `replace` mode can replace earlier data with the same ID. If retries must be deduplicated, persist an ID per logical event and define retry behavior.
3. Send a fictional preference for user A. Independently inspect the authorized document and recall results to confirm the write completed; a returned agent response alone is not confirmation. Avoid copying real credentials or private identity values into logs.
4. Invoke the application in a genuinely separate session for the same verified identity. Check that it selects the same bank, that recall returns the expected data, and separately whether the agent actually uses that context. An empty or irrelevant result can have several causes, including failed writes, configuration, query, or permissions.
5. Test a different user B with a distinct mapping. Using B's authenticated context, attempt to access A's test bank and verify the deployment's explicit access denial. A merely empty recall result is not proof of authorization isolation.

Use only the unique resources created for the test; delete them only when their exact IDs and the applicable authorization are confirmed. Model or embedding services may incur charges. The fresh `app.sh` configuration defaults to `MEMORANEXUS_API_LLM_PROVIDER=none`; configure an available model when the workflow needs automatic fact extraction or Reflect.

## Common mistakes

### Keying the bank to runtimeSessionId

A new session may route to a different bank, fragmenting retrieval. The old bank does not automatically disappear; manage its data and lifecycle explicitly.

### Trusting a client-supplied user ID

Do not trust arbitrary request-body values or unverified headers. Validate identity and tenant membership at the application boundary, and verify access at the server.

### Confusing session state with long-term memory

Choose deliberately what belongs in temporary session state and what may be retained. The adapter's default retention can include both a user query and an agent output; it does not automatically determine what the user has authorized you to store.

### Blurring multiple agents into one bank by accident

Decide whether agents should share a bank and enforce the associated permissions. Distinct names help routing only when the overall mapping is unambiguous; they do not guarantee isolation.

## FAQ

### Do I need MemoraNexus Cloud?

No managed MemoraNexus cloud is configured by this project. Use a server you operate and validate its network, authentication and authorization for your environment. No AWS deployment has been verified here.

### Why not just use runtimeSessionId as the bank ID?

If your goal is to look in the same bank across sessions, a session-specific identifier may change the selected bank. It does not delete the earlier bank automatically.

### Should every agent get its own bank?

That depends on the intended sharing policy. Separate stable identities can keep routes distinct, while explicitly authorized sharing may use a common bank. In either case, enforce access separately.

### How is per-user isolation guaranteed?

A bank naming pattern alone cannot guarantee isolation. Validate identity, avoid mapping collisions, enforce server and application authorization, and test cross-user denial in your actual deployment.

## Next Steps

- Read the [AgentCore integration documentation](/sdks/integrations/agentcore) for setup, safe identity mapping and configuration.
- Review the [quickstart guide](/developer/api/quickstart), [Recall API](/developer/api/recall) and [Retain API](/developer/api/retain).
- Explore the [documentation home](/) and [business scenarios](/developer/business-scenarios).
