---
title: "Hermes 内存模式：MemoraNexus、混合、上下文与工具"
authors: [benfrank241]
date: 2026-04-14
tags: [how-to, hermes, memory, configuration]
description: "为 MemoraNexus 选择合适的 Hermes 内存模式。了解何时使用混合、上下文或工具模式，如何切换模式，以及如何验证 recall。"
image: /img/blog/guide-hermes-memory-modes-with-memoranexus-hybrid-context-tools-brand.svg
hide_table_of_contents: true
---

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布说明的内容均描述了一个未经核实的历史工作流程。请使用您自行操作的服务器和凭据。


![Hermes Memory Modes with MemoraNexus, Hybrid, Context, Tools](/img/blog/guide-hermes-memory-modes-with-memoranexus-hybrid-context-tools-brand.svg)

如果您正在尝试在 **Hermes memory modes with MemoraNexus** 之间做出选择，那么决策的核心其实归结为一个问题：内存是应该自动注入、作为工具暴露，还是两者兼有？Hermes 的原生 MemoraNexus 提供程序支持三种集成模式，即 `hybrid`、`context` 和 `tools`，每种模式都会改变模型在对话过程中体验内存的方式。

这比听起来更重要。团队经常开启 MemoraNexus，看到内存正常工作后就停止了。但模式决定了 recall 是否在每个回合之前发生，模型是否可以直接调用 `memoranexus_recall` 和 `memoranexus_reflect`，以及您的助手是表现得像一个沉默的内存系统还是一个显式使用工具的代理。选错模式时，设置看起来仍然健康，但行为感觉不对劲。

本指南解释了每种模式的作用、使用时机、安全切换方法、`prefetch_method` 如何改变体验，以及如何验证所选模式实际上确实在按您认为的那样工作。如需完整参考，请随时查阅 [Hermes 集成文档](/sdks/integrations/hermes)、[文档主页](/) 和 [快速入门指南](/developer/api/quickstart)。

<!-- truncate -->

> **快速回答**
>
> 1. 如果您想要自动 recall 和显式 MemoraNexus 工具，请使用 **`hybrid`**。
> 2. 如果您想要不可见的自动 recall 且不暴露内存工具，请使用 **`context`**。
> 3. 如果您希望模型有意地调用内存而非自动调用，请使用 **`tools`**。
> 4. 保持 `prefetch_method="recall"` 以获得速度，仅在合成的上下文值得延迟时才切换到 `reflect`。
> 5. 通过 `hermes memory status`、`/tools` 和真实的下一轮 recall 测试来验证您的选择。

## 前提条件

在更改模式之前，请确保：

- Hermes 已配置为使用原生 MemoraNexus 提供程序。
- `hermes memory status` 报告了健康的内存设置。
- 您知道 Hermes MemoraNexus 配置文件的位置。
- 您理解内存模式影响的是 recall 的行为，而不是您的银行是否存在。

Hermes 默认将原生 MemoraNexus 配置存储在 `~/.hermes/memoranexus/config.json`。您可以使用以下命令打印它：

```bash
python - <<'PY'
import json, os, pathlib
base = pathlib.Path(os.environ.get("HERMES_HOME", pathlib.Path.home() / ".hermes"))
path = base / "memoranexus" / "config.json"
print(path.read_text())
PY
```

如果您尚未验证提供程序，请先执行此操作：

```bash
hermes memory status
```

浏览 [Recall API 参考](/developer/api/recall) 和 [Retain API 参考](/developer/api/retain) 也有帮助，因为它们使每种模式的行为更容易推理。`memory_mode` 控制着 recall 如何进入对话，而 retain 行为继续遵循提供程序的保留设置。

## 逐步操作

### 1. 了解每种模式实际改变了什么

这三种模式并非装饰性的。它们塑造了内存如何进入代理循环。

| 模式 | 每个回合前的自动 recall | 可见的显式 MemoraNexus 工具 | 最佳适用场景 |
|---|---|---|---|
| `hybrid` | 是 | 是 | 大多数用户，需要便利性和控制的助手 |
| `context` | 是 | 否 | 干净的 UX，面向消费者的助手，减少工具噪音 |
| `tools` | 否 | 是 | 应决定何时显式查询内存的代理 |

可以这样理解：

- **`hybrid`** 是默认的通用模式。相关的记忆会在 LLM 看到新的用户消息之前被注入，并且如果需要，模型仍然可以显式调用 `memoranexus_recall`、`memoranexus_retain` 和 `memoranexus_reflect`。
- **`context`** 隐藏了工具，仅依赖自动注入。当您希望助手感觉无缝且不暴露额外的内存操作时，这是理想的选择。
- **`tools`** 从提示构建路径中移除了自动 recall。模型必须选择调用内存工具。这更加刻意，但也意味着指令不佳的模型可能会忘记查看。

如果您只记住一条规则，那就是这条：**当自动 recall 消失时，`tools` 模式并没有损坏。这是设计如此。**

### 2. 检查您当前的模式和预取方法

在更改任何内容之前，查看当前值：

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

