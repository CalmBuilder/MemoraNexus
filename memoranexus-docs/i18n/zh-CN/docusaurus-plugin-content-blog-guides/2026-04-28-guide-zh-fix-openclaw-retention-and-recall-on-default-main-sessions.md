---
title: "排查 OpenClaw 默认主会话的记忆写入与召回"
authors: [benfrank241]
date: 2026-04-28T14:00:00Z
tags: [openclaw, retention, troubleshooting, guide]
description: "检查 OpenClaw 的记忆库路由、默认配置和跳过日志，排查主会话没有写入或召回记忆的问题。"
image: /img/guides/guide-fix-openclaw-retention-and-recall-on-default-main-sessions-brand.svg
hide_table_of_contents: true
---

> **部署说明：** 本项目尚未配置托管云、注册页面、公共软件包仓库或托管推理服务。请使用自己维护的服务和凭据。

![排查 OpenClaw 主会话的记忆写入和召回](/img/guides/guide-fix-openclaw-retention-and-recall-on-default-main-sessions-brand.svg)

OpenClaw 的 `agent:main:main` 会话看不到记忆时，可能是会话被跳过，也可能是写入尚未完成、查询了错误的库或发生了其他错误。本页解释当前集成代码中与默认路由有关的一类问题。请同时查看 [OpenClaw 集成文档](/sdks/integrations/openclaw)、[配置指南](/developer/configuration)、[Recall API](/developer/api/recall) 和 [文档首页](/)。

<!-- truncate -->

## 快速答案

- 旧实现中的默认设置可能不一致：一处按智能体划分记忆库，另一处却把未配置的粒度当成不按智能体划分，导致主会话被跳过。
- 当前源码使用共同的默认粒度 `agent`、`channel`、`user`。是否写入或召回仍受其他会话规则和实际配置影响。
- 插件会记录部分跳过原因；请结合日志和目标库中的实际数据排查。

## 为什么默认主会话被跳过

记忆库路由和会话过滤都需要知道是否按智能体划分库。历史问题发生在两处对“未设置”采用不同默认值时：路由准备处理主会话，过滤逻辑却可能将它跳过。因此，表面上像是记忆丢失，实际可能是该轮根本没有发送写入或召回请求。

## 修复改变了什么

当前代码让路由和过滤使用一致的默认粒度；当 `dynamicBankGranularity` 没有设置时，默认包含 `agent`。这只解决该类默认值不一致，不能保证所有会话都会被处理。当前说明依据项目源码和测试，本轮没有验证外部 OpenClaw 的完整运行流程。

## 如果您想要明确的行为，配置什么

如需明确指定与当前源码一致的动态粒度，可以参考：

```json
{
  "dynamicBankGranularity": ["agent", "channel", "user"]
}
```

也可以选择固定记忆库：

```json
{
  "dynamicBankId": false,
  "bankId": "team-memory"
}
```

固定库可能让不同会话共享内容；先核对库名和访问权限。记忆库 ID 只负责选择数据，不能代替身份认证或服务端授权。

<span id="如何验证保留再次工作" />

## 如何验证记忆写入已恢复

1. 检查 OpenClaw 插件版本、配置和 MemoraNexus 服务地址，然后按该环境的方式重新加载插件。
2. 使用可控的测试会话发送一条合成事实，确认它符合插件的写入条件。
3. 在管理界面检查实际目标库、文档与异步任务；等待处理完成。
4. 在相同的授权范围内提出相关问题，检查召回结果和来源。
5. 如果没有写入或召回，检查插件日志中的跳过原因、接口错误和库路由。

日志和请求结果各有局限：出现一次成功请求不等于事实一定已经持久化；应以文档、任务状态和实际召回结果共同判断。

<span id="其他缺少回忆的原因仍然重要" />

## 其他召回失败的原因

还应检查会话是否属于被排除的类型、发送者或渠道身份是否完整、插件是否连接了预期的服务，以及当前用户是否有权访问目标库。参考 [OpenClaw 集成文档](/sdks/integrations/openclaw)、[Recall API](/developer/api/recall) 和 [Retain API](/developer/api/retain) 核对各自的配置和请求。

## 常见问题

### 我现在需要手动设置 `dynamicBankGranularity` 吗？

不一定。当前源码的默认值已包含 `agent`；如果希望配置更明确，可以显式设置，并检查实际运行的插件版本。

### 为什么新的跳过日志受到限制？

同一问题可能在每一轮反复发生。限制重复日志有助于减少日志量；没有看到日志也不能证明会话一定被处理。

<span id="这只影响保留吗" />

### 这只影响记忆写入吗？

不一定。会话路由和跳过条件也可能影响召回，应分别检查写入与查询。

## 后续步骤

- [OpenClaw 集成文档](/sdks/integrations/openclaw)
- [配置指南](/developer/configuration)
- [Recall API](/developer/api/recall)
- [文档首页](/)
