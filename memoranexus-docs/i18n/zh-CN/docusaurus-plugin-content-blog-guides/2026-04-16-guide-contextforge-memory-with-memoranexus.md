---
title: "指南：通过 ContextForge 接入 MemoraNexus 记忆"
authors: [benfrank241]
date: 2026-04-16
tags: [how-to, contextforge, mcp, memory]
description: "了解如何规划 ContextForge 与自托管 MemoraNexus 的 MCP 连接，并核查双方权限。"
image: /img/guides/guide-contextforge-memory-with-memoranexus-zh.svg
hide_table_of_contents: true
---

> **部署与验证说明：**ContextForge 是独立的第三方项目。本项目尚未验证特定网关版本、客户端连接、SSO/RBAC 配置或记忆工作流的端到端效果，也没有配置 MemoraNexus 托管云服务。请使用自己管理的服务和凭据。

![指南：通过 ContextForge 接入 MemoraNexus 记忆](/img/guides/guide-contextforge-memory-with-memoranexus-zh.svg)

网关可以为兼容客户端提供一个访问多个 MCP 服务的入口，MemoraNexus 则可以在网关后面提供记忆操作。连接、工具范围、认证和记忆库权限仍需要在两个服务中分别配置并验证。

<!-- truncate -->

> **建议顺序**
>
> 1. 启动隔离的 MemoraNexus API 和独立管理的 ContextForge 实例。
> 2. 选择记忆库端点，落实后端认证和授权。
> 3. 按实际 ContextForge 版本说明注册上游服务，再通过虚拟服务开放选定工具。
> 4. 分别验证允许和拒绝的用户，然后在获授权的测试库使用合成数据检查写入与召回。

## 前置条件 {#prerequisites}

需要已启动并启用 MCP 的 MemoraNexus API、正在运行的 ContextForge、两者之间的网络连接，以及配置双方的权限。API 可以运行在本机或自己管理的基础设施中。容器内的 `localhost` 指该容器本身，请选择网关能访问的地址。MemoraNexus 的启动方式见[快速开始](/developer/api/quickstart)。

## 为什么配合使用 ContextForge 与 MemoraNexus {#why-pair-contextforge-with-memoranexus}

当多个客户端需要访问时，网关可以帮助统一开放选定 MCP 工具；MemoraNexus 提供 Retain、Recall 和 Reflect 操作。实际可用的用户和工具取决于网关版本、传输方式、可见范围、后端身份和授权，注册成功本身并不能保证这些能力可用。

## 方式一：在 ContextForge 界面注册 MemoraNexus {#option-1-register-memoranexus-in-the-contextforge-ui}

