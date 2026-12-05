---
title: "Historical upstream: One-click memory provider in Hermes Desktop"
authors: [benfrank241]
slug: "2026/06/22/hermes-desktop-memory-provider"
date: 2026-06-22T12:00
tags: [hermes, memory, memoranexus, desktop, integration, release]
description: "Historical upstream article about Hermes Desktop memory. Third-party integration is unverified."
image: /img/blog/hermes-desktop-memory-provider-brand.png
hide_table_of_contents: true
---

> **Historical upstream material:** This article was adapted from the upstream project. Its performance figures, adoption claims, integrations and hosted features describe their original context and are not verified claims about this MemoraNexus deployment.

> **Historical service notice:** This article describes an upstream hosted offering. MemoraNexus has no configured managed cloud, hosted signup or hosted inference service. Use a server you operate; historical hosted-service and pricing instructions below are not current.


![Historical upstream Hermes Desktop memory illustration; third-party integration is unverified](/img/blog/hermes-desktop-memory-provider-brand.svg)

:::note Historical plugin information
The upstream article later described a provider moving to a plugin catalog. A current MemoraNexus listing and Hermes compatibility have not been verified; consult your actual client and deployment configuration.
:::

The historical [Hermes Agent](https://github.com/NousResearch/hermes-agent) article described choosing a memory provider and filling out its settings in the desktop application. The examples below are conceptual diagrams, not screenshots of the current application.

## TL;DR

<!-- truncate -->

- The source showed a **Settings → Memory & Context** provider menu and a configuration panel.
- Its historical fields included **Mode, API key, API URL, Bank ID, and Recall budget**.
- The source described storing credentials as a secret; verify this separately in the client version you run.
- A current MemoraNexus provider listing and third-party compatibility have not been verified.
- No MemoraNexus hosted cloud or signup service is configured.

## What Changed

The upstream article described selecting a provider from a desktop dropdown. Its original image showed **None** selected, with built-in, upstream and Honcho options; it is not evidence that MemoraNexus appears in a current catalog.

![Historical Hermes provider-menu illustration; not a screenshot and current integration unverified](/img/blog/hermes-desktop-provider-dropdown-brand.svg)

The source also described a settings form for its upstream provider. Its behavior, storage and connection must be verified separately in the current client.

## What You Configure

The historical screenshot showed the following fields and example values:

| Setting | Historical example | Current boundary |
| --- | --- | --- |
| **Mode** | `Cloud` for the upstream service | No MemoraNexus managed cloud service is configured. |
| **API key** | Masked | No key is reproduced here; authentication depends on your endpoint. |
| **API URL** | Upstream endpoint omitted | Configure and verify your own server endpoint. |
| **Bank ID** | `hermes-desktop` in the screenshot | A bank ID is a selector and does not grant or enforce authorization. |
| **Recall budget** | `mid` | Historical example, not a verified current default. |

![Historical Hermes provider-fields illustration with example mode, credential, endpoint, bank and budget; not a screenshot](/img/blog/hermes-desktop-config-panel-brand.svg)

The source also discussed a `Local External` mode and a local API URL. The current client's compatibility, URL and credentials must be verified against your deployment.

## The Part Worth Noticing

The upstream article claimed that its provider exposed a fuller configuration panel than other choices. That historical comparison and any present-day catalog availability have not been independently checked here.

## Why It Matters

A settings panel can reduce configuration friction, but the original workflow is not a current integration acceptance test. Verify the provider, actual connection, stored facts, recall behavior and permissions before relying on it.

## Get Started

- **Integration docs:** [Configure MemoraNexus in the Hermes Desktop app](/sdks/integrations/hermes-desktop)
- **Hermes Agent:** [github.com/NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent)
- No hosted MemoraNexus signup is configured. Use a server you operate and configure its endpoint and any required credentials.
- **The native-provider story:** [MemoraNexus Is Now a Native Memory Provider in Hermes Agent](/blog/2026/04/06/hermes-native-memory-provider)
