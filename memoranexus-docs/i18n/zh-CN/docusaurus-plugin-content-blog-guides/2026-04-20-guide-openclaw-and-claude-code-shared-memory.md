---
title: "OpenClaw 与 Claude Code 共享内存设置"
authors: [benfrank241]
date: 2026-04-20
tags: [how-to, openclaw, claude-code, memory, workflow]
description: "使用 MemoraNexus 在 OpenClaw 和 Claude Code 之间设置共享内存，在两个工具间复用同一个存储库（bank），并验证上下文能否在聊天和编码工作之间顺畅迁移。"
image: /img/blog/guide-openclaw-and-claude-code-shared-memory-brand.png
hide_table_of_contents: true
---

> **部署说明：** 未配置任何由 MemoraNexus 管理的云服务、注册页面、公共包注册表或托管推理端点。以下任何关于云服务注册、定价、托管 API 密钥或目录发布说明的内容均描述了一个未经核实的历史工作流程。请使用您自行操作的服务器和凭据。


如果您希望实现 **OpenClaw 和 Claude Code 的共享内存**，关键不在于安装另一个记忆系统，而是有意让这两个工具指向同一个 MemoraNexus 存储库（bank）。一旦实现这一点，在聊天中学到的上下文就会出现在编码会话中，而编码会话中的发现也会回到聊天中，无需任何人重新输入整个背景故事。

当某个工作流程跨越这两个工具时，这种设置非常有用。您可能先与 OpenClaw 助手讨论产品需求，然后切换到 Claude Code 进行实施，最后返回 OpenClaw 获取状态更新。如果没有共享内存，每个工具都从零开始。有了共享存储库，它们可以重用相同的项目事实、偏好和工作上下文。

本指南展示了最安全的连接方式，何时使用固定的共享 `bankId`，如何保持存储库足够精简以维持实用性，以及如何测试上下文是否真的从一个工具移动到另一个工具。在配置过程中，请保持 [OpenClaw 集成文档](/sdks/integrations/openclaw)、Claude Code 帖子（历史页面不可用）和 [快速入门指南](/developer/api/quickstart) 处于打开状态。

<!-- truncate -->

> **快速答案**
>
> 1. 为工作流程选择一个单一的共享 `bankId`，例如 `team-product-alpha`。
> 2. 配置 Claude Code 和 OpenClaw 使用相同的 MemoraNexus 后端和同一个存储库。
> 3. 使用聚焦的 retain 任务，以便两个工具存储兼容且持久的上下文。
> 4. 在 OpenClaw 中写入一条记忆，在 Claude Code 中 recall 它，然后测试反向路径。
> 5. 如果无关项目开始污染 recall，稍后再拆分存储库。

## 前提条件

在工具之间共享内存之前，请确保：

- MemoraNexus 正在运行，无论是本地还是云端。
- OpenClaw 已安装，且 MemoraNexus 插件运行健康。
- Claude Code 已安装 MemoraNexus 插件。
- 您清楚哪个项目或团队应拥有该共享存储库。

如果您还需要基础设置，请从 [快速入门指南](/developer/api/quickstart)、[OpenClaw 集成文档](/sdks/integrations/openclaw)、[文档主页](/) 和 [Retain API 参考](/developer/api/retain) 开始。

## 逐步操作

### 1. 选择一个有意的共享存储库 ID

共享存储库应映射到一个真实的工作流程，而不是您的整个人生。好的例子包括：

- `team-product-alpha`
- `customer-support-escalations`
- `launch-ops-q2`

不好的例子包括：

- `default`
- `shared`
- `everything`

存储库名称应该告诉您记忆是为谁服务的，以及哪些工作属于其中。这一项决定对 recall 质量的提升几乎胜过任何令牌设置的微调。

### 2. 将 OpenClaw 指向共享存储库

更新 OpenClaw 插件配置，以使用固定的 `bankId`：

```bash
python3 - <<'PY'
import json, pathlib
path = pathlib.Path.home() / '.openclaw' / 'openclaw.json'
config = json.loads(path.read_text())
entries = config.setdefault('plugins', {}).setdefault('entries', {})
plugin = entries.setdefault('memoranexus-openclaw', {'enabled': True, 'config': {}})
plugin['enabled'] = True
cfg = plugin.setdefault('config', {})
cfg['dynamicBankId'] = False
cfg['bankId'] = 'team-product-alpha'
path.write_text(json.dumps(config, indent=2) + '\n')
print(f'Updated {path}')
PY
```

这有意覆盖了默认的动态存储库行为。您是在告诉 OpenClaw，“对于这个代理，始终从同一个共享大脑中写入和 recall。”