查阅与实际版本对应的 [ContextForge 服务注册文档](https://ibm.github.io/mcp-context-forge/latest/using/servers/)。注册网关能够访问的上游 MCP 端点并选择受支持的传输方式，然后通过虚拟服务只开放需要的工具。配置并测试传给 MemoraNexus 的身份和权限。具体界面与步骤可能随版本变化，本项目未对其验证。

## 方式二：通过管理 API 注册 MemoraNexus {#option-2-register-memoranexus-through-the-admin-api}

[ContextForge API 指南](https://ibm.github.io/mcp-context-forge/latest/manage/api-usage/)分别介绍了上游网关注册和虚拟服务管理。请使用实际版本的路径、参数和令牌权限。本指南原有的登录和注册命令未经验证，现已移除；不要把密钥粘贴进脚本或共享配置。

## 单库模式与多库模式 {#single-bank-vs-multi-bank-mode}

两个地址只是选择 MemoraNexus 的 MCP 模式，不能认证调用者或建立租户隔离。当前行为详见 [MCP 接入说明](/sdks/integrations/context-forge#bank-modes)，认证方式见 [MCP 认证参考](/developer/mcp-server)。

### 多库模式 {#multi-bank-mode}

本地部署时，根端点示例为 `http://127.0.0.1:8888/mcp/`。适用工具可能接受 `bank_id`，是否开放库管理工具取决于服务端配置和权限。工具列表按会话库过滤，不能仅凭列表推断其他库的权限。

### 单库模式 {#single-bank-mode}

本地端点示例为 `http://127.0.0.1:8888/mcp/example-bank/`。标准内置记忆工具使用路径中的库，并排除跨库管理工具；自定义 MCP 扩展仍可能增加其他工具。根据配置，`delete_bank`、`clear_memories` 等工具仍可能出现。调用者、库和操作的权限都需要另行落实。

## 将客户端连接到 ContextForge {#connect-clients-to-contextforge}

使用网关管理员提供的实际虚拟服务端点和认证方式，并根据实际客户端和网关版本查阅 [ContextForge 客户端指南](https://ibm.github.io/mcp-context-forge/latest/using/clients/claude-desktop/)。网关凭据和后端凭据可能不同，不要随意转发令牌。连接成功也不代表客户端一定能看到所有工具。

## 验证工具是否可用 {#verify-the-tools-are-present}

[接入说明](/sdks/integrations/context-forge#verifying-the-integration)提供了针对隔离本地 MemoraNexus 的只读工具列表检查示例，它只验证后端。之后要通过网关的实际虚拟服务端点，用兼容客户端初始化 MCP 会话、读取所有工具分页并检查名称和错误；网关可能改写工具名。

如获授权，可在隔离记忆库使用合成事实，例如“Project Beacon 的负责人是林岚”。等待异步 `retain` 操作完成，或在可用时使用 `sync_retain`，再用 `recall` 查询项目负责人并核对返回的数据。写入可能持久保存，配置的模型可能产生费用；Reflect 还需要可用模型。应同时测试有权用户和应被拒绝的用户；工具可见或 HTTP 成功都不能单独证明数据隔离。

## 常见问题 {#common-mistakes}

### 注册了错误的 MemoraNexus 地址 {#registering-the-wrong-memoranexus-url}

使用网关所在网络命名空间能够访问的 MCP 路径，不要只填 API 根地址，也不要误用其他容器中的 `localhost`。

### 需要严格隔离却选择多库模式 {#choosing-multi-bank-when-you-really-want-strict-isolation}

指定库的 URL 可以简化选库，但不是安全边界。应在网关和后端分别验证每个调用者、记忆库及操作的授权，不要仅依赖 URL、标签或工具过滤。

### 只直接测试 MemoraNexus，没有经过 ContextForge {#testing-memoranexus-directly-instead-of-through-contextforge}

直接 MCP 测试只能检查后端，不能证明网关注册或客户端权限正确。还需单独验证经过网关的实际调用链。

### 忘记验证权限 {#forgetting-to-verify-permissions}

在两层分别检查允许和拒绝的情况，并查看操作结果。使用默认租户扩展且没有静态 MCP 令牌时，后端 MCP 操作无需认证。旧版静态令牌优先于租户扩展 MCP 认证；详见 [MCP 认证参考](/developer/mcp-server)。不要把 `Authorization` 盲目转发给所有后端。

IBM 的 [CVE-2026-110278 公告](https://www.ibm.com/support/pages/node/7296489)称 ContextForge v1.0.0–v1.1.0 的身份传播存在问题并建议使用 v1.1.1。请依据实际版本查阅供应商最新建议；本项目未检查你的安装版本。

## 常见问答 {#faq}

### 每个客户端都需要直接连接 MemoraNexus 吗？ {#should-every-client-connect-to-memoranexus-directly}

不一定。网关可以集中管理连接；对于单个客户端，直接连接可能更简单。无论采用哪种方式，都需要配置和验证认证与授权。

### MemoraNexus 云服务能使用这种方式吗？ {#is-memoranexus-cloud-compatible-with-this-pattern}

本项目尚未配置 MemoraNexus 托管云服务。请使用自己管理的 API，并验证实际部署的连接和权限。

### 什么时候适合每个团队使用一个记忆库？ {#when-should-i-use-a-bank-per-team}

每个团队一个库有助于组织数据，但库名不是权限系统。应单独落实租户、记忆库和操作权限，并用不同用户身份测试访问。

### 这比在每个工具中手动配置 MemoraNexus 更好吗？ {#is-this-better-than-adding-memoranexus-to-each-tool-manually}

多个客户端都需要访问时，网关可能减少重复配置，但也会增加网关自身的部署与安全配置。请结合实际环境与直接连接方式比较。

## 下一步 {#next-steps}

- 阅读 [ContextForge 接入说明](/sdks/integrations/context-forge)和 [MCP 服务参考](/developer/mcp-server)。
- 按照[快速开始](/developer/api/quickstart)启动服务。
- 阅读[召回 API](/developer/api/recall)和[写入 API](/developer/api/retain)。
