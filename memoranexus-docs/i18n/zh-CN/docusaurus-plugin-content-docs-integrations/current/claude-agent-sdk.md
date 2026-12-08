---
title: "Claude Agent SDK 持久化记忆与 MemoraNexus | 集成"
description: "通过 MemoraNexus 为 Anthropic 的 Claude Agent SDK 添加持久化的长期记忆。即插即用的 MCP 记忆工具让代理能够保留、回忆和反思，而钩子（hooks）则会在每一轮交互前自动注入相关的记忆。"
---

> **包可用性：** 目前尚未发布带有 MemoraNexus 品牌标识的软件包。本页面上的软件包管理器安装命令仅为历史示例，在配置可信版本之前请勿运行。请使用本仓库中的源代码；在受支持的 Linux 系统上，从仓库根目录启动服务器 `./app.sh start`。各个集成需要单独验证。

> **部署通知：** 未配置任何由 MemoraNexus 管理的云服务、注册页面、公共软件包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布的说明均描述了一个未经核实的历史工作流程。请使用您自行运营的服务器和凭据。


# Claude Agent SDK

通过 [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) 为 Anthropic 的 [Claude Agent SDK](https://pypi.org/project/claude-agent-sdk/) 提供持久化的长期记忆。将保留/回忆/反思功能暴露为 MCP 工具，以便代理决定何时使用记忆；或者设置钩子（hooks），在每一轮交互前自动注入相关的记忆。

[查看更新日志 →](/changelog/integrations/claude-agent-sdk)

## 快速开始

:::note 部署
未配置任何 MemoraNexus 托管服务或注册流程。请使用您自行运营的服务器及其明确配置的凭据。
:::
```bash
pip install memoranexus-claude-agent-sdk
```
### 工具（显式记忆）

为你的 Claude 代理提供保留/回忆/反思工具，使其能够决定何时使用记忆：
```python
from claude_agent_sdk import query, ClaudeAgentOptions
from memoranexus_claude_agent_sdk import create_memoranexus_server

server = create_memoranexus_server(
    bank_id="my-agent",
    memoranexus_api_url="http://localhost:8888",
)

async for msg in query(
    prompt="Remember that I prefer dark mode. Then check what you know about me.",
    options=ClaudeAgentOptions(
        mcp_servers={"memoranexus": server},
        allowed_tools=["mcp__memoranexus__*"],
    ),
):
    print(msg)
```
## 功能特性

- **记忆工具** — 将保留、回忆和反思能力封装为 MCP 工具，供代理自行调用
- **自动钩子** — 在每个回合之前注入相关记忆到上下文中，并在之后保留对话内容，无需显式调用工具
- **按代理隔离的记忆库** — 通过 `bank_id` 实现每个代理或用户的记忆隔离
- **云端或自托管** — 指向你部署的 MemoraNexus 实例

## 了解更多

- [Claude Agent SDK 食谱示例](/cookbook/recipes/claude-agent-sdk)
- [GitHub 源代码](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/claude-agent-sdk)