### 3. 将 Claude Code 指向同一个存储库

在 Claude Code 的 MemoraNexus 插件配置中，使用相同的 `bankId` 和相同后端凭据：

```json
{
  "memoranexusApiUrl": "http://localhost:8888",
  "memoranexusApiToken": "YOUR_TOKEN",
  "bankId": "team-product-alpha",
  "retainMission": "Extract durable project decisions, coding conventions, important constraints, and user preferences that should help across chat and coding sessions."
}
```

您的 Claude Code 插件配置的确切位置可能因安装方法而异，因此请使用插件自己的配置界面，但重要的是共享的 `bankId`。如果 Claude Code 指向 `team-product-alpha` 而 OpenClaw 指向 `team-product-alpha`，它们读取和写入的是同一个存储库。

### 4. 对齐两个工具的保留任务

共享存储库只有在存储的记忆在两种环境中都有意义时才有效。这意味着两个工具都应该优先考虑：

- 项目决策
- 用户偏好
- 开放任务和约束
- 架构上下文
- 命名约定和模式

它们应避免存储：

- 瞬态聊天填充内容
- 重复日志
- 一次性操作噪音

这就是团队共享内存帖子（历史页面不可用）和 [使用 MemoraNexus 向 Codex 添加记忆](/sdks/integrations/coding-agents) 有用的地方，因为它们展示了实践中有用的共享存储库是什么样子的。

### 5. 测试双向路径

首先，在 OpenClaw 中写入并在 Claude Code 中 recall。

1. 在 OpenClaw 中，告诉助手：“记住新的启动清单必须包括计费冒烟测试，并且团队偏好简洁的摘要。”
2. 让对话回合完成。
3. 在 Claude Code 中，要求它继续启动工作或总结它关于清单的了解。

然后测试反向路径。

1. 在 Claude Code 中，在实施期间做出一个决定，例如：“我们使用后台作业来处理 Webhook 重试，而不是请求内处理。”
2. 结束会话以便保留运行。
3. 在 OpenClaw 中，请求状态摘要。

如果共享存储库连接正确，上下文应该双向移动。

## 验证其工作原理

### 检查存储库配置

OpenClaw 应显示一个固定的 `bankId`：

```bash
python3 - <<'PY'
import json, pathlib
path = pathlib.Path.home() / '.openclaw' / 'openclaw.json'
config = json.loads(path.read_text())
cfg = config['plugins']['entries']['memoranexus-openclaw']['config']
print('dynamicBankId:', cfg.get('dynamicBankId'))
print('bankId:', cfg.get('bankId'))
PY
```

Claude Code 应在其 MemoraNexus 插件配置中显示相同的存储库。

### 检查跨工具 recall，而不仅仅是本地 recall

真正的成功标准是跨工具连续性。如果每个工具只回忆它自己保留的内容，那么您仍然没有共享内存。

## 故障排除 / 常见错误

### OpenClaw 和 Claude Code 仍然感觉是分离的

其中一个几乎总是指向不同的存储库或不同的后端 URL。

### Recall 质量嘈杂

您的存储库太宽泛了。按团队、项目或客户工作流程拆分，而不是对所有内容使用一个存储库。

### 一个工具存储有用的上下文，另一个工具存储垃圾

对齐 `retainMission`。当一个工具写入持久事实而另一个工具写入对话混乱时，共享内存就会失效。

## 常见问题

### 我应该在这里使用固定存储库还是动态存储库？

对于真正的跨工具共享，请使用固定存储库。当您想要自动隔离时，动态存储库非常好，但当重点完全是共享时，固定存储库更简单。

### 多个 Claude Code 用户也可以共享同一个存储库吗？

是的，但前提是这是有意的。共享存储库应匹配真实的共享工作流程，而不是模糊的便利设置。

### 这比在工具之间手动复制笔记更好吗？

是的，当工作流程活跃且持续进行时。手动笔记仍然重要，但共享内存减少了重复的“赶上进度”工作。

## 下一步

- 如果您希望在聊天和编码工具之间共享一个后端，请从 MemoraNexus Cloud（未配置管理服务）开始。
- 在配置两侧时，请保持 [OpenClaw 集成文档](/sdks/integrations/openclaw) 和 Claude Code 持久内存帖子（历史页面不可用）处于打开状态。
- 如果您仍然需要 MemoraNexus 服务器，请使用 [快速入门指南](/developer/api/quickstart)。
- 查看 [Recall API 参考](/developer/api/recall) 和 [Retain API 参考](/developer/api/retain) 以调整在工具之间移动的上下文量。
- 如果您想将该模式扩展到整个团队，请阅读《AI 编码代理的团队共享内存》（历史页面不可用）。
