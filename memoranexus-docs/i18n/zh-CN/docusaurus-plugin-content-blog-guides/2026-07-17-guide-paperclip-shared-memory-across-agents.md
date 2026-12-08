---
title: "指南：在所有 Paperclip 代理之间共享内存"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, paperclip, multi-agent, memory]
description: "通过 MemoraNexus 赋予每个 Paperclip 代理组织范围的共享内存 —— 只需安装一次插件，一个代理学到的经验即可供其他所有代理使用。"
image: /img/guides/guide-paperclip-shared-memory-across-agents.svg
hide_table_of_contents: true
---

> **部署说明：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布说明的内容均描述的是未经核实的历史工作流程。请使用您自行运营的服务器和凭据。


![指南：在所有您的 Paperclip 代理之间共享内存](/img/guides/guide-paperclip-shared-memory-across-agents.svg)

在 Paperclip 中使用**共享内存**的原因并非单个代理会遗忘，而是每个代理都*独立*遗忘。您只需安装一次 `@memoranexus/paperclip` 插件，此后您 Paperclip 实例中的每个代理都会在每次运行前自动执行 recall，并在每次运行后执行 retain。有趣的选择不在于是否添加内存，而在于您的所有代理是否应从**同一个机构知识库**中获取数据，还是保持各自的独立库。

本指南正是关于这一选择。由于该插件在事件层运行 —— `agent.run.started` 触发 recall，运行输出和评论触发 retain —— 您可以通过一个配置值来选择内存的*形状*。将所有代理指向一个共享库，那么分诊代理学到的经验将立即对审查代理和部署代理可用。或者按公司和代理限定内存范围，使每个代理保持在各自的轨道上。相同的插件，相同的安装，不同的库策略。

下文涵盖“安装一次，所有代理都能记住”的模式、何时一个共享库优于每个代理独立的库、何时隔离实际上很重要，以及当许多代理共享同一内存时，自动执行的 recall 和 retain 是如何表现的。至于底层设施 —— 安装插件和连接凭据 —— [设置指南](/guides/2026/04/16/guide-paperclip-memory-with-memoranexus) 已经涵盖了这些内容，本指南仅在此处链接而非重复。

<!-- truncate -->

> **快速回答**
>
> 1. 安装插件一次 —— 请参阅 [设置指南](/guides/2026/04/16/guide-paperclip-memory-with-memoranexus)。
> 2. 对于共享内存，将 `dynamicBankId` 设置为 `false` 并赋予每个代理相同的 `bankId`。
> 3. 对于隔离，将 `dynamicBankId` 保留为默认值 `true` 并选择一个 `bankGranularity`。
> 4. Recall-before 和 retain-after 然后会自动为每个代理运行，进入您选择的任何一个库。
> 5. 通过让一个代理存储事实，而另一个*不同*的代理 recall 它来验证。

## 安装一次，每个代理都能记住

该插件是在 Paperclip 实例级别安装的，而不是针对每个代理。一旦 `@memoranexus/paperclip` 就位，它就会订阅 Paperclip 的事件系统并统一应用于每个代理：

- 在 `agent.run.started` 时，它会获取问题并调用 recall，将结果缓存到该次运行的插件状态中。
- 在代理运行时，它可以调用 `memoranexus_recall(query)` 进行针对性查找，并调用 `memoranexus_retain(content)` 立即存储决策。
- 在 `issue.comment.created` 时，它会保留完整的评论正文，如果存在则归因于评论作者，否则归因于问题指派人。
- 当 `autoRetain` 处于其默认值 `true` 时，运行输出将在每次运行后被保留。

您无需触碰每个代理的代码。明天向 Paperclip 添加一个代理，它将自动继承相同的 recall-before / retain-after 行为。剩下的唯一问题是每个代理的内存流入哪个库 —— 这正是本指南所关注的配置选择。

## 一个共享库 vs 每个代理独立的库

插件的库行为由两个字段驱动（完整表格请参阅 [集成参考](/sdks/integrations/paperclip)）：

- **`dynamicBankId`**（默认值为 `true`）—— 从 `bankGranularity` 派生库 ID，因此不同的代理/公司落入不同的库。
- **`bankId`** —— 当 `dynamicBankId` 为 `false` 时使用的静态库。共享此值的每个代理都读取和写入相同的内存库。

这给了您两种姿态。

**一个共享的机构库。** 将 `dynamicBankId` 设置为 `false` 并赋予每个代理相同的 `bankId`：

```
{bankId}   ← static shared bank (dynamicBankId = false)
```

现在，任何代理学到的内容都会写入单个库，而其他每个代理都会从中回忆。您的分诊代理注意到客户总是希望在电子邮件之前收到 Slack 警报；您的通知代理在下一次运行时回忆到该偏好，而无需任何人重新编码。这是组织范围的机构记忆模型：整个机队作为一个整体变得更智能，而不是一次一个代理地变智能。

**每个代理（或每个公司）独立的库。** 将 `dynamicBankId` 保留为其默认值 `true` 并让 `bankGranularity` 塑造键。默认值为 `["company", "agent"]`：

```
paperclip::{companyId}::{agentId}   ← default: per company + agent
paperclip::{companyId}              ← company granularity (shared across that company's agents)
paperclip::{agentId}                ← agent granularity (one agent's memory across companies)
```

`company` 粒度是一个有趣的中间地带：一个公司内的代理共享内存，但公司之间保持隔离 —— 即 *每个租户* 的机构记忆，而不是跨整个实例。

## 何时隔离代理

共享内存功能强大，这也正是为什么隔离应该是一个深思熟虑的选择，而不是意外发生的结果。在以下情况下采用每个代理或每个公司独立的库：

