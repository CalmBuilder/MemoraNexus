---
sidebar_position: 2
title: "本地 MCP 服务 | 为 Claude 等助手接入记忆"
description: "将 MCP 客户端连接到本地 MemoraNexus API，并了解数据库、模型和访问设置。"
---

> **软件包获取方式：**[GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 提供 Python wheel 和源码包。本项目尚未配置可信的公共 PyPI 或 npm 仓库；通过包管理器安装时，可能需要自行配置可信源，或使用本地构建的产物及其依赖。在支持的 Linux 系统上，可以在源码目录使用 `./app.sh start` 启动服务。具体客户端接入仍需在自己的环境中验证。

# 本地 MCP 服务 {#local-mcp-server}

MCP 可以让助手调用 MemoraNexus 的工具，保存信息、搜索记忆并执行其他操作。MCP 接口属于 MemoraNexus API：如果 API 已经运行，直接连接现有服务即可，不必再启动一份。

这适合接入 Claude Code、Claude Desktop 等个人助手，也可用于开发和测试；具体客户端是否可用，需要在自己的环境中验证。API 在本机运行，**不代表所有数据都会留在本机**：数据库、语言模型、嵌入模型、日志、追踪或其他配置的服务可能位于外部。

## 工作原理 {#how-it-works}

独立入口 `memoranexus-local-mcp` 会启动完整 API；MCP 启用时，也会提供 HTTP MCP 接口。只有 `MEMORANEXUS_API_DATABASE_URL` 起初未设置时，入口才会先将它设为 `pg0://memoranexus-mcp`。也可以配置其他数据库；API 入口随后会加载发现的 `.env`，它可能覆盖环境变量，包括这个初始默认值。启动前请核实**最终生效的数据库**：同名 pg0 实例可能已经保存数据，启动也可能初始化数据库或执行迁移。

普通非 daemon 模式的 API 默认监听 `0.0.0.0:8888`，并非仅允许本机访问。若没有配置认证，默认 MCP 租户扩展允许操作请求不带凭据。需要让其他机器访问时，应先限制网络范围，并配置和验证认证。设置 `MEMORANEXUS_API_MCP_AUTH_TOKEN` 后，MCP 使用该静态令牌，不再调用 `TenantExtension.authenticate_mcp()`；不能假定两种检查会叠加执行。HTTP API 与 MCP 的认证方式也可能不同。独立入口使用 `--host 127.0.0.1` 可将监听范围限制在本机，但本机其他进程仍可能访问。

## 接入步骤 {#setup}

### 1. 启动服务 {#1-start-the-server}

在支持的 Linux 系统上，进入项目源码目录：

```bash
./app.sh status
./app.sh start
```

`start` 可能创建配置、安装依赖、构建控制台并启动 API、控制台；如果没有配置外部数据库，还会启动项目管理的数据库。它也可能访问已有数据并执行迁移，启动前请检查自己的配置。`app.sh` 首次生成的配置将 LLM 提供方设为 `none`：Retain 使用文本分块；Reflect 等功能需要配置可用模型。已有配置可能不同；外部模型提供方可能接收数据并产生费用。`app.sh` 默认让 API 监听所有网卡，请检查认证和网络访问范围。

也可以在安装源码和所需依赖后，在前台单独运行入口；使用 pg0 时还需要嵌入式数据库依赖。除非明确配置成同一个数据库，它与 `app.sh` 管理的部署使用的数据库配置不同。运行前请确认数据库、模型、依赖和端口；它可能复用已有的同名 pg0 数据库。下面明确指定的主机和端口不会被发现的 `.env` 改写：

```bash
.venv/bin/python -m memoranexus_api.mcp_local --host 127.0.0.1 --port 8889
```

对于这个独立命令，在没有其他配置时，LLM 提供方默认为 `openai`。可按需要配置合适的提供方及凭据，也可选择 `none` 以文本分块方式保存。发现的 `.env` 可能覆盖环境变量，因此应核实最终配置和潜在模型费用。若选择 Ollama，还需自行安装并运行对应模型；本示例未验证其连通性。

### 2. 配置 MCP 客户端 {#2-configure-your-mcp-client}

使用 `app.sh` 默认 API 端口时，Claude Code 命令示例如下：

```bash
claude mcp add --transport http memoranexus http://localhost:8888/mcp/
```

这会修改客户端配置。请先检查已有条目，并根据客户端文档设置配置作用范围以及部署所需的认证请求头。其他 MCP 客户端也可以使用同一 HTTP 地址。如果运行的是上面端口为 8889 的独立示例，请改用 `http://localhost:8889/mcp/`。能访问接口本身，并不能证明工具调用已获得授权。

## 记忆库模式 {#bank-modes}

普通 API 服务同样支持这两种模式。记忆库路径和标签用于选择数据，本身不能验证调用者身份或实现用户间授权。请根据部署配置并测试服务端访问控制。

### 多库模式（默认） {#multi-bank-mode-default}

使用 `http://localhost:8888/mcp/`。适用的工具可以传入 `bank_id`；未传入时，会依次使用 `X-Bank-Id` 请求头、`MEMORANEXUS_MCP_BANK_ID`（默认值为 `default`）选择会话库。客户端看到或能够调用的工具会受配置和扩展影响。例如：

```bash
claude mcp add --transport http memoranexus http://localhost:8888/mcp/
```

### 单库模式 {#single-bank-mode}

使用 `http://localhost:8888/mcp/<bank-id>/` 这一地址格式；路径为库内工具指定目标库。这取代了旧的 `MEMORANEXUS_API_MCP_LOCAL_BANK_ID` 设置。下列 `my-bank` 只是示例，请换成自己获准使用的记忆库，并在修改前检查已有客户端配置。

```bash
claude mcp add --transport http memoranexus http://localhost:8888/mcp/my-bank/
```

知识库工具另有 `/mcp/kb/{bank_id}/` 端点。有关当前模式和认证方式，参见 [MCP 服务参考](/developer/mcp-server#two-modes)。

## 可用工具 {#available-tools}

下面介绍当前源码中的内置工具。客户端能看到或调用哪些工具，可能因配置、记忆库过滤、权限和扩展而变化；工具列表过滤不能代替授权。参数和知识库工具详见 [MCP 服务参考](/developer/mcp-server#available-tools)。

**核心记忆**

| 工具 | 作用 |
|------|------|
| `retain` | 提交异步写入，可附带标签、元数据和文档 ID；应检查操作结果 |
| `sync_retain` | 写入信息并等待处理完成 |
| `recall` | 根据查询搜索记忆，可设置预算和筛选条件 |
| `reflect` | 结合记忆帮助回答问题，需要配置合适的模型 |

**心智模型**

| 工具 | 作用 |
|------|------|
| `list_mental_models` | 列出记忆库中的心智模型 |
| `search_mental_models` | 混合搜索心智模型 |
| `get_mental_model` | 获取指定心智模型 |
| `create_mental_model` | 创建心智模型并提交刷新 |
| `update_mental_model` | 更新心智模型的元数据 |
| `delete_mental_model` | 删除心智模型 |
| `refresh_mental_model` | 提交心智模型刷新 |
| `clear_mental_model` | 清空模型内容，以便后续完整刷新 |

**指令**

| 工具 | 作用 |
|------|------|
| `list_directives` | 列出用于指导记忆处理的指令 |
| `create_directive` | 创建指令 |
| `delete_directive` | 删除指令 |

**浏览记忆**

| 工具 | 作用 |
|------|------|
| `list_memories` | 分页浏览和筛选记忆 |
| `get_memory` | 按 ID 获取一条记忆 |
| `update_memory` | 更新记忆单元 |
| `invalidate_memory` | 将受支持的记忆单元标为失效或恢复 |

**文档**

| 工具 | 作用 |
|------|------|
| `list_documents` | 列出已导入的文档 |
| `get_document` | 获取文档 |
| `delete_document` | 删除文档及其关联记忆 |

**操作**

| 工具 | 作用 |
|------|------|
| `list_operations` | 按状态筛选并列出异步操作 |
| `get_operation` | 查看操作状态和进度 |
| `cancel_operation` | 请求取消一项操作 |

取消父操作不会自动取消子操作，也不会回滚已经提交的数据；需要分别检查和处理相关子操作。

**标签与记忆库管理**

| 工具 | 作用 |
|------|------|
| `list_tags` | 列出记忆库中使用的标签 |
| `get_bank` | 获取记忆库资料 |
| `get_bank_stats` | 获取记忆库统计信息（多库端点） |
| `update_bank` | 更新记忆库资料 |
| `delete_bank` | 删除记忆库及其数据 |
| `clear_memories` | 清空记忆库中的记忆 |
| `list_banks` | 列出调用者可见的记忆库（多库端点） |
| `create_bank` | 创建或获取记忆库（多库端点）；提供名称或使命时可能更新已有库 |

**页面**

| 工具 | 作用 |
|------|------|
| `get_page_tree` | 浏览文件夹和页面树 |
| `search_pages` | 搜索页面 |
| `get_page` | 以 Markdown 格式读取页面 |
| `create_page_folder` | 创建文件夹 |
| `create_page` | 创建页面 |
| `update_page_node` | 重命名或移动节点，或修改页面选项 |
| `delete_page_node` | 删除文件夹或页面及其子树 |

部分操作会删除或修改已有数据。让助手执行前，请使用隔离测试库、核实目标和权限，并备份需要保留的数据。

## 环境变量 {#environment-variables}

所有标准 [MemoraNexus 配置变量](/developer/configuration)都可能适用。下表列出独立入口在没有其他配置覆盖时的默认值；`app.sh` 有自己的配置，可能使用不同值。API 入口加载发现的 `.env` 时允许覆盖已有环境变量，因此不要假设命令前临时设置的变量一定优先。

| 变量 | 是否必需 | 默认值 | 说明 |
|------|----------|--------|------|
| `MEMORANEXUS_API_LLM_API_KEY` | 取决于提供方 | — | 所配置 LLM 提供方需要时使用的凭据 |
| `MEMORANEXUS_API_LLM_PROVIDER` | 否 | `openai` | LLM 提供方；设为 `none` 可在没有 LLM 时保存文本分块 |
| `MEMORANEXUS_API_LLM_MODEL` | 否 | 默认 OpenAI 提供方使用 `gpt-6-luna` | 模型名称；默认值随提供方变化 |
| `MEMORANEXUS_API_DATABASE_URL` | 否 | `pg0://memoranexus-mcp` | 独立入口在加载 `.env` 前设定的数据库默认值 |
| `MEMORANEXUS_API_HOST` | 否 | 普通非 daemon 启动为 `0.0.0.0` | 监听地址；`--host` 优先于配置 |
| `MEMORANEXUS_API_PORT` | 否 | `8888` | 监听端口；`--port` 优先于配置 |
| `MEMORANEXUS_API_LOG_LEVEL` | 否 | `info` | 日志级别 |

## 排查问题 {#troubleshooting}

### 首次启动较慢 {#slow-first-startup}

首次启动可能需要初始化数据库或下载组件，具体取决于所选依赖、数据库和嵌入模型；下载大小与耗时也取决于配置及缓存。请检查日志和网络情况，不要仅凭启动慢就判断程序卡住。

### 端口已被占用 {#port-already-in-use}

先确认已有 API 是否就是你要连接的服务。如果需要单独启动另一份服务，请选择空闲端口，并先核实数据库等设置：

```bash
.venv/bin/python -m memoranexus_api.mcp_local --host 127.0.0.1 --port 9000
```

然后将 MCP 客户端地址改为 `http://localhost:9000/mcp/`。

### 查看日志 {#checking-logs}

如果通过 `app.sh` 启动，可以使用：

```bash
./app.sh logs api
```

独立服务在前台运行时，可查看所在终端的输出；仅在需要时配置 `MEMORANEXUS_API_LOG_LEVEL=debug`。日志和追踪可能包含敏感信息，分享前请做好保护。客户端中有配置条目或 HTTP 探测成功，都不能替代对已授权 MCP 工具调用的测试。
