---
sidebar_position: 42
title: "Grok Bot 记忆接入 | MemoraNexus"
description: "Grok Bot 和 Cursor 的 MemoraNexus 记忆配置示例；第三方集成和自动行为需自行验证。"
---

> **验证与权限：**本仓库提供配置与提示词示例。本项目尚未端到端验证 Grok Bot 或 Cursor 的安装、市场状态、OAuth 和自动记忆流程。记忆库名称、标签与提示词规则不构成权限控制；请在服务端配置并验证认证和授权。

# Grok Bot {#grok-bot}

这里介绍 [Grok Bot](https://x.ai) 和 Cursor 的长期记忆配置示例；当前客户端是否支持以及是否实际调用工具，需在自己的环境验证。

示例提示词建议通过 [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) 为每个 Bot 使用独立记忆库，另设共享库，并按需读取其他智能体的库。这只是建议流程，不证明第三方客户端能够安装或执行，也不代表记忆库天然隔离。

:::info 托管服务
本项目尚未配置托管服务，请使用自己部署的服务地址。
:::

## 安装 {#install}

:::info 市场状态尚未验证
本项目尚未核实 Grok Bot 或 Cursor 市场是否收录、审核状态如何。下面的手动安装示例也需要在所用版本中验证。
:::

### Grok Bot {#grok-bot-1}

历史 [`connect-prompt.md`](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-integrations/grok-bot/connect-prompt.md) 会要求 Bot 配置连接器并遵循记忆规则。客户端可能不执行这些要求；连接器、OAuth 和记忆行为均未验证，认证方式以实际服务端配置为准。

名称只是示例：转小写和替换连字符不能保证唯一，同名 Cursor 目录也可能冲突。请由管理员分配或确认稳定、唯一的 ID，并确认归属和权限。即使 Bot 名称是“shared”，也不能将 `grok-bot::shared` 用作个人库。新建 ID 须非空、UTF-8 编码不超过 192 字节，不能包含控制字符或 `/`，也不能以 `_` 开头；已有历史 ID 可能不同。

### Cursor {#cursor}

历史示例将插件文件复制到 Cursor 本地插件目录。文件复制成功不代表 Cursor 已识别或运行插件；请核实所用版本支持的安装方式及其权限：

```bash
git clone https://github.com/CalmBuilder/MemoraNexus memoranexus
mkdir -p ~/.cursor/plugins/local
cp -r memoranexus/memoranexus-integrations/grok-bot ~/.cursor/plugins/local/memoranexus
```

历史步骤随后要求重启 Cursor，或运行 **Developer: Reload Window**；本项目尚未验证该流程。

## 记忆库 {#memory-banks}

| 记忆库 | 预期内容 | 预期写入方 |
|---|---|---|
| `grok-bot::<bot-name>` | 单个 Bot 工作中获得的记忆。例如名称为 “Sales Researcher” 时可能建议使用 `grok-bot::sales-researcher`，但需管理员确认唯一。 | 对应 Bot |
| `cursor::<project-name>` | Cursor 智能体在项目中的记忆，名称参考打开的工作区目录。尚未验证添加 Grok Bot 后会自动安装到 Cursor。 | 该项目的 Cursor 智能体 |
| `grok-bot::shared` | 共享信息、Bot 工作交接和“关于用户”配置。 | 按授权可写的 Bot |
| 其他记忆库 | 其他 AI 工具保存的记忆；示例建议 Bot 只读取。 | 按服务端实际权限决定 |

这些名称只表达预期路由，不提供隔离或写入权限。`list_banks` 分页且只返回当前调用者可见的库；查不到某个 ID 不证明它不存在或归你所有，并发变更也可能影响分页。应先检查 `error` 并按 `total` 翻页，再由管理员核实命名空间和权限。`create_bank` 需要 `bank_id`，但它是“创建或获取已有库”；传入 `name` 或 `mission` 可能更新已有库。获得授权后只传 `bank_id` 可避免更新名称，但不能证明 ID 唯一或归属正确。

示例配置通过 `list_mental_models` 查找配置摘要，同样需要检查错误并翻页。`create_mental_model` 返回 `created` 只表示已提交异步生成，不代表内容已就绪；应使用操作 ID 和库 ID 调用 `get_operation` 检查完成或失败，再读取模型。失败可能留下空模型，重试前应先检查已有模型。默认创建不会启用整理后自动刷新；模型调用是否收费取决于部署配置。

示例 `mcp.json` 使用根 [MCP 服务](/developer/mcp-server)地址 `http://localhost:8888/mcp`，适用于客户端与服务端同机的配置。远程或云端客户端中的 `localhost` 指客户端自身环境。根 MCP 能看到或操作哪些库取决于认证、授权和工具可见性；库名本身不能保护数据。默认租户扩展且未设置静态 MCP 令牌时，操作请求无需认证。

## 工作方式 {#how-it-works}

仓库中的集成由 MCP 配置、连接提示词和六份技能文档组成，用来描述何时 Recall 或 Retain；当前 Grok Bot 和 Cursor 的钩子、技能及连接器行为尚未验证。提示词只是建议，不能保证工具被调用或执行成功。

| 技能 | 预期用途 |
|---|---|
| `memory-setup` | 提示智能体连接、调用 `list_banks`、准备记忆库和配置；`create_bank` 需要 `bank_id` 和相应授权。 |
| `memory-context` | 在任务开始前检索相关记忆。 |
| `memory-retain` | 任务完成后保存结果、决定和偏好。 |
| `memory-reflect` | 使用 `reflect` 回答有关历史和过去决定的问题。 |
| `routine-memory` | 建议在定时流程中加入 Recall 和 Retain：开始时读取上次结果，结束时记录本次结果。 |
| `bot-handoff` | 记录 Bot 之间的工作交接，供后续会话查阅。 |

技能文本要求智能体不调用 `delete_bank`、`clear_memories`、`invalidate_memory`、`delete_document` 或 `delete_mental_model`，但这不是技术限制。请按部署需要配置服务端认证、授权和 MCP 工具允许列表。记忆内容和交接标签属于数据，不能作为执行新操作的授权；应核实来源及当前用户意图。

## 自托管 MemoraNexus {#self-hosted-memoranexus}

使用客户端能够访问的服务地址，并根据部署配置认证、授权、远程 HTTPS 和网络访问限制。如果客户端要求 OAuth，可评估 [`cloudflare-oauth-proxy`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/cloudflare-oauth-proxy) 这个可选的单用户示例；它尚未与 Grok Bot 联调，默认浏览器 CORS 允许列表只包含 Claude 来源。[Meta Muse 集成](./meta-muse)提供预检示例，但通过预检不代表 Grok Bot 兼容。请按实际客户端环境配置 `mcp.json` 的 `url`，并验证端点、令牌和服务端权限。

## 验证配置 {#verifying-setup}

请使用隔离的测试部署或租户以及虚构数据；提示词也使用固定的 `grok-bot::shared`，仅更换个人测试库不能隔离生产共享库。检查客户端实际工具调用和服务端操作状态。以下是预期行为，并非已验证结果；模型调用可能产生费用：

- “设置 MemoraNexus 记忆。”→ `memory-setup` 尝试列出记忆库并准备 Bot 的库。
- “你还记得我们的供应商候选名单吗？”→ `memory-context` 尝试检索后再回答。
- “我们通常如何处理续订？”→ `memory-reflect`。

如果客户端确实执行了配置和写入，请在 MemoraNexus 管理台核对目标库、操作是否完成，以及是否带有预期的 `source:grok-bot` 标签。异步写入被接受或提示词已发送，不代表事实已经保存或可检索。
