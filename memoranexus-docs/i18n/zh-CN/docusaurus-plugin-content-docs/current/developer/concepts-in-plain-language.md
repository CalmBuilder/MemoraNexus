---
title: 记忆引擎术语与实操
sidebar_label: 术语与实操
---

# 记忆引擎术语与实操

这篇文章用一个项目管理例子解释五个常见名称：**Retain、召回分析器、Reflect、心智模型和 Webhook**。你可以先用管理界面操作，也可以复制下方的 HTTP 示例。

假设你想让助手记住：星舟项目由林岚负责，预算为 72 万元，验收日期为 2027 年 1 月 20 日。以后同事询问时，助手可以找回这些信息，或者根据记忆整理一份回答。

| 名称 | 大白话 | 主要用途 |
| --- | --- | --- |
| **Retain（写入记忆）** | 把资料交给记忆库 | 保存文档，并按配置提取、组织可检索的事实 |
| **召回分析器** | 看一看搜索过程的仪表盘 | 检查哪些记忆被找到、从哪条检索路径找到以及如何排序 |
| **Reflect（认知反思）** | 让助手查资料后回答问题 | 根据相关记忆综合回答，并返回可用的引用信息 |
| **心智模型** | 针对常见问题预先写好的摘要 | 保存可以查看、手动刷新或按配置更新的一份答案 |
| **Webhook（事件通知）** | 事情发生时给另一个系统发消息 | 写入、整理等完成后，把事件推送到你指定的接收地址 |

## 开始前

先从项目目录运行 `./app.sh start`，打开管理界面选择或创建一个记忆库。下面的例子使用本机 API 和一个全新记忆库：

```bash
MN_API="http://127.0.0.1:8888"
MN_BANK="example-project-$(python3 -c 'import uuid; print(uuid.uuid4().hex)')"
printf '本次演示记忆库：%s\n' "$MN_BANK"

curl --fail --silent --show-error \
  -X PUT "$MN_API/v1/default/banks/$MN_BANK" \
  -H 'Content-Type: application/json' \
  -d '{"name":"星舟项目示例"}'
```

命令会用随机 UUID 生成演示库 ID；后续在界面中选择命令输出的 ID。示例中的项目、人名和金额都是虚构数据。示例假设 API 尚未启用额外鉴权；如果你自己的部署要求身份认证，请按实际部署添加凭据。**记忆库和标签可以组织数据，但不能代替用户身份认证与访问权限控制。**

Retain、Reflect 和心智模型生成通常需要配置可用的模型。模型、远程向量服务和自动整理可能产生费用；只想试运行时，先用少量虚构数据，检查自己的服务商用量。

## 1. Retain：把信息变成记忆 {#retain}

**是什么：** Retain 是写入入口。你提交一段文字或文档，系统保存内容，并根据当前配置从中抽取事实、实体和时间等信息，供后续搜索。写入完成后，系统还可能按配置在后台整理相关事实。

**适合做什么：** 保存客服对话中的客户偏好、项目会议的决定、设备维修记录，或智能体完成任务后产生的经验。

**怎么用：** 选择演示记忆库，提交文字和稳定的 `document_id`。默认配置下，在同一记忆库中再次写入相同 `document_id` 会替换该文档的旧内容和提取出的记忆，因此不要在现有业务库中照搬此 ID。下面请求使用异步模式：接口先返回操作 ID；操作完成后再召回更可靠。

```bash
curl --fail --silent --show-error \
  -X POST "$MN_API/v1/default/banks/$MN_BANK/memories" \
  -H 'Content-Type: application/json' \
  -d '{
    "items": [{
      "content": "星舟项目负责人是林岚，预算为72万元，验收日期为2027年1月20日。",
      "document_id": "meeting-001",
      "tags": ["project:starboat"]
    }],
    "async": true
  }'
```

从返回结果取得 `operation_id`，替换下面的占位值后查看任务：

```bash
MN_OPERATION_ID="替换成返回的 operation_id"
curl --fail --silent --show-error \
  "$MN_API/v1/default/banks/$MN_BANK/operations/$MN_OPERATION_ID"
```

等待状态为 `completed`；如果返回子任务，也要确认子任务完成。失败或长时间未完成时，先在管理界面查看操作记录和服务日志。一次文档可能提取出多条事实，也可能没有可提取的事实；应检查实际结果。

