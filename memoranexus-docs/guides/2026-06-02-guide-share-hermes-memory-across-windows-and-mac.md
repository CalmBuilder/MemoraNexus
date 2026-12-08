---
title: "Guide: Share Hermes Memory Across Windows and Mac"
authors: [benfrank241]
date: 2026-06-02T15:00:00Z
tags: [how-to, hermes, windows, mac, memory]
description: "Connect two devices to a self-operated MemoraNexus service and verify access to the same test memory."
image: /img/guides/guide-share-hermes-memory-across-windows-and-mac.svg
hide_table_of_contents: true
---

![Guide: Share Hermes Memory Across Windows and Mac](/img/guides/guide-share-hermes-memory-across-windows-and-mac.svg)

Two devices can potentially retrieve the same memories when their clients connect to the same persistent service and an authorized bank. No MemoraNexus managed cloud is configured; operate your own service.

<!-- truncate -->

:::warning Verification scope
This page describes a cross-device configuration idea. Real Hermes conversations on Windows and macOS have not been validated end to end here. Test each client and its tool calls separately; model calls may incur charges.
:::

## Why this matters

Locally stored memories on separate machines do not merge automatically. A shared service, intended bank and verified access are needed. Bank IDs route data; they do not provide authentication or authorization.

## Step 1: Put both installs on the same backend

On supported Linux systems, run `./app.sh start` from the MemoraNexus checkout. Configure each client using [Connect Hermes Agent](/developer/hermes-agent-integration). A first-generated configuration defaults to `LLM_PROVIDER=none`: retention can store text chunks, while model-based fact extraction and Reflect require a configured model. Existing installations use their actual configuration; model calls may incur charges.

On a remote device, `127.0.0.1` refers to that device itself; use the address that device can reach. The default server has no account authentication, and listening on `0.0.0.0` permits network clients to connect. Before cross-device use, configure and verify network access, encryption, authentication and authorization; do not expose an unprotected service to the public internet.

## Step 2: Keep bank naming consistent

Create a unique test bank such as `cross-device-test` and configure the same ID on both clients. Before using a real bank, check each client's authorization. Different customers and permission scopes need server-side controls; bank names and tags alone do not isolate users.

## Step 3: Test the platform handoff

1. On Windows, use synthetic data and an enabled tool to attempt to retain a short test text.
2. Wait for the operation and inspect the target bank and stored content in the console.
3. On Mac, recall from the same bank and inspect the result and sources.
4. Test the reverse direction and verify unauthorized clients are denied.

An MCP connection or plugin status alone does not prove automatic retention, recall or cross-device conversations succeeded. Inspect actual tool calls and results.

## Good use cases

### Workstation plus laptop

Work on a project at a desktop and retrieve authorized project memories from a laptop.

### Team workflows across mixed operating systems

Team members may share a service after identity and access boundaries are established.

### Personal assistant continuity

Verify what is stored and who can access it before sharing personal preferences between devices.

## What should stay separate

Plan separate scopes for customers, unrelated projects and personal versus team data. Banks organize data but require server-side authentication and authorization.

## Common mistakes

- Using a different service or bank on each device.
- Using `127.0.0.1` on a remote client and reaching that client's own machine.
- Testing recall before the retain operation completes.
- Writing personal or sensitive content into a bank others can access.

## FAQ

### Does this require the same filesystem layout on both machines?

Not necessarily. Clients using the same remote service and bank can have different local paths; test each integration.

### Is Cloud required?

No managed cloud is required. Both clients need safe access to the same service you operate; this project has no configured managed cloud.

### Can this work for team-shared repo memory too?

A shared design is possible after authentication, authorization and data boundaries are established and verified.

## Next Steps

- Read [Connect Hermes Agent](/developer/hermes-agent-integration) and the [Hermes integration docs](/sdks/integrations/hermes).
- See [Business scenarios](/developer/business-scenarios).
- The earlier [cloud-oriented article](/guides/2026/06/02/guide-hermes-cross-device-memory-with-memoranexus-cloud) is historical and does not indicate a configured managed service.
