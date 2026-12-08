---
title: "排查 OpenClaw 默认主会话的记忆写入与召回"
authors: [benfrank241]
date: 2026-04-28T14:00:00Z
tags: [openclaw, retention, troubleshooting, guide]
description: "检查 OpenClaw 默认主会话的记忆库粒度、身份信息和跳过日志，排查记忆未写入或未召回的问题。"
image: /img/guides/guide-fix-openclaw-retention-and-recall-on-default-main-sessions-zh-CN.svg
hide_table_of_contents: true
---

> **部署说明：** 本项目尚未配置托管云、注册页面、公共软件包仓库或托管推理端点。历史资料中的相关说明未经过本项目验证，请使用自己管理的服务和凭据。

![排查 OpenClaw 默认主会话的记忆写入与召回](/img/guides/guide-fix-openclaw-retention-and-recall-on-default-main-sessions-zh-CN.svg)

> **验证范围：** 本页对照本仓库 OpenClaw 集成源码整理，尚未完成真实 OpenClaw 的端到端测试。配置项和日志会随版本变化，请先使用一次性测试库与合成数据验证。记忆库名称不是认证或授权，服务端仍须限制访问。

如果 OpenClaw 默认主会话没有写入或召回记忆，可以检查记忆库粒度和会话身份。历史实现曾因为两处默认值不一致而跳过 `agent:main:main`；当前源码已经调整这一处逻辑，但其他条件仍可能使会话被跳过。排查时可同时参考 [OpenClaw 集成文档](/sdks/integrations/openclaw)、[配置指南](/developer/configuration)、[召回 API 指南](/developer/api/recall) 和 [文档主页](/)。

<!-- truncate -->

## 快速了解 {#the-quick-answer}

- 较旧的实现中，库 ID 派生和身份跳过检查对默认粒度的理解不一致，可能跳过 `agent:main:main` 的写入和召回。
- 当前源码默认按 `agent`、`channel`、`user` 派生库 ID；粒度未设置时，身份检查也按包含 `agent` 处理。
- 集成会记录部分身份跳过原因，并对日志限流；还需要结合实际库、操作状态和其他错误排查。

## 为什么默认主会话会被跳过 {#why-default-main-sessions-were-getting-skipped}

历史问题发生在两处逻辑之间：库 ID 派生默认包含 `agent`，身份跳过检查却可能把未设置的粒度当作不包含 `agent`。这样，即使库路由本来能够处理主会话，身份检查仍可能把它跳过，表面上就像记忆丢失。

## 当前源码做了什么 {#what-the-fix-changes}

当前库 ID 派生的默认粒度是 `['agent', 'channel', 'user']`；当粒度未设置时，身份检查也默认启用按 agent 分库的判断，因此不会再因为上述默认值矛盾而跳过。

这不保证每个主会话都能成功写入或召回：例如缺少稳定的消息来源、身份信息，或者其他过滤规则生效时，仍可能跳过。应查看实际日志和服务端结果。

## 如何显式设置粒度 {#what-to-configure-if-you-want-explicit-behavior}

如果希望在配置中写明当前的默认粒度，可以使用：

```json
{
  "dynamicBankGranularity": ["agent", "channel", "user"]
}
```

如果确实希望相关会话使用同一个固定库，可以配置：

```json
{
  "dynamicBankId": false,
  "bankId": "team-memory"
}
```

两种方式的共享范围不同。固定库会让指向它的会话共用记忆；只有在数据允许共享时才使用，并由服务端执行认证和授权。以上为配置片段，放置位置取决于实际 OpenClaw 安装方式，请先查阅集成文档并备份原配置。

## 如何验证写入和召回 {#how-to-verify-retention-is-working-again}

1. 更新集成后重启 OpenClaw。
2. 在正常主会话中使用合成测试内容，确认请求进入预期会话。
3. 触发一次应写入的交互，确认所用库 ID 和写入操作结果。
4. 在服务端检查目标库中是否出现测试记忆，再从同一范围发起召回。
5. 如果仍未出现，检查身份跳过日志、其他错误和服务端操作状态。

这些日志可以帮助定位部分跳过原因，但日志存在并不代表写入成功；实际结果仍需检查。测试可能调用配置的模型并产生费用。

## 其他可能原因 {#other-causes-of-missing-recall-still-matter}

这项历史修复只处理一种默认值不一致的情况。排查时还应检查被排除的提供方、无状态会话规则、缺少的发送者或消息来源身份，以及正在查看的库是否与会话实际使用的库一致。可结合 [OpenClaw 集成文档](/sdks/integrations/openclaw)、[召回 API 指南](/developer/api/recall) 和 [写入 API 指南](/developer/api/retain) 一起核对。

## 常见问题 {#faq}

### 现在一定要手动设置 `dynamicBankGranularity` 吗？ {#do-i-need-to-set-dynamicbankgranularity-manually-now}

不一定。当前源码在未设置时使用上述默认粒度；如果希望配置更直观，可以显式设置。仍需验证具体会话和身份是否满足其他条件。

### 为什么跳过日志会限流？ {#why-are-the-new-skip-logs-throttled}

为了避免每轮交互都重复输出相同信息。当前源码按操作类型和会话键（`sessionKey`）限流，在该进程的生命周期内对同一组合最多记录一次；重启进程后记录状态会重置。

### 这个问题只影响写入吗？ {#does-this-only-affect-retention}

不是。历史上的默认值不一致可能同时影响 Retain（写入）和 Recall（召回），因此应分别验证两条路径。

## 下一步 {#next-steps}

- 本项目目前未配置托管云服务。
- [OpenClaw 集成文档](/sdks/integrations/openclaw)
- [配置指南](/developer/configuration)
- [召回 API 指南](/developer/api/recall)
- [文档主页](/)
