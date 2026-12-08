---
title: "OpenClaw 跨频道用户级内存设置指南"
authors: [benfrank241]
date: 2026-04-15
tags: [how-to, openclaw, memory, configuration]
description: "使用 MemoraNexus 在跨频道的 OpenClaw 中设置用户级内存，选择合适的银行粒度，并确保同一用户的上下文在所有地方保持一致。"
image: /img/blog/guide-openclaw-per-user-memory-across-channels-setup-brand.svg
hide_table_of_contents: true
---

> **软件包可用性：** 目前尚未发布带有 MemoraNexus 品牌标识的软件包。本页上的软件包管理器安装命令仅为历史示例，在配置了可信版本之前请勿运行。请使用本仓库中的源代码；在受支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云服务、注册页面、公共软件包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布的说明均描述了一个未经核实的历史工作流程。请使用您自行运营的服务器和凭据。


![OpenClaw 跨频道用户级内存设置指南](/img/blog/guide-openclaw-per-user-memory-across-channels-setup-brand.svg)

如果您希望实现 **OpenClaw 跨频道的用户级内存**，关键在于更改 MemoraNexus 插件派生银行 ID 的方式。默认情况下，`memoranexus-openclaw` 按 `agent`、`channel` 和 `user` 隔离内存，这是一个安全的默认设置，但也意味着同一个人每次进入新的私信（DM）、线程或房间时，都会感觉像个陌生人。这对于严格的隔离非常有益，但如果您希望用户的偏好和持续上下文能跟随他们从一个对话转移到另一个对话，这就不是最佳选择。

好消息是，您不需要自定义插件或第二个内存服务。OpenClaw 已经支持这种模式。您只需要将 `dynamicBankGranularity` 设置为正确的值，然后验证银行布局是否与您的用户在频道间的移动方式相匹配。在大多数情况下，`[
  "provider",
  "user"
]` 是最理想的选择，因为它允许同一用户在同一平台内的所有频道之间共享内存，同时仍保持 Slack 与 Telegram 的隔离。

本指南展示了如何安全地设置该功能，何时改用 `[
  "user"
]`，如何测试结果，以及如何避免最常见的内存隔离错误。如果您在工作中需要完整的插件参考文档，请随时查阅 [OpenClaw 集成文档](/sdks/integrations/openclaw)、[文档主页](/) 和 [快速入门指南](/developer/api/quickstart)。

<!-- truncate -->

> **快速答案**
>
> 1. 正常安装并配置 `memoranexus-openclaw`。
> 2. 如果希望同一用户的内存能在同一平台的频道间延续，请将 `dynamicBankGranularity` 从 `[
>   "agent",
>   "channel",
>   "user"
> ]` to `` 更改为 `[
>   "provider",
>   "user"
> ]`。
> 3. 仅当您有意让内存也在不同平台间共享时，才使用 `[
>   "user"
> ]`。
> 4. 重启网关，并使用同一用户在两个不同频道中进行测试。
> 5. 添加一个聚焦的 `retainMission`，以便共享银行存储持久的跨频道上下文，而不是每一个一次性细节。

## 前提条件

在更改银行粒度之前，请确保满足以下基本要求。

您应该具备：

- 已安装并正在运行的 OpenClaw。
- 已安装的 `@memoranexus/openclaw`。
- 可用的 MemoraNexus 后端，无论是本地、云端还是外部 API。
- 较新版本的插件，最好是 0.6 或更高版本，因为正是在这个版本中清晰地记录了银行粒度行为，并在 `openclaw.json` 中进行了配置。

如果您尚未安装该插件，请从这里开始：

```bash
openclaw plugins install @memoranexus/openclaw
npx --package @memoranexus/openclaw memoranexus-openclaw-setup
openclaw gateway
```

在开始之前，了解以下三种模式之间的区别也有帮助：

- **按频道隔离**：同一用户在每个房间或私信中获得独立的内存。
- **跨频道的按用户共享**：同一用户在频道间共享内存，通常限于同一提供商内。
- **单一共享银行**：所有人写入同一个银行，这对某些团队代理很有用，但对于普通的一对一对话来说风险较大。

如果您想了解 recall 和保留机制背后的思维模型，建议先浏览 [Recall API 参考](/developer/api/recall)、[Retain API 参考](/developer/api/retain) 和 [OpenClaw 集成文档](/sdks/integrations/openclaw)。

