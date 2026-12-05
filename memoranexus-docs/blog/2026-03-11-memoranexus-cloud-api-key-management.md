---
title: "What's New in MemoraNexus Cloud: Programmatic API Key Management"
description: "MemoraNexus Cloud keys can now create, list and revoke child keys limited to specific banks, straight from the API."
authors: [benfrank241]
date: 2026-03-11T12:00
tags: [memoranexus-cloud, release, api]
hide_table_of_contents: true
---

> **Historical upstream material:** This article was adapted from the upstream project. Its performance figures, adoption claims, integrations and hosted features describe their original context and are not verified claims about this MemoraNexus deployment.

> **Historical service notice:** This article describes an upstream hosted offering. MemoraNexus has no configured managed cloud, hosted signup or hosted inference service. Use a server you operate; historical hosted-service and pricing instructions below are not current.


No hosted MemoraNexus signup is configured. Use a server you operate and configure its endpoint and any required credentials.

<!-- truncate -->

## What You Can Do

- **Create child keys** — provision short-lived, least-privilege keys scoped to specific banks
- **Bank scope enforcement** — child keys can only access banks within the parent key's scope
- **Expiration constraints** — child keys cannot outlive their parent
- **Cascade revocation** — revoking a parent key automatically revokes all of its children
- **Immutable children** — programmatically created keys cannot have their bank scope edited; revoke and recreate instead
- **Audit trail** — all key creation, revocation, and scope changes are logged with actor identity

## Why This Matters

If you're running a multi-tenant setup — one memory bank per customer, per agent, or per environment — you no longer need to manage keys through the dashboard. Your application can provision scoped keys on the fly, rotate them on a schedule, and revoke them instantly when access should end.

Combined with [bank-scoped API keys](/blog/2026/03/09/memoranexus-document-upload#what-else-is-new) (released March 9), this gives you a complete least-privilege key hierarchy: a parent key with Key Creator capability manages child keys that are each locked to specific banks.

## Get Started

No hosted MemoraNexus signup is configured. Use a server you operate and configure its endpoint and any required credentials.
