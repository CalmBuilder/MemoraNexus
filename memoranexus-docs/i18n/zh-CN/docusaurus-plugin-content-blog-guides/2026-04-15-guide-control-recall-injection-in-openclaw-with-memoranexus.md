---
title: "使用 MemoraNexus 在 OpenClaw 中控制回忆注入"
authors: [benfrank241]
date: 2026-04-15
tags: [how-to, openclaw, memory, recall]
description: "使用 MemoraNexus 在 OpenClaw 中控制回忆注入，选择合适的注入位置，并调整内存放置以优化上下文和提示行为。"
image: /img/blog/guide-control-recall-injection-in-openclaw-with-memoranexus-brand.svg
hide_table_of_contents: true
---

> **部署通知：** 未配置任何由 MemoraNexus 管理的云服务、注册页面、公共包注册表或托管推理端点。以下任何关于云服务注册、定价、托管 API 密钥或目录发布说明的内容均描述了一个未经核实的历史工作流程。请使用您自行操作的服务器和凭据。


![使用 MemoraNexus 在 OpenClaw 中控制回忆注入](/img/blog/guide-control-recall-injection-in-openclaw-with-memoranexus-brand.svg)

如果您需要**在 OpenClaw 中控制回忆注入**，需要了解的主要设置是 `recallInjectionPosition`。MemoraNexus 插件可以将回忆到的记忆放置在系统提示之前、之后，或者作为用户消息。这听起来像是一个小的实现细节，但它会改变模型对记忆的权重分配、大型静态提示的缓存效果，以及由此产生的行为的可解释性。

大多数人从不更改默认设置。这通常没问题，直到他们遇到实际的提示设计问题：例如一个应该保持缓存友好型的大型静态系统提示，一个工作流中回忆到的事实需要更靠近用户消息，或者一种模型行为问题，其中记忆显得过于主导或不够可见。在这种情况下，了解回忆注入的位置就成为了提示工程的一部分，而不仅仅是插件设置。

