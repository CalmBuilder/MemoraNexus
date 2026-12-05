---
sidebar_position: 2
---

import Figure from '@site/src/components/Figure';
import retainFigure from '@site/figures/retain.json';

# Retain：MemoraNexus 如何保存记忆 {#retain-how-memoranexus-stores-memories}

调用 `retain()` 时，MemoraNexus 会将对话或文档转换成可搜索的结构化记忆，并尽可能保留其中的含义与上下文。

## Retain 做什么 {#what-retain-does}

<Figure doc={retainFigure} />

---

## 提取更完整的事实 {#rich-fact-extraction}

MemoraNexus 不只记录说过什么，还可以提取事情的**原因、过程和含义**。

### 提取哪些内容 {#what-gets-captured}

假设写入“爱丽丝去年春天加入谷歌，她很高兴能获得研究机会”，系统可以提取：

- **基本事实**：爱丽丝加入谷歌，时间是去年春天。
- **情绪和含义**：她很高兴，并认为这是一个重要机会。
- **原因**：她选择加入是为了获得研究机会。

这样，后续询问“爱丽丝为什么加入谷歌”时，就有机会得到原因，而不只是“她加入了谷歌”。

### 保留上下文 {#preserving-context}

传统系统可能把一段对话拆成“鲍勃建议 Summer Vibes”“爱丽丝希望名字独特”“他们选择 Beach Beats”等互不相关的片段。

MemoraNexus 可以保留完整叙述：两人讨论夏日派对歌单的名称，鲍勃提出 Summer Vibes，爱丽丝希望更独特，最后他们因为名称活泼而选择 Beach Beats。检索结果因此可以包含相关背景。

---

## 两类事实 {#two-types-of-facts}

事实按**陈述所代表的视角**分类：属于该记忆库的智能体，还是外部世界。

| 类型 | 记录什么 | 示例 |
| --- | --- | --- |
| `experience` | 智能体自身的行动、观察或互动 | “我向爱丽丝推荐了 Python。” |
| `world` | 其他人物、地点、事物和事件的事实 | “爱丽丝在谷歌工作。” |

区分依据是**谁在说话**，而不是单纯看是否使用第一人称。只有说话者就是该记忆库所属的智能体时，第一人称陈述才属于 `experience`：

- 智能体自己的日志：“我修复了认证问题。” → `experience`。
- 用户对智能体说：“我买了一辆车。” → `world`，因为这是关于用户的事实。

为了正确区分，请在每条输入的 `context` 中说明说话者。例如，“客户玛丽亚正在说话”可以帮助系统把她的第一人称陈述归为关于玛丽亚的 `world` 事实；“助手正在说话”则可用于标识智能体自己的 `experience`。

**注意：**`retain()` 完成后，观察结果的归纳通常会在后台自动进行，将新事实中的模式综合成观察结果。

---

## 实体识别 {#entity-recognition}

MemoraNexus 可以识别并跟踪重要的**实体**，例如人物、组织和概念。

### 可以识别哪些实体 {#what-gets-recognized}

- **人物**：爱丽丝、史密斯博士、陈博。
- **组织**：Google、MIT、OpenAI。
- **地点**：巴黎、中央公园、加利福尼亚。
- **产品和概念**：Python、TensorFlow、机器学习。

### 实体消歧 {#entity-resolution}

同一实体的不同称呼可以通过**名称模糊匹配**合并，并结合共同出现的实体和时间接近程度辅助判断。例如，“Alice”“Alice Chen”“Alice C.”可能被识别为同一人。

名称相似的变体可以自动合并；昵称与完全不同的正式姓名则不会仅凭名称合并，但共同出现的其他实体仍可能建立联系。这样，查询“我对爱丽丝了解什么”时，可以找到不同称呼下的相关事实。

