---
title: "OpenClaw 团队记忆库策略"
authors: [benfrank241]
date: 2026-04-20
tags: [how-to, openclaw, memory, teams, configuration]
description: "为使用 MemoraNexus 的团队选择合适的 OpenClaw 记忆库策略，比较按用户和共享模式，并避免最常见的隔离错误。"
image: /img/blog/guide-openclaw-memory-bank-strategy-for-teams-brand.png
hide_table_of_contents: true
---

> **部署通知：** 未配置任何 MemoraNexus 托管云服务、注册页面、公共软件包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布说明的内容均描述了一个未经验证的历史工作流程。请使用您自行操作的服务器和凭据。


如果您正在为团队选择 **OpenClaw 记忆库策略**，关键问题不是“我们是否应该使用记忆？”，而是“什么应被视为一个记忆空间？”这个答案决定了 recall 是否感觉专注，团队上下文是否能有效累积，以及一个用户的聊天记录是否会干扰另一个用户的回答。

OpenClaw 通过 MemoraNexus 银行配置提供了几种可行的模式。您可以按用户隔离、按提供商隔离、按频道隔离，或者为了团队协作流程而合并为一个有意共享的银行。这些选项中没有一个是绝对正确的。最佳选择取决于您的代理是服务于个人、共享队列，还是一个小团队共同在一个项目上工作。

本指南解释了最重要的三种模式，如何在不使设置过于复杂的情况下选择一种，以及在需求变化时如何迁移。在比较时，请保持 [OpenClaw 集成文档](/sdks/integrations/openclaw)、[文档主页](/)、[Recall API 参考](/developer/api/recall) 以及团队共享内存帖子（历史页面不可用）处于打开状态。

<!-- truncate -->

> **快速回答**
>
> 1. 对于大多数服务于个人的团队助手，使用 `["provider", "user"]`。
> 2. 仅在紧密共享的工作流程中使用一个固定的共享 `bankId`。
> 3. 除非代理明确是协作式的，否则避免为每个用户创建一个银行。
> 4. 在扩大共享范围之前，先收紧 `retainMission`。
> 5. 当 recall 变得嘈杂时重新评估布局，而不仅仅是在设置更改时。

## 前提条件

在选择团队策略之前，请确保：

- 已安装 OpenClaw 和 MemoraNexus 插件。
- 您的团队知道哪些对话应保持私密，哪些应共享。
- 您有一个所有参与代理都能访问的 MemoraNexus 后端，无论是本地还是云端。

基础设置参考：[OpenClaw 集成文档](/sdks/integrations/openclaw)、[快速入门指南](/developer/api/quickstart)、[Retain API 参考](/developer/api/retain) 和 [文档主页](/)。

## 逐步操作

### 1. 理解三种重要的银行模式

对于大多数团队来说，真正的选择是：

| 模式 | 示例 | 适用场景 |
|---|---|---|
| 按用户 | `["provider", "user"]` | 个人助手、服务于个人的支持机器人 |
| 按用户加按代理 | `["agent", "provider", "user"]` | 代理角色之间的严格隔离 |
| 固定共享银行 | `bankId="team-product-alpha"` | 协作式团队工作流程 |

默认模式更安全。共享模式功能更强大。您想要哪一个取决于团队实际需要的协调程度。

### 2. 除非工作流程真正共享，否则从按用户开始

大多数团队应从以下内容开始：

```json
["provider", "user"]
```

为什么？因为它将一个人的上下文保持在同一平台上的跨频道中，但仍然自动避免了混合不同用户或不同提供商。

您可以通过以下方式应用它：

```bash
python3 - <<'PY'
import json, pathlib
path = pathlib.Path.home() / '.openclaw' / 'openclaw.json'
config = json.loads(path.read_text())
entries = config.setdefault('plugins', {}).setdefault('entries', {})
plugin = entries.setdefault('memoranexus-openclaw', {'enabled': True, 'config': {}})
cfg = plugin.setdefault('config', {})
cfg['dynamicBankId'] = True
cfg['dynamicBankGranularity'] = ['provider', 'user']
path.write_text(json.dumps(config, indent=2) + '\n')
print(f'Updated {path}')
PY
```

