---
title: "Hermes 跨智能体共享内存设置"
authors: [benfrank241]
date: 2026-04-20
tags: [how-to, hermes, memory, multi-agent, configuration]
description: "使用 MemoraNexus 设置 Hermes 跨智能体的共享内存，故意复用同一个存储库（bank），并测试多个智能体能否安全地在同一上下文中构建。"
image: /img/blog/guide-hermes-shared-memory-across-agents-brand.png
hide_table_of_contents: true
---

> **部署通知：** 未配置任何由 MemoraNexus 管理的云服务、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管的 API 密钥或目录发布说明的描述，均属于未经验证的历史工作流程。请使用您自行操作的服务器和凭据。


如果您希望实现 **Hermes 跨智能体共享内存**，其设置比大多数人预期的要简单得多。多个智能体不需要特殊的联邦层。它们只需要指向相同的 MemoraNexus 后端和相同的 `bank_id`。一旦完成这些配置，智能体就可以检索并对同一内存空间进行 retain。

这种简洁性非常强大，但也意味着您需要有意识地设计。只有当参与的智能体真正属于同一工作流程时，共享内存才能改善结果。如果两个无关的智能体写入同一个存储库，recall 很快就会变得嘈杂。如果两个协作的智能体共享一个具有专注使命的存储库，效果则相反：每个智能体都会变得更聪明，因为它们可以基于其他智能体已经学到的内容进行构建。

本指南展示了如何选择正确的共享存储库，如何配置多个 Hermes 智能体以复用该存储库，如何在不断开存储库的情况下保持角色边界，以及如何验证一个智能体是否可以 recall 另一个智能体产生的记忆。在工作时，请保持 [Hermes 集成文档](/sdks/integrations/hermes)、[快速入门指南](/developer/api/quickstart) 和 [Retain API 参考](/developer/api/retain) 处于打开状态。

<!-- truncate -->

> **快速回答**
>
> 1. 为工作流程选择一个共享的 `bank_id`，而不是为整个组织选择。
> 2. 配置每个 Hermes 智能体使用相同的后端和相同的存储库。
> 3. 如果目标是协作，请在提示词和任务中保持智能体角色的区分，而不是在单独的存储库中区分。
> 4. 使用两个智能体进行测试：一个写入持久事实，另一个回忆它。
> 5. 如果无关上下文开始污染 recall，稍后再拆分存储库。

## 前提条件

在 Hermes 智能体之间共享内存之前，请确保：

- 每个智能体都已使用原生的 MemoraNexus 提供商。
- 您可以控制每个智能体的配置。
- 这些智能体确实属于同一个项目、客户工作流程或团队流程。
- 您知道哪些持久上下文需要共享。

如果您还需要基础提供商设置，请从 [Hermes 集成文档](/sdks/integrations/hermes)、[文档主页](/)、[快速入门指南](/developer/api/quickstart) 和 [Recall API 参考](/developer/api/recall) 开始。

## 逐步操作

### 1. 选择一个与单一真实工作流程匹配的存储库名称

良好的共享存储库示例：

- `support-escalations`
- `team-product-alpha`
- `launch-ops-q2`

不良示例：

- `shared`
- `general`
- `everyone`

一个存储库应该 reflect 一个协作的内存空间。如果您无法解释哪些智能体属于其中，那么该存储库可能太宽泛了。

### 2. 配置第一个 Hermes 智能体

在 Hermes MemoraNexus 配置中，显式设置共享存储库：

```json
{
  "provider": "memoranexus",
  "memoranexus_api_url": "http://localhost:8888",
  "api_key": "YOUR_MEMORANEXUS_TOKEN",
  "bank_id": "team-product-alpha",
  "memory_mode": "hybrid",
  "prefetch_method": "recall"
}
```

这个第一个智能体成为共享存储库中的一个写入者和读取者。

### 3. 使用相同的存储库配置第二个智能体