`prefetch_method` 很重要，因为它改变了自动注入的外观：

- **`recall`** 注入原始内存事实。它更快，通常是正确的默认值。
- **`reflect`** 注入基于相关记忆构建的合成答案。它较慢，但当助手需要一个连贯的摘要而不是一系列事实时，可能更好。

最简单的可靠起点是：

- `memory_mode="hybrid"`
- `prefetch_method="recall"`

这为您提供了自动上下文加上显式工具，且具有最小的延迟开销。

### 3. 当您想要最安全的默认值时，切换到 `hybrid`

如果您想要自动 recall 和显式工具访问权限，请设置 `hybrid`：

```bash
python - <<'PY'
import json, os, pathlib
base = pathlib.Path(os.environ.get("HERMES_HOME", pathlib.Path.home() / ".hermes"))
path = base / "memoranexus" / "config.json"
cfg = json.loads(path.read_text())
cfg["memory_mode"] = "hybrid"
cfg["prefetch_method"] = "recall"
path.write_text(json.dumps(cfg, indent=2) + "\n")
print(f"Updated {path} to hybrid mode")
PY
```

如果以下任一情况为真，请选择 `hybrid`：

- 您希望助手在没有提示的情况下记住相关上下文
- 您还希望高级用户或模型本身显式调用 `memoranexus_reflect` 以进行更深入的合成
- 您仍在评估 MemoraNexus，并希望使用最容易调试的模式

这也是内部助手和技术用户的最佳模式，因为工具可见性不是 UX 问题。

### 4. 当您想要隐形内存时，切换到 `context`

如果您希望 recall 自动发生，但**不**希望内存工具对模型可见，请使用 `context`：

```bash
python - <<'PY'
import json, os, pathlib
base = pathlib.Path(os.environ.get("HERMES_HOME", pathlib.Path.home() / ".hermes"))
path = base / "memoranexus" / "config.json"
cfg = json.loads(path.read_text())
cfg["memory_mode"] = "context"
cfg.setdefault("prefetch_method", "recall")
path.write_text(json.dumps(cfg, indent=2) + "\n")
print(f"Updated {path} to context mode")
PY
```

在以下情况下使用 `context`：

- 您想要更简洁的工具表面
- 您正在运行一个面向客户的助手，其中较少的可见工具意味着较少的行为噪音
- 您更信任自动注入而非工具规划

对于许多生产助手来说，`context` 是最佳的用户体验。模型只需从相关历史开始。它不需要记住内存作为一个工具类别的存在。

### 5. 当您想要有意访问内存时，切换到 `tools`

如果您根本不想自动 recall，请使用 `tools`：

```bash
python - <<'PY'
import json, os, pathlib
base = pathlib.Path(os.environ.get("HERMES_HOME", pathlib.Path.home() / ".hermes"))
path = base / "memoranexus" / "config.json"
cfg = json.loads(path.read_text())
cfg["memory_mode"] = "tools"
path.write_text(json.dumps(cfg, indent=2) + "\n")
print(f"Updated {path} to tools mode")
PY
```

在以下情况下这是正确的选择：

- 您希望模型决定何时内存是相关的
- 您正在优化更紧密的提示控制
- 您正在实验使用 `memoranexus_recall` 和 `memoranexus_reflect` 作为一等公民推理工具的显式代理策略

权衡是明显且重要的：如果模型没有得到良好的提示，它可能会简单地忘记使用内存。`tools` 模式给您控制权，但安全性较低。

### 6. 决定 `prefetch_method` 是保持在 `recall` 还是移动到 `reflect`

`prefetch_method` 仅在自动 recall 激活时有意义，因此它适用于 `hybrid` 和 `context`。

使用以下脚本切换方法：

```bash
python - <<'PY'
import json, os, pathlib
base = pathlib.Path(os.environ.get("HERMES_HOME", pathlib.Path.home() / ".hermes"))
path = base / "memoranexus" / "config.json"
cfg = json.loads(path.read_text())
cfg["prefetch_method"] = "reflect"
path.write_text(json.dumps(cfg, indent=2) + "\n")
print(f"Updated {path} to reflect prefetch")
PY
```

以下是实际差异：

| 预取方法 | Hermes 获取的内容 | 速度 | 最佳适用场景 |
|---|---|---|---|
| `recall` | 原始相关事实 | 更快 | 编码助手、支持、大多数聊天工作流 |
| `reflect` | 跨记忆的合成摘要 | 较慢 | 复杂规划、开放式推理、摘要 |

如果您不确定，请保持在 `recall`。它更容易推理，更容易调试，通常也足够了。只有当模型持续需要连贯的记忆摘要而不是点状事实时，才使用 `reflect`。

### 7. 将模式与工作匹配

一个简单的实用地图：

- **具有 recurring preferences and projects 的个人助手**：`hybrid`
- **您希望实现无缝个性化的面向客户助手**：`context`
- **应有意查询内存的研究或编码代理**：`tools`
- **具有深层历史的重度规划助手**：`hybrid` 或 `context` 加上 `prefetch_method="reflect"`

