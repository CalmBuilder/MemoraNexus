---
title: "指南：将 memoranexus-hermes 迁移到原生 Hermes 内存"
authors: [benfrank241]
date: 2026-04-14
tags: [how-to, hermes, memory, migration]
description: "了解如何将 memoranexus-hermes 迁移到原生 Hermes 内存而不丢失您的银行数据，然后验证 recall、工具和跨会话内存是否正常工作。"
image: /img/blog/guide-migrate-memoranexus-hermes-to-native-hermes-memory-brand.svg
hide_table_of_contents: true
---

> **API token 示例：** `YOUR_API_TOKEN` 是服务器操作员仅在需要身份验证时提供的 token 占位符；默认本地服务器没有账户身份验证。


> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。下面描述的任何云注册、定价、托管 API 密钥或目录发布说明均描述了一个未经核实的历史工作流程。请使用您自己运营的服务器和凭据。


![指南：将 memoranexus-hermes 迁移到原生 Hermes 内存](/img/blog/guide-migrate-memoranexus-hermes-to-native-hermes-memory-brand.svg)

如果您需要**将 `memoranexus-hermes` 迁移到原生 Hermes 内存**，好消息是这次迁移比看起来要简单得多。Hermes 现在内置了 MemoraNexus 提供程序，因此您不再需要原始设置指南中的旧 pip 插件路径。在大多数情况下，迁移只需：卸载旧插件包，将 Hermes 指向原生提供程序，保持相同的银行 ID，并验证在下一次对话中自动 recall 是否正常工作。

最后这一点很重要。许多团队对迁移感到紧张，因为他们认为这意味着从头重建内存、重新训练代理或手动导出和导入数据。通常，这些都不需要。如果您的旧设置已经将记忆存储在 MemoraNexus 中，那么您的银行已经存在。只要保留相同的后端和 `bank_id`，原生提供程序就可以继续使用它。

本指南将介绍安全的路径，包括如何备份当前配置、干净地卸载已弃用的插件、切换到 Hermes 的原生 MemoraNexus 提供程序、验证 recall 和工具，以及修复最常见的迁移错误。如果您在工作中需要更广泛的设置参考，请保持 [Hermes 集成文档](/sdks/integrations/hermes) 和 [MemoraNexus 文档主页](/) 在另一个标签页中打开。

<!-- truncate -->

> **快速回答**
>
> 1. 备份您当前的 Hermes 和 MemoraNexus 配置。
> 2. 从 Hermes Python 环境中卸载 `memoranexus-hermes`。
> 3. 运行 `hermes plugins install memoranexus`，然后运行 `hermes memory setup` 并选择 `memoranexus`，或者手动更新原生配置。
> 4. 如果要保留现有记忆，请保持相同的 `bank_id`。
> 5. 运行 `hermes memory status`，然后在下一次对话中测试 recall，而不是在同一轮对话中测试。

## 前提条件

在开始之前，请确保您知道正在从以下哪种设置进行迁移：

- **旧插件设置**来自早期的 `memoranexus-hermes` 指南，其中软件包安装到了 Hermes 虚拟环境中，并通过 Python 入口点进行注册。
- **MemoraNexus Cloud 后端**，您的记忆已经存在于 MemoraNexus Cloud 中，并且 Hermes 通过 API 密钥访问它们。
- **本地 MemoraNexus 后端**，您的记忆存在于本地 MemoraNexus 服务中，并且 Hermes 通过 URL 指向它。

您还应该具备以下条件：

- 已安装并正常工作的 Hermes。
- 您可以检查的当前 MemoraNexus 配置。
- 能够访问旧插件使用的相同 API 密钥或本地后端。
- 一些已知的记忆，以便在迁移后进行测试。

如果您不确定旧插件是否存在，请检查 Hermes 使用的 Python 环境：

```bash
$HOME/.hermes/hermes-agent/venv/bin/python -m pip show memoranexus-hermes
```

如果该命令打印出包元数据，那么您几乎肯定使用的是旧插件路径。

在开始之前，也值得浏览一下新的 [Hermes 集成文档](/sdks/integrations/hermes)、[快速入门](/developer/api/quickstart) 和 [Retain API 参考](/developer/api/retain)。如果您需要在切换后复查保留率和 recall 的行为，这些文档会很有用。

## 逐步操作

### 1. 在更改任何内容之前备份当前配置

