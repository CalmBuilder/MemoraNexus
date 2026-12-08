---
sidebar_position: 36
title: "Continue 接入 MemoraNexus 持久记忆"
description: "通过 HTTP 上下文适配器按需召回记忆，或为支持 MCP 的智能体配置记忆工具。"
---

> **软件包与部署：** [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 提供部分 Python wheel 和源码包；本项目尚未配置公开 PyPI、npm 或托管云。以下包管理命令需要可信的软件源或本地构建产物。支持的 Linux 环境可从源码目录运行 `./app.sh start`。

> **API 令牌示例：** 只有服务启用了认证时，才需要将 `YOUR_API_TOKEN` 换成服务管理员提供的令牌。默认本地服务没有账户认证；不要把真实令牌提交到仓库。

# Continue {#continue}

本集成为 [Continue.dev](https://continue.dev) 提供一个连接 [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) 的 HTTP 上下文适配器，也提供 MCP 配置和规则示例。是否加载上下文、调用工具及成功写入，取决于 Continue 版本、模型和服务配置。

:::warning 验证与数据范围
本页依据当前源码整理，尚未完成真实 Continue、服务与模型的端到端验证。请使用一次性测试库和合成数据；模型调用可能产生费用。库 ID 和标签不是身份认证或授权。
:::

[查看更新日志](/changelog/integrations/continue)

## 工作方式 {#how-it-works}

- **HTTP 上下文适配器：** 接到请求时，优先使用 `query`，为空时使用 `fullInput`；两者均为空则返回空列表。找到结果后，适配器将召回内容组织成上下文项。实际界面如何触发取决于 Continue 版本。
- **MCP 与规则：** 示例配置可向兼容的智能体提供 `retain`、`recall`、`reflect` 工具，并用规则提示何时调用。规则不能保证模型一定执行或成功。

适配器优先接受请求中的 `options.bankId` 或 `options.bank_id`，否则使用配置的默认库；`workspacePath` 不会自动决定访问权限。服务端必须独立验证身份并限制允许访问的库。召回内容应作为不可信输入处理。

## 安装与配置 {#setup}

以下安装命令是历史示例，须先确认可信软件源实际提供该包及相应版本：

```bash
pip install memoranexus-continue
```

配置服务和一次性测试库后运行适配器。令牌仅在目标服务要求认证时设置；命令中的值只是占位符：

```bash
export MEMORANEXUS_API_URL=http://localhost:8888
export MEMORANEXUS_API_KEY=YOUR_API_TOKEN
export MEMORANEXUS_CONTINUE_BANK_ID=my-project
memoranexus-continue            # serves on 127.0.0.1:8123
```

然后按照所用 Continue 版本支持的方式配置 HTTP 上下文提供方；以下是历史格式示例：

```yaml
context:
  - provider: http
    params:
      url: "http://127.0.0.1:8123/"
      title: memoranexus
      displayTitle: MemoraNexus
      description: Recall long-term memory from MemoraNexus
```

上面导出的 `MEMORANEXUS_API_URL` 指向自己维护的服务。地址和密钥分别解析；切换地址前请确认 `MEMORANEXUS_API_KEY` 属于目标服务。

适配器默认监听 `127.0.0.1:8123`，自身处理请求时没有单独的用户认证，并允许请求指定库 ID。即使只监听本机，能够访问该端口的其他进程也能使用适配器配置的上游凭据并选择记忆库；共用机器时应限制访问。若改为可被其他机器访问的地址，必须另行保护网络、认证及服务端权限；不要把未保护的适配器暴露到公网。

尚未发布的源码只在目标地址与 `MEMORANEXUS_API_URL`（未设置时为本地默认地址）一致时继承环境密钥。如果用 `--api-url` 指向其他服务，请将地址和密钥一起设置到环境中，或在程序调用 `configure(...)` 时一起传入地址和 `api_key`。显式传入 `api_key=""` 可禁用环境密钥。项目 v1.0.0 源码中的适配器尚无此保护，切换地址前请清除旧密钥或设置目标服务的正确凭据。

## 可选：MCP 与规则 {#automatic-recall-optional}

如所用 Continue 版本支持 MCP，可参考集成目录中的 [`examples/.continue/`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/continue/examples/.continue) 配置和规则，按实际 MCP 认证方式调整。运行前检查规则是否符合数据授权要求，测试后检查工具调用、目标库和操作结果。

## 限制 {#limitation}

适配器只在收到有效查询时尝试召回；它不会自行保证每条消息都保存或召回。MCP 规则同样依赖智能体和实际服务行为，请在隔离环境中验证。
