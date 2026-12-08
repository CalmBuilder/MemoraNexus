---
title: "如何修复 Hermes 内存停止回忆上下文的问题"
authors: [benfrank241]
date: 2026-04-14
tags: [how-to, hermes, memory, troubleshooting]
description: "当 Hermes 内存停止回忆上下文时进行调试。检查模式、健康状况、钩子、日志和保留时间，以便自动recall重新正常工作。"
image: /img/blog/guide-debug-hermes-memory-not-recalling-context-brand.svg
hide_table_of_contents: true
---

> **部署通知：** 未配置任何 MemoraNexus 管理的云、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布说明的内容均描述了一个未经验证的历史工作流程。请使用您自己操作的服务器和凭据。


![如何修复 Hermes 内存停止回忆上下文的问题](/img/blog/guide-debug-hermes-memory-not-recalling-context-brand.svg)

如果您正在尝试**调试 Hermes 内存不回忆上下文**的问题，最快的思考方式是：通常有五种情况出错。Hermes 处于错误的内存模式、后端不健康、原生钩子未激活、新内存尚未完成保留，或者模型仍在使用错误的内存路径。

令人沮丧的是，系统在实践失败时看起来可能半正确。`hermes memory status` 可能显示已配置的提供程序，MemoraNexus 工具可能出现在工具列表中，配置文件看起来也没问题，但代理仍然像失忆一样回答。这通常意味着问题是行为性的，而不仅仅是配置性的。错误的模式、错误的期望或错误的时间足以让健康的基础设施感觉损坏。