迁移通常很简单，但最便宜的保险措施是您即将更改的文件的副本。首先备份 Hermes 环境文件和 MemoraNexus 配置目录：

```bash
mkdir -p ~/hermes-memory-migration-backup
cp -R ~/.hermes ~/hermes-memory-migration-backup/hermes
cp -R ~/.memoranexus ~/hermes-memory-migration-backup/memoranexus 2>/dev/null || true
```

如果您使用的是云模式，此备份主要是为了方便。您的记忆存储在远程服务器上，因此关键是要保留相同的 API 凭据和银行 ID。如果您使用的是本地后端，备份则更为重要，因为它为您提供了配置和运行时日志的快速回滚点。

在迁移之前，您还应该检查当前的 MemoraNexus 值。实际上，最重要的值是：

- MemoraNexus API URL
- 银行 ID
- 您使用的是云模式还是本地模式
- 旧插件是否写入共享或个人银行

如果 Hermes 已经有原生配置文件，请直接检查它：

```bash
python - <<'PY'
import json, os, pathlib
base = pathlib.Path(os.environ.get("HERMES_HOME", pathlib.Path.home() / ".hermes"))
path = base / "memoranexus" / "config.json"
print(path)
if path.exists():
    print(path.read_text())
else:
    print("No native Hermes MemoraNexus config yet")
PY
```

如果您的旧设置依赖于环境变量，请同时检查 `~/.hermes/.env`：

```bash
grep '^MEMORANEXUS_' ~/.hermes/.env || true
```

记下当前的 `bank_id`。重用该银行是保留现有记忆历史的方法。

### 2. 从 Hermes 环境中移除已弃用的插件包

旧的 `memoranexus-hermes` 路径已被弃用。Hermes 现在附带一个原生提供程序，您不希望这两种方法竞争责任。从 Hermes 使用的相同 Python 环境中卸载插件：

```bash
uv pip uninstall memoranexus-hermes --python $HOME/.hermes/hermes-agent/venv/bin/python
```

如果您不使用 `uv`，这个备用方法也可以：

```bash
$HOME/.hermes/hermes-agent/venv/bin/python -m pip uninstall -y memoranexus-hermes
```

既然新提供程序可以与相同的后端共存，为什么还要卸载呢？因为共存不是目标。您希望有一个内存路径、一个配置表面和一个调试故事。保留已弃用的插件会使区分缺失的 recall 是来自旧注册路径、新提供程序配置还是两者之间的冲突变得更加困难。

卸载后，确认 Hermes 不再看到插件入口点：

```bash
$HOME/.hermes/hermes-agent/venv/bin/python - <<'PY'
import importlib.metadata
for ep in importlib.metadata.entry_points(group='hermes_agent.plugins'):
    print(f"{ep.name}: {ep.value}")
PY
```

如果您仍然看到 `memoranexus` 的条目，您可能是在错误的环境中卸载。

### 3. 配置原生 MemoraNexus 提供程序

最简单的路径是设置向导：

```bash
hermes plugins install memoranexus
hermes memory setup           # select "memoranexus"
```

当提示时，选择 **MemoraNexus** 作为提供程序。如果您使用 MemoraNexus Cloud，请输入您之前使用的相同 API URL 和 API 密钥。如果您使用本地模式，请将 Hermes 指向相同的本地后端，或在向导中选择本地模式，以便它可以创建预期的原生配置。

如果您更喜欢手动配置，请设置提供程序并编写 Hermes 将来应使用的相同凭据：

```bash
hermes config set memory.provider memoranexus
printf '%s\n' 'MEMORANEXUS_API_KEY=your-key' >> ~/.hermes/.env
printf '%s\n' 'MEMORANEXUS_API_URL=http://localhost:8888' >> ~/.hermes/.env
```

然后验证原生配置是否存在：

```bash
python - <<'PY'
import json, os, pathlib
base = pathlib.Path(os.environ.get("HERMES_HOME", pathlib.Path.home() / ".hermes"))
path = base / "memoranexus" / "config.json"
cfg = json.loads(path.read_text())
print(json.dumps(cfg, indent=2))
PY
```

如果您要保留现有的银行，请确认 `bank_id` 与您之前的设置匹配。这是人们容易忽略的关键迁移细节。记忆附加到 MemoraNexus 银行，而不是附加到已弃用的插件包本身。如果新提供程序指向相同的后端和相同的银行 ID，它就可以继续使用相同的存储。