实体消歧是判断过程，也可能合并错误。在有大量历史记录的记忆库中，如果新出现的短名称与已有实体相似，并与其关联实体共同出现，它可能被吸收到已有实体。遇到这种情况，可查看[实体消歧如何判断](/developer/configuration#how-entity-resolution-decides)，了解比较依据和收紧匹配的配置。

### 结合上下文区分同名实体 {#context-aware-disambiguation}

如果“Alice”多次与“Google”和“Stanford”一起出现，新记录中的 Alice 也提到这些实体时，更可能指向同一个人。系统会利用共同出现的模式辅助区分。

### 实体标签 {#entity-labels}

你可以定义受控的 `key:value` 分类标签，例如 `pedagogy:scaffolding` 或 `engagement:active`。写入时提取的标签会作为实体保存，因此可以在知识图谱中连接相关记忆，并帮助语义和关键词检索。按配置，标签也可以写入记忆单元的 tags，供召回和反思时筛选。

与普通实体不同，标签实体只按**完全一致**匹配，不参与名称模糊合并，避免不同标签值被误合并。配置方法见[记忆库配置中的 entity_labels](/developer/api/memory-banks#entity-labels)。

---

## 建立记忆之间的联系 {#building-connections}

MemoraNexus 会在知识图谱中建立四类联系。

### 实体联系 {#entity-connections}

提到同一实体的事实可以相互连接。例如，“告诉我关于爱丽丝的所有信息”可以找到相关事实。

### 时间联系 {#time-based-connections}

时间接近的事实可以建立联系；日期越接近，联系通常越强。例如，可以询问“当时附近还发生了什么”。

### 语义联系 {#meaning-based-connections}

即使使用不同措辞，含义相近的事实也可以连接，以便检索相似主题。

### 因果联系 {#causal-connections}

系统可以记录因果关系，帮助追踪“为什么会发生”。例如：“爱丽丝感到精疲力尽” ← 原因 ← “她每周工作 80 小时”。

---

## 理解时间 {#understanding-time}

MemoraNexus 区分两个时间维度。

### 事情何时发生 {#when-it-happened}

对于会议、旅行或里程碑等事件，系统记录实际发生时间。例如，“爱丽丝在 2024 年 6 月结婚”对应 2024 年 6 月。

偏好或个人特征等一般事实可能没有明确的发生时间，例如“爱丽丝偏好 Python”。

### 何时获知这条事实 {#when-you-learned-it}

系统还会记录何时获知每条事实。

例如，某人在 2025 年 1 月告诉你“爱丽丝在 2024 年 6 月结婚”，同时保留两个时间可以支持：

- **历史查询**：询问爱丽丝 2024 年做了什么。
- **近期排序**：在搜索时考虑最近提到的信息。
- **时间推理**：查找她结婚之前发生的事。

---

## 为记忆添加标签 {#tagging-memories}

标签可以用于限定检索范围，例如在同一个记忆库中筛选不同用户相关的内容：

- **单项标签**：给单条输入指定范围。
- **文档标签**：给一批内容中的所有项目应用标签。
- **标签筛选**：召回或反思时按标签过滤。

标签是查询过滤条件，不代替身份认证和访问授权。代码示例见 [Retain API](./api/retain)，筛选参数见 [Recall API](./api/recall)。

---

## 内容中的图片和文件 {#images-and-files-in-your-content}

文档的重要信息可能位于截图、流程图或图表中。`content` 可以接收有顺序的内容块，让图片保留在相关文字的位置，而不必事先压缩成一段说明：

```json
{
  "content": [
    {"type": "text",  "text": "To reset the VPN, click the button shown:"},
    {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": "..."}},
    {"type": "text",  "text": "...then reconnect."}
  ]
}
```

直接传入普通字符串仍按原来的纯文本方式处理。对于带图片的内容，提取过程会按顺序一起处理文字和图片，使模型能够结合上下文理解图片。

### 返回什么 {#what-comes-back}

生成的事实使用易读的 `[image: image/png]` 标记附件位置，不用内容哈希替代文字。每条记忆还会附带实际用于生成该记忆的附件和可访问地址：

```json
{
  "text": "The escalation path for a stuck sync begins by contacting Tier 3 Platform.",
  "attachments": [
    {"id": "c414cd0e204d", "kind": "image", "media_type": "image/png",
     "url": "/v1/default/banks/my-bank/attachments/c414cd0e204d"}
  ]
}
```

即使同一文档包含图片，纯文字生成的事实也不会附带与它无关的 `attachments`。因此，记忆旁显示的附件表示生成该记忆时实际参考过它。

观察结果会继承其来源事实的附件；即使召回或反思依据的是观察结果，也能追溯图片。反思的 `based_on` 在设置 `include.facts` 时，会返回引用记忆及其 `attachments`、`document_id`、`chunk_id`、`tags` 和 `metadata`。

### 图表和表格的处理 {#what-to-expect-from-charts-and-tables}

带结构化数据的附件会尽量逐项转写，而不是只生成摘要：每行、每个柱形或带标签的数值都可以形成单独的事实，并保留标签、数值及展示方式。因此，图表通常比普通截图产生更多记忆。

非常密集的页面仍会采样：例如含有一百项的信息图，单次提取可能覆盖其中大部分，但不保证全部提取。

### 使用要求 {#requirements}

- 需要能读取图片的模型。默认使用记忆库的写入模型，也可以通过 `MEMORANEXUS_API_VLM_MODEL` 指定视觉模型，只让带附件的分块使用它，纯文本分块继续使用写入模型。
- 如果模型不能读取图片，或者系统无法确认其能力，例如某些提供混合模型的网关，写入会返回 `422`，而不是静默丢弃附件。参见 [MEMORANEXUS_API_VLM_VISION](/developer/configuration#llm-provider)。
- 批量写入模式（`MEMORANEXUS_API_RETAIN_BATCH_ENABLED`）不支持附件，也会返回 `422`。

这与 [POST /files/retain](/developer/configuration#file-processing) 不同：后者将整个文件转换为 Markdown 并作为独立文档处理，适合扫描报告等场景；内联附件则保留图片与周围文字的相对位置。存储、大小限制和媒体类型见[写入中的内联附件](/developer/configuration#inline-attachments-in-retain)。

---

## 写入后得到什么 {#what-you-get}

`retain()` 完成后，按配置可以得到结构化事实、合并后的实体、实体/时间/语义/因果关系、时间信息，以及可供后续筛选的标签。它们保存在记忆库中，可用于 `recall()` 和 `reflect()`。

## 使用任务说明调整提取重点 {#steering-extraction-with-a-mission}

默认情况下，`retain()` 会提取内容中的重要事实。可以通过 `retain_mission` 用自然语言描述记忆库应关注什么，例如：

```text
始终保留技术决策、API 设计选择和架构取舍。
忽略会议安排、问候和社交寒暄。
```

任务说明会与内置规则一起进入提取提示词，用于引导大模型，而不是替换提取逻辑。它适用于 `concise`、`verbose`、`verbatim` 和 `custom` 等基于大模型的模式；`chunks` 模式会忽略它。

还可以设置提取模式：

| 模式 | 适用场景 |
| --- | --- |
| `concise`（默认） | 通用场景，选择性提取，速度较快 |
| `verbose` | 需要更丰富的上下文和关系 |
| `custom` | 希望完全自定义提取规则 |
| `verbatim` | 保留原始分块文本，并由模型提取实体、日期等元数据 |
| `chunks` | 原样保存分块，不调用大模型，也不提取元数据 |

可以通过[记忆库配置 API](/developer/api/memory-banks#retain-configuration)，或环境变量 [MEMORANEXUS_API_RETAIN_MISSION](/developer/configuration#retain) 和 [MEMORANEXUS_API_RETAIN_EXTRACTION_MODE](/developer/configuration#retain) 设置。

### 任务说明排除了整篇文档时 {#when-a-mission-excludes-everything-in-a-document}

任务说明会缩小可生成记忆的范围。如果一篇文档没有提取出任何事实，它仍会保存，但由于 `recall` 和 `reflect` 搜索的是记忆，这篇没有记忆的文档不能通过它们找到。因此，过于严格的任务说明也会影响原始来源的可检索性。

这是正常结果，写入操作仍会显示完成。可以通过以下信号发现：

| 位置 | 检查内容 |
| --- | --- |
| [retain.completed webhook](/developer/api/webhooks#retaincompleted) | `data.memory_unit_count: 0` |
| [指标](/developer/monitoring#retain-metrics) | `memoranexus.retain.documents.total{outcome="no_facts"}` |

还可通过 `GET /documents` 查看每篇文档的 `memory_unit_count`，筛选出当前为 0 的文档。提取并非完全确定，相同的边界内容在不同运行中可能得到不同结果；出现 0 时应进一步检查，而不是认为它永远无法提取。

要恢复可检索性，可以放宽任务说明并重新处理已保存文档，无需重新上传：

```text
POST /v1/default/banks/{bank_id}/documents/{document_id}/reprocess
```

---

## 观察结果归纳 {#observation-consolidation}

`retain()` 完成后，系统可以在后台异步归纳观察结果：比较新事实与已有观察、发现新模式、根据新证据更新已有观察，并记录支持每条观察的事实。写入调用不必等待后台归纳完成。详细说明见[观察结果](./observations)。

---

## 记忆防御与来源凭证 {#memory-defense-and-source-provenance}

### receipt_uri（可选） {#receipt_uri-optional}

类型为 `string`。它可指向外部凭证或共同签名系统；系统会原样保存，并在该条目相关的记忆防御决定中通过 `security_events.receipt_uri` 返回。

### 422：违反记忆防御策略 {#422--memory-defense-violation}

当目标记忆库启用记忆防御，且批次中的**所有**项目都被策略阻止时，请求返回 422 和违规列表：

```json
{
  "detail": {
    "violations": [
      { "index": 0, "detector": "prompt_injection", "severity": "high", "message": "..." }
    ]
  }
}
```

如果只有部分项目被阻止，请求返回 200 并处理未被阻止的项目；被阻止的项目不出现在结果中，相应决定记录在 `security_events`。详见[记忆防御](/developer/memory-defense)。

---

## 下一步 {#next-steps}

- [**观察结果**](./observations)：了解写入后的知识归纳。
- [**召回**](./retrieval)：了解多策略检索。
- [**反思**](./reflect)：了解智能体如何使用观察结果。
- [**Retain API**](./api/retain)：查看代码示例和参数。
