---
sidebar_position: 2
---

import Figure from '@site/src/components/Figure';
import retainFigure from '@site/figures/retain.zh-CN.json';

# Retain：MemoraNexus 如何保存记忆 {#retain-how-memoranexus-stores-memories}

> **历史文档：**1.0 和 1.1 版共用本页的早期内容。下方勘误依据当前仓库，不能证明这两个历史发行版具有相同行为；请核对实际部署版本的代码与配置。

调用 `retain()` 后，系统可以根据实际配置将对话或文档转换成可搜索记忆。模型提取、实体匹配和召回可能不完整或出错；调用模型可能产生费用。

## Retain 做什么 {#what-retain-does}

下图是配置了可用大模型且处理成功的虚构示例；`Alice Chen` 和 `Zurich office` 是示例实体名。实际提取、实体匹配和后续召回可能失败或出错，模型调用可能产生费用。`app.sh` 首次生成的配置默认不启用大模型，此时 Retain 默认按文本分块，不自动提取结构化事实。采用异步写入时，请检查操作状态；请求已接受不代表处理完成。

下文的 `my-bank`、文档和附件 ID 都只是示例，并不代表你有访问权限。写入或重新处理前，请确认调用者身份与授权，使用隔离部署和唯一、已获授权的测试库；库 ID 和标签本身不提供访问控制。

<Figure doc={retainFigure} />

---

## 提取更完整的事实 {#rich-fact-extraction}

配置合适的大模型后，MemoraNexus 可以尝试提取事情的**原因、过程和含义**。结果具有不确定性，应与原始内容核对。

### 提取哪些内容 {#what-gets-captured}

假设写入“爱丽丝上个春天加入谷歌，她很高兴能获得研究机会”，模型可能提取：

- **基本事实**：爱丽丝加入谷歌，时间是上个春天。
- **情绪和含义**：她很高兴，并认为这是一个重要机会。
- **可能的关联**：这与研究机会有关；原句并未明确说明她的决策过程。

后续回答可能用到这些事实，但推断和答案都不能保证正确；请检查原文和依据。

### 保留上下文 {#preserving-context}

传统系统可能把一段对话拆成“鲍勃建议 Summer Vibes”“爱丽丝希望名字独特”“他们选择 Beach Beats”等互不相关的片段。

模型可能保留更完整的叙述：两人讨论夏日派对歌单的名称，鲍勃提出朗朗上口的 Summer Vibes，爱丽丝希望更独特，最后他们因名称活泼而选择 Beach Beats。检索结果仍可能不完整或被截断，应核对上下文。

---

## 两类事实 {#two-types-of-facts}

提取出的事实可以按**陈述所代表的视角**分类：与记忆库关联的智能体，或外部世界。

| 类型 | 记录什么 | 示例 |
| --- | --- | --- |
| `experience` | 智能体自身的行动、观察或互动 | “我向爱丽丝推荐了 Python。” |
| `world` | 其他人物、地点、事物和事件的事实 | “爱丽丝在谷歌工作。” |

提示词会参考**谁在说话**，而不是单纯看语法，但模型仍可能分错。通常只有说话者是与该库关联的智能体时，第一人称陈述才属于 `experience`：

- 智能体自己的日志：“我修复了认证问题。” → `experience`。
- 用户对智能体说：“我买了一辆车。” → `world`，因为这是关于用户的事实。

为了正确区分，请在每条输入的 `context` 中说明说话者。例如，“客户玛丽亚正在说话”可以帮助系统把她的第一人称陈述归为关于玛丽亚的 `world` 事实；“助手正在说话”则可用于标识智能体自己的 `experience`。请检查实际分类，`context` 只是引导，不提供授权。

**注意：**启用观察及自动归纳时，`retain()` 完成后系统可能安排后台归纳；已安排不等于处理完成，也不保证生成观察结果。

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

名称相似的变体可能合并，但并不保证；昵称与完全不同的正式姓名则不会仅凭名称合并，但共同出现的其他实体仍可能建立联系。这样，查询时可能找到已关联称呼的事实，但不能假定找全。

