---
sidebar_position: 7
title: "Devin Desktop 持久记忆接入 | MemoraNexus"
description: "从本地源码配置 Devin Desktop 集成，了解文件、凭据和记忆库选择的边界。"
---

# Devin Desktop {#devin-desktop}

本仓库提供一个适配器，尝试通过 MCP 将 [Devin Desktop](https://devin.ai) 的 Cascade／Devin Local 配置接入 [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus)。**本项目尚未验证实际桌面客户端、支持的版本和端到端接入。**规则只是提示智能体使用记忆，不能保证它一定调用工具，也不能保证调用成功。

:::note
源码会尝试使用旧的 `.codeium` 路径，以及 `.devin` 和 Devin Local 路径。请先确认所安装客户端实际支持哪种配置；文件存在不代表客户端一定兼容。
:::

[查看更新日志 →](/changelog/integrations/devin-desktop)

## 工作原理 {#how-it-works}

安装器准备一个以 `/mcp/` 结尾的多库 MCP 地址，并通过 `X-Bank-Id` 指定默认的全局库；项目规则和全局规则再提示智能体传入相应的 `bank_id`。源码会尝试写入两个 Cascade MCP 路径：`~/.codeium/windsurf/mcp_config.json` 和 `~/.codeium/mcp_config.json`；也会尝试写入 Devin Local 的 `~/.config/devin/config.json`（Windows 上为 `%APPDATA%\devin\config.json`）。另外还会配置规则，并在未关闭时配置两个客户端的 hooks。

默认全局库为 `devin-desktop`。项目库默认依次根据 Git `origin` 路径、仓库目录或当前目录推导，也可以使用 `--bank-id` 指定。不同远程地址可能生成相同的名称；无法得到可用名称时可能退回全局库。这些名称用于选择数据，**不能代替身份认证、访问授权或租户隔离**；必须由服务端执行访问控制，并明确选择测试库。使用相同全局库的项目会共享其中内容。Retain 可能把项目或用户信息发送到配置的服务；Reflect 和部分处理可能调用模型并产生费用。

默认规则让智能体自行判断哪些长期事实需要保存；全局规则包含用户偏好、编码风格和身份信息，这些信息可能被保存并供多个项目使用。使用前请按数据授权要求审阅并调整生成的规则；重新运行 init 可能覆盖安装器管理的规则。召回内容应当视为不可信的数据，不应直接当作指令执行。规则只是对智能体的提示，不能保证其实际行为。

## 安装与配置 {#setup}

请使用隔离的测试项目和自己管理的服务。在支持的 Linux 系统上，可从 MemoraNexus 仓库根目录运行 `./app.sh start` 启动本地服务。项目目前没有为该集成配置托管云或可信的公开软件包仓库；请使用 Python 3.10 或更新版本从本地源码安装：

```bash
# 在 MemoraNexus 仓库根目录执行
python -m pip install ./memoranexus-integrations/devin-desktop
cd your-project
```

构建需要 `hatchling` 等依赖；pip 可能从其配置的软件源下载。请使用可信来源，或事先准备离线依赖。[v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 包含核心 Python 构件；这里使用的是当前检出目录中的集成源码。

先用全新的用户配置路径预览一个不带认证的本地测试配置。示例显式指定测试库，并关闭安装器管理的 hooks：

```bash
MN_DEVIN_TMP="$(mktemp -d)"
env -u MEMORANEXUS_API_TOKEN memoranexus-devin-desktop init --print-only \
  --api-url http://localhost:8888 --bank-id my-project --global-bank my-global \
  --no-hooks --user-config-path "$MN_DEVIN_TMP/devin-desktop.json"
```

`--print-only` 不会写入目标文件，但可能打印已配置的令牌。上述 Unix shell 示例适用于不启用认证的本地测试服务；需要认证时，请确认目标可信，并以安全方式提供正确的 **MCP 凭据**，不要使用 `env -u`。适配器会将令牌以明文写入 JSON／配置文件，预览或手工配置输出也可能暴露令牌；请限制文件权限，不要提交或分享。已保存的 URL 和令牌分别解析，因此只改 `--api-url` 可能把旧令牌带到新地址，传空令牌也不能可靠清除旧值。无需凭据时应使用新的配置路径，并从本次环境中移除令牌。

实际写入前请检查并备份所有目标文件，确认后再从同一命令中去掉 `--print-only`。源码可能写入两个 Cascade MCP 配置、`./.devin/rules/memoranexus.md`、Cascade 全局规则及 hooks、Devin Local 配置与全局 `AGENTS.md`、项目 `AGENTS.md` 和用户 JSON。它可能替换同名的 `memoranexus` MCP 条目。尚未发布的源码只有在专用项目规则文件的全部内容匹配可识别的生成模板时，才会自动更新或删除它；如果文件有用户修改或属于无法识别的旧模板，init 或 uninstall 会停止并要求人工检查。v1.0.0 源码可能直接覆盖同名项目规则文件，而不会确认归属。某个 JSON 无法解析时可能要求手工处理，但其他文件仍可能被修改。**尚未发布的源码会在 init 或 uninstall 修改相关文件前拒绝不完整或有歧义的标记；v1.0.0 源码中若 BEGIN 缺少对应 END，可能截断其后的内容。** 请勿把自写备注放在托管区块内：程序会把通过检查的单组标记视为自己的内容，更新或卸载时可能替换或删除其中全部文字。为安全起见，标记之前或区块内出现疑似 HTML 或 Markdown 代码围栏符号，以及规则文件本身为符号链接、存在多个硬链接或不是普通文件时，程序也会拒绝操作。请事先备份；跨文件操作不是事务。 对 Devin，出现在生成规则里的项目库或全局库 ID 如果包含类似 `<team>` 的内容，或者反引号使生成的专用规则无法识别，也会在修改配置前被拒绝；请改用能通过这些检查的库 ID。操作前请修复标记或恢复备份。安装器还会添加 Devin Local 的 `mcp__memoranexus__*` 自动批准规则，请结合实际客户端检查其权限。

在当前源码中，`--bank-id` 会影响生成的项目规则，但 Devin Local 的 SessionStart 和 Stop hooks 会根据 `DEVIN_PROJECT_DIR` 与 Git 重新推导项目库，可能选到另一个库。示例使用 `--no-hooks` 避免这项不一致；实际应用时它也会移除安装器管理的 hooks 和 Cascade 可见性 hook，但不会阻止智能体根据文字规则调用工具。`--no-global-bank` 会移除带标记的全局规则块，但不会提供访问授权，也不会移除全局 `X-Bank-Id` 默认值；使用前请确认影响。如果 Git 远程地址包含凭据，普通 init 输出可能打印完整地址；请使用不含凭据的远程地址，或显式传入 `--bank-id`。

## 命令 {#commands}

| 命令 | 作用 |
| --- | --- |
| `memoranexus-devin-desktop init` | 准备两个客户端的配置；`--print-only` 只预览，但可能打印令牌 |
| `memoranexus-devin-desktop status` | 检查本地标记和配置条目，不验证连接、权限或真实工具调用 |
| `memoranexus-devin-desktop uninstall` | 移除两个客户端中匹配的配置、hooks 和规则；操作前请检查并备份 |

尚未发布的安装器在专用项目规则文件完整匹配可识别模板时，可能删除整个文件；用户手写的完全相同文件无法区分，因此仍需备份。v1.0.0 源码只要发现安装器标记就可能删除整个文件。卸载不会删除保存的用户 JSON 或服务端记忆。[软件包 README](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/devin-desktop) 说明相同边界。

## 说明 {#note}

Cascade 是否遵循规则取决于客户端。Devin Local hooks 是独立代码路径，不能证明记忆已成功读取或保存；hooks 可能不可用、失败，或按上文所述选到不同的库。请用非敏感测试数据验证客户端版本、服务端权限、目标库和实际工具结果。
