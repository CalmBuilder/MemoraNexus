---
title: "OpenClaw 项目级内存设置指南"
authors: [benfrank241]
date: 2026-04-20
tags: [how-to, openclaw, memory, projects, configuration]
description: "使用 MemoraNexus 设置 OpenClaw 项目级内存，保持一个项目的上下文与另一个项目隔离，并选择何时使用固定存储库与动态隔离。"
image: /img/blog/guide-openclaw-project-scoped-memory-setup-brand.png
hide_table_of_contents: true
---

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共软件包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布说明的描述均涉及未经核实的历史工作流程。请使用您自行操作的服务器和凭据。


如果您希望实现 **OpenClaw 项目级内存**，目标很简单：当代理正在处理项目 A 时，它不应 recall 来自项目 B 的事实。在实践中，获得该行为的最干净方法是给每个项目分配其自己的存储库（bank），要么为每个项目代理使用固定的 `bankId`，要么采用将单个代理实例映射到一个项目的明确部署模式。

这与按用户划分的内存不同。按用户划分的内存回答“谁在说话？”的问题；项目级内存回答“这次对话应该从哪个工作集中获取信息？”的问题。如果您的 OpenClaw 设置支持多个仓库、产品或客户端环境，项目划分通常比用户划分更重要。

本指南展示了何时适合使用项目级内存、如何为每个项目创建一个存储库，以及如何在不丢失项目内部连续性的情况下验证跨项目数据泄露已消除。请在配置时保留 [OpenClaw 集成文档](/sdks/integrations/openclaw)、[文档主页](/)、[快速入门指南](/developer/api/quickstart) 以及 [Retain API 参考](/developer/api/retain) 在旁边。

<!-- truncate -->

> **快速答案**
>
> 1. 为每个项目创建一个存储库，例如 `project-alpha` 和 `project-beta`。
> 2. 配置每个 OpenClaw 代理或部署以使用正确的固定 `bankId`。
> 3. 除非确实需要两者结合，否则请将项目内存与个人内存分开。
> 4. 通过在一个项目中教授一个事实并确认它不出现在另一个项目中来进行测试。
> 5. 添加一个聚焦的 `retainMission`，以便每个项目存储库存储持久的项目知识。

## 前提条件

在按项目划分内存之前，请确保：

- 已安装 OpenClaw 和 MemoraNexus 插件。
- 您可以为每个项目运行单独的 OpenClaw 代理或配置变体。
- 您知道哪些项目值得拥有隔离的内存存储库。

参考资料：[OpenClaw 集成文档](/sdks/integrations/openclaw)、[快速入门指南](/developer/api/quickstart)、[Recall API 参考](/developer/api/recall) 和 [文档主页](/)。

## 逐步操作

### 1. 确定什么算作项目边界

项目边界应映射到实际工作，例如：

- 一个仓库
- 一个客户部署
- 一条产品线
- 一个内部倡议

如果项目之间的不相关性足以使错误的 recall 产生干扰，那么它们值得拥有单独的存储库。

### 2. 为每个项目使用固定存储库

最简单可靠的模式是每个项目代理一个固定存储库：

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
cfg['bankId'] = 'project-alpha'
path.write_text(json.dumps(config, indent=2) + '\n')
print(f'Updated {path}')
PY
```

然后为第二个项目分配不同的存储库：

```json
{
  "bankId": "project-beta"
}
```

### 3. 保持 retain 使命专注于项目

当代理保留以下内容时，项目存储库效果最佳：

- 架构决策
- 命名约定
- 部署约束
- 重复性工作流
- 已知错误和解决方法

有用的项目使命如下所示：

```text
Extract durable project decisions, architecture context, workflows, constraints, and recurring implementation details. Ignore casual chatter and temporary task noise.
```

### 4. 将一个代理或一个配置变体映射到一个项目

这是最干净的部署模式：

- 代理 A -> `project-alpha`
- 代理 B -> `project-beta`

这种模型比试图临时切换一个活动代理在几个项目存储库之间更容易推理。

### 5. 测试跨项目隔离性

1. 在项目 Alpha 中，告诉代理：“记住 Alpha 使用 Postgres 并从 GitHub Actions 部署。”
2. 让保留过程完成。
3. 切换到项目 Beta。
4. 询问它记得关于部署堆栈的什么内容。

预期结果：项目 Alpha 的事实不应出现在项目 Beta 中。

## 验证是否有效

### 打印当前存储库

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

### 使用独特的项目事实进行测试

选择一个在其他项目中明显错误的事实，然后确认它保持隔离。

## 故障排除 / 常见错误

### 代理仍然回忆错误的项目上下文

您可能在两个项目之间重用了相同的存储库，或者加载了错误的配置文件。

### 有用的个人偏好不再显示

如果您将项目内存与用户内存分开，这是正常的。如果需要两者，请在概念上保持它们分离，并决定哪种方式更适合该工作流。

### 一个项目存储库太嘈杂

收紧 retain 使命，仅存储持久的项目上下文。

## 常见问题

### 项目级内存是否优于按用户划分的内存？

并非总是如此。它们回答不同的问题。项目范围关注的是工作上下文。按用户范围关注的是人员上下文。

### 一个用户能否跨越多个项目存储库工作？

可以。这通常是目的所在。同一个人可以与使用各自存储库的不同项目代理进行交互。

### 是否每个仓库都应该有自己的存储库？

只有当跨仓库的错误 recall 带来的危害大于共享上下文带来的帮助时，才应该这样做。

## 后续步骤

- 如果您希望为多个项目代理提供一个托管后端，请从 MemoraNexus Cloud 开始（未配置托管服务）。
- 保持 [OpenClaw 集成文档](/sdks/integrations/openclaw) 打开以查看完整的插件配置表面。
- 如果您仍然需要建立 MemoraNexus，请使用 [快速入门指南](/developer/api/quickstart)。
- 在调整检索或存储之前，阅读 [Recall API 参考](/developer/api/recall) 和 [Retain API 参考](/developer/api/retain)。
- 比较 [OpenClaw 共享内存](/sdks/integrations/openclaw) 和 AI 编码代理的团队共享内存（历史页面不可用）中的相邻协作模式。