实体消歧是判断过程，也可能合并错误。在有大量历史记录的记忆库中，如果新出现的短名称与已有实体相似，并与其关联实体共同出现，它可能被吸收到已有实体。遇到这种情况，可查看[实体消歧如何判断](/developer/configuration#how-entity-resolution-decides)，了解比较依据和收紧匹配的配置。

### 结合上下文区分同名实体 {#context-aware-disambiguation}

如果“Alice”多次与“Google”和“Stanford”一起出现，新记录中的 Alice 也提到这些实体时，更可能指向同一个人。系统会利用共同出现的模式辅助区分。

### 实体标签 {#entity-labels}

你可以定义受控的 `key:value` 分类标签，例如 `pedagogy:scaffolding` 或 `engagement:active`。写入时提取的标签会作为实体保存，因此可能在知识图谱中连接相关记忆；检索效果取决于提取、索引和配置。按配置，标签也可以写入记忆单元的 tags，供召回和反思时筛选。

与普通实体不同，标签实体只按**完全一致**匹配，不参与名称模糊合并，避免不同标签值被误合并。配置方法见[记忆库配置中的 entity_labels](/developer/api/memory-banks#entity-labels)。

---

## 建立记忆之间的联系 {#building-connections}

根据处理结果和配置，MemoraNexus 可以在知识图谱中建立以下联系；联系及检索结果均不保证完整。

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

对于会议、旅行或里程碑等事件，系统可以记录推断或提供的发生时间；时间也可能缺失或不准确。例如，“爱丽丝在 2024 年 6 月结婚”对应 2024 年 6 月。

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

标签是查询过滤条件，不代替身份认证和访问授权；库 ID 本身也不能证明隔离，请配置并验证服务端访问控制。代码示例见 [Retain API](./api/retain)，筛选参数见 [Recall API](./api/recall)。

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

直接传入普通字符串仍按原来的纯文本方式处理。在支持且正确配置的情况下，提取过程会按顺序一起处理文字和图片；模型的理解仍需核验。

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

即使同一文档包含图片，纯文字生成的事实也不会附带与它无关的 `attachments`。附件关联表示提取时记录的来源归属，不能证明模型正确理解了图片或事实真实。

观察结果会继承其来源事实的附件；即使召回或反思依据的是观察结果，也能追溯图片。反思的 `based_on` 在设置 `include.facts` 时，会返回引用记忆及其 `attachments`、`document_id`、`chunk_id`、`tags` 和 `metadata`。

### 图表和表格的处理 {#what-to-expect-from-charts-and-tables}

模型可以尝试逐项提取行或图表数值，也可能进行摘要、遗漏或误读；密集页面尤其需要检查原图，并使用有代表性的数据测试。

### 使用要求 {#requirements}

- 需要能读取图片的模型。默认使用记忆库的写入模型，也可以通过 `MEMORANEXUS_API_VLM_MODEL` 指定视觉模型，只让带附件的分块使用它，纯文本分块继续使用写入模型。
- 如果模型不能读取图片，或者系统无法确认其能力，例如某些提供混合模型的网关，写入会返回 `422`，而不是静默丢弃附件。参见 [MEMORANEXUS_API_LLM_VISION](/developer/configuration#llm-provider) 和视觉模型单独使用的 `MEMORANEXUS_API_VLM_VISION`；只有在确认模型确实支持图片后才设置能力覆盖。
- 批量写入模式（`MEMORANEXUS_API_RETAIN_BATCH_ENABLED`）不支持附件，也会返回 `422`。

这与 [POST /files/retain](/developer/configuration#file-processing) 不同：后者将整个文件转换为 Markdown 并作为独立文档处理，适合扫描报告等场景；内联附件则保留图片与周围文字的相对位置。存储、大小限制和媒体类型见[写入中的内联附件](/developer/configuration#inline-attachments-in-retain)。

---

## 写入后得到什么 {#what-you-get}

`retain()` 成功处理后，按模式与配置可能得到结构化事实、实体、实体/时间/语义/因果关系、时间信息和标签；不能保证每项都产生或正确。它们与记忆库关联，但库 ID 本身不证明隔离或授权。

## 使用任务说明调整提取重点 {#steering-extraction-with-a-mission}

配置了大模型提取模式时，`retain()` 会尝试提取重要事实，但可能遗漏或误解。可以通过 `retain_mission` 用自然语言描述记忆库应关注什么，例如：

```
e.g. Always include technical decisions, API design choices, and architectural trade-offs.
     Ignore meeting logistics, greetings, and social exchanges.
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

实际模式取决于记忆库及服务配置；`app.sh` 首次生成的 LLM 提供商为 `none`，Retain 使用 `chunks`，不会自动调用模型提取事实。

可以通过[记忆库配置 API](/developer/api/memory-banks#retain-configuration)，或环境变量 [MEMORANEXUS_API_RETAIN_MISSION](/developer/configuration#retain) 和 [MEMORANEXUS_API_RETAIN_EXTRACTION_MODE](/developer/configuration#retain) 设置。

### 任务说明排除了整篇文档时 {#when-a-mission-excludes-everything-in-a-document}

任务说明会缩小可生成记忆的范围。如果处理成功但没有提取出事实，文档记录可能仍存在，具体取决于存储配置；没有记忆单元时，`recall` 和 `reflect` 不会把源文本直接作为记忆检索。关闭 `store_document_text` 时不会保存原始正文。

成功处理的写入可能得到零事实；异步请求仍需单独检查完成状态。在相关功能已配置且可用时，可以参考以下信号：

| 位置 | 检查内容 |
| --- | --- |
| [retain.completed webhook](/developer/api/webhooks#retaincompleted) | `data.memory_unit_count: 0` |
| [指标](/developer/monitoring#retain-metrics) | `memoranexus.retain.documents.total{outcome="no_facts"}` |

还可在调用者有权访问的范围内通过文档 API 分页检查 `memory_unit_count`。数值为 0 是排查线索，不能证明没有其他相关记忆。提取并非完全确定，相同的边界内容在不同运行中可能得到不同结果；出现 0 时应进一步检查，而不是认为它永远无法提取。

重新处理要求原始正文已保存。当前实现会异步提交强制重新提取并采用替换模式，可能删除或替换该文档已有记忆单元；结果可能改变，也可能产生模型费用。操作前请备份并验证恢复，确认身份、授权以及准确的库和文档 ID，先在隔离环境测试。成功响应中的操作 ID 不代表完成，应查询操作状态；若未保存原文或原文不可用，则不能通过该接口重处理。以下只是接口模板，不应直接对现有数据运行：

```
POST /v1/default/banks/{bank_id}/documents/{document_id}/reprocess
```

---

## 观察结果归纳 {#observation-consolidation}

启用观察及自动归纳时，`retain()` 完成后系统可能安排后台异步归纳：比较新事实与已有观察、发现新模式、更新观察并记录依据。归纳可能关闭或失败；同步 Retain 等待自身处理，异步 Retain 只排队，二者的响应都不证明后续归纳完成。详细说明见[观察结果](./observations)。

---

## 记忆防御与来源凭证 {#memory-defense-and-source-provenance}

### receipt_uri（可选） {#receipt_uri-optional}

历史文档曾提及凭证指针。当前公开 Retain `MemoryItem` 不声明 `receipt_uri`，本仓库也没有文中所称的 `security_events` 存储。可选防御扩展可能在 `memory_defense.triggered` webhook 中提供 `receipt_uri`，也可能不提供；它不证明凭证已被存储或验证。

### 422：违反记忆防御策略 {#422--memory-defense-violation}

当记忆防御扩展已启用并正确配置，同步 Retain 中某个处理组的**所有**项目被阻止时，可以返回 422 和违规列表。以下历史示例仅供理解；当前违规项包含 `index`、`detector`、`message`，示例中的 `severity` 不能保证出现：

```json
{
  "detail": {
    "violations": [
      { "index": 0, "detector": "prompt_injection", "severity": "high", "message": "..." }
    ]
  }
}
```

同步处理组部分项目被阻止时，即使请求成功也不代表所有项目均已写入。异步 Retain 的初始响应只是接收确认，应检查操作状态以及已配置的审计或 webhook 输出。审计和 webhook 依赖配置，可能未启用或投递失败；不能假定存在 `security_events` 记录。详见[记忆防御](./memory-defense/)。

---

## 下一步 {#next-steps}

- [**观察结果**](./observations)：了解写入后的知识归纳。
- [**召回**](./retrieval)：了解多策略检索。
- [**反思**](./reflect)：了解智能体如何使用观察结果。
- [**Retain API**](./api/retain)：查看代码示例和参数。