最小的原生云配置如下所示：

```json
{
  "mode": "cloud",
  "api_url": "http://localhost:8888",
  "api_key": "YOUR_API_TOKEN",
  "bank_id": "hermes"
}
```

最小的原生本地配置如下所示：

```json
{
  "mode": "local",
  "llm_provider": "groq",
  "llm_api_key": "your-groq-key",
  "bank_id": "hermes"
}
```

如果您想了解提供程序在保留和 recall 期间所做工作的更深入的心理模型，[Recall API 参考](/developer/api/recall) 和 [Retain API 参考](/developer/api/retain) 值得一读。

### 4. 决定是否禁用 Hermes 的内置内存存储

原生 MemoraNexus 提供程序通过生命周期钩子为您提供自动 recall，还可以暴露显式的 MemoraNexus 工具。Hermes 仍然拥有其内置的内存存储，它写入本地 Markdown 笔记（`MEMORY.md`，以及更精简的 `USER.md` 配置文件）。如果两者都处于活动状态，模型可能会出于习惯继续选择内置路径。

如果您希望 MemoraNexus 成为唯一的内存路径，请关闭平面文件存储：

```bash
hermes config set memory.memory_enabled false
hermes config set memory.user_profile_enabled false
```

将两者设置为 `false` 会从代理中完全移除内置的 `memory` 工具。这在迁移后特别有帮助，因为它消除了歧义。当您测试存储和 recall 时，您知道结果来自 MemoraNexus，而不是来自旧的 Markdown 路径。

您以后可以通过将相同的标志设置为 `true` 来重新开启它们。

### 5. 设置您实际想要的集成模式

原生提供程序支持 `hybrid`、`context` 和 `tools` 模式。迁移后，最安全的默认值通常是 `hybrid`，因为它同时为您提供自动上下文注入和显式工具。

使用这个小脚本显式设置模式：

```bash
python - <<'PY'
import json, os, pathlib
base = pathlib.Path(os.environ.get("HERMES_HOME", pathlib.Path.home() / ".hermes"))
path = base / "memoranexus" / "config.json"
cfg = json.loads(path.read_text())
cfg["memory_mode"] = "hybrid"
cfg.setdefault("prefetch_method", "recall")
path.write_text(json.dumps(cfg, indent=2) + "\n")
print(f"Updated {path}")
PY
```

如果您正在迁移一个仅依赖显式工具的设置，`tools` 模式可能更接近旧的心理模型。如果您想要最容易的用户体验，即在不决定搜索的情况下出现相关记忆，`hybrid` 或 `context` 通常是更好的选择。

### 6. 运行真实的迁移测试

不要止步于 `status`。测试用户真正关心的事情：跨会话记忆。

启动 Hermes 并存储一个简单的信息：

```text
Remember that our launch date is May 21 and the API rollout depends on the billing migration.
```

然后在**下一轮**或新会话中询问后续问题：

```text
What do you remember about the launch plan?
```

下一轮的细节很重要。MemoraNexus 保留在响应后异步运行，而提供程序的预取发生在下一轮之前。如果您尝试在完全相同的轮次中进行 retain 和 recall，您可能会得出迁移失败的结论，而系统实际上表现正常。

## 验证其是否有效

使用分层验证流程，而不是单个检查。

### `hermes memory status`

从显而易见的开始：

```bash
hermes memory status
```

您需要确认 Hermes 将 MemoraNexus 提供程序视为活动状态。如果没有，请在测试任何其他内容之前修复这个问题。

### 配置检查

确认您的重要值在设置过程中没有改变：

- `mode`
- `bank_id`
- `memory_mode`
- `prefetch_method`

最快的检查方法是：

```bash
python - <<'PY'
import json, os, pathlib
base = pathlib.Path(os.environ.get("HERMES_HOME", pathlib.Path.home() / ".hermes"))
path = base / "memoranexus" / "config.json"
print(json.dumps(json.loads(path.read_text()), indent=2))
PY
```

### 工具可见性

如果您使用 `hybrid` 或 `tools`，请启动 Hermes 并检查可用工具。您应该在工具列表中看到 `memoranexus_retain`、`memoranexus_recall` 和 `memoranexus_reflect`。

### 跨会话行为