## 逐步操作

### 1. 理解默认的银行布局

开箱即用，OpenClaw MemoraNexus 插件根据以下内容派生银行 ID：

```json
["agent", "channel", "user"]
```

这意味着存在唯一的内存银行，对应于以下组合：

- 机器人身份
- 对话或频道
- 用户

这是保守的做法，且有其道理。它防止上下文在不同对话之间泄露。但这同时也意味着，同一个人可能在 Slack 私信中与您的代理交谈，然后在 Slack 频道中再次交谈，而第二次对话从零开始，因为 `channel` 维度发生了变化。

您可以直接检查您当前的设置：

```bash
python3 - <<'PY'
import json, pathlib
path = pathlib.Path.home() / '.openclaw' / 'openclaw.json'
config = json.loads(path.read_text())
plugin = config['plugins']['entries']['memoranexus-openclaw']['config']
print(plugin.get('dynamicBankGranularity', ['agent', 'channel', 'user']))
PY
```

如果结果中包含 `channel`，则您仍在按频道隔离内存。

### 2. 为您的用例选择合适的粒度

对于用户级连续性，有两个现实的答案。

#### 选项 A，`[
  "provider",
  "user"
]`

这是 **跨频道的用户级内存** 最安全的版本。同一用户在一个提供商内的所有频道之间共享内存，但不跨不同平台共享。

当以下情况时使用：

- 同一个人通过多个 Slack 对话与您的 OpenClaw 代理交谈
- 您希望在一个提供商内部实现连续性
- 您**不**希望 Slack 和 Telegram 的内存自动混合在一起

这是我推荐给大多数部署的首选选项。

#### 选项 B，`[
  "user"
]`

这更广泛。只要插件将他们识别为同一用户，它就在每个提供商和每个频道之间共享同一用户的内存。

当以下情况时使用：

- 同一个人确实在您关心的所有表面上拥有唯一的身份
- 您希望内存跟随他们到任何地方
- 您了解隐私和身份匹配的潜在影响

这很强大，但值得更加谨慎。在一个 Slack 内部稳定的用户 ID，除非您的部署正确规范化了身份，否则在 Slack、Telegram、Discord 和 SMS 之间并不自动具有意义。

### 3. 更新 `openclaw.json`

更改银行粒度最可靠的方法是直接使用小脚本修补 `~/.openclaw/openclaw.json`。

对于推荐的同一提供商、跨频道设置：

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

如果您有意让内存也跟随用户跨提供商流动，请改用此方法：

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
cfg['dynamicBankGranularity'] = ['user']
path.write_text(json.dumps(config, indent=2) + '\n')
print(f'Updated {path}')
PY
```

重要的是要保持 `dynamicBankId` 启用。如果您将其关闭并设置单个静态 `bankId`，您就不再是在进行跨频道的用户级内存。您正在转向完全共享的银行。

### 4. 添加适合共享用户内存的保留规则

当用户的内存可以跨越多个频道时，银行的價值变得更高，但也可能变得更嘈杂。保持其可用性的最安全方法是使用聚焦的 `retainMission`。

这是一个很好的起点：

```bash
python3 - <<'PY'
import json, pathlib
path = pathlib.Path.home() / '.openclaw' / 'openclaw.json'
config = json.loads(path.read_text())
cfg = config['plugins']['entries']['memoranexus-openclaw']['config']
cfg['retainMission'] = (
    'Extract user preferences, ongoing projects, recurring commitments, '
    'important context, and durable facts that should help across future '
    'conversations. Skip one-off chatter and temporary task noise.'
)
path.write_text(json.dumps(config, indent=2) + '\n')
print(f'Updated {path}')
PY
```

这很重要，因为按用户银行会积累来自多个对话的上下文。如果没有任务目标，内存引擎会存储比大多数助手所需的更多原始对话细节。有了任务目标，银行就变成了用户及其持续工作的可重用配置文件。

如果您想了解其他代理中共享内存行为的示例，[使用 MemoraNexus 向 Codex 添加内存](/sdks/integrations/coding-agents) 和团队共享内存帖子（历史页面不可用）是有用的对比阅读材料。

### 5. 重启网关

更改配置后，重启 OpenClaw 以便插件重新加载新的银行规则：

```bash
openclaw gateway restart
```

