---
title: "Fix OpenClaw Retention and Recall on Default Main Sessions"
authors: [benfrank241]
date: 2026-04-28T14:00:00Z
tags: [openclaw, retention, troubleshooting, guide]
description: "Fix OpenClaw retention on default main sessions by aligning bank granularity defaults, validating config, and checking new skip logs when recall seems missing."
image: /img/guides/guide-fix-openclaw-retention-and-recall-on-default-main-sessions-brand.svg
hide_table_of_contents: true
---

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


![Fix OpenClaw Retention and Recall on Default Main Sessions](/img/guides/guide-fix-openclaw-retention-and-recall-on-default-main-sessions-brand.svg)

If you need to **fix OpenClaw retention and recall on default main sessions**, the recent OpenClaw integration update is the one to know. It fixes a subtle default mismatch that could make `agent:main:main` sessions get skipped even though the runtime's default bank granularity already implied they should be retained. The result looked like missing memory, but the root problem was configuration logic. Keep [the OpenClaw integration docs](/sdks/integrations/openclaw), [the configuration guide](/developer/configuration), [the recall API guide](/developer/api/recall), and [the docs home](/) nearby while you verify the fix.

:::note Verification and access
This page is based on the current integration source; a real OpenClaw end-to-end run has not been verified. Test with synthetic data in a disposable bank. Bank IDs are not authentication or authorization; enforce access on the server.
:::

<!-- truncate -->

## The quick answer

- Older OpenClaw sessions could silently skip retain and recall on default `agent:main:main` paths because two defaulting paths disagreed about agent banking.
- The fix aligns the default dynamic bank granularity with the skip logic, so unset config now behaves like the runtime already intended.
- The integration also adds throttled info level skip logs, which makes it much easier to see when a session is being skipped on purpose.

## Why default main sessions were getting skipped

The bug was a mismatch between two pieces of logic. The bank derivation path already defaulted to `['agent', 'channel', 'user']`, which means agent scoped banking was effectively on. But the identity skip path treated an unset value as if agent banking were off.

That meant `agent:main:main` sessions could look invalid to the skip logic even though the bank derivation path was prepared to route them. In practice, retention and recall could disappear without an obvious error.

## What the fix changes

Bank derivation defaults to the `agent`, `channel`, and `user` granularity. When the setting is unset, the identity check also treats agent banking as enabled.

This removes the contradictory default branch, but other checks can still skip a main session, for example when a stable message provider or identity is missing. Verify the actual operation and logs.

## What to configure if you want explicit behavior

If you want to make the behavior explicit, use the dynamic bank granularity that matches the fixed default:

```json
{
  "dynamicBankGranularity": ["agent", "channel", "user"]
}
```

If you do not want dynamic routing at all, pin a static bank instead:

```json
{
  "dynamicBankId": false,
  "bankId": "team-memory"
}
```

These setups have different sharing scopes. A static bank is shared by sessions routed to it; use it only when that sharing is authorized, and enforce authentication and authorization on the server. These are configuration fragments; back up your existing configuration and consult the integration guide for where to place them. The problem before this fix was not that either model was wrong. It was that unset config could be interpreted differently by different parts of the plugin.

## How to verify retention is working again

Check the workflow in order:

1. restart the OpenClaw side after updating the integration
2. use a normal main session, not a one off test surface with unusual routing
3. trigger a turn that should retain something durable
4. check whether the target bank receives the new memory
5. look for the new info level skip logs if it still does not

When a session key is available, these logs can reveal some identity skips. Other filters may log differently or not at info level; inspect other logs and the server operation result as well.

## Other causes of missing recall still matter

This fix covers one specific class of silent skips. It does not remove every other reason memory can look absent.

You should still check for excluded providers, stateless session patterns, missing sender identity, or a bank scope that does not match the session you are inspecting. The surrounding behavior is easier to understand once [the OpenClaw integration docs](/sdks/integrations/openclaw), [the recall API guide](/developer/api/recall), and [the retain API guide](/developer/api/retain) are all talking about the same session and bank boundaries.

## FAQ

### Do I need to set `dynamicBankGranularity` manually now?

Not necessarily. The fix makes the unset default behave correctly. Set it explicitly only if you want the routing policy to be obvious in config.

### Why are the new skip logs throttled?

Because a broken routing rule could otherwise spam every turn. The current implementation logs at most once per operation and session key during a process lifetime; restarting the process resets that state.

### Does this only affect retention?

No. The same mismatch could affect both retain and recall behavior, which is why the guide talks about both together.

## Next Steps

- MemoraNexus Cloud (managed service not configured)
- [the OpenClaw integration docs](/sdks/integrations/openclaw)
- [the configuration guide](/developer/configuration)
- [the recall API guide](/developer/api/recall)
- [the docs home](/)
