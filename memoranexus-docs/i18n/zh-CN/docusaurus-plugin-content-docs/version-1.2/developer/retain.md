---
sidebar_position: 2
---

import Figure from '@site/src/components/Figure';
import retainFigure from '@site/figures/retain.json';

# Retain：MemoraNexus 如何存储记忆

当你调用 `retain()` 时，MemoraNexus 会将对话和文档转换为结构化、可搜索的记忆，从而保留其含义和上下文。

## Retain 的作用

<Figure doc={retainFigure} />

---

## 丰富的信息提取

MemoraNexus 不仅仅存储所说的内容——它还捕捉**为什么**、**如何**以及**这意味着什么**。

### 捕获的内容

当你 retain “Alice 去年春天加入 Google，她对那里的研究机会感到兴奋” 时，MemoraNexus 会提取：

**核心事实：**
- Alice 加入了 Google
- 这件事发生在去年春天

**情感和含义：**
- 她感到兴奋
- 这代表了一个重要的机会

**推理过程：**
- 她选择它是为了研究机会

这种丰富的提取意味着你稍后问“为什么 Alice 加入 Google？”时，会得到一个有意义的回答，而不仅仅是“她加入了 Google”。

### 保留上下文

传统系统会碎片化信息：
- “Bob 建议了 Summer Vibes”
- “Alice 想要一些独特的东西”
- “他们选择了 Beach Beats”

MemoraNexus 保留了完整的叙事：
- “Alice 和 Bob 讨论命名他们的夏季派对播放列表。Bob 建议‘Summer Vibes’因为它朗朗上口，但 Alice 想要一些独特的东西。最终他们决定使用‘Beach Beats’，因为它的语气更有趣。”

这意味着搜索结果包含完整的上下文，而不是断开的片段。

---

## 两种类型的事实

每个事实都根据**它捕捉的视角**进行分类——即拥有该银行（bank）的代理，还是外部世界：

| 类型 | 捕捉的内容 | 示例 |
|----------------|------------------------------------------------------------------------------|---------|
| **experience** | 银行自己的代理的行为、观察或交互——其第一人称历史 | “我向 Alice 推荐了 Python” |
| **world**      | 关于其他人、地方、事物和事件的事实                          | “Alice 在 Google 工作” |

这种划分由**谁在说话**决定，而不是由语法决定。只有当说话者*是*银行的代理时，第一人称陈述才是 `experience`。如果同样的话由其他人说出，则是关于那个人的 `world` 事实：

- 代理自己的日志 —— “我修复了认证 bug” → **experience**（代理做的）。
- 用户与代理交谈 —— “我买了一辆特斯拉” → **world**（关于*用户*的事实，而不是代理）。

**在每个项目的 `context` 中描述说话者**以正确引导这一点。当保留转录本或第三方内容时，像 *"Customer Maria is speaking"* 这样的上下文确保她的第一人称陈述被存储为关于 Maria 的 `world` 事实，而不是误认为是代理自己的经历。对于代理自己的日志，像 *"The assistant is speaking"* 这样的上下文将其第一人称陈述归因于代理作为 `experience` 事实。

**注意：** 观察结果会在 `retain()` 操作完成后在后台自动合并。此合并过程将新事实中的模式综合为观察结果。

---

## 实体识别

MemoraNexus 自动识别并跟踪**实体**——那些重要的人、组织和概念。

### 识别的内容

- **人：** “Alice”、“Dr. Smith”、“Bob Chen”
- **组织：** “Google”、“MIT”、“OpenAI”
- **地点：** “Paris”、“Central Park”、“California”
- **产品与概念：** “Python”、“TensorFlow”、“machine learning”

### 实体解析

通过**模糊名称匹配**统一以不同方式提及的同一实体，并通过共现和时间邻近性得到加强：
- “Alice” + “Alice Chen” + “Alice C.” → 同一个人

由于解析依赖于名称相似性，相似的变体会自动合并。彼此不相似的名称（例如昵称和不相关的正式名称）不会仅凭名称进行统一，尽管共享的共现实体仍然可以将它们链接起来。

