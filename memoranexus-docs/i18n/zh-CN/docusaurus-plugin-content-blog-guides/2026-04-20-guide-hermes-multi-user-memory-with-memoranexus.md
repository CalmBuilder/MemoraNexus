---
title: "使用 MemoraNexus 设置 Hermes 多用户内存"
authors: [benfrank241]
date: 2026-04-20
tags: [how-to, hermes, memory, multi-user, configuration]
description: "使用 MemoraNexus 设置 Hermes 多用户内存，将每个用户映射到正确的存储库（bank），并保持 recall 隔离，以确保一个用户不会继承另一个用户的上下文。"
image: /img/blog/guide-hermes-multi-user-memory-with-memoranexus-brand.png
hide_table_of_contents: true
---

> **部署通知：** 未配置任何由 MemoraNexus 管理的云服务、注册页面、公共软件包注册表或托管推理端点。以下任何关于云服务注册、定价、托管 API 密钥或目录发布说明的描述均涉及未经验证的历史工作流程。请使用您自行操作的服务器和凭据。


如果您希望实现 **Hermes 多用户内存与 MemoraNexus**，最关键的设计决策并非 `memory_mode`。而是如何为每个用户派生 `bank_id`。对于个人助手而言，使用单个静态存储库（bank）是可以的。但在多用户部署中，这样做存在风险，因为当存储库包含正确人员的历史记录时，recall 的效果才会更好。

安全的原则很简单：一个用户，一个存储库身份。在实践中，这通常意味着从稳定的用户标识符（以及通常是租户标识符）派生 `bank_id`，然后将该值传递给每个会话的 Hermes MemoraNexus 提供程序。一旦完成此设置，recall 将保持相关性，并且内存隔离变得更容易推理。

本指南展示了如何选择存储库命名方案、如何为 Hermes 生成每用户配置、何时包含租户前缀，以及如何验证一个用户的偏好绝不会渗入另一个用户的会话。在工作时，请随时查阅 [Hermes 集成文档](/sdks/integrations/hermes)、[文档主页](/)、[快速入门指南](/developer/api/quickstart) 以及 [Recall API 参考](/developer/api/recall)。

<!-- truncate -->

> **快速回答**
>
> 1. 为每个用户（如果您的部署是多租户的，则为每个租户）派生一个唯一的 `bank_id`。
> 2. 在会话开始前将该存储库传递给 Hermes。
> 3. 将 `memory_mode` 和 `prefetch_method` 与身份分离，它们解决的是不同的问题。
> 4. 通过为用户 A 存储一个事实，然后确认用户 B 无法 recall 它来验证隔离性。
> 5. 如果并行运行暂存和生产环境，请添加环境后缀。

## 前提条件

在将 Hermes 连接至多个用户之前，请确保：

- Hermes 已在使用原生 MemoraNexus 提供程序。
- 您可以控制为每个用户会话启动 Hermes 的方式。
- 您的应用拥有稳定的用户 ID，而非瞬态连接 ID。
- 您清楚用户是否属于不同的租户。

如果您仍需要基础提供程序设置，请从 [Hermes 集成文档](/sdks/integrations/hermes)、[快速入门指南](/developer/api/quickstart)、[Retain API 参考](/developer/api/retain) 和 [文档主页](/) 开始。

## 逐步操作

### 1. 选择合适的存储库命名模式

可靠的多用户命名方案通常如下所示之一：

```text
user:12345
tenant:acme:user:12345
tenant:acme:user:12345:env:prod
```

重点不在于确切的字符串格式。重点在于它应该：

- 跨会话稳定
- 每个用户唯一
- 在调试期间易于检查
- 跨租户和环境安全

如果用户可以存在于多个租户中，请包含租户。如果您针对同一后端运行暂存和生产环境，请同时包含环境。

### 2. 在启动前生成每用户 Hermes 配置

Hermes 默认将 MemoraNexus 提供程序配置存储在 `~/.hermes/memoranexus/config.json` 中。在多用户应用中，您可以生成一个特定于会话的配置，为当前用户设置 `bank_id`：

```bash
python - <<'PY'
import json, pathlib
user_id = '12345'
tenant_id = 'acme'
base = pathlib.Path.home() / '.hermes'
path = base / 'memoranexus' / 'config.json'
path.parent.mkdir(parents=True, exist_ok=True)

cfg = {
    'provider': 'memoranexus',
    'memoranexus_api_url': 'http://localhost:8888',
    'api_key': 'YOUR_MEMORANEXUS_TOKEN',
    'bank_id': f'tenant:{tenant_id}:user:{user_id}:env:prod',
    'memory_mode': 'hybrid',
    'prefetch_method': 'recall'
}

path.write_text(json.dumps(cfg, indent=2) + '\n')
print(f'Wrote {path} with bank_id={cfg["bank_id"]}')
PY
```