对第二个智能体也使用相同的后端和相同的 `bank_id`：

```json
{
  "provider": "memoranexus",
  "memoranexus_api_url": "http://localhost:8888",
  "api_key": "YOUR_MEMORANEXUS_TOKEN",
  "bank_id": "team-product-alpha",
  "memory_mode": "hybrid",
  "prefetch_method": "recall"
}
```

现在，两个智能体都连接到同一个内存空间。它们在提示词、工具访问和操作规则方面的角色仍然可以不同，但它们的内存存储库是共享的。

### 4. 在指令中保持角色分离，而不是在存储库 ID 中分离

常见的错误是试图通过拆分存储库来保留角色差异。这违背了共享内存的意义。相反：

- 保持一个共享存储库
- 为每个智能体使用不同的提示词或技能
- 使用专注的 retain 任务，以便仅存储持久的工作流程上下文

这与“AI 编码代理的团队共享内存”（历史页面不可用）以及 [将记忆添加到 Codex 中使用 MemoraNexus](/sdks/integrations/coding-agents) 中讨论的心理模型相同。

### 5. 测试真实的跨智能体交接

一个简单的测试如下所示：

1. 智能体 A 学习：“客户想要简洁的每周摘要，并且账单导出必须包含税码。”
2. 会话结束，保留完成。
3. 在同一个共享存储库上启动智能体 B。
4. 向智能体 B 提问，那些事实对此问题至关重要。

如果共享存储库正常工作，智能体 B 应该能够 recall 保留的上下文，而无需您重复提供。

## 验证是否有效

### 确认两个智能体使用相同的存储库 ID

```bash
python - <<'PY'
import json, os, pathlib
base = pathlib.Path(os.environ.get('HERMES_HOME', pathlib.Path.home() / '.hermes'))
path = base / 'memoranexus' / 'config.json'
cfg = json.loads(path.read_text())
print(cfg.get('bank_id'))
PY
```

在每个智能体环境中运行此检查。值应完全匹配。

### 确认跨智能体 recall，而不仅仅是单智能体 recall

如果智能体 A 记得自己的事实，而智能体 B 不记得，问题不在于 MemoraNexus 本身。而是这两个智能体不在同一个存储库上。

## 故障排除 / 常见错误

### 第二个智能体没有 recall 任何东西

通常是因为存储库 ID 不匹配，或者其中一个智能体仍然指向不同的 MemoraNexus 后端。

### 共享 recall 太嘈杂

存储库太宽泛了。应按工作流程或团队进行拆分，而不是让每个 Hermes 智能体写入一个通用存储库。

### 智能体在概念上相互覆盖

这通常意味着 retain 任务过于模糊。收紧什么应被视为持久共享内存的标准。

## 常见问题解答

### 公司中的每个 Hermes 智能体都应该共享一个存储库吗？

通常不是。共享内存在一个有界的工作流程中效果最好，而不是在整个组织中。

### 我可以将共享存储库与每个智能体的不同内存模式结合使用吗？

可以。只要符合您想要的用户体验，存储库可以保持共享，同时一个智能体使用 `hybrid`，另一个使用 `context`。

### 一个共享存储库比手动传递笔记更好吗？

对于持续的工作流程，是的。共享内存减少了重复的手写上下文，并允许智能体随时间积累知识。

## 后续步骤

- 如果您希望为所有 Hermes 智能体提供一个托管后端，请从 MemoraNexus Cloud（未配置管理服务）开始。
- 保持 [Hermes 集成文档](/sdks/integrations/hermes) 处于打开状态，以获取完整的提供商配置详细信息。
- 如果您仍然需要后端，请使用 [快速入门指南](/developer/api/quickstart)。
- 阅读 [Recall API 参考](/developer/api/recall) 和 [Retain API 参考](/developer/api/retain) 以调整检索和存储。
- 比较“AI 编码代理的团队共享内存”中的协作模型（历史页面不可用）。