本指南展示了每种注入模式的作用、如何安全地切换它、哪些相关的回忆设置很重要、如何验证结果以及需要避免哪些错误。如果您希望在操作过程中查阅完整参考文档，请保持 [OpenClaw 集成文档](/sdks/integrations/openclaw)、[文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 处于打开状态。

<!-- truncate -->

> **快速答案**
>
> 1. 默认设置为 `user`，它在用户消息之前注入记忆，并保留系统提示的缓存。
> 2. 如果记忆需要提供系统级上下文，同时保持大型静态系统提示前缀可缓存，请使用 `append`。
> 3. 仅当记忆必须出现在系统提示之前且可接受缓存权衡时，才使用 `prepend`。
> 4. 更改设置后重启网关。
> 5. 使用真实的记忆密集型提示进行测试，并观察日志，而不仅仅是配置文件。

## 前提条件

在更改回忆注入之前，请确保：

- OpenClaw 已运行并配置了 `@memoranexus/openclaw`。
- 自动回忆已启用。
- 您的记忆库中已有有用的记忆，以便有内容可以注入。
- 您清楚自己的主要问题是提示布局、延迟还是模型行为。

您可以使用以下小脚本检查当前的回忆设置：
```bash
python3 - <<'PY'
import json, pathlib
path = pathlib.Path.home() / '.openclaw' / 'openclaw.json'
config = json.loads(path.read_text())
plugin = config['plugins']['entries']['memoranexus-openclaw']['config']
print('autoRecall:', plugin.get('autoRecall', True))
print('recallInjectionPosition:', plugin.get('recallInjectionPosition', 'user'))
print('recallBudget:', plugin.get('recallBudget', 'mid'))
print('recallMaxTokens:', plugin.get('recallMaxTokens', 1024))
print('recallContextTurns:', plugin.get('recallContextTurns', 1))
PY
```
如果 `autoRecall` 处于关闭状态，更改注入位置将不会生效。这听起来显而易见，但它是常见的混淆来源。

在做出任何更改之前，也建议快速浏览一下 [Recall API 参考文档](/developer/api/recall) 和 [OpenClaw 集成文档](/sdks/integrations/openclaw)。这将使判断缺失的记忆是检索问题还是仅仅是放置选择变得更加容易。

## 逐步指南

### 1. 了解每个注入位置的含义

OpenClaw 支持 `recallInjectionPosition` 的三个值。

| 值 | 作用 | 最佳适用场景 |
|---|---|---|
| `prepend` | 在系统提示之前注入记忆 | 当不关心缓存时，提供最强的记忆框架 |
| `append` | 在系统提示之后注入记忆 | 大型静态提示，对提示缓存友好 |
| `user` | 在用户消息之前注入记忆 | 默认行为，提示缓存，用户侧上下文 |

一个简单的思维模型：

- **`prepend`** 表示，“先记忆，然后是系统规则。”
- **`append`** 表示，“保持系统规则稳定，然后添加记忆。”
- **`user`** 表示，“将召回的上下文视为额外的对话输入。”

这就是该设置重要的原因。你并没有改变哪些记忆被召回，而是改变了这些记忆在模型输入中的位置。

### 2. 当你想要最强的记忆框架时使用 `prepend`

`prepend` 将变化的召回内容置于系统提示的开头。这为记忆提供了强大的框架，但也导致在大多数轮次中使基于前缀的提示缓存失效。

像这样显式地设置它：
```bash
python3 - <<'PY'
import json, pathlib
path = pathlib.Path.home() / '.openclaw' / 'openclaw.json'
config = json.loads(path.read_text())
plugin = config['plugins']['entries']['memoranexus-openclaw']['config']
plugin['recallInjectionPosition'] = 'prepend'
path.write_text(json.dumps(config, indent=2) + '\n')
print(f'Updated {path}')
PY
```
使用 `prepend` 的场景：

- 你需要让记忆出现在所有其他系统上下文之前
- 你并不试图在大型静态系统提示词上优化提示缓存

如果你不确定，请保留 `user` 默认设置。

### 3. 当提示稳定性至关重要时，切换至 `append`

采用 `append` 的最强理由是一个大型静态系统提示词，它受益于在多轮对话中保持不变。当被召回的记忆注入到该静态部分**之后**时，这部分内容会更具缓存友好性。

像这样切换至 `append`：
```bash
python3 - <<'PY'
import json, pathlib
path = pathlib.Path.home() / '.openclaw' / 'openclaw.json'
config = json.loads(path.read_text())
plugin = config['plugins']['entries']['memoranexus-openclaw']['config']
plugin['recallInjectionPosition'] = 'append'
path.write_text(json.dumps(config, indent=2) + '\n')
print(f'Updated {path}')
PY
```
当满足以下条件时使用 `append`：

- 你的系统提示词较大且大部分是静态的
- 你希望在该静态提示部分在不同轮次之间保持稳定
- 你希望记忆能够影响回答，但不作为模型上下文中的第一个内容

这对于精心设计的生产环境提示词尤其有吸引力，其中指令较长、成本较高且有意保持稳定性。

### 4. 将 `user` 保留为缓存友好的默认选项

`user` 模式将召回的记忆置于系统提示词之外。这可以保持稳定的系统提示词缓存，同时将记忆视为上下文输入而非系统级指令。

按如下方式设置：
```bash
python3 - <<'PY'
import json, pathlib
path = pathlib.Path.home() / '.openclaw' / 'openclaw.json'
config = json.loads(path.read_text())
plugin = config['plugins']['entries']['memoranexus-openclaw']['config']
plugin['recallInjectionPosition'] = 'user'
path.write_text(json.dumps(config, indent=2) + '\n')
print(f'Updated {path}')
PY
```
使用 `user` 的场景包括：

- 您希望保留系统提示词缓存
- 您希望系统指令在召回内容上保持优先级
- 近用户上下文适合您的记忆数据

这是未显式设置 `recallInjectionPosition` 的新配置和现有配置的默认行为。

### 5. 调整与注入位置交互的设置

更改记忆的注入位置只是其中一部分。这些设置决定了有多少记忆会显示出来以及它们是如何组合的：

- `autoRecall`
- `recallBudget`
- `recallMaxTokens`
- `recallTopK`
- `recallContextTurns`
- `recallPromptPreamble`

一个更重但仍受控的召回设置的实用示例：
```bash
python3 - <<'PY'
import json, pathlib
path = pathlib.Path.home() / '.openclaw' / 'openclaw.json'
config = json.loads(path.read_text())
plugin = config['plugins']['entries']['memoranexus-openclaw']['config']
plugin['autoRecall'] = True
plugin['recallInjectionPosition'] = 'append'
plugin['recallBudget'] = 'mid'
plugin['recallMaxTokens'] = 1024
plugin['recallContextTurns'] = 2
path.write_text(json.dumps(config, indent=2) + '\n')
print(f'Updated {path}')
PY
```
如果召回效果不佳，问题可能出在召回量或相关性上，而非注入位置。这就是为什么 [Recall API 参考文档](/developer/api/recall) 在此处至关重要。

### 6. 重启 OpenClaw 并测试行为，而不仅仅是检查设置

做出更改后：
```bash
openclaw gateway restart
```
然后运行一个真实的测试，而不是合成的一行命令。使用一个对话场景，其中记住的上下文显然很重要。

一个好的模式：

1. 给代理一个持久的事实，例如：“我们从 `develop` 部署预发布环境，从 `main` 部署生产环境。”
2. 等待当前轮次结束，以便让记忆保留机制生效。
3. 在下一轮中提出相关问题，例如：“我应该为预发布环境使用哪个分支？”
4. 比较在执行注入位置更改前后的响应质量。

### 7. 如果需要查看更多细节，请开启日志

如果行为不明确，请使用主 OpenClaw 指南中相同的 MemoraNexus 日志方法：
```bash
tail -f /tmp/openclaw/openclaw-*.log | grep MemoraNexus
```
你需要寻找以下证据：

- 确认 recall 插件正在正常触发
- 确认记忆正在被注入
- 系统在重启后运行健康

如果你需要更多的信号，请启用插件调试日志：
```bash
python3 - <<'PY'
import json, pathlib
path = pathlib.Path.home() / '.openclaw' / 'openclaw.json'
config = json.loads(path.read_text())
plugin = config['plugins']['entries']['memoranexus-openclaw']['config']
plugin['debug'] = True
path.write_text(json.dumps(config, indent=2) + '\n')
print(f'Updated {path}')
PY
```
## 验证其是否正常工作

### 检查配置

更改后打印关键设置：
```bash
python3 - <<'PY'
import json, pathlib
path = pathlib.Path.home() / '.openclaw' / 'openclaw.json'
config = json.loads(path.read_text())
plugin = config['plugins']['entries']['memoranexus-openclaw']['config']
for key in ['autoRecall', 'recallInjectionPosition', 'recallBudget', 'recallMaxTokens', 'recallContextTurns']:
    print(f'{key}:', plugin.get(key))
PY
```
### 在实际提示词下检查响应行为

最好的验证方式是使用一个真实的答案，其中记忆放置位置会影响结果。助手是否自然地利用了召回的上下文？它是否仍然遵守你的系统规则？与之前相比，响应感觉更好还是更差？

### 检查是否真正解决了问题

如果你的目标是提示词缓存优化，`append` 可能会有所帮助。如果你的目标是增强记忆影响力，`prepend` 可能仍然更好。如果你的目标是用户侧上下文，`user` 可能值得这种权衡。正确的答案取决于你试图修复的问题。

## 常见问题的故障排除

### 问题：更改设置没有任何变化

最可能的原因：

- `autoRecall` 处于关闭状态
- 没有可注入的有效记忆
- 网关未重启

### 问题：`append` 未能改善行为

这种情况可能发生。`append` 主要关注放置位置和提示词稳定性，而非检索质量。如果召回内容本身质量较差，注入位置无法挽救它。

### 问题：`user` 模式感觉奇怪或过于强势

这是正常的。你指示插件将记忆放置在更接近用户轮次的位置。如果你希望不那么具有主导性的行为，请切换回 `prepend` 或 `append`。

### 问题：记忆似乎过于主导

尝试使用 `append`，降低 `recallMaxTokens`，或减少 `recallContextTurns`。有时问题在于召回量，而非位置。

### 问题：记忆似乎过于微弱

尝试使用 `prepend`，提高 `recallBudget`，或增加 `recallMaxTokens`。[Retain API 参考](/developer/api/retain) 也值得检查，以防正确的事实从未被干净地存储。

## 常见问题解答 (FAQ)

### 大多数人应该使用哪种召回注入位置？

从 `user` 开始。它是缓存友好的默认设置，并将召回内容保持在系统指令下方。

### 何时切换到 `append`？

当你拥有一个大型且稳定的系统提示词，并希望在其后添加召回的记忆以实现更好的提示词形状稳定性时。

### 何时使用 `user`？

当召回的记忆应像用户侧上下文一样运作，且保持系统提示词缓存的重要性较高时使用。

### 这会改变 MemoraNexus 召回的内容吗？

不会。它改变的是召回记忆的注入位置，而不是检索算法本身。

### 除了 `recallInjectionPosition` 之外，还有什么重要因素？

通常是 `autoRecall`、`recallBudget`、`recallMaxTokens` 和 `recallContextTurns`。[OpenClaw 集成文档](/sdks/integrations/openclaw)、[Recall API 参考](/developer/api/recall) 和 [Retain API 参考](/developer/api/retain) 是深入了解的正确途径。

## 后续步骤

- 启动由你操作的 MemoraNexus 服务器，并配置其端点和凭据。
- 保持 [OpenClaw 集成文档](/sdks/integrations/openclaw) 打开，以便查阅完整的插件参考。
- 如果需要一个干净的基线配置进行比较，请将 [快速入门指南](/developer/api/quickstart) 放在手边。
- 使用 [Recall API 参考](/developer/api/recall) 来推理在放置位置发挥作用之前会检索到哪些内容。
- 如果你怀疑错误的事实正在被存储，请使用 [Retain API 参考](/developer/api/retain)。
- 比较相关的记忆工作流，例如 [使用 MemoraNexus 为 Codex 添加记忆](/sdks/integrations/coding-agents) 以及团队共享记忆帖子（历史页面不可用），如果你想要了解在其他代理中提示词和记忆布局如何相互作用的灵感。
