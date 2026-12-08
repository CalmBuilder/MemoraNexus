---
title: 业务场景与使用示例
description: 用项目跟进、客户服务和企业知识问答等例子，理解如何使用记忆引擎。
---

# 业务场景与使用示例

这页从业务问题出发，介绍应该使用哪些能力，以及怎样检查结果。示例使用虚构数据，适合先在独立测试库中运行。**示例中的回答只是可能的结果**：记忆提取和大模型生成并不保证每次完全一致；涉及金额、日期和权限时，应核对原文并由业务系统作最终判断。

## 项目能力地图

下面的“预期效果”说明功能设计目标，**并不表示每一项都已针对你的部署和数据完成业务验收**。请按示例中的核对方法逐项试验：

| 场景 | 如何实现 | 预期效果及详细说明 |
|---|---|---|
| 记住会议、工单或对话 | Retain 写入文字并提取事实，保存文档 ID 和标签。 | 以后可以查询相关事实并回到原文；见[记忆写入](/developer/retain)。 |
| 找回历史信息 | Recall 结合语义、关键词、实体关系和时间查找候选。 | 对相近问题找到有关事实；见[召回原理](/developer/retrieval)。 |
| 用多条记忆回答问题 | Reflect 检索信息并生成答案，可返回参考事实。 | 得到有上下文的回答并核查依据；见[认知反思](/developer/reflect)。 |
| 隔离用户、团队或项目 | 使用独立记忆库，并在应用侧做身份与访问控制。 | 各库各自存储记忆；见[记忆库 API](/developer/api/memory-banks)。 |
| 按部门、主题或时间筛选 | 写入标签，召回时使用严格标签匹配、组合过滤或时间窗口。 | 缩小候选范围；见[召回 API](/developer/api/recall)。 |
| 导入文档并追踪来源 | 上传支持的文件或写入文本，记录文档 ID；异步处理时检查操作状态。 | 将内容处理成可检索资料并追踪文档；格式能力依赖部署，见[文档 API](/developer/api/documents)和[写入 API](/developer/api/retain)。 |
| 搜索制度、手册等原文 | 在知识库导入文件或文本，搜索匹配的段落。 | 返回原文段落及文档标识；见[知识库](/developer/knowledge-banks)。 |
| 根据人物或项目关联查找 | 由引擎提取实体及关系，召回时结合图遍历。 | 找到通过共同实体关联的记忆；见[召回原理](/developer/retrieval)。 |
| 从零散事实形成稳定认知 | 开启整理，查看从事实汇总出的观察结果。 | 将相关事实整理为可更新的结论；见[观察结果](/developer/observations)。 |
| 长期跟踪固定问题 | 创建心智模型并刷新，例如“这个客户的沟通偏好是什么”。 | 保存并更新该问题的摘要；见[心智模型](/developer/mental-models)。 |
| 维护团队知识页面 | 配置 Pages 的问题、目录和刷新方式。 | 生成可浏览、可刷新的主题页面；见[Pages](/developer/pages)。 |
| 减少某些简单判断的开销 | 配置兼容的决策模型，按操作启用。 | 某些筛选、排序或刷新判断可交给决策模型；具体收益取决于配置，见[决策模型](/developer/decision-models)。 |
| 批量创建相似业务库 | 使用记忆库模板定义配置并创建库。 | 多个库复用同一套初始化配置；见[记忆库模板](/developer/api/bank-templates)。 |
| 给业务系统发送事件 | 注册 Webhook，订阅写入、整理或模型刷新等事件。 | 在接收端收到并验证通知；见 [Webhook API](/developer/api/webhooks)。 |
| 定位召回为何不符合预期 | 使用召回分析器或 trace，检查候选、过滤条件和任务状态。 | 找到检索或过滤问题；见[召回原理](/developer/retrieval)和[操作 API](/developer/api/operations)。 |
| 接入应用和智能体 | 使用 API、SDK、MCP 或 Hermes 插件。 | 在应用的真实对话与工作流中使用记忆；见 [API](/developer/api/quickstart)、[Python SDK](/sdks/python)、[MCP](/developer/mcp-server)和 [Hermes](/developer/hermes-agent-integration)。 |
| 检查风险与运行状态 | 按需配置记忆防御，观察监控、日志与模型消耗。 | 发现异常输入或处理失败并排查；见[记忆防御](/developer/memory-defense)和[监控](/developer/monitoring)。 |
| 配置、备份和恢复 | 配置模型与存储，按数据库部署方式备份并演练恢复。 | 服务重启后保留数据，故障时可按备份恢复；见[配置](/developer/configuration)和[存储](/developer/storage)。 |

