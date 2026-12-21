---
sidebar_position: 6
title: "编码智能体"
description: "编码智能体通用记忆插件：根据 Git 历史和会话为每个仓库构建记忆库，并在工作时提供相关上下文。"
---

{/* GENERATED from memoranexus-integrations/coding-agents/README.md — edit that file, then run
    node memoranexus-docs/scripts/sync-coding-agents-doc.mjs */}

import useBaseUrl from '@docusaurus/useBaseUrl';
import Figure from '@site/src/components/Figure';
import codingAgents from '@site/figures/coding-agents.json';
import CodingAgentsChart from '@site/src/components/CodingAgentsChart';

> **软件包来源：** [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 已提供 Python 和 CLI 工件。本项目尚未配置可信的公共 npm 或 PyPI 仓库；本页的包管理器命令需要使用自行配置的可信索引，或本地构建的软件包及其依赖，不会自动获取 GitHub Release 工件。受支持的 Linux 系统可在源码目录执行 `./app.sh start`；各项集成需分别验证。

> **部署说明：** 项目尚未配置托管云、注册页面、公共软件包仓库或托管推理服务。文中的云服务注册、定价、托管 API 密钥和发布说明属于未经本项目验证的历史内容；请使用自己运营的服务和凭据。

长期项目记忆可供**编码智能体**使用，由 [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) 提供。一个软件包支持多个智能体：共享 Reflect 和上下文注入核心，每个智能体有独立的接入入口（**Claude Code**、**Codex CLI**、**DeepAgents Dcode**、**opencode**、**opencode 2**、**Kilo CLI**、**Cursor CLI**、**GitHub Copilot CLI**、**Grok Build**、**Qwen Code**、**Kimi Code**、**Factory Droid**、**ZCode**、**TraeCode**、**Antigravity CLI**、**Devin CLI**、**Cline CLI**、**pi**、**Prime Agent**、**DeepSeek Harness**、**WorkBuddy**、**CodeBuddy**）。无需单独运行导入命令：工作期间，仓库的 Git 历史和对话会在后台写入对应的记忆库。

项目中一些决策没有体现在代码里，例如舍入规则、重试允许列表和冲突处理规则，却可能出现在提交记录或历史对话中。插件会在智能体开始工作时提供这些上下文，并维护一组可供后续会话使用的**页面**，如架构、惯例和进行中的事项。

智能体使用 `memoranexus_search_pages`、`memoranexus_list_pages` 和 `memoranexus_read_page` 读取页面。旧名称分别为 `memoranexus_search_knowledge_pages`、`memoranexus_list_knowledge_pages` 和 `memoranexus_read_knowledge_page`；如果智能体权限设置引用了旧名称，需要更新权限规则。

<Figure doc={codingAgents} />

[查看更新日志 →](/changelog/integrations/coding-agents)

## 历史基准参考 {#does-it-work}

> **数据来源：** 本节图表和数字来自上游项目的历史测试，测试对象是上游实现，并非 MemoraNexus 的实测结果。请勿将其作为当前部署的性能承诺。

[AMB 的 sdebench](https://agentmemorybenchmark.ai/dataset/sdebench) 对编码智能体在 61 个真实仓库任务中的表现进行比较，每个任务在有、无记忆的条件下分别运行 3 次。历史结果中，每次运行解决了其中的 60 至 61 个任务；下表关注用户纠正次数和 token 成本。

<CodingAgentsChart title="AMB · sdebench" />

| 智能体 | 用户纠正次数 / 任务 | 成本 / 任务 |
| --- | --- | --- |
| Claude Code | 0.85 → **0.36** | $0.445 → **$0.338** |
| Codex CLI | 1.34 → **0.47** | $0.577 → **$0.276** |
| opencode | 1.20 → **0.80** | $0.634 → **$0.553** |

表中的箭头表示无记忆到使用上游记忆方案，数值为 3 次运行的平均值；纠正次数沿用 AMB 图表上的标签，成本根据同一组运行数据计算。上游文章认为，提前提供项目决策可以减少智能体猜错后被用户纠正和重做的次数；实际效果取决于任务、模型和部署配置，应自行验证。


## 安装 {#install}

```bash
npx @memoranexus/coding-agents install all          # every detected agent, wired natively
npx @memoranexus/coding-agents install claude-code  # or just one
npx @memoranexus/coding-agents uninstall all        # removes exactly what install added
npx @memoranexus/coding-agents update               # refresh the runtime only, no rewiring
npx @memoranexus/coding-agents stats                # how often each agent uses MemoraNexus
```

`install` 必须指定安装目标：`all` 或一个及以上的智能体名称。只运行 `npx @memoranexus/coding-agents install` 时，命令会列出可选项，不会改动配置。要重新接入并更新运行时，也可以再次执行相同的 `install` 命令。

默认启用 `autoUpdate`：每天首次启动会话时检查 npm，并在后台准备较新的运行时；设为 `false` 可固定现有版本。自动更新只替换通过 `npx` 安装的运行时，不会自动替换 `npm i -g`、项目依赖或本地源码目录中的副本。手动执行 `update` 或 `install` 则会将已发布版本重新写入运行时目录，即使现有版本来自本地构建。`update` 只刷新各智能体共用的运行时，不修改宿主配置；新版本添加了钩子入口或需要接入新的智能体时，应重新运行 `install`。

在交互式终端中，安装程序会询问记忆服务的位置：自行运行的服务（默认）、明确配置 URL 和 token 的 `cloud` 模式，或本机守护进程。脚本中可传入 `--server cloud|self-hosted|daemon`，非交互场景也可设置 `MEMORANEXUS_API_URL`。如果没有明确提供、保留或迁移服务地址，也没有选择守护进程，记忆功能保持禁用。项目尚未配置托管云服务。

### 已有名为 `memoranexus` 的服务器？ {#already-have-a-server-called-memoranexus}

每个智能体维护一份以名称区分的 MCP 服务列表；插件默认将自己的服务注册为 `memoranexus`。如果这个名称已被其他服务使用，安装会停止并保留原配置。可指定另一个名称：

```bash
npx @memoranexus/coding-agents install all --mcp-name memoranexus-code
```

该名称保存为 `~/.memoranexus/coding-agent.json` 中的 `mcpServerName`，以后安装和卸载无需再次传参。使用其他名称重新安装会把本插件的服务迁移到新名称；卸载只删除本插件写入的服务。工具自身的名称（如 `memoranexus_search_pages`）不变，智能体添加的前缀会随服务名称变化，例如 Claude Code 中的 `mcp__memoranexus-code__memoranexus_search_pages`。Dcode 将服务内置于插件，并使用插件名称作为前缀，因此不会发生同名冲突，该参数对它也不起作用。

### 按智能体安装 {#per-agent}

全局安装软件包后，使用相同的 `install` 命令并指定相应智能体名称。

#### <img src={useBaseUrl("/img/harness/claude-code.png")} alt="" width="20" height="20" /> Claude Code {#-claude-code}

```bash
npx @memoranexus/coding-agents install claude-code
```

在 `~/.claude/settings.json` 中注册 3 个钩子，通过 `claude mcp add` 注册用户级 MCP 服务，并安装配套 skill。

#### <img src={useBaseUrl("/img/harness/codex.svg")} alt="" width="20" height="20" /> Codex CLI {#-codex-cli}

```bash
npx @memoranexus/coding-agents install codex
```

在 `~/.codex/hooks.json` 中注册 3 个钩子，在 `config.toml` 中写入 `[mcp_servers]`，并要求 `codex_hooks = true`。

#### <img src={useBaseUrl("/img/harness/dcode.svg")} alt="" width="20" height="20" /> DeepAgents Dcode {#-deepagents-dcode}

```bash
npx @memoranexus/coding-agents install dcode
```

安装器将本包注册为 Dcode 的本地插件市场，再调用 Dcode 自带的 `plugin install`。本包是原生 Agent Plugin：根目录 `plugin.json` 提供共享 skill、Hooks V2 的 `SessionStart`、`UserPromptSubmit`、`Stop` 生命周期和带命名空间的 `memoranexus_*` MCP 服务。在 Dcode 插件管理器中启用即可，不需要修改 Dcode 配置的补丁或兼容桥。

Dcode 为 MCP 工具加上插件命名空间，因此工具显示为 `plugin__memoranexus-coding-…__memoranexus_…`，智能体从工具指南中识别它们。无头模式（`dcode -n`）允许只读工具，但两个写入工具 `memoranexus_ingest_document`、`memoranexus_capture_initiative` 需要无法在无头界面确认的授权；要导入文档或记录事项，请使用交互式 TUI。Dcode 也不会执行一次性代码库调查：调查只在当前智能体自己的 CLI 中运行，目前只有 Claude Code、Codex、Antigravity 和 opencode v1 有无头只读方案。

#### <img src={useBaseUrl("/img/harness/opencode.png")} alt="" width="20" height="20" /> opencode {#-opencode}

```bash
npx @memoranexus/coding-agents install opencode
```

向 `~/.config/opencode/opencode.json` 添加插件项，使用原生工具，无需 MCP。

#### <img src={useBaseUrl("/img/harness/opencode.png")} alt="" width="20" height="20" /> opencode 2 {#-opencode-2}

```bash
npx @memoranexus/coding-agents install opencode2
```

opencode v2（`npm @opencode/cli`）在 `opencode` 之外提供 `opencode2` 可执行别名，并重写了插件 API，因此作为独立接入端处理。两个版本共享 `~/.config/opencode/opencode.json` 和同一个插件注册项，各自从注册路径加载自己的入口；v1 看到 v2 的 `plugins` 键会拒绝整个配置。安装或卸载任一版本都会添加或移除这个共享条目。

与 v1 相比，v2 插件不能定义调查所需的只读智能体，因此没有一次性代码库调查，且初始化提示写入插件日志而不是 TUI 通知。Recall、注入、原生 `memoranexus_*` 工具和会话写回相同。配套 skill 的内容也相同，但通过 v2 的 skill API 在内存中注册，不复制到其他智能体的 skill 目录。

#### <img src={useBaseUrl("/img/harness/kilo.svg")} alt="" width="20" height="20" /> Kilo CLI {#-kilo-cli}

```bash
npx @memoranexus/coding-agents install kilo
```

向 `~/.config/kilo/kilo.json[c]` 添加插件项。

#### <img src={useBaseUrl("/img/harness/cursor-cli.svg")} alt="" width="20" height="20" /> Cursor CLI {#-cursor-cli}

```bash
npx @memoranexus/coding-agents install cursor-cli
```

在 `~/.cursor/hooks.json` 和 `~/.cursor/mcp.json` 中配置钩子及 MCP，并安装配套 skill。

#### <img src={useBaseUrl("/img/harness/copilot-cli.svg")} alt="" width="20" height="20" /> GitHub Copilot CLI {#-github-copilot-cli}

```bash
npx @memoranexus/coding-agents install copilot-cli
```

在 `~/.copilot/hooks/`、`mcp-config.json` 中配置钩子和 MCP，并安装配套 skill。

#### <img src={useBaseUrl("/img/harness/grok-build.svg")} alt="" width="20" height="20" /> Grok Build {#-grok-build}

```bash
npx @memoranexus/coding-agents install grok-build
```

在 `~/.grok/hooks/memoranexus.json` 中配置原生钩子，在 `~/.grok/config.toml` 中配置 MCP，并安装配套 skill。Grok 也会读取 `~/.claude/settings.json` 中的 Claude Code 钩子；这些钩子在 Grok 内保持静默，因此同时接入两个宿主时，每个 Grok 会话只记录一次。Grok 只通过工具钩子向模型传递钩子上下文，因此每次提示后的第一次工具调用结果会携带会话和提示上下文（`PostToolUse`）。

#### <img src={useBaseUrl("/img/harness/qwen-code.svg")} alt="" width="20" height="20" /> Qwen Code {#-qwen-code}

```bash
npx @memoranexus/coding-agents install qwen-code
```

在 `~/.qwen/settings.json` 中配置原生钩子，并安装 MCP 和配套 skill。

> Qwen 的钩子 `timeout` 单位为**毫秒**，安装值为 `30000/30000/60000`，与其他受支持的智能体不同。只有真正提交提示时才执行 Recall；`UserPromptSubmit` 也会在工具结果续接时触发，因此交互会话每个提示只召回一次。无头模式（`qwen -p`）、`serve`、SDK 和 ACP 会话会初始化及写入记忆，但不会执行 Recall。

#### <img src={useBaseUrl("/img/harness/kimi-code.svg")} alt="" width="20" height="20" /> Kimi Code {#-kimi-code}

```bash
npx @memoranexus/coding-agents install kimi-code
```

在 `~/.kimi-code/config.toml` 中配置原生钩子，在 `~/.kimi-code/mcp.json` 中配置 MCP，并安装配套 skill。设置 `$KIMI_CODE_HOME` 时，钩子和 MCP 路径改用该目录。

> Kimi 的 SessionStart 钩子无法触达模型，因此会话简报不会在此时显示；召回记忆会在首次提示时作为 `<hook_result>` 块提供。写回包含会话目录下各智能体 `wire.jsonl` 中的记录，包括子智能体。

#### <img src={useBaseUrl("/img/harness/factory-droid.svg")} alt="" width="20" height="20" /> Factory Droid {#-factory-droid}

```bash
npx @memoranexus/coding-agents install factory-droid
```

在用户级 `~/.factory/hooks.json` 中注册 4 个钩子，包括可安全处理取消的 `Notification` 写回；在 `~/.factory/mcp.json` 的 `mcpServers.memoranexus` 下注册 stdio MCP，并在 `~/.factory/skills` 安装配套 skill。安装器只修改 JSON，不调用 Droid CLI，也不会覆盖用户自行管理的同名 MCP 服务。Droid 的钩子协议与 Claude Code 一致（输入 `session_id`、`transcript_path`、`cwd`，输出 `hookSpecificOutput.additionalContext`），Recall 和注入共用该协议。Droid 在取消一轮后不发送 `Stop`，因此写回还会处理取消通知。

#### <img src={useBaseUrl("/img/harness/zcode.svg")} alt="" width="20" height="20" /> ZCode {#-zcode}

```bash
npx @memoranexus/coding-agents install zcode
```

在 ZCode 自身的 CLI 配置 `~/.zcode/cli/config.json` 中注册 3 个钩子，以及 `mcp.servers.memoranexus` 下的 stdio MCP 服务；即使 ZCode 内置 Claude Code 运行时并使用其钩子协议，也不会修改真实的 Claude Code 配置。配套 skill 位于 `~/.zcode/skills`。ZCode 默认禁用配置钩子，安装器会将 `hooks.enabled` 设为 `true`；卸载后若钩子块中没有其他注册项，会移除整个块。它不会修改并非本插件写入的同名 MCP 服务。

> ZCode 的 `timeoutMs` 单位为**毫秒**，安装值为 `30000/30000/60000`。`hooks.maxOutputBytes` 限制钩子输出，超限时包括注入内容在内的输出会被丢弃；只有用户未设置时，安装器才将其设为 `32768`。
>
> ZCode 不保存可持久读取的会话记录：`Stop` 仅提供回复及一个仅含助手内容、钩子返回后即删除的临时文件，也不包含用户提示。因此插件会自行记录提示和回复，并逐轮追加到同一个会话文档。由于磁盘上没有可回填的旧历史，ZCode 不支持 `--import-conversations`。

#### <img src={useBaseUrl("/img/harness/traecode.png")} alt="" width="20" height="20" /> TraeCode {#-traecode}

```bash
npx @memoranexus/coding-agents install traecode
```

在 TraeCode 用户级 `hooks.json` 中注册 3 个钩子，在同一配置目录的 `skills/` 安装 skill，并在 `sandbox.json` 中添加两项 `filesystem.readWrite` 规则：一项允许写入 `~/.memoranexus`，否则沙箱会阻止写入而钩子可能静默返回成功；另一项允许写入窗口存储数据库目录 `<userData>/User/workspaceStorage`，供 SessionStart 初始化工作区 MCP 开关。网络默认允许。中文版使用 `~/.trae-cn` 和 “Trae CN”，国际版使用 `~/.trae` 和 “Trae”；安装器检测已有版本目录，不存在时默认中文名称，只修改 JSON，不调用 CLI。TraeCode 使用 Claude Code 钩子协议，Recall 和注入的行为一致；事件映射位于顶层 `hooks`，宿主写入的 `version` 会保留。

MCP 按仓库而非用户级注册：Trae 使用 Electron 进程的工作目录启动用户级服务，可能因 `optInOnly` 禁用或解析到用户主目录的库。安装器为 `mapPathToBank` 中获准的仓库在 `<repo>/.trae/mcp.json` 注册 `mcpServers.memoranexus` stdio 服务，并用 `MEMORANEXUS_MCP_PROJECT_CWD` 固定仓库；同时移除 `<userData>/User/mcp.json` 中遗留的旧用户级条目并设置工作区开关。SessionStart 每次会话会检查并仅在缺失或过期时补写；仓库配置采用合并方式，仓库有 `.gitignore` 时会忽略该机器专用路径。不属于本插件的同名服务不会被修改。

Trae 只有在全局 `trae.mcp.enableWorkspaceMcp` 打开后才读取仓库配置，该开关默认关闭。交互式安装会询问，非交互式安装传入 `--enable-workspace-mcp`；设置后需重启 Trae 窗口。若拒绝或设置文件含注释，安装器会提示手动操作。注册和开关在下次窗口生效；首次会话后重新加载才能看到 MCP 工具。安装后新加入 `mapPathToBank` 的仓库需再次运行 `install traecode`；如果 MCP 面板仍显示禁用，需在那里手动启用一次。

> 安装后还需在 TraeCode Settings > Hooks 手动启用钩子；若之前拒绝工作区 MCP，可在设置中搜索 `enableWorkspaceMcp` 后启用。
>
> TraeCode 会话保存在加密本地数据库或云端，没有可读取的历史记录。插件会像 ZCode 一样自行记录用户提示，并通过 `Stop` 的 `last_assistant_message` 保存回复，因此不支持 `--import-conversations` 回填旧历史。

#### <img src={useBaseUrl("/img/harness/antigravity-cli.png")} alt="" width="20" height="20" /> Antigravity CLI {#-antigravity-cli}

```bash
npx @memoranexus/coding-agents install agy
```

配置生命周期钩子、MCP 和 `MemoraNexus · <bank>` 状态栏。

#### <img src={useBaseUrl("/img/harness/devin-cli.svg")} alt="" width="20" height="20" /> Devin CLI {#-devin-cli}

```bash
npx @memoranexus/coding-agents install devin-cli
```

在 `~/.config/devin/config.json` 中配置钩子与 MCP。需要 Node 22.5 或更新版本，原因见下方。

#### <img src={useBaseUrl("/img/harness/cline-cli.svg")} alt="" width="20" height="20" /> Cline CLI {#-cline-cli}

```bash
npx @memoranexus/coding-agents install cline-cli
```

通过 `cline plugin install` 安装原生插件，并配置 MCP 和配套 skill。

#### <img src={useBaseUrl("/img/harness/pi.svg")} alt="" width="20" height="20" /> pi {#-pi}

```bash
npx @memoranexus/coding-agents install pi
```

在 `~/.pi/agent/settings.json` 中添加扩展项，在 `~/.pi/agent/skills` 安装配套 skill；使用原生工具，无需 MCP。

这是唯一支持的安装方式，不支持 `pi install npm:@memoranexus/coding-agents`。Prime Agent 0.9 也读取软件包 `package.json` 的 `pi` 键，同一个键指向两个宿主会导致身份识别错误，因此本包不声明该键。

#### <img src={useBaseUrl("/img/harness/prime-agent.svg")} alt="" width="20" height="20" /> Prime Agent {#-prime-agent}

```bash
npx @memoranexus/coding-agents install prime-agent
```

需要 Prime Agent **0.10 或更新版本**（Rust 重写版），不再支持 0.9 及更早版本。0.10 移除了扩展系统且没有钩子，安装器会配置：

- 在 `~/.prime/agent/settings.json` 注册名为 `memoranexus` 的 MCP 服务。Prime 智能体通过 Python 调用工具，如 `await mcp.call_tool("memoranexus", "memoranexus_reflect", {...})`，首次调用时启动服务；服务运行期间也会保存会话记录。
- 在 `~/.prime/agent/AGENTS.md` 或已有的全局 `CLAUDE.md` 中加入简短规则，要求智能体在每个任务开始时调用 `memoranexus_reflect`。由于没有钩子，是否执行取决于模型是否遵循该规则。
- 在 `~/.prime/agent/skills` 安装配套 skill。

如果会话从未调用 MemoraNexus 工具，MCP 服务不会启动，会话也不会被保存。在仓库内运行 `install prime-agent --import-conversations` 可从 Prime 的会话文件回填。对于旧 0.9 安装，重新安装会移除 0.10 已忽略的 `extensions` 项；卸载会删除上述三项。pi 和 Prime Agent 默认按仓库共享 `coding-agent::{gitProject}` 记忆库，并在写入文档时分别标记自己的智能体身份。

#### <img src={useBaseUrl("/img/harness/amp.svg")} alt="" width="20" height="20" /> Amp {#-amp}

在项目源码目录构建插件并运行本地安装器：

```bash
cd memoranexus-integrations/coding-agents
npm install
npm run build
node dist/installer.js install amp
```

安装后重新加载 Amp。插件按打开的工作区选择记忆库，未完成的会话写入会在下次启动时重试。

#### <img src={useBaseUrl("/img/harness/dsh.svg")} alt="" width="20" height="20" /> DeepSeek Harness {#-deepseek-harness}

```bash
npx @memoranexus/coding-agents install dsh
```

在 `$DSH_HOME/cordis.patch.yml`（默认目录 `~/.dsh`）中添加 Cordis 插件项，供所有 dsh profile 组合使用；使用原生工具，无需 MCP。一个 dsh 进程可服务多个仓库，因此每个会话按自己的工作区解析记忆库，而非按进程解析。dsh 0.2.2 中，只有工作区启用记忆的会话（不是子智能体）能看到 `memoranexus_*` 工具；0.2.3 alpha 会在所有会话中列出，但在未启用的工作区调用会返回记忆已关闭。dsh 没有供插件使用的通知渠道，所以初始化提示写入插件日志。

分叉会话只保存分叉后新增的轮次，继承部分已存在于父会话；面向模型的召回记忆、页面前言和 `memoranexus_*` 工具不受影响。也可以使用已发布软件包安装：`dsh plugin --profile web add @memoranexus/coding-agents`；软件包自带 profile patch，无需额外修改。两种安装方式都提供配套 skill；由宿主插件管理器安装时，由插件在首个会话自行安装 skill。

#### <img src={useBaseUrl("/img/harness/workbuddy.png")} alt="" width="20" height="20" /> WorkBuddy {#-workbuddy}

```bash
npx @memoranexus/coding-agents install workbuddy
```

在 `~/.workbuddy/settings.json` 注册 3 个钩子，在 `~/.workbuddy/mcp.json` 注册 stdio MCP，并在 `~/.workbuddy/skills` 安装 skill。WorkBuddy 是腾讯 AI 工作台，使用共享的 `@genie/agent-cli` 引擎，其钩子遵循 Claude Code 协议；主要区别是会话记录格式（`type:"message"` 记录的顶层包含 `role` 和 `content`），由插件读取器转换。

#### <img src={useBaseUrl("/img/harness/codebuddy.png")} alt="" width="20" height="20" /> CodeBuddy {#-codebuddy}

```bash
npx @memoranexus/coding-agents install codebuddy
```

在 `~/.codebuddy/settings.json` 注册 3 个钩子，在推荐文件 `~/.codebuddy/.mcp.json` 注册 stdio MCP，并在 `~/.codebuddy/skills` 安装 skill。安装器遵循 CodeBuddy 的回退顺序：如果已有旧版 `~/.codebuddy/mcp.json` 或 `~/.codebuddy.json`，会合并其中，而不是新增文件遮蔽它。CodeBuddy Code 与 WorkBuddy 使用相同的 `@genie/agent-cli` 引擎，因此复用其钩子运行时，区别是写入的根目录。

**CLI 和 IDE 都支持，但会话格式不同。** CLI 使用共享读取器能够解析的 WorkBuddy JSONL；IDE 的 Stop 钩子提供每个会话的目录 `CodeBuddyIDE/<uid>/history/<md5(workspace)>/<conversationId>/`，其中 `index.json` 是 `transcript_path`，正文位于下一级 `messages/<messageId>.json`。读取器按输入格式选择处理方式（`core/transcript-codebuddy-ide.ts`）。


卸载方式相同，例如 `npx @memoranexus/coding-agents uninstall claude-code`，也可以使用 `uninstall all`。

**Devin CLI 需要 Node 22.5 或更新版本。** 它的钩子只传递会话 ID，对话保存在 `~/.local/share/devin/cli/sessions.db`，读取依赖 Node 内置的 `node:sqlite`。安装 `devin-cli` 时会先检查版本，不满足时说明原因并拒绝安装，避免配置无法写入记忆的钩子。其他智能体可使用项目支持的任意 Node 版本。

`install` 将运行时复制到 `~/.memoranexus/coding-agents`，让各智能体的配置指向该位置，因此不依赖执行命令时所在的目录。重新运行安装命令会更新运行时，同时保持接入配置有效，让新会话使用新版本。

安装器将本地钩子及必要的 MCP 注册项合并进各宿主配置，保留已有内容；操作是幂等的，软件包移动后可重复运行。对已存在的文件，修改前会保存为 `<file>.memoranexus-backup`；`uninstall` 只移除插件自己写入的条目。

支持 skill 的宿主还会安装两个配套 skill（Claude Code 的目录为 `~/.claude/skills/`）：`memoranexus-coding-agent` 介绍记忆写入、可用工具及纠错等日常用法；`memoranexus-coding-agent-setup` 介绍安装、按仓库配置和调试。也可手动接入：

**opencode** 和 **opencode 2** 可直接在 `opencode.json` 中指向软件包目录：

```json
{ "plugin": ["/path/to/memoranexus-coding-agents"] }
```

同一个条目可供两个 CLI 使用：v1 通过 `package.json` 的 `main` 解析目录，v2 通过 `index.js` 解析，因此各自加载对应入口。

**Claude Code** 和 **Codex** 可通过本包安装器完成完整的三个钩子及 MCP 接入：`npx @memoranexus/coding-agents install claude-code` 或 `install codex`。包中的 `bin` 入口 `memoranexus-claude-hook`、`memoranexus-codex-hook` 和 `memoranexus-cursor-hook` 是仅注入 `UserPromptSubmit` 的单独入口，适合最小化手工配置。

添加智能体时：钩子型接入端需要编写 `HookSpec` 入口（参见 `src/cursor-hook.ts`），并在 `src/harness/registry.ts` 注册 `hookAdapter`；常驻插件需要完整实现 `HarnessAdapter`（`src/core/types.ts`，参见 `src/harness/opencode.ts`），非 opencode 分支的宿主也可直接将自己的插件 API 绑定到 `RuntimeCore`（参见 `src/cline.ts`、`src/dsh.ts`）。


## 从各智能体独立插件迁移 {#migrating-from-the-per-agent-plugins}

旧的各智能体独立集成和 Coding Agents 插件使用不同的配置与记忆库布局。修改现有设置前，请核对目标服务、记忆库、认证、保存设置与数据范围。本项目尚未配置可信的公开 npm 仓库；本页其他位置的 `npx` 示例需要可信仓库或自行构建的软件包及其依赖。

**服务地址只在符合条件时迁移。** 未提供 `--server`，且新配置既没有 `serverMode` 也没有 `apiUrl` 时，安装器会优先读取正在安装的智能体对应的 `~/.memoranexus/codex.json` 或 `~/.memoranexus/claude-code.json`，再回退到另一个已知文件。它将 `memoranexusApiUrl` 映射为 `apiUrl`，将非空的 `memoranexusApiToken` 映射为 `apiToken`；旧文件存在但没有 URL 时会解释为 daemon 模式，并使用其中指定的端口。缺失或无效的文件会跳过，其他旧项目的不同数据目录不会自动读取。除显式覆盖外，已选择的新服务会保留。请在不泄露凭据的前提下确认选中的地址，并保护配置及备份文件。

**会话导入是可选操作。** 在取得可信的本地构建并决定导入后，于目标仓库向安装器传入 `--import-conversations`。安装器会修改宿主配置；即使该智能体的安装报告失败，也可能继续尝试导入。它读取匹配的本机会话，而不是复制旧记忆库。Codex 读取器扫描 `~/.codex/sessions`，该扫描不使用自定义 `CODEX_HOME`；会话按记录中的工作目录和来源排除配置筛选。缺失、无法读取、无效或不匹配的记录可能被跳过。当前子目录比较只使用 `/`，因此原生 Windows 的 `\` 分隔路径可能漏掉子目录会话。安装状态不能证明导入完整，请检查日志与实际保存的记录。

找到匹配会话时，安装器会在操作系统临时目录写入 `memoranexus-import-*/conversations.json` 副本；当前源码在成功和失败时都不会删除该副本，其中可能包含敏感对话。即使设置 `retainSessions=false`，也可能先生成本地副本，然后 deepen 才跳过会话入库。被调用的 deepen 流程还可能按有效配置修改记忆库设置和导入 Git 历史（`manageBankConfig` 默认 `true`，`gitIngest` 默认 `message`），也可能调用模型，从而产生持久数据和费用。导入失败会单独记录，安装器仍可能显示成功。执行前请核对目标、配置、临时文件处理、数据和费用，执行后检查操作结果。

**其他会话读取器。** Claude Code、Codex、DeepSeek Harness、pi 和 Prime Agent 使用会话中记录的工作目录，不根据文件夹名猜测；缺失或无法读取的记录可能被跳过，且不一定计数。DeepSeek Harness 的压缩记录需要 Node 22.15 或更新版本。Dcode 使用 `dcode threads list --json`；缺少该 CLI 时会跳过导入。opencode、opencode 2、Kilo、Cursor、Cline、Copilot 和 Devin 使用内部 SQLite 会话库，当前导入器会报告不支持。请核对实际版本的日志。

**其他设置和旧记忆库不会自动迁移。** 旧的 `recall*`、`retain*`、使命和库命名设置不会自动转换。新插件默认按仓库生成记忆库，但配置可以覆盖；下面的模板只改变后续库命名，不会导入或合并旧库：

```jsonc
{ "bankIdTemplate": "{harness}::{gitProject}" }
```

## 记忆服务运行在哪里 {#where-memory-lives}

安装时选择以下三种模式之一；交互式安装会提问，脚本可通过 `--server` 指定。

| 模式 | 运行方式 | 需要的条件 |
| --- | --- | --- |
| `cloud` | 明确配置的远程服务 | HTTP(S) URL 和 API token；项目当前没有配置托管服务 |
| `self-hosted` | 自己运行的服务，交互式安装的默认值 | 明确的 HTTP(S) URL |
| `daemon` | 本机的 `memoranexus-embed` | `PATH` 中可用的 `uv`，以及用于提取记忆的 LLM 凭据 |

```bash
npx @memoranexus/coding-agents install claude-code --server daemon
npx @memoranexus/coding-agents install claude-code --server self-hosted --api-url http://localhost:8888
npx @memoranexus/coding-agents install claude-code --server cloud --api-url https://memory.example.com --api-token <token>
```

上面的域名和 token 是示例占位符。重复运行 `install` 会保留现有服务配置；项目未预设托管服务地址。

### 本地守护进程模式 {#local-daemon-mode}

插件按需在 `127.0.0.1:9077` 启动本机 `memoranexus-embed`，各智能体共用该服务。

- 如果端口上已有服务，插件会直接复用，不会重启它；所有智能体和仓库可以共用一个守护进程。
- 首次启动需要加载模型，会话开始时在后台启动。如果服务尚未就绪，最初一两轮可能没有记忆；此时按服务不可达处理，与远程或自建服务不可达采用相同的错误处理和诊断方式。
- 守护进程会持续运行，直到用户停止。它不会随单个会话退出而停止，以免影响其他正在工作的智能体。
- macOS 还需要较新的 Rust 工具链：API 的间接依赖 `litellm` 仅为 Linux 和 Windows 提供 wheel，macOS 需要通过 maturin 从源码编译，其依赖要求较新的 `rustc`。可从 [rustup.rs](https://rustup.rs) 安装并更新；Linux 和 Windows 使用 wheel，无此要求。
- 记忆事实提取需要 LLM。优先使用 `MEMORANEXUS_API_LLM_PROVIDER`；未设置时，按顺序检查 `OPENAI_API_KEY`、`ANTHROPIC_API_KEY`、`GEMINI_API_KEY`、`GROQ_API_KEY`，再尝试无需密钥的 Claude Code CLI。`install` 会提示检测结果。

守护进程设置沿用旧 Claude Code 插件的环境变量名称，以兼容现有配置：

| 字段 | 环境变量 | 默认值 | 含义 |
| --- | --- | --- | --- |
| `serverMode` | `MEMORANEXUS_SERVER_MODE` | `self-hosted` | `cloud`、`self-hosted` 或 `daemon` |
| `apiPort` | `MEMORANEXUS_API_PORT` | `9077` | 本地守护进程监听端口 |
| `daemonIdleTimeout` | `MEMORANEXUS_DAEMON_IDLE_TIMEOUT` | — | 已弃用且被忽略；守护进程不会自动退出 |
| `daemonProfile` | `MEMORANEXUS_DAEMON_PROFILE` | `coding-agent` | 选择使用的本地数据库 |
| `embedVersion` | `MEMORANEXUS_EMBED_VERSION` | — | 没有本地源码或已安装程序时，可明确选择可信软件包版本 |
| `embedPackagePath` | `MEMORANEXUS_EMBED_PACKAGE_PATH` | — | 从本地源码目录运行，用于开发 |

导出的 `MEMORANEXUS_API_*` 变量会转发给守护进程，因此无需为服务端设置另设同名选项。

## 会话保存、检索与连接选项

- `retainActions: false` 可省略保存的工具动作行，仍会保存对话。使用 `autoInject: "thoughts"` 时，实时检查需要工具动作，这些动作仍可能写入。
- `pageSearchMinScores` 可分别设置 `semantic` 和 `keyword` 分数下限。召回默认发送用户当地时间及 UTC 偏移量，以便解释“昨天”之类的时间表达。
- `requireGitRepo: true` 让插件仅在 Git 仓库或 `mapPathToBank` 明确指定的路径启用。设置 `showHookNotices: false` 可隐藏例行通知。
- `apiTokenEnv` 接受环境变量名，同一配置段中的 `apiToken` 优先。也可用 `apiHeadersCommand` 从自己配置的命令读取短期认证头。只将可信命令写入本机用户配置。认证失败或跳往外部登录页时，插件刷新凭据后可向原服务重试。

## 配置 {#configuration}

配置保存在**一个 JSON 文件**中：`~/.memoranexus/coding-agent.json`。同一字段按以下顺序覆盖，越靠后的优先级越高：

1. 内置默认值。
2. 环境变量，如 `MEMORANEXUS_API_URL`、`MEMORANEXUS_API_TOKEN` 及其他标量字段对应的 `MEMORANEXUS_<FIELD_IN_CAPS>`，适用于容器或 CI。
3. JSON 文件顶层字段。
4. `harnesses.<name>`：针对指定智能体覆盖。
5. `paths.<prefix>`：解析记忆库后按目录覆盖。
6. `banks.<resolvedBankId>`：解析记忆库后按仓库对应库覆盖。

环境变量是**后备值**：文件中已经指定的字段会覆盖环境变量。列表项 `retainTags`、`recallTags` 和 `optInPaths` 可使用逗号分隔的环境变量，例如 `MEMORANEXUS_RETAIN_TAGS="project:{gitProject},env:work"`；各项会去除首尾空格并丢弃空值。映射类型 `mapPathToBank`、`harnesses`、`paths`、`banks` 和 `retainMetadata` 只能在文件中设置。容器或 CI 可通过 `MEMORANEXUS_MAX_PARALLEL_RETAINS` 设置 `maxParallelRetains`。

使用 `MEMORANEXUS_CONFIG` 可以改变该配置文件的位置，例如容器或测试环境中 `$HOME` 不适合作为基准路径时。它仍是同一个配置文件，只是路径发生变化。`MEMORANEXUS_LOG_FILE`、`MEMORANEXUS_DIAG_FILE`、`MEMORANEXUS_USAGE_FILE` 和 `MEMORANEXUS_LOG_LEVEL` 控制日志，参见后面的诊断与日志说明。

### 更改何时生效 {#when-a-change-takes-effect}

配置在进程启动时读取，不会持续监听文件；生效时机取决于读取方：

| 读取方 | 读取时间 | 修改生效时间 |
| --- | --- | --- |
| 钩子型接入端（Claude Code、Codex CLI、Cursor CLI、GitHub Copilot CLI、Grok Build、Antigravity CLI、Devin） | 每次钩子调用各启动一个短进程 | 下次提示时 |
| 常驻插件（opencode、opencode 2、Kilo CLI、Cline CLI、pi、DeepSeek Harness） | 宿主加载工作区插件时 | 重启智能体后 |
| 提供 `memoranexus_*` 工具的 MCP 服务 | 服务启动时 | 下次会话 |

`apiToken` 是例外：服务拒绝请求时，各接入端会重新读取 token，因此启用认证或轮换密钥后，下次调用即可拾取新值，无需重启。`apiUrl`、`disabled`、记忆库路由、`gitIngest`、代码调查和页面设置等仍遵循上表。`memoranexus_diagnose` 可同时报告文件当前值和运行中客户端实际使用的值。

### 仅在明确允许的项目中启用 {#opt-in-only}

默认所有项目都可使用记忆。如果希望只有批准的项目可以使用，请启用 `optInOnly` 并设置路径：

```jsonc
{
  "optInOnly": true,
  "optInPaths": ["~/work/client-x", "~/oss"],
}
```

路径外的项目不会创建记忆库、写入记忆或执行初始导入，智能体按未安装插件时的方式运行。`optInPaths` 指定的是允许哪些项目使用，**不改变库名**；获准仓库仍使用各自的 `coding-agent::{gitProject}`。路径按前缀匹配，例如允许 `~/work` 会允许其下每个仓库，但各仓库仍使用自己的记忆库。

`mapPathToBank` 中明确映射的目录也视为已允许；单独设置 `bankId` 只指定库名，不能指明允许哪些项目，因此不算允许项目。项目目录内没有可携带的独立配置文件，防止克隆的仓库自行启用记忆。按仓库路由使用 `mapPathToBank`，按智能体覆盖使用 `harnesses.<name>`。

各入口知道自己属于哪个智能体，因此多个智能体可共用同一份配置：

```jsonc
{
  "apiUrl": "http://localhost:8888",
  "harnesses": {
    "opencode": { "reflectTimeoutMs": 60000 },
    "claude-code": { "disabled": true }, // e.g. memory off for Claude only
  },
}
```

### 配置项参考 {#reference}

| 字段 | 默认值 | 含义 |
| --- | --- | --- |
| `apiUrl` | — | 明确指定 HTTP(S) 服务 URL。`http://localhost:8888` 是本机示例；非守护进程模式未设置 URL 时，记忆功能保持禁用。 |
| `apiToken` | — | 由服务运营者提供的 Bearer token。`cloud` 模式必填；其他模式仅在服务端要求时使用。 |
| `mcpServerName` | `memoranexus` | 插件在各智能体中注册 MCP 服务使用的名称，可与用户已有的 `memoranexus` 服务并存。通过 `install --mcp-name <name>` 设置，只允许字母、数字、`-` 和 `_`，最多 64 字符。只能在配置顶层设置，不读取 `harnesses`、`banks` 或 `paths` 中的值；Dcode 不使用此项。 |
| `apiHeaders` | — | 每次请求附加的 HTTP 请求头，格式为名称到值的映射，可用于检查自定义请求头的代理，例如 Cloudflare Access 的服务 token：`{"CF-Access-Client-Id": "<id>.access", "CF-Access-Client-Secret": "<secret>"}`。只支持固定值；设置 `apiToken` 时 `Authorization` 仍由插件管理。可以在 `paths` 下按目录设置。 |
| `bankId` | — | 明确指定一个静态记忆库；未设置时按仓库动态解析。 |
| `dynamicBankId` | 未设置 `bankId` 时动态解析 | 强制动态解析（`true`）或静态解析（`false`）；默认在没有 `bankId` 时动态解析。 |
| `bankIdTemplate` | `"coding-agent::{gitProject}"` | 动态记忆库 ID 的格式。默认同一仓库的所有智能体共享一个库。 |
| `mapPathToBank` | — | 绝对路径到记忆库的映射，以**最长匹配前缀**为准，优先级高于其他路由；关联的 worktree 继承主工作副本的映射。 |
| `optInOnly` | `false` | 为 `true` 时只在明确允许的项目中运行记忆；其他项目不运行，也不会创建记忆库。详见“仅在明确允许的项目中启用”。 |
| `optInPaths` | — | 允许使用记忆的目录，按路径前缀匹配并展开 `~`。目录下的各仓库及其关联 worktree 获准使用，同时各自保留动态记忆库。 |
| `resolveWorktrees` | `true` | 关联的 worktree 继承主工作副本的记忆库标识、路径授权和映射。 |
| `retainTags` | — | 集成写入的每份文档附加的标签，例如 `["project:{gitProject}"]`；详见“记录记忆的来源”。 |
| `retainMetadata` | — | 集成写入的每份文档附加的元数据，例如 `{"repo": "{gitProject}"}`。 |
| `retainContext` | 见说明 | 每次会话写回时发送的 `context`。提取过程根据它判断陈述属于谁；默认上下文说明双方身份，并要求将智能体说的“已修复”或“已通过”记录为其主张，而非已验证事实。支持与 `retainTags` 相同的 `{placeholder}` 模板。 |
| `keepToolInputs` | — | 指定哪些工具的输入代表智能体**对用户说的话**，应作为完整助手消息保存，而非只保留操作摘要。例如聊天桥接的回复工具可设置 `{"mcp__plugin_telegram_telegram__reply": "text"}`。对同时执行其他命令的 shell 工具，可指定字段与正则，例如 `{"exec_command": {"field": "command", "match": "^send-reply "}}`；使用名为 `text` 的捕获组可只保留消息内容，例如 `"^send-reply \"(?<text>[\\s\\S]*)\"$"`。保留文本最多 8000 字符。Claude Code、Codex 的 code 模式、opencode、opencode2 和 kilo 在宿主报告失败时只记录操作摘要；其他接入端及普通 Codex 函数调用会按已发送内容保留。antigravity-cli、cline-cli、copilot-cli、devin-cli、traecode 和 zcode 的读取器不保留工具调用，此项无效。无效规则会被丢弃并发出警告。只能全局或按智能体设置，不能按库设置；`harnesses.<name>` 中的映射替换全局映射，不与之合并；只能写在文件中。 |
| `recallTags` | — | 限制每次读取匹配的标签，适用于提示前自动注入的 Recall、Reflect 以及 `memoranexus_reflect`。支持与 `retainTags` 相同的占位符；共享库中可用 `["project:{gitProject}"]`。未设置时读取整个库，详见“仅读取本仓库的记忆”。 |
| `recallTagsMatch` | `"any"` | 控制 `recallTags` 的匹配方式：`"any"` 匹配任一标签并包含无标签记忆；还可选 `"all"`、`"any_strict"` 和 `"all_strict"`，strict 模式排除无标签记忆。 |
| `manageBankConfig` | `true` | 允许插件配置记忆库的写入策略、`knowledge` 实体标签组，以及库中尚不存在的 mission。写入为**增量补充**：只添加库中未定义的项目，保留管理界面的既有修改；唯一例外是插件自身策略的提取模式会跟随 `retainExtractionMode`。设为 `false` 后插件完全不管理库配置，详见“自行管理记忆库配置”。 |
| `retainExtractionMode` | `"concise"` | 服务端从会话、提交和文档中提取记忆的方式：`"concise"`、`"verbose"`、`"verbatim"` 或 `"chunks"`；`chunks` 只保存文本，不提取。每次 Stop 都会写回会话，`verbose` 提取更细、可能消耗数倍 token。每次会话同步到插件自身策略，已有库也会更新；`manageBankConfig: false` 时不生效。 |
| `defaultBankConfig` | — | 插件管理的记忆库可使用的额外配置，例如 `{"enable_observations": false, "enable_auto_consolidation": false, "mental_model_min_refresh_interval_seconds": 21600}`；键名与记忆库配置 API 一致。遵循增量规则：只写库中未定义的字段，不覆盖管理界面设置；新建库会采用这些值。字段同时存在于模板和此处时，此处优先。插件自行管理的 `retain_strategies`、`entity_labels`、`retain_extraction_mode` 不接受在此设置；`manageBankConfig: false` 时忽略。只能写在文件中，`banks.<id>` 的映射替换全局映射，不与之合并。 |
| `observationScopes` | `"shared"` | 整理时如何对观察结果分组。`"shared"`（默认）为每个库建立一个全局范围，同一仓库各智能体共享一组观察结果；还支持 `"combined"`（服务端默认）、`"per_tag"`、`"all_combinations"`、`[["t"]]`。`"per_source"` 在全局范围外再按 `source:` 类型分组，让提交与对话知识分别整理。 |
| `disabled` | `false` | 总关闭开关；启用后插件及钩子不执行记忆操作，可作为无记忆基线。 |
| `reflectTimeoutMs` | `15000` | 会话中**自动** Reflect 的超时毫秒数。钩子型宿主的安装默认注册 30 秒提示钩子超时；若将此项设得高于约 20 秒，也应提高宿主配置中的钩子 `timeout`，否则宿主可能中途终止 Reflect。超时或遇到 5xx 时依次回退到页面搜索和对观察结果的原始 Recall，并记录该情况。 |
| `reflectToolTimeoutMs` | `330000` | 智能体主动调用 `memoranexus_reflect` 工具的超时毫秒数。大库上的高预算综合可能耗时数分钟。默认值高于服务端 Reflect 总超时（`MEMORANEXUS_API_REFLECT_WALL_TIMEOUT`，300 秒），由服务端决定何时停止；未设置时可继承显式提高的 `reflectTimeoutMs`，但较短的自动 Reflect 超时不会降低此值。 |
| `injectTimeoutMs` | `5000` | `autoInject: "pages"` 和 `autoInject: "recall"` 的检索超时，单位毫秒；Reflect 超时或 5xx 后，页面搜索与后续 Recall **共用**此预算，Recall 只能使用页面搜索剩余的时间。提示钩子及会话开始钩子获取页面列表也使用此上限。可用 `2000` 降低延迟，或在较慢的自建服务上使用 `15000`；环境变量为 `MEMORANEXUS_INJECT_TIMEOUT_MS`。总耗时必须落在宿主提示钩子时限内（默认 30 秒）；启用 Reflect 回退时，按 `reflectTimeoutMs + injectTimeoutMs` 留出时间，必要时提高宿主钩子 `timeout`。 |
| `injectQueryMaxChars` | 未设置 | `autoInject: "pages"`、`autoInject: "recall"` 和 Reflect 回退检索所用提示文本的最大字符数，不影响 Reflect 本身接收完整提示。未设置时沿用默认：页面搜索取前 500 字符，Recall 约取 500 token（英文约 1000 字符、西里尔文约 250 字符）。CPU 服务上长问题可能让重排耗尽 `injectTimeoutMs` 而没有记忆注入，可试设为 `300`；环境变量为 `MEMORANEXUS_INJECT_QUERY_MAX_CHARS`。 |
| `reflectBudget` | `"high"` | `memoranexus_reflect` 工具的预算，取值 `"low"`、`"mid"` 或 `"high"`。大库上高预算综合超过服务端总超时时可调低。会话开始时的自动 Reflect 始终使用 `"low"` 以适应钩子时间限制，不受此项影响。 |
| `autoInject` | `"reflect"` | 会话**首次提示**时注入的内容；`"pages"` 和 `"recall"` 还可按 `autoInjectEveryTurns` 周期注入。`"reflect"` 使用低预算 Reflect 综合，超时或 5xx 时回退到页面搜索再到 Recall；`"pages"` 搜索匹配页面；`"recall"` 根据提示召回记忆，使用 `recallOptions`（默认观察结果）；`"none"` 不自动注入，由智能体先搜索页面，信息不足时再 Reflect。`pages` 和 `recall` 只检索、不调用 LLM，时限为 `injectTimeoutMs`；本轮无结果时下个提示重试，最多 5 个提示。上下文压缩视为新会话开始，压缩后的首次提示会重新注入；Claude Code、Codex、Qwen Code、Factory Droid、Cursor、Kimi Code、opencode、Kilo、opencode2 和 pi 会报告压缩事件。 |
| `autoInjectEveryTurns` | `0` | 对 `"recall"` 或 `"pages"` 自动注入，每隔 N 轮用户对话以当前提示为查询再次执行，使长会话中的记忆跟随话题变化。`0` 表示仅首次提示注入；只有首次运行显示通知。`"reflect"` 忽略此项，避免每隔几轮增加一次 LLM 调用。 |
| `autoReflect` | `true` | **已弃用**，请使用 `autoInject`。旧值仍有效（`false` 相当于 `autoInject: "none"`）；显式设置 `autoInject` 时忽略此项，并记录弃用警告。 |
| `pageSearchLimit` | `3` | 一次页面搜索返回的页面数。此限制位于共用客户端，适用于 `autoInject: "pages"`、Reflect 回退和智能体调用的 `memoranexus_search_pages`。 |
| `recallOptions` | 见说明 | 逐键合并到每次 Recall 请求体的覆盖项，供 `autoInject: "recall"` 和 Reflect 回退使用。键直接对应 Recall API 参数，除 `query` 不能替换外均可设置。默认请求体为 `{"types": ["observation"], "budget": "low", "max_tokens": 2000, "include": {"entities": null}}`；例如只设 `{"max_tokens": 4000}` 会保留其他默认项。观察结果来自整理层，若记忆库**禁用了整理**，观察结果不会增长，默认 Recall 会为空；可设置 `{"types": ["world", "experience"]}` 或用 `{"types": null}` 查询所有类型。服务端提供来源数时，注入的每条观察结果末尾会显示 `(sources: N)`。只能写在配置文件中，不能把对象展开为单个环境变量。 |
| `writeTools` | `true` | `false` 时不注册两个写入工具 `memoranexus_capture_initiative` 和 `memoranexus_ingest_document`，也不在工具指南或纠正提示中要求智能体调用；适合宿主禁止写入的场景。代码库调查仍可使用 `memoranexus_ingest_document`。 |
| `toolGuideExtra` | — | 补充智能体应如何使用记忆的自定义指南，追加在内置完整工具指南之后，也追加在 `memoranexus_search_pages` 工具描述的来源注明提示之后，不替换内置内容。可按智能体或库设置，例如 `"Memory is a past record, not current state: verify any claim against the code before acting on it."`。 |
| `sessionContext` | — | 会话开始时按顺序直接注入**内容**的心智模型和页面，格式为 `mental_model:<id>` 或 `page:<id>`；不带前缀的 ID 视为心智模型，例如 `["mental_model:standing-rules"]`。适合必须始终可见的长期规则。每项每会话读取一次、并行执行、各限 5 秒，不调用 LLM；更新在下次会话生效。无法读取或尚无内容的项会跳过并写入插件警告。与 Hermes 插件的 `session_context` 等价；环境变量 `MEMORANEXUS_SESSION_CONTEXT` 使用逗号分隔。 |
| `toolGuideMoments` | — | 替换工具指南中“先搜索记忆”的默认时机场景，如收到缺陷报告、编写测试、实现功能、询问原因或准备提交。每行一个时机，适合非代码仓库场景；指南的其余部分及来源注明规则不变。 |
| `pageRefreshEveryTurns` | `1` | 每 N 轮用户对话重新获取页面，并再次注入页面清单；`0` 也按 1 处理。完整工具指南每个会话只发送一次，之后刷新仅发送一行提醒。 |
| `pageTriggerType` | `"cron"` | 新建页面的刷新方式：`"cron"`（默认）只按 `pageTriggerCron` 定时，并仅在内容过期时刷新；`"auto-refresh"` 在每次产生新材料的整理后刷新；`"manual"` 不自动刷新。自动刷新最及时，但每次整理、每个页面各需一次综合，费用最高。该项对应 API 的 `trigger.refresh_cron` 或 `trigger.refresh_after_consolidation`（自动为 `true`，手动为 `false`）。 |
| `pageTriggerCron` | `"H * * * *"` | `pageTriggerType: "cron"` 的 UTC 计划，使用标准五字段 cron，如 `"0 3 * * *"`。默认每小时刷新，各页面使用哈希得到的不同分钟；设置 API 中的 `trigger.refresh_cron`，与 `refresh_after_consolidation` 互斥。没有变化时跳过定时刷新；字段使用 `H` 可按页面分散取值，详见“用 H 分散刷新时间”。 |
| `pages` | 全部页面 | 按页面名称（不区分大小写）配置预置页面：`false` 完全跳过该页面，`{"source_query": "..."}` 使用自定义问题代替内置问题；未设置时初始化全部五个页面。插件会将页面的实际问题重新同步为此处配置，因此通过 API 或管理界面修改的问题会在下次会话被覆盖。跳过页面**不会删除**已有内容，只停止同步。范围说明也会追加到自定义问题，避免把依赖项目的决策当成本项目决策。只能写在文件中，`banks.<id>` 中的映射替换全局映射，不与之合并。 |
| `customPages` | — | 自定义页面，与上述五个预置页面一起创建，以页面名为键，如 `{"Security posture": {"source_query": "...", "tags": ["knowledge:decision"]}}`。`source_query` 必填；`tags` 可选，用于限定页面所用事实，省略时使用整个库。与 `pages` 分开设置，避免将 `pages` 中的拼写错误误认为新页面。只能写在文件中；`banks.<id>` 中的设置替换而非合并全局映射。 |
| `pageScope` | 内置 | 追加在每个页面问题（预置页面、`customPages` 和事项页面）末尾的范围说明。未设置时限定当前仓库；多个仓库共享库时，按项目归属内容并排除外部工具的决策。提供字符串可替换默认说明，`""` 可去除说明；仅文件支持空字符串，空环境变量会被视为未设置。已创建页面会在下次会话更新为新的表述。 |
| `autoSeed` | `true` | 会话开始时，从 Git 历史为尚未初始化的仓库记忆库自动导入初始内容。 |
| `seedLimit` | `300` | Git 日志文档的大小控制：完整写入保留最新提交，数量介于此值的一半与此值之间，窗口以半个该值为步长移动；日志记录丢弃了多少旧提交。 |
| `codebaseSurvey` | `true` | 会话开始时对尚未初始化的仓库进行无头结构调查，只在当前接入端自身的 CLI 可用时运行；支持 Claude Code、Codex、Antigravity 和 opencode v1，其他智能体不执行该调查。 |
| `surveyModel` | `haiku` | 调查使用的模型，仅适用于 Claude 调用方式（`claude -p --model`）；其他智能体使用各自配置的默认模型。 |
| `surveyBudgetUsd` | `2` | 调查费用上限，仅适用于 Claude 调用方式（`claude -p --max-budget-usd`）；其他智能体依赖其只读沙箱。 |
| `surveyRefreshCommits` | `20` | 自上次调查后累计达到该数量的提交，在会话开始时重新调查，使结构页面跟踪架构变化。`0` 表示仅对未初始化的仓库调查一次。 |
| `retainSessions` | `true` | 是否写回会话记录，各接入端均遵循。钩子型接入端在 Stop 时写回，Factory Droid 也在取消通知时写回；插件型接入端（opencode、opencode 2、Kilo）每轮 upsert，并在空闲时补写每轮处理尚不可见的回复。可全局、按智能体或按库设为 `false`，停止会话写回及后台历史导入；Recall、Git 导入和记忆工具仍可用。 |
| `skipOriginators` | `[]` | 仅 Codex：对 `session_meta.originator` 进行区分大小写的精确匹配，跳过由指定客户端启动的会话写回。例如在 `harnesses.codex` 中设 `["Claude Code"]`，避免 Claude Code 委派 Codex 的任务重复保存。子智能体线程也携带客户端 originator，因此一起跳过；`--import-conversations` 同样跳过。Recall 不受影响，跳过时记录 `retain_skipped_originator`。 |
| `maxParallelRetains` | `10` | 并发 retain 相关请求的上限，涵盖 `drain()` 的各操作轮询和 deepen 的聊天／Git 写入任务池。API 对突发请求限流；遇到 429 时应调低此值而不是调高。 |
| `logLevel` | `"info"` | 插件日志级别：`"debug"`、`"info"`、`"warn"` 或 `"error"`；环境变量 `MEMORANEXUS_LOG_LEVEL` 优先。 |
| `autoUpdate` | `true` | 是否自动更新已安装运行时。默认每天首次启动会话时向 npm 检查发布版本，发现较新版本后在后台更新 `~/.memoranexus/coding-agents`；不会修改宿主接入配置，所以新版本增加钩子入口后仍需手动 `install`。设为 `false` 固定版本；插件处于 `disabled` 状态时也不会更新。只替换按文档通过 `npx` 安装的副本；`npm i -g`、项目依赖或源码构建的副本由各自的管理方式更新。需要 `PATH` 中存在 `npx` 和 `npm`。 |
| `gitIngest` | `"message"` | 初始导入和持续更新共用的 Git 导入深度：`"message"` 只导入提交消息，保存为一个文档，HEAD 出现未收录提交时重新 upsert；`"full"` 导入消息及每次提交的完整 diff，按从新到旧逐步处理；`"none"` 关闭 Git 导入。 |
| `harnesses.<name>` | — | 按智能体覆盖上面的任意字段。 |
| `harness` | `opencode` | **仅 deepen 引擎使用**：指定 `--conversations` 应按哪种会话格式读取。 |

默认每个页面**每小时错峰刷新**：`pageTriggerCron` 为 `"H * * * *"`，每个页面使用各自的分钟；没有新内容时服务端会跳过该次刷新。相比每次整理后都为每个页面调用一次 LLM 综合，这种方式可以控制费用。要在每次整理后刷新，可设置 `pageTriggerType: "auto-refresh"`。

`pageTriggerType` 和 `pageTriggerCron` 只决定**何时**刷新；**如何**刷新由服务端决定。MemoraNexus 默认采用增量刷新，即每次修改现有页面而非重建，并且不对同级页面进行 Reflect；上述配置在默认值基础上合并，不会取代这些行为。

### 用 `H` 分散刷新时间 {#spreading-refreshes-with-h}

同一个 `pageTriggerCron` 应用于插件连接的所有仓库和页面。像 `"0 3 * * *"` 这样的固定时间会让所有页面在 03:00 同时刷新，每个库默认有五个页面，还会与 Retain 共用工作线程，造成排队。仅改变小时数只是把高峰移到另一个时间。

将 cron 字段写成 `H`，插件会根据记忆库 ID 和页面名称计算稳定的哈希值，使每个页面拥有自己的时间槽：

| `pageTriggerCron` | 每个页面的刷新时间 |
| --- | --- |
| `"H H * * *"` | 每天一次，各有固定的小时和分钟 |
| `"H * * * *"` | 每小时一次，各有固定的分钟 |
| `"H 3 * * *"` | 每天 03:MM，在该小时内分散 |
| `"H H(0-5) * * *"` | 每天在 00:00–05:59 内分散 |
| `"0 3 * * *"` | 没有 `H`，全部在 03:00 同时刷新 |

`H` 沿用 [Jenkins 的 cron 语法](https://www.jenkins.io/doc/book/pipeline/syntax/#cron-syntax)。它不会发送到 API：创建页面时插件会将其解析为普通 cron 表达式，例如 `"41 17 * * *"`，因此管理界面显示的计划仍可编辑。哈希是分散而非严格分区，仍可能有两个页面落在同一分钟。

**已有页面也会同步这些设置。** 每次会话都会比较插件创建的预置页面和已记录的事项页面与当前配置，并重新同步差异。因此旧页面会自动采用每小时默认计划，手动在管理界面修改的触发计划也会在下次会话恢复。配置文件是这些页面计划的依据；需要调整时请修改 `pageTriggerType`／`pageTriggerCron`，也可以按库设置。插件未声明的页面字段，例如 `mode`、排除的其他页面和最小刷新间隔，不会被修改。

### 自定义预置页面 — `pages` {#customize-pages--pages}

每个仓库默认初始化五种页面。它们是**知识分类**，不是对源码本身的摘要：页面由记忆库导入的提交历史和会话记录综合生成，每类只读取其知识层级对应的事实。

| 页面 | 主要回答的问题 | 知识层级标签 |
| --- | --- | --- |
| `Component map` | 主要组件、模块、子系统的职责和依赖 | `knowledge:component` |
| `Core concepts` | 领域抽象和关键实体的含义 | `knowledge:concept` |
| `Conventions and patterns` | 项目的测试、错误处理、命名、结构和修改习惯 | `knowledge:convention` |
| `Key decisions and rationale` | 重要技术决策及其长期原因 | `knowledge:decision` |
| `Initiatives and enhancements` | 历史事项和功能，并链接到各事项页面 | `knowledge:feature-work` |

`pages` 决定是否初始化某个页面及使用什么问题。键名匹配上述页面名称，忽略大小写及首尾空格：

```jsonc
{
  "pages": {
    // don't seed this page at all
    "Component map": false,
    // seed it, but ask your question instead of the built-in one
    "Key decisions and rationale": {
      "source_query": "What did we decide about data retention, encryption and PII handling, and why? Prefer decisions that constrain what new code may do.",
    },
  },
}
```

不设置 `pages` 时，会用内置问题初始化全部五个页面。每个页面每次刷新需要一次 LLM 综合，可关闭不需要的页面以控制费用：

```jsonc
{
  "pages": {
    "Initiatives and enhancements": false,
    "Conventions and patterns": false,
    "Key decisions and rationale": false,
  },
}
```

也可以按仓库对应的记忆库设置，例如：

```jsonc
{
  "banks": {
    "coding-agent::payments-api": {
      "pages": {
        "Core concepts": {
          "source_query": "What are the payment domain's entities — orders, ledgers, settlement states — and what does each mean in OUR model?",
        },
      },
    },
  },
}
```

- **持久修改问题请使用本配置。** 每次会话会重新同步实际问题与配置；通过 API 或管理界面修改的 `source_query` 会在下次会话被配置值替换，替换的页面会写入插件日志。
- 自定义问题仍会追加范围说明，避免把所依赖的库和服务的决策误写成本项目决策。
- 知识层级标签不随问题变化；修改问题不会改变页面读取哪些事实。
- `false` **不会删除**已存在的页面，只停止再次同步；如需删除，请在管理界面操作。

不匹配预置页面的名称会被忽略并写入警告。此设置不用于创建自定义页面；智能体的 `memoranexus_capture_initiative` 工具会为各事项分别创建页面。

#### 添加自定义页面 — `customPages` {#pages-of-your-own--custompages}

`pages` 只配置上述五个预置页面；要创建其他页面，请使用 `customPages`：

```jsonc
{
  "customPages": {
    "Security posture": {
      "source_query": "What are this project's security decisions — authn, secrets handling, PII, dependency policy — and what do they constrain in new code?",
      "tags": ["knowledge:decision"],
    },
    "Operational runbook": {
      "source_query": "How does this project get deployed, monitored and rolled back? What has broken in production, and what fixed it?",
    },
  },
}
```

`source_query` 必填。可选的 `tags` 用于选择事实，可使用上表的层级标签，也可使用 `retainTags` 写入的自定义标签。省略时页面使用整个记忆库；刷新时按 `all` 匹配标签，因此无标签约束**不代表空页面**。

自定义页面与预置页面位于相同根目录，采用相同刷新计划，也在会话时按配置重新同步。可以同时配置 `pages` 和 `customPages`，例如关闭两个预置页面并添加自己的页面。两项分开是为了让 `pages` 中的拼写错误（如 `"Componnet map"`）产生警告，而不是静默创建新页面；反过来，预置页面名称也不能写到 `customPages`，应在 `pages` 中修改。用户自己在管理界面创建的页面不受插件同步影响。

#### 用于非代码仓库的记忆库 {#a-bank-that-is-not-a-code-repository}

默认页面与工具指南面向代码仓库。以下两个配置可以在文件顶层或 `banks.<id>` 下按库修改：

- `pageScope`：每个页面问题后的范围说明。通过 `mapPathToBank` 访问共享库时，默认排除项目所使用的外部工具和服务；如果这些本身正是要研究的主题，可替换说明或设为 `""` 移除。已有页面在下次会话更新。
- `toolGuideMoments`：告诉智能体应当先搜索记忆的时机；每行写一个。

```jsonc
{
  "banks": {
    "research-notes": {
      "pageScope": "This bank is one project; the tools and services it configures are part of its subject.",
      "toolGuideMoments": "• the user asks what was decided, or why;\n• you are about to change something a past decision covers.",
    },
  },
}
```

### 自行管理记忆库配置 — `manageBankConfig` {#a-bank-you-shape-yourself--managebankconfig}

插件默认会为目标记忆库补充所需配置：写入 `git`、`gitlog`、`conversation`、`document`、`survey` 的 Retain 策略；将事实分配给页面的 `knowledge` 实体标签组；以及库中尚无 mission 时的编码任务说明。

**插件只补充缺失项。** 用户定义或修改过的策略、标签组及 mission 都会保留；因此插件新版如果仅调整了已有默认策略的措辞，不会自动覆盖已有库。要重新采用当前默认值，可在管理界面删除对应策略或整个 `retain_strategies` 覆盖项，下次会话会补回。

一个例外是插件自身四种策略 `git`、`gitlog`、`conversation`、`document` 的提取模式：它们每次会话会同步为 `retainExtractionMode`，应在 `coding-agent.json` 修改，而不是在管理界面修改。策略的其他字段和用户自定义策略仍会保留。

**为新库设置默认值 — `defaultBankConfig`。** 模板未指定的配置采用服务端默认值，包括自动整理、观察结果以及心智模型刷新间隔最短 60 秒。每个新仓库可能新建一个库，这些设置会带来费用；可统一指定默认值：

```json
{
  "defaultBankConfig": {
    "enable_observations": false,
    "enable_auto_consolidation": false,
    "mental_model_min_refresh_interval_seconds": 21600
  }
}
```

键名直接对应记忆库配置 API，同样只写入库中未设置的字段；已有值、管理界面修改和先前插件版本写入的值都会保留，即使某个值恰好等于服务端默认值。模板同时指定某字段时，`defaultBankConfig` 优先；例如旧模板已将 `enable_observations` 写为 `true` 时，需要先清除库中的覆盖值才能采用新的默认值。插件自己管理的 `retain_strategies`、`entity_labels` 和 `retain_extraction_mode` 不能放在此处，会被拒绝并警告。

设置 `manageBankConfig: false` 可让插件完全不修改记忆库配置，包括忽略 `defaultBankConfig`；适合与非编码业务共享或由用户自行管理的库。此时应自行定义上述五种策略。服务端不会因指定了不存在的策略而拒绝 Retain，而是记录警告并按库的通用配置提取；因此提交 diff、会话和调查标记可能得到相同的通用处理。页面仍会初始化，费用由 `pageTriggerType` 等设置决定。也可按库设置：

```json
{
  "bankId": "my-global-bank",
  "banks": { "my-global-bank": { "manageBankConfig": false } }
}
```

### 按仓库启用或禁用 — `banks.<bankId>` {#per-repo-opt-inout--banksbankid}

按仓库覆盖保存在**同一个配置文件**中，以解析后的**记忆库 ID** 为键；该 ID 显示在会话提示中。覆盖在库解析完成后应用，因此仓库移动目录后仍然有效：

```jsonc
{
  "banks": {
    "coding-agent::secret-client": { "disabled": true }, // blacklist: no memory at all
    "coding-agent::old-name": { "bank": "team::shared" }, // rename / converge banks
    "coding-agent::big-mono": { "gitIngest": "full", "retainSessions": false },
  },
}
```

任何行为字段都可按库覆盖。`bank` 可重命名目标库，但只跳转一次：先用解析出的 ID 选择配置节，再将目标视为字面量，不再读取目标库自己的配置节。多个 ID 可以指向同一共享库；库配置节中其他影响库解析的字段会被忽略。

#### 示例：两个仓库共享一个库 {#recipe-two-repos-one-shared-bank}

已知仓库名称且希望目录移动后继续生效时，可按解析出的 ID 汇合到同一目标：

```jsonc
{
  "banks": {
    "coding-agent::backend": { "bank": "team::product" },
    "coding-agent::frontend": { "bank": "team::product" },
  },
}
```

如果仓库都放在同一目录下，也可以按路径前缀覆盖该目录下现有和未来的仓库：

```jsonc
{
  "mapPathToBank": { "/Users/me/work/client-x": "client-x-memory" },
}
```

手工挑选几个仓库时适合按 ID 汇合；以整个目录作为边界时适合按路径映射，例如 `work/client-x` 下所有仓库共享记忆。

### 按目录覆盖 — `paths.<prefix>` {#per-directory-overrides--pathsprefix}

如果需要按目录使用不同的服务器或租户，而不是合并记忆库，可使用目录覆盖：

```jsonc
{
  "apiToken": "personal-key",
  "paths": {
    "~/work/client-x": { "apiToken": "client-x-key" },
    "~/work/acme": { "apiUrl": "https://memoranexus.acme.internal", "apiToken": "acme-key" },
    "~/oss": { "serverMode": "daemon" },
  },
}
```

前缀下各仓库保留自己的库，但使用相应连接设置。最长前缀优先；位于该目录外的关联 worktree 继承主工作副本的配置。该节在库解析之后、`banks.<bankId>` 之前生效，因此库级覆盖仍然优先。影响库解析或项目授权的字段（`bankId`、`mapPathToBank`、`bank`、`optInOnly`、`optInPaths` 等）在路径节中会被忽略。可覆盖 `serverMode`、`apiUrl`、`apiPort`、`apiToken` 等连接设置，让不同目录分别使用本地、远程或自建服务。请求被拒绝时会重新读取 token，但只在目录仍指向同一服务时适用。

### 记忆库如何确定 {#bank-resolution}

编码记忆默认**按仓库**隔离，工作目录按以下顺序解析：

1. `mapPathToBank`：采用最长匹配的绝对路径前缀，覆盖所有其他选择，包括明确设置的 `bankId`；仓库根目录覆盖其子目录，更深前缀优先。
2. 静态库：设置了 `bankId`，或设置 `dynamicBankId: false`。
3. 动态库：使用 `bankIdTemplate`，支持：
   - `{gitProject}`：使用 `git rev-parse --git-common-dir` 找到主 worktree，采用其目录名，使关联 worktree 共享一个库；裸仓库使用裸目录名。仓库外使用**会话启动目录**的名称，因此会话中 `cd` 到子目录仍写入原库，只有明确在子目录启动新会话才使用该目录的库。
   - `{project}`：当前工作目录名。
   - `{harness}`：请求的接入端，如 `opencode`、`claude-code`、`codex`、`antigravity-cli`、`cursor-cli`、`copilot-cli`。
   - `{channel}`／`{user}`：分别来自 `$MEMORANEXUS_CHANNEL_ID`／`$MEMORANEXUS_USER_ID`。

默认 `"coding-agent::{gitProject}"` 不区分智能体，同一仓库的 opencode、Claude Code 和 Codex 共享记忆；要按智能体拆分可使用 `"{harness}-{gitProject}"`。

每轮都会根据智能体工作目录重新解析记忆库。会话 `cd` 到其他映射前缀后，从该轮开始写入新库，不会迁移已保存的历史；返回原目录时继续追加到原库已有会话。每次切换都会在 `plugin.log` 记录警告。

### 记录记忆的来源 {#recording-where-a-memory-came-from}

按仓库建库时，库本身已说明来源；如果多个项目有意共享一个库，`retainTags` 和 `retainMetadata` 可以为会话、Git 历史和 diff、调查生命周期文档、事项标记及 `memoranexus_ingest_document` 保存的文档标记来源：

```jsonc
{
  "bankId": "shared", // one bank for everything
  "retainTags": ["project:{gitProject}", "env:work"],
  "retainMetadata": { "repo": "{gitProject}" },
}
```

可以按 `project:<repo>` 标签筛选，文档也会显示来自哪个仓库。二者支持 `bankIdTemplate` 的 `{gitProject}`、`{project}`、`{harness}`、`{channel}`、`{user}`，还支持 `{bankId}`、`{sessionId}`、`{timestamp}`、`{branch}`。`{gitProject}` 会识别关联 worktree；非会话文档的 `{sessionId}` 为 `unknown`；`{branch}` 为保存时的分支，detached HEAD 时为 `detached`，不在 Git 仓库时为 `unknown`。

Git 仓库写入的记忆还会自动记录 `metadata.branch`，便于区分未合并分支的事实与项目当前状态；如需作为标签筛选，需显式添加 `"retainTags": ["branch:{branch}"]`。插件安装前导入的历史没有分支信息，不能以当前检出的分支代替历史事实。`source:` 和 `harness:` 标签命名空间由插件保留，用户设置的同名前缀会被忽略并记录警告，以保证智能体来源准确。

#### 仅读取本仓库的记忆 {#reading-back-only-this-repos-memories}

写入时添加标签并不会自动限制读取。默认 Recall 和 Reflect 会读取共享库中的全部记忆；使用 `recallTags` 可限制读取范围：

```jsonc
{
  "bankId": "shared",
  "retainTags": ["project:{gitProject}"],
  "recallTags": ["project:{gitProject}"],
}
```

该设置适用于提示前自动注入的 Recall／Reflect 和 `memoranexus_reflect`。`{timestamp}`、`{sessionId}` 在每次保存时变化，不适合这里的读取过滤。`recallTagsMatch` 控制匹配方式：默认 `"any"` 匹配任一标签，**同时包含无标签记忆**；`"any_strict"`、`"all_strict"` 排除无标签记忆，`"all"` 要求匹配全部标签。页面搜索目前还不能按标签收窄。

### 每个仓库共用一组观察结果 {#one-set-of-beliefs-per-repo}

集成写入的文档带有 `source:chat`、`harness:<id>`、`knowledge:<kind>` 及自定义 `retainTags`，用于标记来源、筛选 Recall 并显示智能体标识；这些标签保留在事实中。

服务端整理的默认 `combined` 会按不同标签组合分别生成[观察结果](/developer/observations)。同一仓库若由两个智能体协作，就可能形成互不合并的两组结果，并产生两份整理成本。集成因此默认使用 `observationScopes: "shared"`，为每个库建立一组无标签的全局观察结果；也可以覆盖：

```jsonc
{
  "observationScopes": "combined", // one observation set per distinct tag set (server default)
  "banks": {
    "coding-agent::mono": { "observationScopes": "per_tag" }, // per-repo, like any behavioral field
  },
}
```

### 区分代码与对话 — `per_source` {#splitting-code-from-conversation--per_source}

`shared` 将仓库文档汇总到一组观察结果；`"per_source"` 在保留全局结果的同时，为每种来源另建范围，使提交与对话可以分别查询：

```jsonc
{ "observationScopes": "per_source" }
```

每个文档会进入全局范围，另外按其 `source:` 标签进入对应范围：例如会话为 `[[], ["source:chat"]]`，提交 diff 为 `[[], ["source:git"]]`。查询某个来源可使用 `tags: ["source:git"], tags_match: "exact"`，查询全局合并结果可使用 `tags: [], tags_match: "exact"`。

文档带有两个 `source:` 标签时会分别进入两个范围。提交消息初始文档同时带 `source:git` 和 `source:git-log`，因此后者只包含提交消息；`source:git` 在 `gitIngest: "full"` 时还包含各提交 diff。各范围内的整理分别去重，同一事实属于多个范围是预期行为。

不能用固定范围列表实现这一点：显式 `list[list[str]]` 会无条件应用于所有文档，不会按文档自身标签过滤；例如 `[[], ["source:git"], ["source:chat"]]` 会让聊天记录也进入 Git 范围。`per_source` 必须逐文档判断。

此模式每份文档增加一次整理处理，只读取 `source:` 标签，因此不断变化的来源标签不会意外成为独立范围。全局范围仍先写入且内容不变，无标签观察结果页面不受影响。`"per_tag"` 和 `"all_combinations"` 会进一步拆分；显式 `[["project:demo"], …]` 按字面声明范围。环境变量 `MEMORANEXUS_OBSERVATION_SCOPES` 支持标量模式，范围列表只能写在文件里。变更配置不会迁移已经整理的观察结果，只有之后的新内容使用新规则。

## 诊断与日志 {#diagnostics--logging}

所有日志位于仅文件所有者可访问的 `~/.memoranexus/coding-agents-logs/`；单个文件达到 10 MB 后轮转为 `<file>.1`。

**插件日志**供人工排查：默认为 `~/.memoranexus/coding-agents-logs/plugin.log`，可用 `MEMORANEXUS_LOG_FILE` 覆盖。各组件（包括导入引擎）写入带时间戳的 `LEVEL [scope] message` 行。默认级别为 `info`；临时排查可在配置中设 `"logLevel": "debug"`，或设置 `MEMORANEXUS_LOG_LEVEL=debug`。`debug` 还会将下述所有诊断事件同步写入此日志。

**结构化诊断事件**供程序和接入端读取：每次 Reflect 和页面获取结果写为一行 JSON，默认为 `~/.memoranexus/coding-agents-logs/diag.jsonl`，可用 `MEMORANEXUS_DIAG_FILE` 覆盖：

```json
{
  "ts": "2026-07-27T07:05:52Z",
  "harness": "claude-code",
  "event": "reflect_ok",
  "ms": 14210,
  "chars": 792,
  "query": "..."
}
```

`reflect_failed` 和 `pages_failed` 记录错误；比较启用与禁用记忆的效果时，应先检查此日志，Reflect 失败的运行实际没有获得该次反思结果。超时或 5xx 时，钩子会先尝试页面搜索，未匹配时再尝试记忆库的原始 Recall；`reflect_fallback_pages` 和 `reflect_fallback_observations` 分别记录结果，错误使用对应的 `*_failed` 事件。初始化开始记录为 `seed_started`。

当 `autoInject` 配置为检索源而非 Reflect 时，`"pages"` 写入 `inject_pages`，`"recall"` 写入 `inject_recall`，包含返回项数；失败分别写入 `inject_pages_failed`、`inject_recall_failed`。这些轮次没有执行 Reflect，因此不会写 Reflect 事件。

**工具使用记录**默认为 `~/.memoranexus/coding-agents-logs/usage.jsonl`，可用 `MEMORANEXUS_USAGE_FILE` 覆盖。每完成一轮用户对话写一行 JSON，记录智能体调用的 `memoranexus_*` 工具，以及回答是否注明来自 MemoraNexus 记忆。来源注明率只统计调用了检索工具（搜索、列表、读取、Reflect）的轮次，保存文档不要求注明来源。无论 `retainSessions` 是否写回会话，每轮结束都会记录；数据不会离开本机。按智能体汇总：

```bash
npx @memoranexus/coding-agents stats
```

### 记忆准备好了吗？ {#is-the-memory-ready-yet}

智能体可调用 `memoranexus_sync_status`，脚本可使用 `dist/status.js`：`"synced": true` 表示初始记忆已可查询。结果还包含 Git 日志新鲜度、逐提交深度导入的进度、代码库调查状态及仍在运行的提取操作。`surveyBaseline` 是上次调查开始时的 HEAD，`surveyDocs` 为已写入的调查结果文档数（0–4）；有基线但无结果时会自动重试，每个提交最多三次。调查因当前智能体不支持或找不到 CLI 而跳过、无法启动或异常退出时，插件日志会记录一行 `[survey]`。

### 重置仓库记忆 {#resetting-a-repos-memory}

在服务端删除该仓库对应的记忆库。记忆库是此集成保留的唯一状态；下次在该仓库开启会话时，会重新初始化并调查，无需清理客户端文件。

删除记忆库不可撤销。智能体不会自行执行，应先说明仓库和将丢失的内容，由所有者自行在管理界面删除。

### 可能看到的标记文档 {#marker-documents-you-may-notice}

以下文档 ID 供内部记录使用，可以忽略，也可以删除：

- `survey-baseline:<sha>`：调查运行时显示“🛰️ researching…”，结果写入后变为“✅ completed”。使用 `survey` 策略，其标记规则不会从状态文本提取事实；该文档用于计算重新调查间隔 `surveyRefreshCommits` 以及同步状态中的 `surveyBaseline`。
- `gitlog:<repo>`：汇总提交消息的初始文档，按时间从旧到新排列。初始化后只**追加** `gitlog-head:<sha>` 标签所指提交之后的新提交，避免每次重新提取整个日志。以下情况会重新完整写入（受 `seedLimit` 限制）：记录的提交不再是 HEAD 的祖先，例如 rebase 或强推；新增提交超过 `seedLimit`；或者服务端无法安全追加。

### 记忆似乎丢失时 {#when-memory-seems-to-be-missing}

Reflect、页面获取或 Retain 失败不会中断智能体，而会退化为普通的无记忆轮次并记录日志。先检查该记忆库的诊断文件中是否出现 `session_start` 和 `deepen_started`。安装插件时已运行的会话没有经历 SessionStart；安装后的第一次提示会自行修复这一点。

### 直接调用 MemoraNexus API {#calling-the-memoranexus-api-directly}

要查看服务端实际内容，请使用插件配置的 `apiUrl` 和 `apiToken`；守护进程模式地址为 `http://127.0.0.1:<apiPort>`。记忆库 ID 可从会话提示中读取，例如 `coding-agent::my-repo`，在路径中按原样使用：

```bash
API=http://localhost:8888; BANK='coding-agent::my-repo'
AUTH="Authorization: Bearer <apiToken>"   # drop the -H "$AUTH" for a server without auth
curl -s -H "$AUTH" "$API/v1/default/banks/$BANK/stats"       # memory, document and pending counts
curl -s -H "$AUTH" "$API/v1/default/banks/$BANK/documents"   # what was retained (gitlog, survey, sessions)
curl -s -H "$AUTH" -H 'Content-Type: application/json' \
  -d '{"query": "retry policy"}' "$API/v1/default/banks/$BANK/memories/recall"
```

空库、401 和记忆库 ID 与会话提示不同对应不同排查方向：分别可能是初始化尚未运行、token 错误或库解析选择了其他库。

## 会话保存更新

页面检索默认使用 `pageSearchMinScores.semantic: 0.55` 过滤向量候选。若需要兼容原行为，可按需要调整阈值。

#### 原生 oh-my-openagent {#-oh-my-openagent}

原生 oh-my-openagent CLI 可用 `omo` 安装目标，复用当前插件的记忆设置和会话写回。
