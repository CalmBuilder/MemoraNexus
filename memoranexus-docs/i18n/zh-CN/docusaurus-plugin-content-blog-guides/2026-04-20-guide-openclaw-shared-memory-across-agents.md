---
title: "OpenClaw 跨智能体共享内存指南"
authors: [benfrank241]
date: 2026-04-20
tags: [how-to, openclaw, memory, configuration]
description: "使用 MemoraNexus 设置 OpenClaw 跨智能体的共享内存，选择合适的银行粒度，并验证多个智能体安全地重用相同上下文。"
image: /img/blog/guide-openclaw-shared-memory-across-agents-brand.png
hide_table_of_contents: true
---

> **包可用性：** MemoraNexus 品牌的软件包目前尚未发布。本页上的包管理器安装命令是历史示例，在配置可信版本之前不应运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。下面描述的任何云注册、定价、托管 API 密钥或目录发布说明均描述了一个未经验证的历史工作流程。请使用您自己运营的服务器和凭据。


如果您希望实现 **OpenClaw 跨智能体的共享内存**，真正的问题不在于 MemoraNexus 能否做到。它能。问题在于您希望保留多少默认的银行隔离方案。开箱即用，OpenClaw 插件按 `agent`、`channel` 和 `user` 隔离内存，这是一个安全的起点，但也意味着两个智能体可以与同一个人交谈，但仍然表现得像陌生人一样。

当每个智能体应保持独立的“大脑”时，这种默认设置很有用。当您故意希望支持机器人、运营机器人和个人助手共享相同的用户上下文时，这是错误的布局。在这种情况下，修复很简单：从银行键中移除 `agent`，保留用户维度，并确保每个智能体都指向同一个 MemoraNexus 后端。