记忆库和标签用于组织及筛选数据，**它们本身不是用户身份认证或授权**。多用户系统应由应用和服务部署共同完成身份校验、库访问控制与密钥管理，不能相信客户端随意提交的库名或标签。

## 示例一：让项目助手记住会议决策

假设一次会议确定了负责人、预算和验收时间，后续希望助手回答“预算为什么调整”。先从管理界面新建一个只用于演示的记忆库，ID 设为 `demo-starship`；如果已存在同名库，请换一个新 ID，并同步修改下方变量。不要在已有业务库中执行此示例。

服务与数据库应已启动，事实提取和反思还需要在服务端配置可用模型。以下命令在服务所在机器运行；跨机器访问时把地址改成可访问地址。如果服务启用了认证，请通过你自己的安全方式附加认证头。

```bash
export MN_API_URL="http://127.0.0.1:8888"
export MN_BANK_ID="demo-starship"
curl -fsS "$MN_API_URL/health/ready"
```

为了控制这个演示的模型调用，在**新建的演示库**中暂时关闭自动整理；这只影响该库，不会关闭事实提取。正式业务如果需要观察结果和心智模型，请按需求开启整理。

```bash
curl -fsS -X PATCH "$MN_API_URL/v1/default/banks/$MN_BANK_ID/config" \
  -H 'Content-Type: application/json' \
  -d '{"updates":{"enable_auto_consolidation":false}}'
```

写入一条虚构的会议记录：

```bash
curl -fsS --max-time 180 -X POST "$MN_API_URL/v1/default/banks/$MN_BANK_ID/memories" \
  -H 'Content-Type: application/json' \
  -d '{
    "items": [{
      "content": "2026年12月4日会议确认：星舟项目负责人林岚，预算72万元，验收日期2027年1月20日；预算调整原因是客户新增数据迁移工作。",
      "document_id": "meeting-demo-001",
      "tags": ["project:starship"]
    }],
    "async": false
  }'
```

这里使用同步写入，等请求返回后再查；它仍会调用模型，耗时取决于模型和网络。重复使用同一个 `document_id` 会替换该文档已有的内容和提取出的记忆，**不要用它覆盖需要保留的真实历史**。异步写入时，收到任务编号不等于处理完成，应查询操作状态。

用 Recall 查相关事实：

```bash
curl -fsS --max-time 180 -X POST "$MN_API_URL/v1/default/banks/$MN_BANK_ID/memories/recall" \
  -H 'Content-Type: application/json' \
  -d '{
    "query": "星舟项目的负责人、预算、验收日期以及调整原因是什么？",
    "types": ["world", "experience"],
    "budget": "mid",
    "max_tokens": 2048,
    "tags": ["project:starship"],
    "tags_match": "any_strict"
  }'
```

检查返回的 `results`：相关事实应能对应会议记录中的林岚、72 万元、2027 年 1 月 20 日和新增迁移工作。模型可能拆成多条事实；如果没有找到，请检查写入响应、库 ID、标签以及模型配置，而不是只看接口状态码。

再让 Reflect 根据记忆组织回答：

