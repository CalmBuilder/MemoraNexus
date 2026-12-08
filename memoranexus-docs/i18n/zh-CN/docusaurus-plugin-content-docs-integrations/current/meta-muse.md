---
sidebar_position: 41
title: "Meta Muse 与 MemoraNexus｜试验性集成"
description: "了解尚未验证的 Meta Muse MCP 接入示例及端点预检范围。"
---

# Meta Muse {#meta-muse}

[查看更新日志 →](/changelog/integrations/meta-muse)

本仓库提供一个拟用于接入 [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) MCP 服务的[连接提示词](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-integrations/meta-muse/connect-prompt.md)和端点预检工具；仓库本身不包含 Meta Muse 客户端，也不能证明客户端一定可以连接。历史指南曾链接 [muse.ai](https://muse.ai)，本次未核实该网站的归属及其与此示例的关系。

:::warning 验证与部署状态
本项目尚未验证客户端及其连接器界面、OAuth 流程、定时任务、自动使用记忆和端到端交互，也未配置 MemoraNexus 托管服务或注册页面。请使用自己管理的服务，并在实际环境中分别验证客户端与服务端后再依赖此集成。
:::

## 工作原理 {#how-it-works}

如果客户端支持已部署服务使用的 MCP 传输方式和认证流程，它可以请求服务器开放的工具。可用工具和记忆库取决于服务端配置及授权；提示词要求调用某个工具，并不保证客户端会执行。

| 工具 | 预期作用，实际受配置和授权限制 |
|---|---|
| `recall` | 在记忆库中搜索相关事实。 |
| `retain` | 向记忆库提交内容。 |
| `reflect` | 根据记忆请求模型生成回答。 |
| `list_mental_models`、`get_mental_model`、`create_mental_model` | 列出、读取或创建心智模型。 |
| `list_banks`、`create_bank` | 在多库端点和权限允许时列出或创建记忆库。 |

历史提示词请求访问多个记忆库并创建每日任务；这些只是请求，不能证明客户端支持这些功能，也不能代替安全控制。请先审阅提示词，在每次读取数据、写入、创建模型或安排任务之前取得用户同意。应在服务端配置并验证权限：提示词要求智能体不调用 `delete_bank`、`clear_memories` 或 `invalidate_memory`，并不能阻止它实际调用。

## 配置 {#setup}

1. 准备自己管理的测试服务。如果客户端与服务不在同一台机器，应提供客户端能够访问的地址；远端客户端中的 `localhost` 指向客户端自身。服务对外开放前，配置认证、授权和网络访问控制；默认 MCP 配置可能允许匿名请求。
2. 优先使用单独的测试记忆库，并只开放测试所需的权限。指定库的 `/mcp/<bank>/` 端点将内置记忆库工具限制在该库；URL 本身不是授权机制，也不能阻止调用者访问其他端点，仍需在部署中验证权限。多库端点 `/mcp/` 可能暴露库管理及跨库操作，实际能力受服务端权限控制。
3. 使用前请审阅[连接提示词](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-integrations/meta-muse/connect-prompt.md)。如果使用单库端点，应先修改提示词：原提示词假设使用多库端点，并引用 `list_banks`、`create_bank` 和指定库参数。没有用户明确同意和服务端约束时，不要启用自动写入、跨库访问或定时任务。
4. 如果实际客户端支持兼容的连接器，按该客户端当前说明配置。使用合成数据，分别验证连接、授权及所需操作。提示词或预检通过不代表客户端已经调用工具或保存了记忆。

`list_banks` 和 `list_mental_models` 都按页返回结果（默认每页 100 条）；先检查错误，再根据返回的总数逐页查看。结果仅代表调用者有权看到的范围，且不保证并发变更期间是固定快照；没有看到某个 ID，不能证明它未被使用或归你所有。请让管理员事先分配并确认独立测试库 ID。`create_bank` 可能创建新库或返回已有库；提供 `name` 或 `mission` 时，同 ID 的已有库还可能被更新。心智模型创建后会异步生成内容，应使用返回的 `operation_id` 配合 `get_operation` 检查最终结果；创建或提交刷新失败时，重试前先检查库内状态。

模型驱动的事实提取、Reflect、整理和心智模型刷新可能产生模型提供方费用。`app.sh` 首次生成的配置使用 LLM 提供方 `none`，Retain 会采用 `chunks` 模式；若 Reflect 的有效提供方也是 `none`，API 会返回 HTTP 400。请以自己的模型和部署为准，不要套用历史资料中的免费、付费或账户充值说法。

## 自托管 MemoraNexus {#self-hosted-memoranexus}

远端客户端可能要求 HTTPS 及特定认证方式。请核对实际客户端的要求，并为自己的部署配置；静态 Bearer 令牌本身不提供 OAuth 发现或动态客户端注册。仓库中有可选的 [`cloudflare-oauth-proxy`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/cloudflare-oauth-proxy)，但本项目尚未验证其部署及与该客户端的兼容性。它是需要自行配置和评估的外部服务，不是已经配置好的 MemoraNexus 云服务。

以下历史预检命令应在项目根目录执行；先将示例 URL 替换为自己管理的可信端点。命令可能安装依赖，并会访问该端点及其返回的元数据地址：

```bash
uvx --from ./memoranexus-integrations/meta-muse memoranexus-muse-preflight https://memory.example.com/mcp
```

[集成目录](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/meta-muse)包含预检源码。该工具期待未认证请求收到 401，读取 OAuth 资源和授权服务器元数据，并检查是否列出注册端点和 PKCE S256。只有在环境变量 `MEMORANEXUS_API_KEY` 中提供令牌时，它才会尝试 MCP `initialize` 和 `tools/list`；否则跳过工具检查。它不会实际完成客户端注册、OAuth 授权、PKCE 交换或记忆操作，也没有检查提示词所用的 `list_mental_models` 和 `get_operation`。匿名服务或仅使用静态令牌的服务，即使 MCP 本身可用，也可能无法通过这个 OAuth 探针。预检只根据 URL 路径是否以 `/mcp` 结尾推测是否为多库端点；反向代理改写路径时可能判断错误。它只检查一次 `tools/list` 的返回，不会跟随分页游标，也不会调用这些工具。预检通过不代表客户端兼容、数据权限正确或端到端接入成功。端点及认证选项请参阅 [MCP 服务参考](/developer/mcp-server)。

## 验证配置 {#verifying-setup}

如果实际客户端能够连接，请使用独立测试库和合成事实，检查自己已授权的操作。查看工具调用记录、响应、适用时的异步任务状态及服务端实际保存的数据；分别验证读取与写入。请求被接受不代表事实一定已经保存或能够召回。还应确认被禁止的记忆库和删除类操作确实受到服务端策略限制。

定时摘要或让其他客户端使用同一记忆库，需要分别配置、取得同意并测试。不要根据本示例假定跨工具共享或自动保存已经生效。