例如，系统可能将会议内容整理为“负责人是林岚”“预算为 72 万元”和“验收日期为 2027 年 1 月 20 日”等记忆。事实如何拆分取决于模型和配置，不能把示例输出当成固定格式。

[深入了解 Retain](./retain) · [Retain API](./api/retain)

## 2. 召回分析器：看清为什么找到这些记忆 {#recall-analyzer}

**是什么：** 召回是从记忆库里找相关信息；管理界面的**召回分析器**是这个搜索过程的调试页面。它会发起带 `trace: true` 的 Recall 请求，让你查看检索路径、合并排序和结果。

**适合做什么：** 当助手回答不完整时，先判断是“没有写进去”，还是“写进去了但没有召回”，再检查标签、时间范围或排序。分析器主要用于诊断，它本身不等于模型最终回答。

**界面怎么用：**

1. 进入管理界面，先选择前面命令输出的演示记忆库 ID。
2. 打开“召回分析器”，输入“星舟项目的预算和验收日期是什么”。
3. 按需选择事实类型、标签、时间范围和搜索预算，执行召回。
4. 查看结果和追踪信息：各检索方式的候选结果、合并及重排序情况；需要核对原文时，可在界面勾选包含原文片段。

同样的请求也可以通过 API 发出：

```bash
curl --fail --silent --show-error \
  -X POST "$MN_API/v1/default/banks/$MN_BANK/memories/recall" \
  -H 'Content-Type: application/json' \
  -d '{
    "query": "星舟项目的预算和验收日期是什么？",
    "types": ["world", "experience"],
    "budget": "low",
    "max_tokens": 1024,
    "tags": ["project:starboat"],
    "tags_match": "any_strict",
    "trace": true
  }'
```

`results` 是召回结果，`trace` 是诊断信息；具体可见的检索路径取决于配置。`any_strict` 表示结果至少匹配一个给定标签，并排除无标签记忆。找不到时，可依次检查记忆库、任务状态、标签以及选择的事实类型；不要仅凭分数判断事实一定正确。

**不要混淆两个“分析器”：** 管理界面的“召回分析器”展示整次检索追踪；配置项 `MEMORANEXUS_API_QUERY_ANALYZER` 控制的是后台如何从问题中识别时间表达，例如“上个月”。它们有关联，但不是同一个界面或开关。

[了解检索与排序](./retrieval) · [Recall API](./api/recall)

## 3. Reflect：根据记忆组织回答 {#reflect}

**是什么：** Reflect 接到问题后，会寻找可用的心智模型、观察结果或原始记忆，再用模型组织回答。它与 Recall 的区别是：Recall 返回找到的记忆，Reflect 尝试根据证据给出完整回答。

**适合做什么：** 总结客户的长期偏好、解释项目变更的原因，或给出带依据的背景说明。需要原始材料供自己的应用处理时，可以直接使用 Recall。

**怎么用：** 在选定记忆库后打开“认知反思”，输入问题；也可以调用 API：

```bash
curl --fail --silent --show-error \
  -X POST "$MN_API/v1/default/banks/$MN_BANK/reflect" \
  -H 'Content-Type: application/json' \
  -d '{
    "query": "请根据已有记忆说明星舟项目的负责人、预算和验收日期。",
    "budget": "low",
    "max_tokens": 512,
    "include": {"facts": {}}
  }'
```

返回的 `text` 是回答；按请求和实际结果，`based_on` 可提供使用过的记忆。检查引用和原始内容，特别是日期、金额和可能已经变化的信息。模型可能理解或总结错误，重要决策需要人工核对。

`budget: "low"` 可以减少允许的推理步数，但一次 Reflect 仍可能调用模型多次。`max_tokens` 是回答预算，不是本次请求的输入 token 总量或费用上限。

[深入了解 Reflect](./reflect) · [Reflect API](./api/reflect)

## 4. 心智模型：把常见问题的答案存起来 {#mental-models}

**是什么：** 心智模型是一份根据记忆生成并保存的摘要。你先指定一个长期关心的问题，例如“星舟项目当前情况是什么”，系统运行一次后台生成，将答案保存下来。以后可以读取它，也可以按需刷新。

**适合做什么：** 为每个客户维护一份偏好摘要，为每个项目维护一份进展说明，或为智能体准备一份可重复读取的背景。

