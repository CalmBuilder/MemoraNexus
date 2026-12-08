---
title: "Guide: Use Shared Hermes Memory Across Devices"
authors: [benfrank241]
date: 2026-06-02T15:00:00Z
tags: [how-to, hermes, memory]
description: "Connect authorized devices to a server you operate and verify shared memory and access controls."
image: /img/guides/guide-hermes-cross-device-memory-self-hosted-en.svg
hide_table_of_contents: true
---

![Use Shared Hermes Memory Across Devices](/img/guides/guide-hermes-cross-device-memory-self-hosted-en.svg)

Local memory on separate Hermes installations does not automatically merge. Authorized clients can connect to one MemoraNexus server you operate and use the intended bank, then verify the actual writes and recalls.

:::warning Verification and access
No MemoraNexus managed cloud is configured for this project. Historical cloud signup and installation instructions do not apply to the current deployment. This page describes a self-hosted approach; real Windows, macOS, and remote Hermes conversations have not been verified end to end. The default server has no account-level authentication; bank IDs and tags do not provide authentication or authorization.
:::

<!-- truncate -->

> **Quick answer**
>
> 1. Start and secure a server you operate and make it reachable by authorized devices.
> 2. Follow the [Hermes integration guide](/developer/hermes-agent-integration) for the client version you actually use.
> 3. Share a bank only for data that should be shared, with server-side authorization.
> 4. Write a synthetic fact on device A, confirm completion, then recall it on device B.
> 5. Do not treat different bank names as proof of security isolation.

## Why local memory is not enough across devices

A local file or database on one machine does not automatically appear on another. Clients need access to the same persistent server and permission for the intended bank. Actual writes and recalls still depend on the plugin, server, and operation results.

## Step 1: Choose a server you operate {#step-1-choose-memoranexus-cloud}

On supported Linux systems, the project documents starting from source with `./app.sh start`. The initial generated configuration defaults to `MEMORANEXUS_API_LLM_PROVIDER=none`: Retain stores text chunks without structured fact extraction. Fact extraction and Reflect require an effective model configuration and may incur charges. On a remote device, `127.0.0.1` refers to that device itself; use an address it can actually reach.

The default server has no account-level authentication, and listening on `0.0.0.0` permits network-reachable clients to connect. Before cross-device use, configure and test network restrictions, transport encryption, authentication, and authorization; do not expose an unprotected server to the public internet. See the [Hermes integration guide](/developer/hermes-agent-integration) and [Windows and Mac guide](/guides/2026/06/02/guide-share-hermes-memory-across-windows-and-mac).

## Step 2: Make your bank strategy explicit

Choose bank IDs based on authenticated users, projects, or teams. Clients meant to share should point to the same server and bank and be individually authorized. Different bank names route data; they do not automatically prevent another client from accessing a bank.

For example, use `project-demo` for a synthetic project and verify the resolved bank on each device. Keep unrelated personal information and other customers' data within their authorized boundaries.

## Step 3: Verify the flow end to end

1. On device A, submit a synthetic fact with the configured retain operation.
2. Check the target server, bank ID, and asynchronous operation result; confirm the write completed.
3. On device B, connect to the same server and bank, recall the fact, and inspect the result.
4. Test authorization using a second identity that must not have access.

A successful connection or plugin status does not prove automatic writes, recalls, or cross-device conversation. Real verification may call a configured model and incur charges.

## Best use cases for cross-device memory

### Personal assistant workflows

Continue using a user's authorized preferences or context across that user's approved devices.

### Coding workflows

Retrieve a project's conventions and confirmed decisions from two workstations after checking each resolved bank ID.

### Team operations

Share project documents or common decisions only with explicit authorization; separately manage member identity, read/write rights, and data retention.

## When not to share a bank

Separate customers, projects without sharing permission, sensitive personal information, and other unauthorized data according to actual access rules. Separate banks help organize data, but operators must still implement and verify authentication and authorization.

## Common mistakes

- Using different server addresses or bank IDs on the two devices.
- Combining unrelated projects or customers in one bank without authorization.
- Treating a bank name, tag, or network connection as authorization.
- Checking only device A instead of verifying device B's recall and operation results.

## FAQ

### Can I share one bank across laptop and server?

You can configure both to use an authorized server and bank, then test the actual clients.

### Do I need the same local Hermes install path on every machine?

No. Each client needs access to the intended server and bank and must actually perform the write and recall.

### Should teams share one bank too?

Only when the workflow requires sharing and the relevant people are authorized. Separate personal and customer data according to permissions.

## Next Steps

- [Connect Hermes Agent](/developer/hermes-agent-integration)
- [Use Hermes memory across Windows and Mac](/guides/2026/06/02/guide-share-hermes-memory-across-windows-and-mac)
- [Move selected local memory to a self-hosted service](/guides/2026/04/20/guide-move-hermes-memory-from-local-files-to-memoranexus-cloud). The [single-bank versus multi-bank comparison](/guides/2026/04/16/comparison-single-bank-vs-multi-bank-memoranexus) is historical; recheck its claims and commands before use.
