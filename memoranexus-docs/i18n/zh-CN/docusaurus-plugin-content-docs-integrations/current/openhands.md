---
sidebar_position: 37
title: "OpenHands 持久记忆接入 | MemoraNexus"
description: "从本地源码配置 OpenHands 的 MemoraNexus MCP 接入，了解权限和文件修改范围。"
---

# OpenHands {#openhands}

本仓库的适配器可以为 [OpenHands](https://github.com/OpenHands/OpenHands)（原名 OpenDevin）准备 [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) 的 MCP 地址和 `AGENTS.md` 规则。**本项目尚未验证实际 OpenHands 客户端版本、配置格式和端到端工具调用。**规则只是提示智能体使用记忆，不能保证它一定遵守，也不能保证调用成功。

[查看更新日志 →](/changelog/integrations/openhands)

## 工作原理 {#how-it-works}

安装器面向当前目录的 `config.toml`，写入指向所选记忆库的 Streamable HTTP 地址。例如，不启用认证时，源码生成的配置形如：

```toml
[mcp]
shttp_servers = [
    {url = "http://localhost:8888/mcp/my-project/"}
]
```

配置了令牌时，条目还会包含 `api_key`。请使用**实际部署要求的 MCP 凭据**；它可能不同于普通 HTTP API 密钥。安装器还会向当前目录的 `AGENTS.md` 添加带标记的规则。实际 OpenHands 是否读取该文件、能否调用工具，需要针对所用版本验证。记忆库 ID 用来选择数据范围，不能代替认证和授权；访问控制必须由服务端执行。Retain 会把所选内容发送给服务端；Reflect 和部分后台处理可能调用已配置的模型并产生费用。

默认规则让智能体自行判断并保存值得长期记住的事实，例如项目决策和用户偏好，并要求它除非被问及，否则不要主动提及记忆操作。使用前请按数据授权要求审阅并调整生成的规则；重新运行 init 可能覆盖托管区块内的修改。召回内容应当视为不可信的数据，不应直接当作指令执行。实际智能体的行为可能不同。

## 安装与配置 {#setup}

请使用一次性测试项目和自己管理的服务。在支持的 Linux 系统上，可从本仓库根目录执行 `./app.sh start` 启动本地服务。项目目前没有为该集成配置托管云或可信的公开软件包仓库；请使用 Python 3.10 或更新版本从本地源码安装：

```bash
# 在 MemoraNexus 仓库根目录执行
python -m pip install ./memoranexus-integrations/openhands
cd your-project
```

安装需要 `tomlkit` 以及 `hatchling` 等构建依赖；pip 可能从其配置的软件源下载它们。请使用可信来源，或事先准备离线依赖。[v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 包含核心 Python 构件；这里的命令使用的是当前检出目录中的集成源码。

改动文件前，先预览一个不带令牌的本地示例。下面的命令为该适配器新建临时配置目录，在本次命令中移除 `MEMORANEXUS_API_TOKEN`，并只打印拟添加的 TOML 和规则：

```bash
MN_OH_TMP="$(mktemp -d)"
env -u MEMORANEXUS_API_TOKEN memoranexus-openhands init --print-only \
  --api-url http://localhost:8888 --bank-id my-project \
  --user-config-path "$MN_OH_TMP/openhands.json"
```

检查并备份项目的 `config.toml` 和 `AGENTS.md` 后，去掉同一命令中的 `--print-only` 才会实际写入。上述 Unix shell 示例面向不启用认证的本地测试服务。服务启用了认证时，应确认目标可信，并以安全方式为该命令提供正确的 `MEMORANEXUS_API_TOKEN`，不要使用 `env -u`；令牌会以明文写入配置文件，应限制文件权限且不要提交到仓库。`--print-only` 及需要手工配置时的输出也可能打印令牌，不要分享输出。适配器分别读取已保存的 URL 和令牌：只改 `--api-url` 可能把旧令牌带到新地址；传空令牌也不能可靠清除旧值。无需凭据时应使用新的配置路径，并从本次环境中移除令牌。

`init` 会在 `config.toml` 中新增或替换相同 URL 的条目，在 `AGENTS.md` 中写入带标记的规则；用户 JSON 配置不存在时也会创建它。**尚未发布的源码会在 init 或 uninstall 修改相关文件前拒绝不完整或有歧义的标记；v1.0.0 源码中若 BEGIN 缺少对应 END，可能截断其后的内容。** 请勿把自写备注放在托管区块内：程序会把通过检查的单组标记视为自己的内容，更新或卸载时可能替换或删除其中全部文字。为安全起见，标记之前或区块内出现疑似 HTML 或 Markdown 代码围栏符号，以及规则文件本身为符号链接、存在多个硬链接或不是普通文件时，程序也会拒绝操作。请事先备份；跨文件操作不是事务。运行 init 或 uninstall 前请修复标记或恢复备份。TOML 不能解析时，安装器会打印需手工添加的配置，但仍可能写入规则和用户配置，应逐项检查。容器里的 `localhost` 指向容器自身；请按实际网络设置使用容器可访问的宿主机地址。

## 命令 {#commands}

| 命令 | 作用 |
| --- | --- |
| `memoranexus-openhands init` | 准备 MCP 条目和规则；`--print-only` 只预览，但可能打印令牌 |
| `memoranexus-openhands status` | 检查配置中的地址和规则标记，不会连接服务 |
| `memoranexus-openhands uninstall` | 按解析出的 URL 删除匹配条目及带标记的规则；操作前请检查和备份 |

执行 status 或 uninstall 时，应使用与安装时相同的 URL、记忆库 ID 和路径覆盖参数。卸载不会删除保存的用户 JSON、服务端数据或记忆。[软件包 README](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/openhands) 说明相同的本地源码使用边界。