这是真正的成功标准。告诉 Hermes 一些令人难忘的事情，然后在下一轮或新会话中询问它。如果使用相同的银行 ID 和后端，您应该能够在迁移后保持记忆历史。

### 本地后端健康检查

如果您使用本地模式，请验证守护进程是否可达：

```bash
curl http://localhost:9077/health
```

健康的响应告诉您提供程序有真实的内容可以交谈。如果您使用云模式，更好的信号是干净的 `hermes memory status` 结果加上成功的实时 recall。

## 故障排除常见的迁移问题

### 问题：已配置提供程序，但没有自动回忆

检查 `memory_mode`。如果设置为 `tools`，则自动 recall 按设计被禁用。模型必须显式调用 `memoranexus_recall`。如果您希望在每轮之前自动注入记忆，请切换到 `hybrid` 或 `context`。

### 问题：卸载后旧插件仍然出现

您可能是在错误的 Python 环境中卸载。使用确切的 Hermes 虚拟环境路径重复卸载：

```bash
$HOME/.hermes/hermes-agent/venv/bin/python -m pip uninstall -y memoranexus-hermes
```

然后重新运行入口点检查命令。

### 问题：迁移成功，但代理似乎什么都不记得

确认新配置使用了与旧设置相同的 `bank_id` 和相同的后端。更改其中任何一个都会有效地将 Hermes 指向不同的大脑。

### 问题：工具出现了，但自动 recall 仍然没有发生

Hermes 文档指出，生命周期钩子需要具有 `pre_llm_call` 和 `post_llm_call` 支持的构建。在较旧的 Hermes 版本上，只注册了三个工具。在这种情况下，提供程序部分存在，但自动注入被跳过。

### 问题：本地模式在首次启动后立即感觉损坏

新的本地模式启动可能需要一段时间，因为嵌入式 MemoraNexus 服务器和 PostgreSQL 需要初始化。检查启动日志：

```bash
cat ~/.hermes/logs/memoranexus-embed.log
```

如果您只等待了几秒钟就假设失败，请再多等一会儿并重试。

### 问题：recall 在 retain 后立即失败

这可能是正常的。保留是异步的。在下一轮进行测试。这是最容易出现的迁移误报之一。

## 常见问题解答

### 迁移时我会丢失现有的记忆吗？

通常不会。如果旧插件和新提供程序都指向相同的 MemoraNexus 后端和相同的 `bank_id`，那么记忆银行是相同的。迁移改变了集成路径，而不是底层存储的记忆。

### 我需要先导出或导入任何东西吗？

对于正常的插件到原生迁移，不需要。主要的迁移工作是配置，而不是数据转换。

### 我应该保持相同的银行 ID 吗？

是的，如果您的目标是连续性。只有当您有意想要一个新的记忆银行时，才更改银行 ID。

### 我还需要内置的 Hermes `memory` 工具吗？

不一定。许多团队禁用了它，以便 MemoraNexus 成为持久记忆的唯一事实来源。这使得测试和调试更加清晰。

### 迁移后最好的模式是什么？

对于大多数用户来说，`hybrid` 是最安全的默认值。您获得自动 recall 加上显式工具。如果您想要对模型不可见的记忆且不显示任何工具，请使用 `context`。如果您只想手动检索，请使用 `tools`。

### 如果我想要更完整的设置参考，应该去哪里？

请保持 [Hermes 集成文档](/sdks/integrations/hermes)、[文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 在旁边。如果您想比较其他代理集成如何处理共享记忆，[OpenClaw 集成文档](/sdks/integrations/openclaw) 和 [使用 MemoraNexus 向 Codex 添加记忆](/sdks/integrations/coding-agents) 是有用的参考点。

## 下一步

- 启动您运营的 MemoraNexus 服务器并配置其端点和凭据。
- 阅读 [Hermes 集成文档](/sdks/integrations/hermes) 以获取完整的配置表面。
- 如果您想要较小的端到端 MemoraNexus 复习，请阅读 [快速入门指南](/developer/api/quickstart)。
- 当您需要对自动 recall 实际返回的内容进行推理时，请使用 [Recall API 参考](/developer/api/recall)。
- 如果您想调整存储在银行中的内容，请使用 [Retain API 参考](/developer/api/retain)。
- 比较相邻的工作流程，如 [OpenClaw 集成文档](/sdks/integrations/openclaw)，以查看其他代理框架如何处理自动记忆注入。