这是核心步骤。其他所有内容，包括内存模式，都建立在存储库身份之上。

### 3. 将隔离性与 recall 行为分开

不要混淆这两个关注点：

- `bank_id` 决定您正在读取谁的内存。
- `memory_mode` 决定 Hermes 在轮次期间如何使用内存。

多用户助手的稳妥起点是：

```json
{
  "bank_id": "tenant:acme:user:12345:env:prod",
  "memory_mode": "hybrid",
  "prefetch_method": "recall"
}
```

当您想要自动 recall 加上显式工具时，请使用 `hybrid`。如果您更喜欢更简洁的工具表面，请切换到 `context`。[Hermes 内存模式指南](/guides/2026/04/14/guide-hermes-memory-modes-with-memoranexus-hybrid-context-tools) 是稍后调整该部分的最佳位置。

### 4. 尽早添加租户和环境边界

多用户错误通常只有在第二个客户进入同一环境后才会显现。这就是为什么我建议在您需要它们之前就添加租户和环境标记。

良好的生产模式是：

```text
tenant:{tenant_id}:user:{user_id}:env:{environment}
```

这使得会话应访问哪个存储库一目了然，并为调试意外的 recall 提供了可预测的规则。

### 5. 使用两个真实用户验证隔离性

不要仅停留在配置检查上。测试实际行为。

1. 以用户 A 的身份启动 Hermes。
2. 告诉它一些持久的信息，例如：“记住我倾向于在周五接收每周摘要。”
3. 结束会话以便完成保留。
4. 使用不同的 `bank_id` 以用户 B 的身份启动 Hermes。
5. 询问它关于摘要偏好的记忆。

预期结果：用户 B 不应继承用户 A 的事实。

然后再次以用户 A 的身份启动 Hermes，并确认偏好仍然存在。

## 验证其有效性

### 打印有效的存储库 ID

```bash
python - <<'PY'
import json, os, pathlib
base = pathlib.Path(os.environ.get('HERMES_HOME', pathlib.Path.home() / '.hermes'))
path = base / 'memoranexus' / 'config.json'
cfg = json.loads(path.read_text())
print('bank_id:', cfg.get('bank_id'))
print('memory_mode:', cfg.get('memory_mode'))
print('prefetch_method:', cfg.get('prefetch_method'))
PY
```

### 运行隔离测试，而不仅仅是健康检查

`hermes memory status` 告诉您提供程序已配置。它并不能证明隔离性。只有当两个用户无法 recall 彼此的上下文时，才能证明隔离性。

## 故障排除 / 常见错误

### 两个用户仍然共享上下文

通常他们仍在使用相同的 `bank_id`，或者包装器在启动前忘记覆盖默认配置。

### 返回用户的 Recall 为空

由于用户身份源不稳定，提供程序可能在会话之间切换存储库 ID。请勿使用连接 ID 或临时会话令牌。

### 暂存环境污染了生产内存

在存储库命名方案中添加明确的环境后缀。

## 常见问题

### 我应该为每个用户使用一个存储库还是使用一个存储库加标签？

对于大多数 Hermes 多用户设置，每个用户使用一个存储库是更简单且更安全的答案。当您有强有力的理由在一个检索空间内对用户进行分组时，标签才有用。

### 即使用户 ID 在全球范围内唯一，我也应该包含租户吗？

如果您确定它们是全局唯一的，可以跳过它。在实践中，租户前缀使调试更容易，并减少未来的意外情况。

### 多用户设置是否需要不同的内存模式？

不需要。身份和 recall 模式是分开的决策。除非有明确的理由偏好 `context` 或 `tools`，否则请从 `hybrid` 开始。

## 后续步骤

- 如果您希望为多用户 Hermes 获得托管后端，请从 MemoraNexus Cloud（未配置管理服务）开始。
- 保持 [Hermes 集成文档](/sdks/integrations/hermes) 打开以查看提供程序配置表面。
- 如果您仍需要后端，请使用 [快速入门指南](/developer/api/quickstart)。
- 阅读 [Recall API 参考](/developer/api/recall) 和 [Retain API 参考](/developer/api/retain) 以了解哪些内容被展示和存储。
- 比较 AI 编码代理团队共享内存中的存储库范围权衡（历史页面不可用）。