```bash
curl -fsS --max-time 180 -X POST "$MN_API_URL/v1/default/banks/$MN_BANK_ID/reflect" \
  -H 'Content-Type: application/json' \
  -d '{
    "query": "负责人、预算、验收日期和预算调整原因分别是什么？",
    "budget": "low",
    "max_tokens": 512,
    "tags": ["project:starship"],
    "tags_match": "any_strict",
    "fact_types": ["world", "experience"],
    "exclude_mental_models": true,
    "include": {"facts": {}}
  }'
```

查看 `text` 和 `based_on`，再到管理界面或 `GET /v1/default/banks/{bank_id}/documents/meeting-demo-001` 核对原文。预算等重要信息必须和原文比较，不能因为回答流畅就认为它一定正确。`usage` 可帮助检查模型消耗。

## 示例二：客户服务中的偏好和隔离

一家服务团队希望助手记住客户 A 喜欢邮件沟通、客户 B 喜欢电话沟通：

1. 为 A、B 分别建立独立记忆库，使用合成信息先做测试。把对应客户的事实写进其自己的库；不要把两个客户混写进一个共享库，再仅靠提示词区分。
2. 在 A 的库中召回“首选联系方式”，核对结果和原文；再在 B 的库中执行相同查询，结果应对应 B。
3. 用一个库的凭据尝试访问另一个库，按部署的认证和授权策略检查是否被拒绝。记忆库隔离不替代权限控制；具体拒绝行为取决于实际部署。
4. 客户修改偏好时，记录更新日期与来源；若需要保留变更历史，使用不同文档 ID 保存事件，并在应用中决定哪个来源有效。

可为工单添加 `channel:email`、`topic:billing` 等标签；需要严格筛选时使用标签过滤。标签应由可信的服务端控制。不要把密码、令牌和不应长期保存的敏感信息写入记忆。

## 示例三：检索制度原文

记忆库适合积累从经历中提取的事实；知识库用于检索上传资料的相关原文段落。两者各自管理数据，创建知识库不会自动把已有文件复制进去。

以下创建一个带时间戳的临时知识库，然后写入一段虚构制度。该示例不会运行 Reflect；知识库仍可能需要下载或运行嵌入模型。执行写入和搜索前，请确认部署已启用知识库功能。使用新版 `app.sh` 新建配置时，默认 `MEMORANEXUS_API_KB_EMBEDDINGS_PROVIDER=text`，复用记忆引擎的嵌入模型，支持文本和文档中的文字层；图片、音频和视频的语义检索需要另行配置支持这些类型的多模态嵌入服务。

如果沿用旧配置且本地多模态依赖未安装，知识库写入可能因缺少 `torch` 等依赖失败。请先确认知识库没有需要保留的已有文档，再按部署需求配置嵌入提供方。**已有文档的知识库不要直接切换嵌入模型**：即使向量维度相同，不同模型也不一定兼容。应先备份，单独制定并验证向量重建和迁移方案；相同内容重新导入可能被判定为未变更而跳过，不能假设简单重传就会重建向量。

```bash
export MN_API_URL="${MN_API_URL:-http://127.0.0.1:8888}"
export MN_KB_ID="demo-policy-$(date +%s)"
curl -fsS -X POST "$MN_API_URL/v1/default/knowledge-banks" \
  -H 'Content-Type: application/json' \
  -d "{\"bank_id\":\"$MN_KB_ID\"}"

curl -fsS --max-time 180 -X POST "$MN_API_URL/v1/default/knowledge-banks/$MN_KB_ID/ingest" \
  -H 'Content-Type: application/json' \
  -d '{
    "items": [{
      "document_id": "policy-demo-001",
      "text": "示例制度：员工出差前须由部门负责人审批；交通和住宿报销须附有效票据。",
      "tags": ["policy"]
    }],
    "async": false
  }'

curl -fsS --max-time 180 -X POST "$MN_API_URL/v1/default/knowledge-banks/$MN_KB_ID/search" \
  -H 'Content-Type: application/json' \
  -d '{"query":"出差前需要谁审批？","budget":"low","max_tokens":512}'
```