本指南展示了如何配置这种共享设置，如何在 `["provider", "user"]` 和 `["user"]` 之间做出决定，如何使用专注的 retain 使命保持共享内存清洁，以及如何测试一个智能体是否真的可以重用另一个智能体学到的内容。在工作时，请保持 [OpenClaw 集成文档](/sdks/integrations/openclaw)、[文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 打开。

<!-- truncate -->

> **快速回答**
>
> 1. 在每个智能体上正常安装和配置 `memoranexus-openclaw`。
> 2. 从 `dynamicBankGranularity` 中移除 `agent`，以便所有智能体为同一用户派生出相同的银行。
> 3. 除非有意进行跨平台共享，否则从 `["provider", "user"]` 开始，而不是 `["user"]`。
> 4. 添加共享的 `retainMission`，以便银行存储持久上下文而不是每个智能体的噪音。
> 5. 重启每个智能体，并在两个智能体上使用同一用户进行测试。

## 前提条件

在跨智能体共享内存之前，确保以下基本条件已经满足：

- OpenClaw 已安装且网关健康。
- 每个参与的智能体都已安装 `@memoranexus/openclaw`。
- 每个参与的智能体都指向相同的 MemoraNexus 后端，无论是本地还是云端。
- 您知道您是希望按提供商共享还是跨所有提供商共享。

如果您尚未安装该插件，请从这里开始：

```bash
openclaw plugins install @memoranexus/openclaw
npx --package @memoranexus/openclaw memoranexus-openclaw-setup
openclaw gateway status
```

也值得浏览一下 [Recall API 参考](/developer/api/recall)、[Retain API 参考](/developer/api/retain) 和 [OpenClaw 共享内存文章](/sdks/integrations/openclaw)。这三个参考文件使权衡更加清晰。

## 逐步操作

### 1. 了解为什么智能体默认不共享内存

默认的银行粒度是保守的：

```json
["agent", "channel", "user"]
```

这意味着当以下任何一项发生变化时，银行身份也会改变：

- OpenClaw 智能体身份
- 频道或房间
- 用户

如果智能体 A 了解到用户偏好简洁的回复，智能体 B 稍后将看不到该偏好，因为 `agent` 维度不同。没有任何东西损坏，智能体只是被隔离了。

您可以直接检查当前设置：

```bash
python3 - <<'PY'
import json, pathlib
path = pathlib.Path.home() / '.openclaw' / 'openclaw.json'
config = json.loads(path.read_text())
plugin = config['plugins']['entries']['memoranexus-openclaw']['config']
print(plugin.get('dynamicBankGranularity', ['agent', 'channel', 'user']))
PY
```

如果列表中出现了 `agent`，则内存仍然按智能体隔离。

### 2. 选择合适的共享内存范围

对于大多数多智能体 OpenClaw 设置，最佳默认值是：

```json
["provider", "user"]
```

这为您提供了每个用户、每个平台的一个共享内存银行。同一用户可以在 Slack 上的多个 OpenClaw 智能体之间移动并保持连续性，但他们的 Slack 和 Telegram 内存仍然保持分离。

仅当您有意让单个用户银行也在每个平台上共享时，才使用 `["user"]`。这可能有用，但它会引发更多的身份和隐私问题。

### 3. 更新每个智能体以使用相同的银行模式

修补每个参与智能体上的 `~/.openclaw/openclaw.json`，使银行不再包含 `agent`：

```bash
python3 - <<'PY'
import json, pathlib
path = pathlib.Path.home() / '.openclaw' / 'openclaw.json'
config = json.loads(path.read_text())
entries = config.setdefault('plugins', {}).setdefault('entries', {})
plugin = entries.setdefault('memoranexus-openclaw', {'enabled': True, 'config': {}})
plugin['enabled'] = True
cfg = plugin.setdefault('config', {})
cfg['dynamicBankId'] = True
cfg['dynamicBankGranularity'] = ['provider', 'user']
path.write_text(json.dumps(config, indent=2) + '\n')
print(f'Updated {path}')
PY
```

关键是一致性。如果一个智能体使用 `["agent", "channel", "user"]` 而另一个使用 `["provider", "user"]`，即使它们在孤立状态下配置正确，它们也不会共享一个银行。

### 4. 使用专为共享内存构建的保留使命

共享银行的价值在于它们可以累积上下文。当它们积累每一个临时细节时，它们也是危险的。将相同的 `retainMission` 添加到每个智能体：

```bash
python3 - <<'PY'
import json, pathlib
path = pathlib.Path.home() / '.openclaw' / 'openclaw.json'
config = json.loads(path.read_text())
cfg = config['plugins']['entries']['memoranexus-openclaw']['config']
cfg['retainMission'] = (
    'Extract durable user preferences, recurring tasks, project context, '
    'important constraints, and decisions that should help any cooperating '
    'agent. Ignore one-off chatter, duplicate tool output, and transient noise.'
)
path.write_text(json.dumps(config, indent=2) + '\n')
print(f'Updated {path}')
PY
```

如果您想了解此设置背后的思维模型，团队共享内存文章（历史页面不可用）和 [使用 MemoraNexus 向 Codex 添加内存](/sdks/integrations/coding-agents) 是有用的比较。

### 5. 重启每个智能体并运行交接测试

更改配置后，重启每个智能体的网关：

```bash
openclaw gateway restart
```

然后测试真实的跨智能体流程：

1. 要求智能体 A 学习一些持久的内容，例如：“记住我更喜欢简洁的摘要，我当前的发布日期是 5 月 15 日。”
2. 等待回合结束，以便完成保留。
3. 向智能体 B 提问，其中涉及该上下文。
4. 确认第二个智能体可以使用保留的偏好或项目事实来回答。

## 验证其有效性

使用两个信号，而不是一个。

### 确认配置

```bash
python3 - <<'PY'
import json, pathlib
path = pathlib.Path.home() / '.openclaw' / 'openclaw.json'
config = json.loads(path.read_text())
plugin = config['plugins']['entries']['memoranexus-openclaw']['config']
print('dynamicBankId:', plugin.get('dynamicBankId', True))
print('dynamicBankGranularity:', plugin.get('dynamicBankGranularity'))
print('retainMission:', plugin.get('retainMission'))
PY
```

### 确认行为

真正的测试不是文件，而是第二个智能体是否感觉受到了启发。如果智能体 B 仍然像从未见过用户一样回答，那么共享尚未生效。

## 故障排除 / 常见错误

### 智能体仍然不共享内存

通常是一个智能体仍然在粒度列表中包含 `agent` 或 `channel`。在两个智能体上打印有效配置并逐行比较。

### 内存太宽泛

如果不相关的事实不断出现，您的银行共享范围太大或您的 `retainMission` 太宽松。首先收紧使命，然后再扩大隔离范围。

### 在您不希望的情况下发生了跨平台共享

这意味着您使用了 `["user"]` 而 `["provider", "user"]` 是更安全的适合选择。

## 常见问题

### 我应该永远在所有用户之间共享一个银行吗？

通常不。对于大多数 OpenClaw 助手，共享内存应该是针对每个用户的，而不是全局的。完全共享的银行仅适用于专门的团队智能体。

### `["provider", "user"]` 比 `["user"]` 好吗？

对于大多数部署来说，是的。它保留了一个平台内的连续性，而不假设用户身份在每个平台上都是值得信赖的。

### 我需要在每个智能体上使用相同的 MemoraNexus API 凭据吗？

是的。如果智能体指向不同的后端或不同的账户，它们就没有共享相同的内存系统。

### 我可以将其与按用户指南结合使用吗？

可以。本指南建立在相同的理念之上。前面的按用户指南侧重于单个智能体的频道共享。本指南将该模型扩展到多个智能体。

## 下一步

- 如果您希望每个智能体都有一个共享后端，请从 MemoraNexus Cloud 开始（未配置托管服务）。
- 保持 [OpenClaw 集成文档](/sdks/integrations/openclaw) 打开以获取完整的插件参考。
- 如果您仍然需要建立 MemoraNexus，请查看 [快速入门指南](/developer/api/quickstart)。
- 在调整检索和存储时，使用 [Recall API 参考](/developer/api/recall) 和 [Retain API 参考](/developer/api/retain)。
- 在 AI 编码代理的团队共享内存中比较更广泛的模式（历史页面不可用）。
