---
title: "Move Selected Hermes Memory to a Self-Hosted MemoraNexus"
authors: [benfrank241]
date: 2026-04-20
tags: [how-to, hermes, memory, migration]
description: "Preserve local notes, connect an authorized self-hosted service, and verify selected memories after transfer."
image: /img/guides/guide-hermes-local-memory-self-hosted-en.svg
hide_table_of_contents: true
---

![Move selected Hermes memory to a self-hosted service](/img/guides/guide-hermes-local-memory-self-hosted-en.svg)

Hermes' local files do not automatically move when you connect a different memory service. This guide describes a **manual, selective transfer**: keep a protected backup, test a separate bank with fictional data, then explicitly retain only authorized content. It does not promise a byte-for-byte copy, automatic import, or equivalent search results. The URL keeps its historical name so existing links continue to work; it does not point to a cloud service.

:::warning Verification and access
This project has no configured managed cloud. The self-hosted MCP connection and tool listing were tested locally, but a complete migration and automatic native-plugin behavior have not been verified end to end. The native plugin's installation fix is not yet published; follow [Connect Hermes Agent](/developer/hermes-agent-integration) for its current status. The default service does not provide account-level authentication; a bank ID or tag is not an access-control boundary.
:::

<!-- truncate -->

> **Quick answer**
>
> 1. Identify the actual Hermes profile, local files and current service; keep a protected backup.
> 2. Start and secure a self-hosted service, then connect an authorized separate test bank.
> 3. Test a fictional write, its completion, and a recall in a new session.
> 4. Review and explicitly retain only the old information you are permitted to transfer.
> 5. Keep the backup and original setup available until your own acceptance and retention rules are satisfied.

## Prerequisites

You need a working Hermes installation, access to its actual profile and notes, and a MemoraNexus API and PostgreSQL instance you operate or are authorized to use. Profile paths differ across Linux, Windows, WSL2 and custom `HERMES_HOME` settings; check the selected Hermes version rather than assuming `~/.hermes` is the active profile. The API must be reachable from Hermes and protected by the deployment's authentication, authorization, network restrictions and transport security.

On supported Linux systems, the project documents `./app.sh start`. Its initial configuration sets the LLM provider to `none`: Retain stores text chunks, not automatically extracted structured facts; Reflect and model-based fact extraction need an effective model configuration and may incur charges. An external embedding service can also charge. Check deployment-specific settings before sending data.

## Step by step

### 1. Back up the local Hermes memory files

Identify the files and settings that your actual Hermes profile uses. Make a protected backup in a location selected under your organization's policies, with restricted access and encryption as appropriate. Configuration can contain tokens and other secrets; do not paste it into chat, logs or public issues. Do not overwrite the original files or delete them as part of this procedure.

### 2. Decide what should be preserved

Review preferences, project context and decisions with the data owner. Omit passwords, tokens and unrelated personal or customer information. Transfer only data you are authorized to move to the selected server and model provider. Local files, full conversations and provider-specific metadata are not automatically imported by changing a connection.

When enabled and supported by the running Hermes version, the native plugin's separate `mirror_builtin_memory` option is designed to enqueue new built-in `MEMORY.md` / `USER.md` add and replace events. It does not import all existing entries, does not mirror removals, and writes may fail. Its end-to-end installation and automatic behavior remain unverified for this project; do not rely on it as a migration or backup.

### 3. Connect Hermes to your self-hosted service {#3-configure-hermes-for-memoranexus-cloud}

First confirm the API address, transport, identity, authorization and target database. When Hermes runs elsewhere, `127.0.0.1` points to the connecting environment; use its reachable address, not `0.0.0.0`. Use a **new, unique, authorized test bank**, reserving its ID in an isolated environment before creation. Check that it is not an existing user's bank; creating a bank with an existing ID can update its name, so do not assume a same-name create is harmless.

Follow [Connect Hermes Agent](/developer/hermes-agent-integration) to add a single-bank MCP endpoint and test its tools. MCP tool access alone does not automatically save or inject every conversation; the model must call the appropriate tool. The native memory plugin is a separate path and has additional unpublished-fix and verification limits described there. Do not overwrite an existing configuration file with an example or expose credentials in logs.

