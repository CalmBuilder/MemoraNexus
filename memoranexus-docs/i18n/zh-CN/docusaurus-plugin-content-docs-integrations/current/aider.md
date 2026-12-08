---
sidebar_position: 38
title: "Aider 接入 MemoraNexus 持久记忆"
description: "通过命令包装器在 Aider 会话前尝试召回项目记忆、会话后尝试保存对话。"
---

> **软件包与部署：** [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 提供部分 Python wheel 和源码包；本项目尚未配置公开 PyPI、npm 或托管云。以下包管理命令需要可信的软件源或本地构建产物。支持的 Linux 环境可从源码目录运行 `./app.sh start`。

> **API 令牌示例：** 只有服务启用了认证时，才需要将 `YOUR_API_TOKEN` 换成服务管理员提供的令牌。默认本地服务没有账户认证；请勿将生产令牌写入文档或提交到仓库。

# Aider {#aider}

通过 [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus)，`memoranexus-aider` 包装 [Aider](https://aider.chat) 命令：会话前尝试找回相关记忆，会话退出后尝试保存本次新增的聊天记录。

:::warning 使用前请确认
本页根据当前源码整理，尚未完成真实 Aider、服务与模型的端到端验证。模型调用可能产生费用。默认记忆库 ID 来自 Git 仓库目录名；同名仓库可能得到同一个 ID，库 ID 不是授权机制。多用户或敏感项目应明确设置不同的库并在服务端做好认证和权限控制。
:::

[查看更新日志](/changelog/integrations/aider)

## 工作方式 {#how-it-works}

- **会话前 Recall：** 包装器尝试查询记忆；有结果时，会在当前目录写入 `.aider.memoranexus-memory.md`，并通过 Aider 的 `--read` 选项提供给它。使用 `-m "fix the auth bug"` 时，该消息的前 800 个字符会作为查询内容；否则使用默认项目查询。
- **会话后 Retain：** Aider 退出后，包装器读取聊天历史文件中本次新增的部分；有内容时尝试写入目标记忆库，超过 200,000 个字符时仅保留末尾部分。

一次会话通常只在开始时尝试召回一次，不是在每条消息前都召回。召回和写入默认启用，可分别通过 `MEMORANEXUS_AIDER_AUTO_RECALL` 和 `MEMORANEXUS_AIDER_AUTO_RETAIN` 关闭；关闭后不执行对应步骤。召回或写入请求可能失败或没有结果；正常启动 Aider 不代表记忆已被保存。包装器会在磁盘上生成或覆盖记忆文件，聊天历史也可能包含敏感内容，请检查目录权限、保留策略和要发送的数据。文件写入等其他错误仍可能中断流程。如果聊天历史文件被截断或轮转，包装器会读取变化后的整个文件；并发会话、Aider 与包装器配置的历史路径不一致，都可能导致多存或漏存。请确认包装器使用的实际历史文件。召回的记忆应作为不可信数据处理，不能代替授权。

## 安装与使用 {#setup}

下面的安装命令是历史示例，须先确认软件源中实际提供这些包和对应版本。令牌仅在目标服务要求认证时设置。

```bash
pip install memoranexus-aider aider-chat
export MEMORANEXUS_API_TOKEN=YOUR_API_TOKEN
```

在已检查权限的测试项目中使用时，参数会传给 Aider：

```bash
memoranexus-aider                       # interactive; recall is attempted when enabled
memoranexus-aider -m "add retry logic"  # one-shot; recall uses the message
memoranexus-aider src/app.py            # any aider args
```

通过 `MEMORANEXUS_API_URL=http://localhost:8888` 连接自己维护的服务；需要避免同名仓库混用时，可设置 `MEMORANEXUS_AIDER_BANK_ID`，但显式 ID 也会被转小写并规范化，仍可能发生碰撞；请核对最终 ID，并在服务端实施访问控制。切换服务地址不会自动清除 Aider 配置或 `MEMORANEXUS_API_KEY` 中的旧令牌，连接其他服务前请检查全部凭据来源。完整配置见[集成源码和 README](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/aider)。