本指南为您提供一个可靠的故障排除序列。您将检查活动模式，确认 MemoraNexus 后端可达，验证自动-recall 钩子是否可用，运行真实的下一轮内存测试，检查日志，并修复导致缺少 recall 的最常见原因。如果在工作时需要完整的配置参考，请保持 [Hermes 集成文档](/sdks/integrations/hermes)、[文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 打开。

<!-- truncate -->

> **快速答案**
>
> 1. 运行 `hermes memory status` 并确认 MemoraNexus 处于活动状态。
> 2. 检查 `memory_mode`，因为 `tools` 按设计禁用了自动 recall。
> 3. 确认 MemoraNexus 后端健康且银行中有真实记忆。
> 4. 在一轮上测试 retain，在下一轮上测试 recall，而不是立即测试。
> 5. 检查 Hermes 是否支持原生生命周期钩子。
> 6. 检查日志，如果它混淆了模型，则禁用内置的 `memory` 工具。

## 先决条件

在调试任何东西之前，确保您实际上使用的是原生 MemoraNexus 提供程序，而不是较旧的混合设置。

您应该拥有：

- 已安装并正常启动的 Hermes。
- 已配置的 MemoraNexus 提供程序。
- 对运行 Hermes 的机器的访问权限。
- 至少一个您可以测试的已知事实。

从状态开始：

```bash
hermes memory status
```

然后检查提供程序配置文件：

```bash
python - <<'PY'
import json, os, pathlib
base = pathlib.Path(os.environ.get("HERMES_HOME", pathlib.Path.home() / ".hermes"))
path = base / "memoranexus" / "config.json"
print(json.dumps(json.loads(path.read_text()), indent=2))
PY
```

如果您是 MemoraNexus 的检索和保留行为的新手，值得阅读一次 [Recall API 参考](/developer/api/recall) 和 [Retain API 参考](/developer/api/retain)。这两份文档解释了为什么系统可以成功 retain，但在您期望时仍未显示上下文。

## 逐步操作

### 1. 首先检查 `memory_mode`

这是造成混淆的最常见原因。

Hermes 支持三种 MemoraNexus 内存模式：

- `hybrid`，自动 recall 加上显式工具
- `context`，仅自动 recall
- `tools`，仅显式工具

如果您的配置说 `tools`，那么不应该发生自动-recall。模型必须显式调用 `memoranexus_recall` 或 `memoranexus_reflect`。许多人看到缺少自动上下文，并假设 recall 坏了，而系统只是遵循所选模式。

直接打印模式：

```bash
python - <<'PY'
import json, os, pathlib
base = pathlib.Path(os.environ.get("HERMES_HOME", pathlib.Path.home() / ".hermes"))
path = base / "memoranexus" / "config.json"
cfg = json.loads(path.read_text())
print("memory_mode:", cfg.get("memory_mode", "hybrid"))
print("prefetch_method:", cfg.get("prefetch_method", "recall"))
PY
```

如果您想要自动 recall，请切换到 `hybrid` 或 `context`：

```bash
python - <<'PY'
import json, os, pathlib
base = pathlib.Path(os.environ.get("HERMES_HOME", pathlib.Path.home() / ".hermes"))
path = base / "memoranexus" / "config.json"
cfg = json.loads(path.read_text())
cfg["memory_mode"] = "hybrid"
cfg.setdefault("prefetch_method", "recall")
path.write_text(json.dumps(cfg, indent=2) + "\n")
print(f"Updated {path} to hybrid mode")
PY
```

如果您正在处理高级模式选择，有关带有 MemoraNexus 的 Hermes 内存模式的专用指南（历史页面不可用）是更深入的解释。

### 2. 确认后端健康

如果 Hermes 无法到达 MemoraNexus，recall 显然无法工作。

对于**本地模式**，直接测试嵌入式服务器：

```bash
curl http://localhost:9077/health
```

您需要来自本地 API 的健康响应。如果连接被拒绝或进程仍在启动中，即使 Hermes 本身没问题，recall 也可能失败。

对于**云模式**，最好的快速信号仍然是 `hermes memory status`，加上检查您的 env 文件是否具有所需的值：

```bash
grep '^MEMORANEXUS_' ~/.hermes/.env || true
```

如果缺少 API 密钥或 URL，Hermes 可能会在没有工作后端的初始化下启动。

如果您使用本地模式并希望获得更广泛的设置参考，请在调试时保持 [Hermes 集成文档](/sdks/integrations/hermes) 和 [快速入门指南](/developer/api/quickstart) 在手边。

### 3. 测试保留是否成功

Recall 只能返回银行中存在的内容。一个令人惊讶的常见问题是，用户在从未保留过任何有用内容的银行上测试 recall。

运行一个非常受控的测试。

在一个 Hermes 回合中，告诉它一些独特的内容：

```text
Remember that the billing freeze ends Friday and the onboarding rewrite is blocked on analytics events.
```

然后等待响应完成。之后，在**下一轮**中，询问：

```text
What do you remember about the billing freeze?
```

这个下一轮要求很重要。MemoraNexus 在助手响应后异步保留，然后使新记忆可用于未来的检索。如果您 retain 并立即尝试在同一轮中验证，您可能会将正常的异步行为误认为是损坏的系统。

如果您想要更严格的测试，请要求 Hermes 在工具可用时使用显式内存检索：

```text
Use memoranexus_recall and tell me what you know about the billing freeze.
```

这有助于区分两个不同的问题：

- recall 数据不存在
- recall 数据存在，但自动注入没有发生

### 4. 检查 Hermes 是否有原生生命周期钩子

Hermes 文档指出一个重要的注意事项：自动 recall 和自动 retain 依赖于诸如 `pre_llm_call` 和 `post_llm_call` 之类的生命周期钩子。在较旧的 Hermes 构建中，MemoraNexus 工具可能仍然注册，但自动注入可能会被跳过。

这会创建特定的故障模式：

- `memoranexus_recall` 作为工具存在
- 显式工具调用有效
- 自动上下文注入没有发生

如果这听起来像您的情况，您可能正在处理 Hermes 版本问题，而不是坏的 MemoraNexus 配置。

一个简单的基于症状的测试是：

- 如果显式 `memoranexus_recall` 有效，但内存从不自动出现在 `hybrid` 或 `context` 中
- 并且您的后端健康
- 并且您的银行明显包含数据

那么钩子支持可能是缺失的部分。

### 5. 检查模型是否使用了错误的内存路径

Hermes 仍然有一个内置的内存存储，它在本地写入 Markdown 笔记（`MEMORY.md`，以及一个更精简的 `USER.md` 配置文件）。如果这些保持启用，模型可能会继续使用它们而不是 MemoraNexus。结果令人困惑，因为助手看起来像是在存储内存，但不是在您试图调试的路径中。

在测试期间关闭平面文件存储：

```bash
hermes config set memory.memory_enabled false
hermes config set memory.user_profile_enabled false
```

然后重复受控的 retain 和 recall 测试。这消除了虚假阳性来源中最混乱的一个。

如果您后来决定为特定工作流程重新启用内置存储，请将相同的标志设置回 `true`。

### 6. 检查日志而不是猜测

日志将模糊的内存投诉转化为具体的系统问题。

对于本地模式启动问题，检查嵌入式守护程序日志：

```bash
cat ~/.hermes/logs/memoranexus-embed.log
```

对于 MemoraNexus 本身的运行时问题，检查活动配置文件日志：

```bash
tail -f ~/.memoranexus/profiles/*.log
```

如果您希望提供程序具有更多详细程度，请在配置文件中启用调试模式：

```bash
python - <<'PY'
import json, os, pathlib
base = pathlib.Path(os.environ.get("HERMES_HOME", pathlib.Path.home() / ".hermes"))
path = base / "memoranexus" / "config.json"
cfg = json.loads(path.read_text())
cfg["debug"] = True
path.write_text(json.dumps(cfg, indent=2) + "\n")
print(f"Enabled debug logging in {path}")
PY
```

然后重新启动 Hermes 并重现问题。

日志对于区分以下情况特别有用：

- 提供程序从未初始化
- 后端不可达
- 保留发生，但 recall 没有找到相关内容
- 预取运行，但模型仍然回答得很差

### 7. 验证银行 ID 是您认为的银行

有时 recall 是健康的，但 Hermes 指向了错误的银行。这在迁移后或有人手动编辑配置时最常发生。

直接打印银行 ID：

```bash
python - <<'PY'
import json, os, pathlib
base = pathlib.Path(os.environ.get("HERMES_HOME", pathlib.Path.home() / ".hermes"))
path = base / "memoranexus" / "config.json"
cfg = json.loads(path.read_text())
print("bank_id:", cfg.get("bank_id"))
PY
```

如果银行是错误的，Hermes 并没有失败于 recall。它正在从错误的地方回忆。

这也是为什么迁移指南强调在从旧插件路径移动时保持相同的银行。如果您需要该演练，请参阅指南：将 memoranexus-hermes 迁移到原生 Hermes 内存（历史页面不可用）。

## 验证其工作原理

修复疑似问题后，分层验证。

### 状态

```bash
hermes memory status
```

这应显示 MemoraNexus 处于活动状态。

### 配置健全性

确认：

- `memory_mode` 是您意图的
- `prefetch_method` 是您意图的
- `bank_id` 是正确的
- 您的后端设置与现实匹配

### 受控的下一轮测试

使用一个新的事实，然后在下一轮查询它。不要依赖以前对话中的旧模糊印象。

### 显式 recall 测试

如果工具可见，请要求 Hermes 直接调用 `memoranexus_recall`。如果这有效而自动-recall 无效，那么问题几乎总是模式选择或钩子可用性。

### UX 测试

最后，测试您真正关心的行为。在现实对话中询问自然后续问题，看看 Hermes 是否在不重新陈述的情况下从正确的上下文开始。

## 常见故障模式故障排除

### 模式：`hermes memory status` 很好，但自动-recall 从未发生

最可能的原因：

- `memory_mode` 是 `tools`
- Hermes 缺乏钩子支持
- 银行还没有有用的记忆

### 模式：显式 `memoranexus_recall` 有效，但正常回复感觉无状态

最可能的原因：

- 自动-recall 模式已禁用
- 缺少钩子支持
- `prefetch_method` 已配置，但您期望同一轮结果

### 模式：本地模式仅在首次启动时失败

最可能的原因：

- 嵌入式 MemoraNexus 和 PostgreSQL 仍在初始化

在假设设置已死之前检查 `~/.hermes/logs/memoranexus-embed.log`。

### 模式：内存昨天有效，现在感觉不一致

最可能的原因：

- 配置已更改
- 银行 ID 已更改
- 模型再次使用内置的 Hermes `memory` 工具
- 后端凭据从 `~/.hermes/.env` 消失

### 模式：模型似乎忽略了明显相关的历史

即使 recall 在技术上健康，这也可能发生。在这种情况下，问题可能是相关性或提示使用，而不是提供程序故障。[Recall API 参考](/developer/api/recall) 帮助您推理 MemoraNexus 认为什么是相关的。

## 常见问题

### 为什么当我在存储记忆后立即测试时 recall 失败？

因为保留是异步的。新记忆在稍后的回合中变得可用，而不是在同一轮中即时可用。

### 为什么我看到 MemoraNexus 工具，但没有自动上下文？

通常是因为 Hermes 在较旧的构建上没有原生生命周期钩子，或者因为 `memory_mode` 设置为 `tools`。

### `tools` 模式是否意味着 MemoraNexus 坏了？

不。这意味着模型必须选择显式使用内存工具。

### 我应该禁用 Hermes 的内置 `memory` 工具吗？

在调试期间，是的。它消除了歧义。一旦 recall 稳定，您可以决定是否要该工具回来。

### 我如何知道银行是空的还是 recall 坏了？

运行受控的 retain 测试，等待响应完成，然后在下一轮查询新事实。如果显式 `memoranexus_recall` 也找不到任何东西，那么银行可能不包含预期的数据。

### 如果我想要比 CLI 更深入的调试，可以在哪里了解更多？

从 [Hermes 集成文档](/sdks/integrations/hermes) 开始，然后阅读 [Recall API 参考](/developer/api/recall) 和 [Retain API 参考](/developer/api/retain)。如果您想要另一个关于实践中自动内存注入的例子，[OpenClaw 集成文档](/sdks/integrations/openclaw) 是一个有用的比较。

## 下一步

- 启动您操作的 MemoraNexus 服务器并配置其端点和凭据。
- 在调试实时问题时保持 [Hermes 集成文档](/sdks/integrations/hermes) 打开。
- 如果您希望在进一步故障排除之前获得更简单的设置基线，请阅读 [快速入门指南](/developer/api/quickstart)。
- 使用 [Recall API 参考](/developer/api/recall) 了解当 recall 健康时应返回什么。
- 使用 [Retain API 参考](/developer/api/retain) 推理为什么预期信息可能从未存储。
- 如果这是在迁移后开始的，请将您的设置与指南：将 memoranexus-hermes 迁移到原生 Hermes 内存（历史页面不可用）进行比较。
