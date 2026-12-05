---
sidebar_position: 39
title: "Hermes Desktop: Historical Memory Provider Example"
description: "A historical upstream illustration of Hermes Desktop memory-provider settings; current integration is unverified."
---

> **Availability:** The MemoraNexus website, managed cloud, public package and image registries, and historical benchmark services are not configured. Replace example values with services you operate.

> **Historical upstream example:** The images and workflow below describe an upstream version of Hermes Desktop. A MemoraNexus provider listing, plugin-catalog availability, and compatibility with this deployment have not been verified.

# Hermes Desktop

The upstream guide described choosing a memory provider from **Settings → Memory & Context** and configuring it in the desktop app. The diagrams below preserve that historical workflow; they are not screenshots of the current application.

:::tip
For background on the related CLI and plugin approach, see the [Hermes Agent integration](/sdks/integrations/hermes). Verify the actual client, server and authorization behavior in your deployment.
:::

## Setup

The historical source illustrated the **Memory Provider** menu under **Settings → Memory & Context**. Its example showed `None` selected, alongside built-in, upstream and Honcho options; it does not establish a current MemoraNexus listing.

![Historical Hermes provider-menu illustration; not a screenshot and current integration unverified](/img/integrations/hermes-desktop-dropdown-brand.svg)

The source also showed a provider configuration panel with these fields:

![Historical Hermes provider-fields illustration with example mode, credential, endpoint, bank and budget; not a screenshot](/img/integrations/hermes-desktop-config-panel-brand.svg)

| Field | Historical example | Interpretation |
| --- | --- | --- |
| **Mode** | `Cloud` in the upstream example | This is a historical upstream service; no MemoraNexus hosted service is configured. |
| **API key** | Masked | No key is included here. Credential requirements depend on the endpoint you operate. |
| **API URL** | Upstream endpoint omitted | Use the endpoint for your own server only after verifying the client connection. |
| **Bank ID** | `hermes-desktop` | Example selector; a bank ID does not by itself grant or enforce authorization. |
| **Recall budget** | `mid` | Historical example, not a verified current default. |

The original source described saving these settings. A successful current connection, persistence and tool access must be tested separately.

## Connection Modes

### Hosted service

A MemoraNexus hosted service is not configured. Do not use historical cloud signup or key-creation instructions as current setup instructions.

### Local External

The upstream guide described a `Local External` mode for an independently operated server. Configure your own endpoint and required credentials, then verify whether the current Hermes client can connect to it.

## How Memory Is Stored

The historical source described storing the API key as a write-only secret and other settings in a profile configuration. Current Hermes behavior and storage should be checked in the actual version you run.

A bank ID selects memory; it does not authenticate a caller or establish access control. Configure and verify authentication and authorization separately, especially when multiple profiles or users share a server.

## Next Steps

- **Hermes CLI and plugin background:** [Hermes Agent integration](/sdks/integrations/hermes)
- **Hermes Agent:** [github.com/NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent)
