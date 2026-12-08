---
sidebar_position: 12
title: "使用 MemoraNexus 为 SmolAgents 添加持久化记忆 | 集成指南"
description: "通过 MemoraNexus 的 retain（保留）、recall（检索）和 reflect（反思）工具，为 HuggingFace SmolAgents 添加长期记忆能力——这些可直接由智能体调用的开箱即用 Tool 子类。"
---

> **包可用性说明：** 目前尚未发布带有 MemoraNexus 品牌标识的软件包。本页面上的软件包管理器安装命令仅为历史示例，在配置可信版本之前请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录启动服务器 `./app.sh start`。各项集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云服务、注册页面、公共软件包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布的说明均描述未经核实的历史工作流程。请使用您自行运营的服务器和凭据。


> **API 令牌示例：** 仅在需要身份验证时，将 `YOUR_API_TOKEN` 替换为您的部署操作员提供的令牌。默认本地服务器无需账户身份验证。

# SmolAgents

通过 MemoraNexus 为 [SmolAgents](https://github.com/huggingface/smolagents) 智能体提供持久化记忆工具。利用 SmolAgents 原生的 Tool 模式，赋予您的智能体长期记忆能力，支持 retain（保留）、recall（检索）和 reflect（反思）。

[查看更新日志 →](/changelog/integrations/smolagents)

## 功能特性

- **原生 Tool 子类** - 每个工具均继承自 SmolAgents 的 `Tool` 基类
- **记忆指令** - 预检索记忆并注入到智能体的系统提示中
- **三种记忆工具** - Retain（存储）、Recall（搜索）、Reflect（综合）——可按需组合使用任意工具
- **工厂函数** - 通过一次调用创建所有工具，共享配置
- **简单配置** - 全局一次性配置，或直接传入客户端实例

## 安装
```bash
pip install memoranexus-smolagents
```
## 快速开始

:::note 部署说明
未配置 MemoraNexus 托管服务或注册流程。请使用您自行管理的服务器及其明确配置的凭据。
:::
```python
from smolagents import CodeAgent, HfApiModel
from memoranexus_smolagents import create_memoranexus_tools

tools = create_memoranexus_tools(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
    api_key="YOUR_API_TOKEN",  # or set MEMORANEXUS_API_KEY env var
)

agent = CodeAgent(
    tools=tools,
    model=HfApiModel(),
)

agent.run("Remember that I prefer dark mode")
agent.run("What are my preferences?")
```
该代理现在拥有三个可调用的工具：

- **`memoranexus_retain`** — 将信息存储到长期记忆中
- **`memoranexus_recall`** — 在长期记忆中搜索相关事实
- **`memoranexus_reflect`** — 从记忆内容中综合推理出答案

### 自托管（本地开发）

如果您正在使用 `./scripts/dev/start-api.sh` 在本地运行 MemoraNexus，请替换 URL：
```python
tools = create_memoranexus_tools(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
)
```
请参阅 [安装指南](/developer/installation) 以获取自托管设置说明。

## 使用记忆指令

预召回相关记忆并将其注入系统提示中：
```python
from memoranexus_smolagents import create_memoranexus_tools, memory_instructions

tools = create_memoranexus_tools(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
)

memories = memory_instructions(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
)

agent = CodeAgent(
    tools=tools,
    model=HfApiModel(),
    system_prompt=f"You are a helpful assistant.\n\n{memories}",
)
```
## 独立工具

您也可以直接使用这些工具类：
```python
from memoranexus_smolagents import MemoraNexusRetainTool, MemoraNexusRecallTool

agent = CodeAgent(
    tools=[
        MemoraNexusRetainTool(
            bank_id="user-123",
            memoranexus_api_url="http://localhost:8888",
        ),
        MemoraNexusRecallTool(
            bank_id="user-123",
            memoranexus_api_url="http://localhost:8888",
        ),
    ],
    model=HfApiModel(),
)
```
## 选择工具

仅通过工厂包含你所需的工具：
```python
tools = create_memoranexus_tools(
    bank_id="user-123",
    memoranexus_api_url="http://localhost:8888",
    enable_retain=True,
    enable_recall=True,
    enable_reflect=False,  # Omit reflect
)
```
## 全局配置

无需向每个工具传递连接详情，只需进行一次配置：
```python
from memoranexus_smolagents import configure, create_memoranexus_tools

configure(
    memoranexus_api_url="http://localhost:8888",
    api_key="your-api-key",       # Or set MEMORANEXUS_API_KEY env var
    budget="mid",                  # Recall budget: low/mid/high
    max_tokens=4096,               # Max tokens for recall results
    tags=["env:prod"],             # Tags for stored memories
    recall_tags=["scope:global"],  # Tags to filter recall
    recall_tags_match="any",       # Tag match mode: any/all/any_strict/all_strict
)

# Now create tools without passing connection details
tools = create_memoranexus_tools(bank_id="user-123")
```
## 配置参考

### `create_memoranexus_tools()`

| 参数 | 默认值 | 描述 |
|---|---|---|
| `bank_id` | *必填* | MemoraNexus 记忆库 ID |
| `client` | `None` | 预配置的 MemoraNexus 客户端 |
| `memoranexus_api_url` | `None` | API URL（如果未提供客户端则使用） |
| `api_key` | `None` | API 密钥（如果未提供客户端则使用） |
| `budget` | `"mid"` | 回忆/反思预算级别（低/中/高） |
| `max_tokens` | `4096` | 回忆结果的最大令牌数 |
| `tags` | `None` | 存储记忆时应用的标签 |
| `recall_tags` | `None` | 搜索时要过滤的标签 |
| `recall_tags_match` | `"any"` | 标签匹配模式 |
| `enable_retain` | `True` | 包含保留（存储）工具 |
| `enable_recall` | `True` | 包含回忆（搜索）工具 |
| `enable_reflect` | `True` | 包含反思（合成）工具 |

### `memory_instructions()`

| 参数 | 默认值 | 描述 |
|---|---|---|
| `bank_id` | *必填* | MemoraNexus 记忆库 ID |
| `client` | `None` | 预配置的 MemoraNexus 客户端 |
| `memoranexus_api_url` | `None` | API URL（如果未提供客户端则使用） |
| `api_key` | `None` | API 密钥（如果未提供客户端则使用） |
| `query` | `"relevant context about the user"` | 用于记忆注入的回忆查询 |
| `budget` | `"low"` | 回忆预算级别 |
| `max_results` | `5` | 最大注入记忆数量 |
| `max_tokens` | `4096` | 回忆结果的最大令牌数 |
| `prefix` | `"Relevant memories:\n"` | 在记忆列表之前添加的文本 |
| `tags` | `None` | 用于过滤回忆结果的标签 |
| `tags_match` | `"any"` | 标签匹配模式 |

### `configure()`

| 参数 | 默认值 | 描述 |
|---|---|---|
| `memoranexus_api_url` | `http://localhost:8888` (本地示例) | MemoraNexus API URL |
| `api_key` | `MEMORANEXUS_API_KEY` env | 用于身份验证的 API 密钥 |
| `budget` | `"mid"` | 默认回忆预算级别 |
| `max_tokens` | `4096` | 默认回忆最大令牌数 |
| `tags` | `None` | 保留操作的默认标签 |
| `recall_tags` | `None` | 用于过滤回忆的默认标签 |
| `recall_tags_match` | `"any"` | 默认标签匹配模式 |
| `verbose` | `False` | 启用详细日志记录 |

## 要求

- Python >= 3.10
- smolagents
- memoranexus-sdk >= 0.4.0
- 正在运行的 MemoraNexus API 服务器