- **租户之间不得相互渗透。** 在多租户设置中，一个公司的上下文被回忆到另一个公司的运行中是一个数据隔离问题。在粒度中保留 `companyId`，或添加 `"user"` 以实现每个用户隔离：

  ```
  paperclip::{companyId}::{agentId}::user::{userId}   ← per-user (GDPR-friendly)
  ```

- **代理具有冲突的世界观。** 如果“保守审查者”代理和“激进优化器”代理共享一个库，每个代理都会用与其自身角色相矛盾的经验污染另一个代理的上下文。隔离使每个代理的内存与其工作保持一致。
- **您正在进行实验。** 您仍在调整的新代理不应将其未成形的结论写入整个机队依赖的库中。给它一个自己的库，直到您信任它，然后再将其提升到共享库中。

经验法则：当代理在同一领域协作时，默认共享；当它们之间的边界是正确性或合规性边界时，进行隔离。

## 将 Paperclip 连接到 MemoraNexus

安装插件、自托管或指向 MemoraNexus Cloud，以及连接 API 密钥已在现有的设置指南中端到端地涵盖。请先遵循它，然后回来选择您的库策略：

- [指南：使用 MemoraNexus 添加 Paperclip 内存](/guides/2026/04/16/guide-paperclip-memory-with-memoranexus)

一旦插件已安装并配置，实现共享内存所需的唯一更改就是 **设置 → 插件 → MemoraNexus 内存** 中的 `dynamicBankId` / `bankId` 设置。

## 跨代理的自动 recall 和 retain 行为

使用共享库，recall-before / retain-after 周期变成了一个全机队的反馈循环，而不是每个代理独立的循环：

- **Recall 是全机队范围的读取。** 当任何代理开始运行时，其 recall 查询会从每个代理写入共享库的所有内容中提取。一个新代理的第一次运行就已经受益于几个月积累的机队内存。
- **Retain 是全机队范围的写入。** 每次运行的输出、每个存储的决策和每个问题评论都流入同一个库。内存按库进行键控，而不是按运行 ID 键控，因此它会累积而不是每次运行重置。
- **Recall 预算仍然适用于每次运行。** `recallBudget`（`low`，`mid`，`high`）控制每次 recall 的彻底程度；它不改变读取*哪个*库。更大的共享库不会导致更慢的 recall —— 根据需要调整预算。
- **归因得以保留。** 即使在共享库中，保留的事实也带有其作者（评论作者或问题指派人），因此 recall 可以显示谁确立了某个特定惯例。

实际后果是：代理不再独立地重新发现相同的上下文。一个代理辛苦获得的经验成为下一次运行时整个机队的起始知识。

## 验证共享内存是否正常工作

真正证明*共享*内存（而不仅仅是每个代理独立的内存）的测试是使用两个不同的代理针对一个库进行的：

1. 配置一个共享库（`dynamicBankId` = `false`，两个代理上使用相同的 `bankId`）。
2. 让 **代理 A** 运行并存储一个独特的信息 —— 例如，部署必须等待值班审批。
3. 在与相关问题相关的触发 **代理 B**（一个不同的代理）。
4. 确认代理 B 的 recall 显示了代理 A 的信息，而无需您重新编码。

如果代理 B 看到了代理 A 学到的内容，则跨代理共享内存已生效。如果没有，那么这两个代理几乎肯定落入了不同的库 —— 检查两者是否都有 `dynamicBankId` = `false` 且完全相同的 `bankId`。

## 常见错误

### 期望共享但 `dynamicBankId` 为 `true`

默认粒度是 `["company", "agent"]`，因此每个代理都有自己的库。共享内存需要更粗的粒度（如 `company`）或带有 `dynamicBankId` = `false` 的静态 `bankId`。

### 不匹配的 `bankId` 值

一个拼写错误意味着两个代理写入两个不同的库，并且永远看不到彼此的内存。对于共享库，每个代理都必须具有完全相同的 `bankId` 字符串。

### 在敌对租户之间共享一个库

公司范围或实例范围的共享对于协作非常有益，但对于隔离则是错误的。如果两家公司不得看到彼此的数据，请在粒度中保留 `companyId`。

### 使用一个代理进行验证

一个代理回忆自己保留的事实只能证明每个代理独立的内存。要证明*共享*内存，写入代理和读取代理必须是不同的。

## 常见问题

### 我需要 MemoraNexus Cloud 吗？

不需要。自托管的 MemoraNexus 服务器工作方式相同 —— 将 `memoranexusApiUrl` 指向您的实例（例如 `http://localhost:8888`）。设置指南涵盖了这两种路径。

### 我可以在一个实例中混合共享和隔离的代理吗？

可以。库行为由配置驱动，因此您可以将一组核心协作代理指向共享的 `bankId`，同时让其他代理保留默认的每个代理独立的粒度。

### 更大的共享库会使 recall 变慢吗？

没有显著影响。Recall 的彻底程度由 `recallBudget` 决定，而不是库大小。将其保持在 `mid` 以取得平衡，或保持在 `low` 以获得速度。

### 我如何稍后从每个代理独立的库切换到共享库？

将 `dynamicBankId` 切换为 `false` 并设置一个通用的 `bankId`。现有的每个代理独立的库仍停留在原处；新的内存从现在开始累积在共享库中。

## 下一步

- 首先使用 [Paperclip 设置指南](/guides/2026/04/16/guide-paperclip-memory-with-memoranexus) 设置插件
- 启动并运营您自己的服务器
- 阅读 [完整的 MemoraNexus 文档](/)
- 遵循 [快速入门指南](/developer/api/quickstart)
- 查看 [MemoraNexus 的 recall API](/developer/api/recall)
- 查看 [MemoraNexus 的 retain API](/developer/api/retain)
- 阅读 [Paperclip 集成文档](/sdks/integrations/paperclip)