**界面怎么用：** 进入某个记忆库的“页面”，选择“心智模型”，填写名称和生成问题。提交后在操作记录中查看后台生成状态，再打开内容检查事实和来源。

**API 示例：**

```bash
curl --fail --silent --show-error \
  -X POST "$MN_API/v1/default/banks/$MN_BANK/mental-models" \
  -H 'Content-Type: application/json' \
  -d '{
    "id": "project-progress",
    "name": "星舟项目进展",
    "source_query": "根据记忆总结星舟项目负责人、预算和验收日期。",
    "tags": ["project:starboat"],
    "max_tokens": 256,
    "trigger": {"budget": "low", "refresh_after_consolidation": false}
  }'
```

响应包含 `mental_model_id` 和 `operation_id`。等待操作完成，然后读取保存的摘要：

```bash
curl --fail --silent --show-error \
  "$MN_API/v1/default/banks/$MN_BANK/mental-models/project-progress"
```

这里使用固定 ID；如果已经存在，请更换 ID 或操作已有模型。创建本身会启动一次后台生成，**读取已保存的内容不会再次生成**。示例关闭整理后自动刷新，也没有设置定时刷新；需要自动更新时再明确配置。生成和刷新可能各包含多次模型调用，`max_tokens` 也不是总费用上限。

[心智模型原理](./mental-models) · [创建、刷新和历史记录](./api/mental-models)

## 5. Webhook：发生事件后通知你的应用 {#webhooks}

**是什么：** Webhook 是一条主动通知。你先登记一个由自己维护的 HTTP 接收地址；订阅的事件发生后，MemoraNexus 向该地址发送请求。它不负责替你实现接收服务，也不会自动保证接收方只处理一次。

**适合做什么：** 文档记忆写入完成后更新业务状态，整理完成后通知工作流，或在心智模型刷新后更新你自己的缓存。

**界面怎么用：** 在目标记忆库中打开 Webhook 设置，填写接收地址、签名密钥和需要订阅的事件并保存。让接收服务先启动，再执行会产生该事件的操作，最后在投递记录中检查状态。

**API 示例：** 先把地址换成你自己真正可访问的 HTTPS 接收服务；示例使用交互式输入，避免把实际密钥写入示例代码。

```bash
MN_WEBHOOK_URL="https://your-service.example/webhooks/memory"
read -r -s -p "请输入 Webhook 签名密钥: " MN_WEBHOOK_SECRET; printf '\n'
export MN_WEBHOOK_URL MN_WEBHOOK_SECRET
python3 - <<'PY' | curl --fail --silent --show-error \
  -X POST "$MN_API/v1/default/banks/$MN_BANK/webhooks" \
  -H 'Content-Type: application/json' --data-binary @-
import json, os
print(json.dumps({
    "url": os.environ["MN_WEBHOOK_URL"],
    "secret": os.environ["MN_WEBHOOK_SECRET"],
    "event_types": ["retain.completed"],
}))
PY
unset MN_WEBHOOK_SECRET
```

响应包含 webhook 的 `id`；出于安全考虑，服务不会在响应中回显密钥。订阅成功后，再向该记忆库写入一条测试记忆，接收方应收到 `retain.completed` 事件。每篇文档可以对应独立事件；同一事件失败重试时可能重复送达，接收方应使用 `event_id` 做去重，并验证签名。查询投递记录：

```bash
MN_WEBHOOK_ID="替换成返回的 webhook id"
curl --fail --silent --show-error \
  "$MN_API/v1/default/banks/$MN_BANK/webhooks/$MN_WEBHOOK_ID/deliveries"
```

目标地址必须能从 **API 服务所在机器或容器**访问。默认禁止回环地址和内网地址作为通知目标；确需内部接收服务时，管理员应在服务端配置 `MEMORANEXUS_API_WEBHOOK_ALLOWED_HOSTS` 的最小白名单并重启服务。不要为了测试把整个内网随意加入白名单。

[Webhook 事件、签名与重试](./api/webhooks)

## 应该先用哪一个？

一般按这个顺序开始：**建库 → Retain 写入 → 用召回分析器检查 → Reflect 回答 → 按需保存心智模型 → 需要通知时再配置 Webhook**。如果某一步失败，先检查该步骤的操作状态和输入，再处理后续步骤；不必一开始就启用全部自动化。