### 4. Add selected content to the new bank {#4-seed-the-new-bank-if-you-need-continuity-on-day-one}

Start with **fictional** content in the test bank. For a single-bank MCP endpoint with the `retain`, `get_operation` and `recall` tools enabled and authorized, the following is an example of the `retain` tool's arguments:

```json
{"content":"Synthetic Starbridge project owner is Lin Lan.","context":"migration verification"}
```

`retain` may return `status: accepted` and an `operation_id`; acceptance is not completion. If an ID is returned, check it through `get_operation` or the console until it completes, and investigate a failure. These examples do not select a bank themselves: verify the actual single-bank endpoint and identity first. The agent might not choose or successfully execute a requested tool; inspect its tool call and the server result.

After the synthetic test and data-owner approval, explicitly retain the chosen real content in the intended bank. If you summarize or use a remote model, validate the output and confirm the destination and provider are authorized for that data. Retain may transform or split content depending on configuration; it is not a byte-for-byte migration.

### 5. Verify recall in a fresh session

Start a new Hermes session with the same intended service, authorized identity and test bank. Ask it to call `recall` for the synthetic fact; inspect the actual tool request and returned memory. A possible `recall` argument is:

```json
{"query":"Who owns the synthetic Starbridge project?"}
```

Confirm the returned content and, where available, its source; use the console to inspect the stored document when needed. Do not rely only on an assistant's unaudited answer. Repeat checks for each approved item you transfer; retrieval and model behavior can vary, so one successful test does not prove complete migration. The native plugin's default auto-recall scope may include only observations; new chunk or fact data may need different `recall_types` as explained in the integration guide.

## Verifying it works

### Inspect the active configuration safely {#print-the-active-config}

Check the actual Hermes profile, service address, selected bank, enabled tools and permissions without printing the complete configuration or keys. `hermes mcp test` can check MCP connectivity and listed tools; a connected status does not prove a write or recall. The plugin's status likewise does not prove that automatic retention ran.

### Run a clean-session recall test

Verify the returned operation reached completion and the new session retrieves the expected synthetic content from the intended server and bank. Check the actual operation and, where available, the source or stored document; repeat after a restart if persistence is a requirement. Keep the original files and protected backup until the applicable acceptance and retention policies allow any later change.

## Troubleshooting / common errors

### Recall stopped working after the switch

Check endpoint, authentication, bank, allowed tools, labels, operation status and time for processing. `recall` can return no match even when a write exists; inspect the stored document and settings. A service health check alone does not verify the workflow.

### The assistant feels like it forgot everything

Changing connection settings does not import local files. Confirm the exact old content was reviewed and explicitly retained, then inspect the tool call and result rather than assuming the assistant accessed the intended bank.

### I am seeing staging and production mix together

Verify the actual server, database, credentials and authorized bank on each side. Different bank IDs help route data but do not themselves enforce access control; separate environments and server-side authorization where needed.

## FAQ

### Do I need to migrate every local memory file exactly?

No. Select authorized information according to the use case. If you need archival fidelity, preserve and verify an appropriate separate backup; Retain is not an archival file-copy tool.

### Does keeping a bank ID preserve data after switching servers? {#should-i-keep-the-same-bank_id-forever-after-moving-to-cloud}

No. The same ID on another service or database does not move existing data. Verify the actual target, permissions and explicitly transferred content.

### Is a self-hosted service always better than local files? {#is-memoranexus-cloud-better-than-local-files-for-every-hermes-use-case}

No. Local files and a server have different maintenance, access and recovery requirements. Choose according to your data, workflow and operational capacity; no managed cloud is configured here.

## Next Steps

- [Connect Hermes Agent](/developer/hermes-agent-integration) for MCP and native-plugin prerequisites.
- [Retain API](/developer/api/retain) and [Recall API](/developer/api/recall) for explicit operations.
- [Shared memory across devices](/guides/2026/06/02/guide-hermes-cross-device-memory-with-memoranexus-cloud) for access and persistence checks.
