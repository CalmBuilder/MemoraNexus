---
sidebar_position: 21
title: "ContextForge 与 MemoraNexus｜接入说明"
description: "了解自托管 MemoraNexus MCP 服务接入独立 ContextForge 网关时的注意事项。"
---

# ContextForge {#contextforge}

[ContextForge](https://github.com/IBM/mcp-context-forge) 是独立的 MCP 网关项目，可以为兼容客户端汇集多个 MCP 服务的工具。本仓库不包含 ContextForge，也尚未对特定版本、网关与 MemoraNexus 的连接、SSO/RBAC 配置、团队隔离或客户端工作流做端到端验证。本页是接入核查说明，不代表集成已经实测通过。

## 为什么将 ContextForge 与 MemoraNexus 配合使用？ {#why-contextforge--memoranexus}

网关可以为客户端提供统一入口，MemoraNexus 则提供记忆工具。实际可用工具、身份、网络和权限取决于两边的部署。网关登录、团队标签、记忆库地址或普通标签都不能单独代替 MemoraNexus 的数据授权与隔离。

## 架构 {#architecture}

```text
MCP 客户端 → ContextForge 网关 → MemoraNexus MCP 端点 → 记忆存储
```

网关按自身配置认证接入的客户端；它同时也是 MemoraNexus 的独立客户端，必须满足后端自己的认证与授权规则。应明确设计后端如何取得有效身份或凭据。

## 前置条件 {#prerequisites}

- 已启动并启用 MCP 的自托管 MemoraNexus API；本项目尚未配置 MemoraNexus 托管云服务。
- 独立安装的 ContextForge，以及支持所需 MCP 传输方式和认证的客户端。
- 从网关进程到 API 的可达网络、合适的 TLS 和部署专用的访问控制方案。容器内的 `localhost` 指该容器本身，不是宿主机。
- 配置网关的权限和一个合成数据测试库；仅操作已获授权的资源。

## 设置 {#setup}

### 选项 1：通过 ContextForge 管理界面注册 {#option-1-register-via-contextforge-admin-ui}

请依据已安装版本查阅 [ContextForge 服务注册文档](https://ibm.github.io/mcp-context-forge/latest/using/servers/)。其术语区分“注册上游网关”和“通过虚拟服务发布选定工具”；界面和权限要求可能随版本变化。选择网关能够访问的 MemoraNexus MCP 地址，并在受支持时选择 Streamable HTTP。分别配置后端认证和工具可见范围，再用目标用户测试权限。保存注册信息不代表连接和授权已经通过。

### 选项 2：通过管理 API 注册 {#option-2-register-via-admin-api}

请使用与已安装版本对应的 [ContextForge API 指南](https://ibm.github.io/mcp-context-forge/latest/manage/api-usage/)。IBM 当前指南将上游网关注册和虚拟服务管理分开；本页原有的 `/auth/login` 与 `/admin/servers` 调用未经验证，因此不再当作可运行脚本提供。请核对实际 API 路径、参数、令牌权限和后端凭据处理方式。不要在示例或提交的文件中写入真实密码和令牌。

### 选项 3：Kubernetes（Helm） {#option-3-kubernetes-helm}

使用实际部署的服务 DNS、命名空间、端口和网络策略。例如，位于另一个 Pod 的网关需要能够从该 Pod 访问的地址，而不是网关自己的 `127.0.0.1`。服务地址不是授权规则。接入前请分别核对 TLS、密钥、网关权限和后端权限；本项目未验证 ContextForge 的 Helm 部署。

## 验证集成 {#verifying-the-integration}

先使用真正的 MCP 客户端直接检查 MemoraNexus 端点。以下示例在项目根目录运行，要求本地 API 已启动、使用隔离环境且**未要求认证**，并已安装项目 Python 环境；它会列出全部工具分页，不写入记忆，也不调用模型。受保护的部署请按实际凭据和 [MCP 认证参考](/developer/mcp-server#authentication)配置客户端，不要把密钥复制进脚本。

```bash
.venv/bin/python - <<'PY_MCP'
import asyncio
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

async def main():
    async with streamable_http_client("http://127.0.0.1:8888/mcp/") as (reader, writer, _):
        async with ClientSession(reader, writer) as session:
            await session.initialize()
            cursor = None
            while True:
                page = await session.list_tools(cursor=cursor)
                for tool in page.tools:
                    print(tool.name)
                cursor = page.nextCursor
                if not cursor:
                    break

asyncio.run(main())
PY_MCP
```

这只能检查 MemoraNexus，不能证明 ContextForge 接入成功。接下来应使用兼容 MCP 的客户端，携带网关要求的认证信息连接实际虚拟服务端点，初始化会话并读取所有工具分页。网关可能改写工具名。请分别测试允许和拒绝的用户，检查操作错误，不能只看 HTTP 状态或工具是否可见。如需验证写入与召回，请在隔离库使用合成数据：`retain` 是异步的，要跟踪操作状态；适用时也可使用等待完成的 `sync_retain`。Reflect 需要可用模型，可能产生模型费用。写入请求被接受或服务健康本身，不能证明召回结果正确。

## 记忆库模式 {#bank-modes}

### 多库模式（默认） {#multi-bank-mode-default}

本地部署的根端点示例为 `http://127.0.0.1:8888/mcp/`。适用的工具可显式接收 `bank_id`；是否提供记忆库管理工具还取决于配置和权限。工具列表可能按当前会话库过滤，因此不能仅凭列表推断另一个库允许什么操作。

### 单库模式 {#single-bank-mode}

一个记忆库地址示例是 `http://127.0.0.1:8888/mcp/example-bank/`。标准内置记忆工具使用路径中的库，且不提供跨库管理工具；自定义 MCP 扩展仍可增加其他工具。该路径用于选择库，不能认证调用者，也不能保证租户隔离。应在网关和后端分别落实并验证权限。

## 可用工具 {#available-tools}

根据端点、配置和访问规则，标准服务可能提供：

| 工具 | 作用 |
|------|------|
| `retain`、`sync_retain` | 分别用于异步提交记忆，或等待写入完成 |
| `recall` | 搜索选定记忆库 |
| `reflect` | 配置可用模型后综合生成回答 |
| `list_banks` | 在多库端点分页列出调用者可见的记忆库；具体操作权限可能不同 |
| `create_bank` | 创建或获取库；提供名称或使命时可能更新同名库 |
| `list_mental_models`、`create_mental_model` | 查看或创建心智模型 |
| `list_documents` | 列出已写入的文档 |

上表并非完整清单。根据配置，单库工具也可能包含 `delete_bank`、`clear_memories` 等删除操作。工具过滤和网关可见性不能代替授权，过滤出错时还可能回退。详见 [MCP 服务](/developer/mcp-server#available-tools)，并验证实际提供给每个调用者的工具和权限。

## Helm 自动注册 {#helm-auto-registration}

自动注册会修改网关配置，需要匹配具体版本的 API、凭据及幂等处理。本项目未验证此类 Job；请参考对应版本的 [ContextForge Helm 文档](https://ibm.github.io/mcp-context-forge/latest/deployment/helm/)与 API 文档。原示例 Job 的登录、注册、错误处理和更新行为均未验证，因此已移除。

## 通过 ContextForge 连接 AI 工具 {#connecting-ai-tools-via-contextforge}

使用实际 ContextForge 部署提供的虚拟服务端点和认证方式。网关可能改名或限制工具；客户端接入后不会自动获得所有工具或所有记忆库权限。

### Dust {#dust}

请查阅实际 Dust 版本的 MCP 连接文档，并向网关管理员确认端点和认证方式。本项目未验证 Dust 到 ContextForge 的工作流。

### Claude Desktop {#claude-desktop}

请参考 [ContextForge 的 Claude Desktop 指南](https://ibm.github.io/mcp-context-forge/latest/using/clients/claude-desktop/)和实际 Claude Desktop 版本。客户端配置格式及远程 MCP 支持可能不同；本项目未验证两者组合的工作流。不要把网关令牌粘贴到共享配置文件。

## 故障排除 {#troubleshooting}

### MemoraNexus 工具未出现 {#memoranexus-tools-not-appearing}

先检查直接 MCP 会话，再检查网关注册、虚拟服务的工具选择、分页、用户范围和后端工具过滤。`GET` 探测成功或工具可见，都不能证明调用已经获授权。

### ContextForge 连接被拒绝 {#connection-refused-from-contextforge}

从网关所在的网络命名空间检查地址、DNS、端口、传输方式、TLS 和网络策略。请参考实际 ContextForge 版本的出站网络和 SSRF 设置；不要为连接成功而全局关闭网络保护。

### 认证错误 {#auth-errors}

网关和 MemoraNexus 的凭据可能不同。应分别配置和测试，不要把用户的 `Authorization` 请求头盲目转发给所有后端。使用默认租户扩展且未设置静态 MCP 令牌时，MemoraNexus 操作请求无需认证。如果设置 `MEMORANEXUS_API_MCP_AUTH_TOKEN`，则优先采用旧版静态令牌校验，不会叠加调用 `TenantExtension.authenticate_mcp()`；详见 [MCP 认证参考](/developer/mcp-server#authentication)。

IBM 的 [CVE-2026-110278 公告](https://www.ibm.com/support/pages/node/7296489)称 ContextForge v1.0.0–v1.1.0 的身份传播存在问题并建议使用 v1.1.1；请依据实际部署查阅该公告和供应商的最新建议。本项目未检查你的 ContextForge 版本。