如果您不确定配置是否已加载，请先执行：

```bash
openclaw gateway status
```

然后重启。

### 6. 使用真实用户测试跨频道行为

不要止步于文件编辑。测试实际行为。

一个简单的测试如下所示：

1. 在一个频道中，让用户告诉代理一些持久的信息，例如：“我更喜欢简洁的回复，并且我计划下个月推出一个产品。”
2. 让回合结束，以便保留发生。
3. 在**同一提供商**的不同频道中，让同一用户提出一个问题，其中那些事实至关重要。
4. 检查代理是否在未被再次告知的情况下回忆起了偏好和项目上下文。

如果您选择了 `[
  "provider",
  "user"
]`，这应该可以在同一平台的不同频道之间工作。如果不行，通常是以下三件事之一出了问题：

- `channel` 仍然存在于粒度列表中
- 提供商在不同频道之间没有一致地识别同一个人
- 保留的上下文过于短暂而无法使用

## 验证是否有效

### 检查配置

更改后打印有效的粒度：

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

### 验证内存模式，而不仅仅是配置

真正的信号是同一用户是否在第二个频道中被认出。询问依赖于保留上下文的问题，而不是通用事实查找。

### 如有需要，查看网关日志

如果您需要进行更低级别的检查，请使用主 OpenClaw 指南中的 MemoraNexus 日志模式：

```bash
tail -f /tmp/openclaw/openclaw-*.log | grep MemoraNexus
```

您正在寻找配置更改后的 retain 和 recall 活动。

## 常见问题排查

### 问题：内存仍然感觉按频道隔离

仔细检查 `dynamicBankGranularity` 中是否已移除 `channel`。这是最常见的遗漏。

### 问题：内存意外地过于广泛地共享

您可能切换到了 `[
  "user"
]` when you really wanted `` 或 `[
  "provider",
  "user"
]`, or you disabled `dynamicBankId` 并回退到了共享静态银行。

### 问题：同一用户未在频道间被识别

这通常是身份问题，而不是 recall 问题。您的提供商必须暴露一个稳定的用户身份，该身份在您期望共享内存的频道之间保持一致。

### 问题：银行充满了嘈杂的对话片段

收紧 `retainMission`。共享用户内存在存储持久上下文而非每一个 fleeting 请求时效果最佳。

### 问题：内存共享在一个提供商中有效，但在另一个中无效

这可能正是您配置的结果。`[
  "provider",
  "user"
]` 故意保持提供商分离。

## 常见问题解答 (FAQ)

### 我应该使用 `[
  "provider",
  "user"
]` or `` 还是 `[
  "user"
]`？

从 `[
  "provider",
  "user"
]` 开始。它更安全，并且符合大多数人所说的“跨频道的用户级内存”。

### 这会自动在所有频道间共享内存吗？

仅在您定义的粒度范围内。如果移除了 `channel` 且同一用户身份稳定，是的。

### 这与使用一个全局共享银行相同吗？

不。全局共享银行通常是 `dynamicBankId: false` 带有一个静态 `bankId`。按用户共享内存仍然保持用户分离。

### 这适用于团队代理吗？

是的，但团队设置可能需要不同的模式。如果您需要多个 OpenClaw 实例共享内存，[OpenClaw 集成文档](/sdks/integrations/openclaw) 和现有的共享内存帖子是更好的参考点。

### 在银行粒度之后，我还应该调整什么？

通常是 `retainMission`、`recallBudget` 和 `recallContextTurns`。[Recall API 参考](/developer/api/recall) 和 [Retain API 参考](/developer/api/retain) 有助于您推理这些选择。

## 下一步

- 启动您运营的 MemoraNexus 服务器并配置其端点和凭据。
- 阅读 [OpenClaw 集成文档](/sdks/integrations/openclaw) 以获取完整的插件配置参考。
- 如果需要一个干净的设置基线，请保留 [快速入门指南](/developer/api/quickstart) 在手边。
- 使用 [Recall API 参考](/developer/api/recall) 了解在回复之前注入了什么。
- 使用 [Retain API 参考](/developer/api/retain) 控制什么成为持久的跨频道用户内存。
- 如果需要更广泛的设计思路，请比较相关模式，如 [使用 MemoraNexus 向 Codex 添加内存](/sdks/integrations/coding-agents) 和团队共享内存帖子（历史页面不可用）。
