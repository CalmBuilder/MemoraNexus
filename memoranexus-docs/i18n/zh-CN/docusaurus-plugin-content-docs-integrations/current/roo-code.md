---
sidebar_position: 20
title: "Roo Code 持久化内存与 MemoraNexus | 集成"
description: "通过 MemoraNexus MCP 为 Roo Code 添加持久化的长期记忆。在每次任务前自动召回相关上下文，并在任务后保留学习成果——让每一次会话都建立在上一次的基础之上。"
---

> **包可用性说明：** MemoraNexus 品牌的软件包目前尚未发布。本页面上的包管理器安装命令仅为历史示例，在配置了可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布的说明均描述了一个未经核实的历史工作流程。请使用您自行运营的服务器和凭据。


# Roo Code

通过 [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) 为 [Roo Code](https://github.com/RooVetGit/Roo-Code) 提供持久化的长期记忆。一键安装程序会注册 MemoraNexus 的 MCP 服务器，并注入自定义规则，教导 Roo 在任务开始前 recall 上下文，并在任务结束后 retain 学习成果。

[查看更新日志 →](/changelog/integrations/roo-code)

## 快速开始

:::info 托管服务
尚未配置托管服务。请使用您自己部署的端点。
:::

```bash
# Install the CLI
pip install memoranexus-roo-code

# Install the integration into your project (use a reachable server you operate)
memoranexus-roo-code install

# Restart Roo Code — memory is active
```

**自托管替代方案：**

```bash
# Start MemoraNexus locally first
pip install memoranexus-all
export MEMORANEXUS_API_LLM_API_KEY=your-openai-key
memoranexus-api

# Then install with the local URL
memoranexus-roo-code install --api-url http://localhost:8888
```

## 工作原理

Roo Code 拥有两种主要的可扩展性机制：**MCP 服务器**用于工具，以及**自定义规则**用于系统提示词注入。此集成同时使用了这两种机制。

```
New task starts
  └─ Rules file instructs Roo to call recall
       └─ Relevant memories injected into context automatically

Agent working…
  └─ Agent calls retain for significant decisions/discoveries

Task ends
  └─ Rules file instructs Roo to call retain with a summary
       └─ Summary stored for future sessions
```

安装程序会写入：
- **`.roo/mcp.json`** — 将 MemoraNexus 的 `/mcp` 端点注册为 MCP 服务器，并自动批准 `recall` 和 `retain`
- **`.roo/rules/memoranexus-memory.md`** — 注入到每个 Roo 系统提示词中的指令

## 安装选项

### 项目本地安装（默认）

写入当前目录下的 `.roo/` — 内存范围限定于此项目：

```bash
memoranexus-roo-code install
memoranexus-roo-code install --api-url http://localhost:8888  # local example
memoranexus-roo-code install --project-dir /path/to/project
```

### 全局安装

写入 `~/.roo/` — 适用于所有项目：

```bash
memoranexus-roo-code install --global
```

## 配置

写入 `.roo/mcp.json` 的 MCP 条目：

```json
{
  "mcpServers": {
    "memoranexus": {
      "type": "streamable-http",
      "url": "http://localhost:8888/mcp",
      "timeout": 30,
      "alwaysAllow": ["recall", "retain"]
    }
  }
}
```

要在安装后更新 API URL，请重新运行安装程序或直接编辑 `.roo/mcp.json`。

## MCP 工具

MemoraNexus 通过其 `/mcp` 端点暴露了两个工具：

| 工具 | 描述 |
|------|-------------|
| `recall` | 搜索与查询相关的上下文记忆 |
| `retain` | 立即将内容存储到记忆中 |

规则文件指示 Roo 在任务开始和结束时自动调用这些工具。代理也可以在任务中间显式调用它们。

## 验证设置

1. 启动 MemoraNexus 并运行安装程序
2. 在项目打开 Roo Code
3. 检查 **设置 → MCP 服务器** — `memoranexus` 应显示为已连接
4. 启动一个任务 — 您应该在工具调用日志中看到 `recall` 被调用

## 前置条件

一个正在运行的 MemoraNexus 实例：

**托管服务：** 未配置。请使用您自行运营的服务器。

**自托管：**
```bash
pip install memoranexus-all
export MEMORANEXUS_API_LLM_API_KEY=your-api-key
memoranexus-api  # starts on http://localhost:8888
```