**为什么很重要：** 你可以问“我知道关于 Alice 的什么？”，即使她在某些对话中被提及为“Alice Chen”，也能获得所有相关信息。

解析是一种判断，所以它也可能反向发生：在一个拥有大量历史的银行中，一个短小的新名称如果与现有实体相似，并且出现在现有实体已关联的实体旁边，则可能被吸收进其中，而不是成为独立的实体。如果你看到关于新人的事实附加在不相关的实体上，[How entity resolution decides](/developer/configuration#how-entity-resolution-decides) 解释了正在比较的内容以及哪个设置使匹配更严格。

### 上下文感知的消歧

如果“Alice”多次与“Google”和“Stanford”一起出现，那么提到这些的新“Alice”很可能是同一个人。MemoraNexus 使用共现模式来消除常见名称的歧义。

### 实体标签

你可以定义受控词汇表的 `key:value` 分类标签（例如 `pedagogy:scaffolding`、`engagement:active`），这些标签在 retain 时提取并存储为实体。因为标签成为实体，它们会自动在知识图谱中链接相关记忆，并改善语义和关键词检索。标签还可以选择性地写入记忆单元的标签，从而在 recall 和 reflect 期间启用基于标准标签的过滤。

与常规实体不同，标签实体永远不会按名称相似性合并——不同的标签值必须保持不同，因此它们仅通过精确匹配进行解析，并完全排除在模糊名称匹配之外。

有关完整的配置详细信息，请参阅 [entity_labels in the bank config](/developer/api/memory-banks#entity-labels)。

---

## 构建连接

记忆不是孤立的——MemoraNexus 创建一个具有四种连接类型的**知识图谱**：

### 实体连接

所有提及同一实体的事实都被链接在一起。

**启用：** “告诉我关于 Alice 的一切” → 检索所有与 Alice 相关的事实

### 基于时间的连接

时间相近的事实被连接，日期越近链接越强。

**启用：** “那时还发生了什么？” → 找到上下文相关的事件

### 基于意义的连接

语义相似的事实被链接，即使它们使用不同的词语。

**启用：** “告诉我关于类似主题的信息” → 找到主题相关的信息

### 因果连接

因果关系被明确跟踪。

**启用：** “为什么会发生这种情况？” → 追踪推理链
**示例：** “Alice 感到筋疲力尽” ← 由 ← “她每周工作 80 小时”导致

---

## 理解时间

MemoraNexus 跟踪**两个时间维度**：

### 何时发生

对于事件（会议、旅行、里程碑），MemoraNexus 记录它们发生的时间。
- “Alice 在 2024 年 6 月结婚” → 发生在 2024 年 6 月

对于一般事实（偏好、特征），没有特定的发生时间。
- “Alice 喜欢 Python” → 持续的偏好

### 你何时得知

MemoraNexus 还跟踪你告知它每个事实的时间。

**为什么两者都需要？**

想象一下，在 2025 年 1 月，有人告诉你“Alice 在 2024 年 6 月结婚”：
- **历史查询**有效：“Alice 在 2024 年做了什么？” → 找到婚姻
- **近期排名**有效：最近的提及在搜索中获得优先权
- **时间推理**有效：“在她结婚之前发生了什么？” → 找到更早的事件

如果没有这种区分，旧信息要么无法按日期搜索，要么被视为无关紧要。

---

## 标记记忆

标签允许可见性范围限定——当一个记忆库服务于多个用户，但每个用户只能看到相关记忆时非常有用。

- **项目标签：** 用特定范围标记单个记忆
- **文档标签：** 将标签应用于批次中的所有项目
- **标签过滤：** 在 recall/reflect 期间按标签过滤

请参阅 [Retain API](./api/retain) 获取代码示例，以及 [Recall API](./api/recall) 获取过滤选项。

---

## 内容中的图像和文件

文档实际说的很多内容存在于其图片中：指令引用的按钮截图、持有升级路径的图表、*本身就是*数据的图表。`content` 接受有序块列表，以便它们位于应有的位置，而不是事先总结为标题：

```json
{
  "content": [
    {"type": "text",  "text": "To reset the VPN, click the button shown:"},
    {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": "..."}},
    {"type": "text",  "text": "...then reconnect."}
  ]
}
```

纯字符串仍然像以前一样工作——纯文本 retain 没有任何变化。

重点是**位置**。提取将文本和图片一起按顺序发送，因此模型阅读介绍它的句子旁边的截图。“点击下面显示的按钮”本身毫无意义；在旁边有图片的情况下，它成为一个命名按钮的事实。

### 返回什么

事实读取自然——`[image: image/png]` 标记附件的位置，而不是内容哈希——每个记忆都携带**从中提取的**附件，带有你可以获取的 URL：

```json
{
  "text": "The escalation path for a stuck sync begins by contacting Tier 3 Platform.",
  "attachments": [
    {"id": "c414cd0e204d", "kind": "image", "media_type": "image/png",
     "url": "/v1/default/banks/my-bank/attachments/c414cd0e204d"}
  ]
}
```

来自散文的事实没有 `attachments`，即使同一文档充满图片。因此，显示在记忆旁边的附件意味着模型查看了它以生成该记忆——它是证据，而不是装饰。

观察结果携带它合并自的事实的所有附件，因此当 recall 或 reflect 从观察结果而不是原始事实回答时，截图仍然会到达你手中。Reflect 的 `based_on`（带有 `include.facts`）返回每个引用的记忆及其 `attachments`，以及存储时使用的 `document_id`、`chunk_id`、`tags` 和 `metadata`。

### 对图表和表格的预期

携带结构化数据的附件会被转录而不是总结：每一行、条形图或带标签的值都成为其 own 事实，携带其标签、数值和绘制方式。因此，图表产生的记忆比截图多得多——这是故意的，因为二十个条形图的摘要保留了三个值并无声地丢弃了十七个，而后续问题询问的是它丢弃的那些。

非常密集的页面仍然是采样而不是穷尽：对列出百条目的信息图进行一次提取传递将捕获其中很大一部分，而不是全部。

### 要求

- 能够读取图像的模型。默认情况下是银行的 retain 模型，但不一定是这样：`MEMORANEXUS_API_VLM_MODEL` 命名了一个**视觉槽位**，仅用于实际携带附件的块，将所有纯文本块留在 retain LLM 上。因此，文档主要是散文的银行可以保留便宜的文本模型，并仅在有需要查看的地方支付视觉费用。
- 如果该模型不能读取图像——或者如果 MemoraNexus 无法确定，这对于服务混合目录的网关后端来说是这种情况——retain 将被拒绝并返回 `422`，而不是无声地丢弃附件。请参阅 [`MEMORANEXUS_API_LLM_VISION`](/developer/configuration#llm-provider)。
- 批量 retain（`MEMORANEXUS_API_RETAIN_BATCH_ENABLED`）不能携带附件，并且也会以 `422` 拒绝。

这与 [`POST /files/retain`](/developer/configuration#file-processing) 不同，后者将整个文件转换为 markdown 作为其**自己的**文档。这仍然是解析你想要解析的扫描报告的合适工具——但它将文件与引用它的散文分开，这正是内联附件所避免的。

有关存储、大小限制和接受的媒体类型，请参阅 [Inline attachments in retain](/developer/configuration#inline-attachments-in-retain)。

---

## 你得到了什么

`retain()` 完成后：

- **结构化事实**，保留含义、情感和推理
- **统一实体**，解决不同的名称变体
- **知识图谱**，具有实体、时间、语义和因果链接
- **时间定位**，用于历史和基于近期的查询
- **可选标签**，用于在 recall 期间过滤

所有这些都存储在你的隔离**记忆库**中，准备好用于 `recall()` 和 `reflect()`。

---

## 使用任务引导提取

默认情况下，`retain()` 从内容中提取所有重要事实。你可以使用 **retain 任务**（`retain_mission`）缩小这一焦点——这是一个普通语言描述，说明这个银行应该关注什么。

```
e.g. Always include technical decisions, API design choices, and architectural trade-offs.
     Ignore meeting logistics, greetings, and social exchanges.
```

任务与内置规则一起注入到提取提示中——它引导 LLM 而不替换提取逻辑。它与基于 LLM 的提取模式（`concise`、`verbose`、`verbatim`、`custom`）一起工作，并在 `chunks` 模式下被忽略。

为了更精细的控制，你还可以更改**提取模式**：

| 模式 | 使用时机 |
|------|-------------|
| `concise` *(默认)* | 通用目的——选择性，快速 |
| `verbose` | 当你需要更丰富的带有完整上下文和关系的事实时 |
| `custom` | 当你想完全编写自己的提取规则时 |
| `verbatim` | 当你需要保留原始块文本，并带有 LLM 提取的元数据如实体和日期时 |
| `chunks` | 当你希望原样存储块而没有 LLM 调用或提取的元数据时 |

通过 [bank config API](/developer/api/memory-banks#retain-configuration) 设置 `retain_mission` 和 `retain_extraction_mode`，或使用 [`MEMORANEXUS_API_RETAIN_MISSION`](/developer/configuration#retain) 和 [`MEMORANEXUS_API_RETAIN_EXTRACTION_MODE`](/developer/configuration#retain) 环境变量。

### 当任务排除文档中的所有内容的情况

任务缩小成为记忆的内容——而产生零事实的内容不会产生任何记忆。文档本身仍然被存储，但 `recall` 和 `reflect` 搜索记忆，因此零记忆的文档无法通过任何一种方式找到。收紧任务因此牺牲了原始源的检索，而不仅仅是事实创建。

这是一个正常结果，而不是错误：retain 成功，操作报告为已完成。两个信号告诉你它发生了：

| 位置 | 寻找什么 |
|-------|------------------|
| [`retain.completed` webhook](/developer/api/webhooks#retaincompleted) | `data.memory_unit_count: 0` |
| [Metrics](/developer/monitoring#retain-metrics) | `memoranexus.retain.documents.total{outcome="no_facts"}` |

你也可以事后审计：`GET /documents` 返回每个文档的 `memory_unit_count`，因此过滤 `0` 列出当前不可达的所有内容。

提取不是完全确定性的——边界文档在一次运行中可能产生事实，而在下一次运行中则没有。将零视为“此文档需要再次处理”，而不是永久判决。

要恢复文档，扩大任务并重新处理它——存储的文本会被重新提取，不需要重新上传：

```
POST /v1/default/banks/{bank_id}/documents/{document_id}/reprocess
```

---

## 观察合并

`retain()` 完成后，MemoraNexus 自动触发后台的**观察合并**。此过程：

1. 分析新事实与现有观察结果
2. 当模式出现时创建新的观察结果
3. 用新证据完善现有观察结果
4. 跟踪支持每个观察结果的事实

这是异步发生的——你的 `retain()` 调用立即返回，而合并在后台运行。

有关合并如何工作的详细信息，请参阅 [Observations](./observations)。

---

## 记忆防御和来源溯源

### receipt_uri (可选)

类型：`string`。

指向外部收据或共同签名系统的可选指针。原样存储，并在针对此项目的任何 Memory Defense 决策中显示在 `security_events.receipt_uri` 中。

### 422 — Memory Defense 违规

当目标银行启用了 Memory Defense 并且批次中的**每个**项目都被策略阻止时，请求返回 422 并附带违规列表：

```json
{
  "detail": {
    "violations": [
      { "index": 0, "detector": "prompt_injection", "severity": "high", "message": "..." }
    ]
  }
}
```

部分阻止的批次返回 200 并处理未阻止的项目；阻止的项目从结果中无声删除，其决定记录在 `security_events` 中。

请参阅 [Memory Defense](./memory-defense/index.md) 获取完整指南。

---

## 下一步

- [**Observations**](./observations) — retain 之后知识如何合并
- [**Recall**](./retrieval) — 多策略搜索如何检索相关记忆
- [**Reflect**](./reflect) — 智能代理循环如何使用观察结果
- [**Retain API**](./api/retain) — 代码示例和参数