这也是相邻集成的有用参考点。如果您喜欢隐形内存模式，[OpenClaw 集成文档](/sdks/integrations/openclaw) 展示了不同代理架构中的相同理念。如果您想要以工具为中心的工作流，[Adding memory to Codex with MemoraNexus](/sdks/integrations/coding-agents) 是一个很好的比较。

## 验证其工作原理

不要仅信任配置文件。验证行为。

### 检查提供程序状态

```bash
hermes memory status
```

这确认了提供程序处于活动状态，而不是所选模式按您期望的方式行为。为此，您需要实时测试。

### 检查工具可见性

启动 Hermes 并检查工具列表。

- 在 **`hybrid`** 中，您应该看到 MemoraNexus 工具。
- 在 **`context`** 中，您不应该看到。
- 在 **`tools`** 中，您应该看到工具，但在回合之前不应发生自动 recall。

### 运行下一轮 recall 测试

告诉 Hermes 一些它可以记住的事情：

```text
Remember that the design review is Thursday at 3 PM and we are prioritizing the mobile onboarding flow.
```

然后，在下一个回合，询问：

```text
What do you remember about the design review?
```

预期行为：

- **`hybrid`** 和 **`context`**：在模型回答之前，相关记忆应该已经在上下文中。
- **`tools`**：模型必须选择调用 MemoraNexus 工具，否则它可能会在不使用内存的情况下回答。

### 根据您的预期验证所选模式

许多虚假的错误报告实际上是期望不匹配：

- 用户选择了 `tools`，然后期望自动 recall
- 用户选择了 `context`，然后期望在 `/tools` 中看到 MemoraNexus 工具
- 用户选择了 `reflect` 预取，然后对更高的延迟感到惊讶

行为必须与您选择的模式相匹配。

## 常见错误的故障排除

### 问题：`tools` 模式似乎忘记了所有内容

这通常只是一个提示问题。在 `tools` 模式中，模型必须决定使用内存工具。如果您想要可靠的自动内存使用，请切换到 `hybrid` 或 `context`。

### 问题：`context` 模式有效，但我找不到 `memoranexus_reflect`

这是预期的。`context` 隐藏了显式工具。自动 recall 是功能，而不是工具暴露。

### 问题：`hybrid` 显示工具，但没有注入内存

检查您的 Hermes 构建是否支持所需的生命周期钩子。Hermes 文档指出，在旧版本构建中，仅注册工具并跳过自动注入。

### 问题：`reflect` 预取感觉很慢

它设计上较慢，因为它合成上下文而不是注入原始召回的事实。如果响应速度比连贯性更重要，请切换回 `recall`。

### 问题：编辑配置文件后没有任何变化

确保您在 `~/.hermes/memoranexus/config.json` 下编辑了正确的文件，然后重启 Hermes 以加载新配置。

### 问题：用户在分享新事实后，内存立即显得陈旧或不完整

请记住异步流程：保留发生在响应之后，然后新内存在下一个回合可用。测试下一轮行为，而不是同一轮行为。

## 常见问题解答

### 大多数人应该从哪种模式开始？

`hybrid`。它是最安全的默认值，也是最容易调试的。

### 什么时候 `context` 比 `hybrid` 更好？

当您想要隐形个性化和更简洁的工具表面时。这对于应该感觉简单和对话式的助手特别好。

### 什么时候 `tools` 比 `hybrid` 更好？

当您明确希望模型推理是否应该咨询内存时。它给您更多的控制权，但自动化程度较低。

### `tools` 模式也会禁用保留吗？

不会。`tools` 模式改变了 recall 如何进入代理体验。保留行为仍由提供程序的保留设置和生命周期钩子管理。

### 我应该到处都使用 `prefetch_method="reflect"` 吗？

通常不。默认使用 `recall`。当您真正需要合成的内存上下文时，再移动到 `reflect`。

### 在哪里可以了解更多关于 MemoraNexus 正在注入的内容？

[Recall API 参考](/developer/api/recall) 是了解事实检索的最佳场所，而 [Retain API 参考](/developer/api/retain) 解释了新信息如何首先成为内存。[Hermes 集成文档](/sdks/integrations/hermes) 将这些概念与 Hermes 配置联系起来。

## 下一步

- 启动您操作的 MemoraNexus 服务器并配置其端点和凭据。
- 阅读 [Hermes 集成文档](/sdks/integrations/hermes) 以获取完整的配置表面。
- 如果您想要更清晰的整体设置参考，请保持 [快速入门指南](/developer/api/quickstart) 打开。
- 阅读 [Recall API 参考](/developer/api/recall) 以了解 `recall` 预取实际返回的内容。
- 如果您想收紧哪些内容成为内存，请阅读 [Retain API 参考](/developer/api/retain)。
- 如果您想要其他内存交互风格的示例，请比较 [OpenClaw 集成文档](/sdks/integrations/openclaw) 和 [Adding memory to Codex with MemoraNexus](/sdks/integrations/coding-agents)。