在 `results` 中检查段落 `text` 和 `document_id`，确认原文提到部门负责人。实际制度还应检查文件版本、生效日期和用户是否有权查看。重新导入相同 `document_id` 会替换已有内容；要保留不同版本，请使用不同 ID 并管理其有效期。

## 示例四：为项目生成可复查的长期摘要

承接示例一，在同一个测试记忆库里创建心智模型，让它整理“星舟项目的负责人、预算、验收日期和预算变更原因”。这会启动后台反思，可能进行多次模型调用；下面没有设置定时刷新，适合控制试验费用。若 `demo-project-summary` 已存在，请先换一个 ID。

```bash
curl -fsS -X POST "$MN_API_URL/v1/default/banks/$MN_BANK_ID/mental-models" \
  -H 'Content-Type: application/json' \
  -d '{
    "id": "demo-project-summary",
    "name": "星舟项目决策摘要",
    "source_query": "星舟项目的负责人、预算、验收日期和预算调整原因是什么？",
    "tags": ["project:starship"],
    "max_tokens": 512,
    "trigger": {"refresh_after_consolidation": false}
  }'
```

响应中的 `operation_id` 表示刷新任务已提交，而不是已经完成。把它填到下面的变量中，查询到任务完成后再查看摘要：

```bash
export MN_OPERATION_ID="替换为返回的 operation_id"
curl -fsS "$MN_API_URL/v1/default/banks/$MN_BANK_ID/operations/$MN_OPERATION_ID"
curl -fsS "$MN_API_URL/v1/default/banks/$MN_BANK_ID/mental-models/demo-project-summary"
```

预期摘要列出负责人林岚、预算 72 万元、验收日期 2027 年 1 月 20 日，以及增加数据迁移工作这一原因。逐项对照会议原文；以后事实发生变化时，需要按配置手动或自动刷新，不能把旧摘要当作实时事实。

## 示例五：将记忆写入结果通知工单系统

假设工单系统希望在会议记录写入完成后更新一条工单：

1. 准备由你控制的 HTTP 接收地址和签名密钥；先使用测试环境，并确认 MemoraNexus 服务能访问该地址。
2. 在演示记忆库注册 Webhook，订阅 `retain.completed`，并设置签名密钥。具体请求格式见 [Webhook API](/developer/api/webhooks)。
3. 再写入一条新的合成会议记录，等待处理和投递。检查接收端的 `event`、`bank_id`、`data.document_id`，同时在管理界面或投递记录 API 查看投递状态。
4. 接收端按原始请求体验证签名，并以 `event_id` 去重；失败投递会重试，因此同一事件可能收到多次。验证通过后再更新工单，失败时根据投递记录排查。

预期效果是工单系统收到对应记忆库和文档的完成事件，而不是靠定时反复查询。实际能否送达取决于接收地址、网络和接收端处理；本步骤需要你自己的接收服务配合验证。

## 进一步使用

- **长期画像和汇总：**在事实写入并完成整理后，创建心智模型，用明确的问题定义摘要，再检查其来源、刷新操作和输出。刷新可能多次调用模型；不要把摘要当成原始证据。
- **业务事件通知：**在受控的接收端配置 Webhook，例如订阅 `retain.completed` 或 `mental_model.refreshed`；先用测试接收端核对签名、事件和投递记录，再做业务自动化。网络失败后应按实际投递结果处理，不要假定每条通知都已送达。
- **文件、实体关系与排查：**根据需要导入支持的文件，查看文档和实体关系；通过召回分析器检查查询过程，并检查后台操作是否成功。文件解析和识别能力取决于格式与部署配置。
- **备份和运维：**按部署方式管理数据库备份、恢复和访问权限；先在测试环境验证恢复，再用于正式业务。删除演示数据前先确认库 ID，避免误删真实库。

更多名词解释请看[人话版概念指南](/developer/concepts-in-plain-language)，接入智能体请看 [Hermes Agent 接入](/developer/hermes-agent-integration)。
