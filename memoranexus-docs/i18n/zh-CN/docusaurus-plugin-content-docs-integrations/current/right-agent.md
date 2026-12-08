---
sidebar_position: 5
title: "Right Agent 与 MemoraNexus｜接入说明"
description: "了解 Right Agent 与自托管 MemoraNexus 的接入注意事项；兼容性尚未验证。"
---

> **部署与验证状态：**本项目尚未配置 MemoraNexus 托管云、注册页面、公开软件包仓库或托管推理端点。Right Agent 是独立的第三方项目；本仓库不包含其原生提供方实现，也尚未验证 Right Agent 安装、MemoraNexus 提供方或自动记忆的端到端流程。

# Right Agent {#right-agent}

[Right Agent](https://github.com/onsails/right-agent) 是独立的智能体项目，其功能与配置可能独立于 [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) 发生变化。旧接入指南描述的是另一套上游记忆提供方；把其中的名称替换成 `memoranexus`，并不能证明 Right Agent 认识该提供方或能够连接本项目。

## 快速开始 {#quick-start}

请按照所选 Right Agent 版本的第三方[安装指南](https://right-agent.ai/docs/install/)操作。历史说明曾使用以下命令初始化并启动 Right Agent：

```bash
right init
right up
```

这些命令会影响 Right Agent 自身的配置和服务；执行前请查阅其当前说明并检查已有配置。它们不会自动配置或证明 MemoraNexus 已接入。请先核对实际客户端版本支持的 MCP 或 API 配置方式。

以下 Bash 示例仅用于单独检查 MemoraNexus：它生成唯一测试库名并使用合成数据，假设本地服务已启动且无需认证。Retain 会写入持久数据，也可能产生模型费用，请使用隔离的服务和记忆库。**此示例不测试 Right Agent 接入：**

```bash
mn_api_url="http://127.0.0.1:8888"
mn_test_bank="right-agent-demo-$(python3 -c 'import uuid; print(uuid.uuid4().hex)')"
curl -fsS "$mn_api_url/health/ready"
curl -fsS -X POST "$mn_api_url/v1/default/banks/$mn_test_bank/memories" \
  -H 'Content-Type: application/json' \
  -d '{"items":[{"content":"Project Beacon owner is Lin Lan."}],"async":false}'
curl -fsS -X POST "$mn_api_url/v1/default/banks/$mn_test_bank/memories/recall" \
  -H 'Content-Type: application/json' \
  -d '{"query":"Who owns Project Beacon?","budget":"low"}'
```

请检查响应和服务端保存的数据；请求被接受不保证已提取事实或能召回相关结果。如果服务要求认证，请按部署说明配置，不要把凭据写入示例。示例不会自动清理数据。

## 功能 {#features}

历史指南曾描述自动召回、自动保存、显式记忆工具、本地重试队列和 Telegram 聊天标签。这些行为属于第三方实现，本项目尚未验证其与 MemoraNexus 的兼容性。不要假定写入一定排队、重试或持久保存，也不要假定智能体会自动调用工具；请核对实际客户端、版本、请求和服务端结果。

## 工作原理 {#how-it-works}

### 记忆流程 {#memory-flow}

如果客户端自身支持已部署的传输和认证方式，它可以请求 MemoraNexus 的 Retain、Recall、Reflect API 或 MCP 工具。本页不能证明 Right Agent 已具备该能力。请先核对客户端何时发送哪些数据，查看工具调用记录，并分别验证写入完成和后续召回。

### 按聊天筛选 {#per-chat-scoping}

标签只能筛选结果，不能认证用户或授权访问记忆库。标签非空时，`tags_match: "any"` 也可能返回无标签记忆；标签为空时，`any`、`all` 及其严格模式都不会限制结果。如果需要排除无标签数据，应使用适当的非空标签和严格模式，并在服务端另行落实租户、记忆库及操作权限。不能仅凭聊天 ID、标签或指定库 URL 认定已经实现安全隔离。

### MemoraNexus 客户端在哪里运行 {#where-the-memoranexus-client-runs}

本仓库不能证明某个 Right Agent 版本将记忆客户端和凭据放在哪里。请在实际部署中核对进程位置、沙箱与网络规则、凭据存储和端点访问权限；不要假定凭据一定不会进入沙箱。

## 记忆工具 {#memory-tools}

MemoraNexus 可根据服务端配置和权限开放 `retain`、`recall`、`reflect` 等 MCP 工具。旧 Right Agent 指南曾使用 `mcp__right__memory_retain`、`mcp__right__memory_recall` 和 `mcp__right__memory_reflect` 等名称；这些工具名在实际 Right Agent 与 MemoraNexus 组合中是否可用尚未验证。请查看客户端工具列表，只测试已授权的操作。详情见 [MCP 服务参考](/developer/mcp-server)。

## 配置 {#configuration}

旧指南展示了特定提供方的 `agent.yaml`，并暗示 Right Agent 支持 `provider: memoranexus`。本仓库没有证据证明该设置、字段名或自动传递凭据的行为有效。请以实际 Right Agent 版本的配置文档和自己管理的服务地址为准；未核实前，不要把历史设置复制进正在使用的环境。

`app.sh` 首次生成的配置使用 LLM 提供方 `none`，Retain 会采用 `chunks` 模式；若 Reflect 的有效提供方也是 `none`，API 会返回 HTTP 400。事实提取、认知反思及其他模型操作可能产生费用，建议先使用少量合成数据测试。

### 使用环境变量 {#using-an-environment-variable}

旧指南声称 Right Agent 会把 `MEMORANEXUS_API_KEY` 用作后备密钥；本项目尚未验证。环境变量只有在实际进程支持且能读取时才有作用，请参考客户端文档和所用的密钥管理方式。不要公开凭据，也不要假定设置变量就完成了授权。

## 常见问题 {#troubleshooting}

- **无法连接：**核对客户端是否支持所需传输方式、客户端进程能否访问服务地址，以及认证和授权配置是否匹配。远端客户端中的 `localhost` 不是你的服务器。
- **没有召回记忆：**在 MemoraNexus 服务端核对库名、标签筛选、模型配置和已完成的写入。连接成功本身不能证明记忆已保存或召回。
- **队列、重启或配额行为不清楚：**请检查实际 Right Agent 版本和服务部署。本项目未验证本地重试、错误处理、提供方切换或配额行为；调整之前请保留已有数据和配置。

## 相关链接 {#links}

- [Right Agent 的 GitHub 仓库](https://github.com/onsails/right-agent)
- [Right Agent 安装指南](https://right-agent.ai/docs/install/)
- [MemoraNexus MCP 服务参考](/developer/mcp-server)