### 3. 仅当协作为目的时，才移至固定共享银行

如果多个人或多个代理需要基于一个共享上下文进行构建，请使用固定银行：

```bash
python3 - <<'PY'
import json, pathlib
path = pathlib.Path.home() / '.openclaw' / 'openclaw.json'
config = json.loads(path.read_text())
entries = config.setdefault('plugins', {}).setdefault('entries', {})
plugin = entries.setdefault('memoranexus-openclaw', {'enabled': True, 'config': {}})
cfg = plugin.setdefault('config', {})
cfg['dynamicBankId'] = False
cfg['bankId'] = 'team-product-alpha'
path.write_text(json.dumps(config, indent=2) + '\n')
print(f'Updated {path}')
PY
```

这非常适合团队规划、共享项目协调和集体知识捕获。但它不适合个人助手工作流程。

### 4. 使用 `retainMission` 保持 recall 整洁

无论您选择哪种银行模式，在团队设置中，集中的保留规则更为重要，因为银行填充得更快：

```text
Extract durable project decisions, recurring tasks, stable preferences, important constraints, and shared context. Ignore one-off chatter, duplicate logs, and transient tool output.
```

这是整个系统中杠杆作用最高的设置之一。它通常比 recall 预算更重要。

### 5. 为每个工作流程选择一个模式，而不是为公司选择一个模式

一家公司通常需要多种策略。

例如：

- 客户支持代理：按用户
- 共享发布经理：固定团队银行
- 工程助手：团队银行或项目银行

这比将整个组织强制纳入一种记忆形状更健康。

## 验证其有效性

### 打印当前银行设置

```bash
python3 - <<'PY'
import json, pathlib
path = pathlib.Path.home() / '.openclaw' / 'openclaw.json'
config = json.loads(path.read_text())
plugin = config['plugins']['entries']['memoranexus-openclaw']['config']
print('dynamicBankId:', plugin.get('dynamicBankId'))
print('dynamicBankGranularity:', plugin.get('dynamicBankGranularity'))
print('bankId:', plugin.get('bankId'))
PY
```

### 测试您实际选择的模式

- 如果您选择了按用户共享，同一用户应在跨频道中保持 retain 连续性。
- 如果您选择了共享团队银行，不同的团队成员或代理角色应能够基于相同的上下文进行构建。

## 故障排除 / 常见错误

### Recall 太嘈杂

您的银行范围太广，或者您的 retain 任务太宽松。

### 用户看到彼此的上下文

您为原本应按用户划分的工作流程选择了共享银行。

### 团队知识从未累积

尽管工作流程是协作式的，但您仍坚持严格的按用户模式。

## 常见问题

### 我们应该始终从银行粒度中移除 `agent` 吗？

不。仅在代理应通过相同的记忆银行协作时才移除它。

### 一个固定银行更容易管理吗？

是的，但容易并不总是正确的。单个银行仅在共享工作流程是有意的情况下才有用。

### 我们以后可以改变策略吗？

可以。只要您理解每种策略都指向不同的记忆空间，您就可以从动态银行迁移到固定银行，反之亦然。

## 后续步骤

- 如果您的团队希望拥有一个托管后端，请从 MemoraNexus Cloud（未配置托管服务）开始。
- 保持 [OpenClaw 集成文档](/sdks/integrations/openclaw) 处于打开状态以获取完整的插件配置表面。
- 如果您仍然需要后端，请使用 [快速入门指南](/developer/api/quickstart)。
- 在调整检索或存储之前，阅读 [Recall API 参考](/developer/api/recall) 和 [Retain API 参考](/developer/api/retain)。
- 在 AI 编码代理的团队共享内存中比较更广泛的协作模式（历史页面不可用）。
