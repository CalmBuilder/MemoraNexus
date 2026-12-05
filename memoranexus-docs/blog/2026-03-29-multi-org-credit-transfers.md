---
title: "Historical upstream cloud features: organizations and credit transfers"
authors: [memoranexus]
date: 2026-03-29T12:00
tags: [memoranexus-cloud, release, billing, organizations]
description: "A historical account of upstream cloud organization and credit features, which are not configured for MemoraNexus."
image: /img/blog/memoranexus-cloud-multi-org.png
hide_table_of_contents: true
---

> **Historical upstream material:** This article was adapted from the upstream project. Its performance figures, adoption claims, integrations and hosted features describe their original context and are not verified claims about this MemoraNexus deployment.

> **Historical service notice:** This article describes an upstream hosted offering. MemoraNexus has no configured managed cloud, hosted signup or hosted inference service. Use a server you operate; historical hosted-service and pricing instructions below are not current.


**Historical hosted-service description; not configured for MemoraNexus:** ![Historical upstream organization-creation interface; not a current MemoraNexus screenshot](/img/blog/memoranexus-cloud-multi-org.png)

No hosted MemoraNexus signup is configured. Use a server you operate and configure its endpoint and any required credentials.

<!-- truncate -->

## TL;DR

- **Multiple organizations** — create separate orgs for production and development, or for distinct projects, and switch between them instantly from the top nav
- **Credit transfers** — move credits between orgs you own directly from the Billing page; no support ticket required
- **Owner-only transfers** — only users who own both the source and destination organization can initiate a transfer
- **Historical upstream feature:** managed cloud organization and credit features are not configured for MemoraNexus.

## Multiple Organizations

You can now create multiple organizations from the organization switcher in the top navigation bar. This is useful for:

- **Separating environments** — keep production and development memory banks in separate orgs with separate API keys, so a development agent can never affect production data
- **Distinct projects** — run completely separate MemoraNexus setups for different clients, codebases, or teams without any cross-contamination of memory banks or billing

To create a new organization, click your org name in the top navigation bar and select **New Organization**. Switching between organizations is instant — the dashboard, memory banks, API keys, and billing page all update to reflect the selected org.

## Credit Transfers Between Organizations

Owners can now transfer credits between organizations they own directly from the Billing page — no need to contact support.

Key details:

- **Atomic transfers** — credits move instantly; both organizations' balances update at the same time, with no intermediate state
- **Full transaction history** — the source organization records a `transfer_out` entry and the destination organization records a `transfer_in` entry, both visible on each org's billing page
- **Confirmation step** — a confirmation dialog shows the amount and destination organization before any funds move
- **Owner-only** — only users who own both the source and destination organization can initiate a transfer; Admins and Members cannot

To transfer credits, go to **Billing** in the source organization and select **Transfer Credits**.

Learn more about credit transfers →

## Get Started

No hosted MemoraNexus signup is configured. Use a server you operate and configure its endpoint and any required credentials.
