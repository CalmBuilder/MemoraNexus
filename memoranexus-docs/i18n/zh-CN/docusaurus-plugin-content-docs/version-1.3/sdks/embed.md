---
sidebar_position: 5
---

> **软件包获取：**[GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 提供 Python wheel 和源码包。项目尚未配置可信的公共 PyPI 或 npm 仓库；包管理器示例可能需要另行配置可信仓库，或者使用本地构建产物及其依赖。在支持的 Linux 系统中，可在源码目录运行 `./app.sh start` 启动服务。各集成请分别验证。

# 守护进程命令行（memoranexus-embed） {#daemon-cli-memoranexus-embed}

:::warning 历史归档与组件下载
本页记载的是继承的历史文档，并非 MemoraNexus 发行记录；历史版本尚未实测。v1.0.0 wheel 和当前源码会优先使用可用的本地 API／管理台组件；缺少组件时默认报错。显式设置 `MEMORANEXUS_EMBED_ALLOW_PACKAGE_DOWNLOAD=1` 会允许通过 `uvx` 回退查找 API 或通过 `npx` 回退查找管理台。启动器不会验证各工具配置的或默认的软件源是否可信，启用前请自行检查。项目尚未配置公开包仓库，其他依赖或模型文件可能也需要单独下载。不要假定历史运行时具有相同行为；请参阅[当前守护进程命令行文档](/sdks/embed)。下文关于 `--daemon`、只能本机访问、空闲 5 分钟退出和每库独立数据库的说法都属于未验证的历史资料，并非当前保证。v1.0.0 启动器和当前源码启动 API 时不传 `--daemon`；当前 API 守护进程默认绑定回环地址，但可显式更改；`ui start` 默认监听 `0.0.0.0`。当前 API 会忽略旧空闲超时，同一 profile 中的记忆库共用该 profile 的默认数据库。
:::


历史资料将它描述为提供自动守护进程管理的零配置本地记忆系统，面向开发、原型和单用户应用。该归档行为未验证；当前版本仍可能需要配置模型供应商和安装依赖。

## 概览 {#overview}

历史资料将 `memoranexus-embed` 描述为把 MemoraNexus API 与 PostgreSQL 数据库封装成自动管理的本地守护进程的零配置 SDK，旨在减少开发、原型和单用户应用的基础设施开销。下列是归档中的描述，不保证反映当前实现：

**工作过程：**

1. **首次命令触发启动**：归档资料称，每个 `memoranexus-embed` 命令都会检查本地守护进程是否运行。
2. **自动管理守护进程**：若进程不存在，资料称会在后台启动 `memoranexus-api --daemon`。
3. **内嵌数据库**：资料称守护进程使用 `pg0` 内嵌 PostgreSQL，无需另装数据库。
4. **命令转发**：资料称通过 HTTP 将命令转发到本地守护进程（`localhost:8888`）。
5. **自动关闭**：资料称空闲 5 分钟后进程会关闭，时间可配置。

这些都是未实测的历史描述；同一归档后文还写了“不会自动退出”。当前源码中，记忆命令按需启动，`daemon status` 只检查状态；启动器不传 `--daemon`；默认数据库按 profile 而不是按库划分；旧空闲超时参数不再使进程自动退出。当前设置和已安装版本可能不同。

**主要特点：**

归档资料列出的特点（未验证）：

- **零配置**：执行一次 `configure`。
- **自动生命周期**：守护进程按需启动并供客户端复用。
- **隔离存储**：资料声称每个记忆库有自己的内嵌 PostgreSQL；当前实现则按 profile 使用数据库。
- **仅限本机**：资料写为绑定 `127.0.0.1:8888`；当前守护进程默认回环，但主机地址可显式配置。
- **相同的记忆引擎**：资料称使用与完整 API 服务相同的核心引擎。

资料把它类比为长期记忆的 SQLite；具体依赖、模型设置和网络边界请以实际部署为准。

## 安装 {#installation}

历史资料建议通过 `uvx` 安装并声称可直接获取最新版本。以下原始示例依赖实际提供该软件包和依赖的可信来源；本项目尚未配置公开包仓库。可参考 GitHub Release 的 wheel 或源码构建，并先检查依赖来源：

:::warning 配置之前
当前实现中，非交互式 `configure` 会根据环境变量重写默认 profile 的配置，未提供的旧设置可能丢失。交互式配置也可能重写默认 profile 或创建命名 profile，并可能停止和重启所选守护进程。请先确认目标 profile 和运行中的进程，安全备份相关配置。下面的 `sk-xxxxxxxxxxxx` 等值只是占位符，不能当作真实凭据使用。
:::

```bash
# Run directly without installation
uvx memoranexus-embed@latest configure

# Or use pipx for persistent installation
pipx install memoranexus-embed
```

## 快速开始 {#quick-start}

### 1. 配置 {#1-configure}

```bash
# Interactive configuration
memoranexus-embed configure

# Or non-interactive via environment variables
export MEMORANEXUS_API_LLM_PROVIDER=openai
export MEMORANEXUS_API_LLM_API_KEY=sk-xxxxxxxxxxxx
export MEMORANEXUS_API_LLM_MODEL=gpt-4o-mini
memoranexus-embed configure
```

默认 profile 的配置保存在 `~/.memoranexus/embed`：

```bash
MEMORANEXUS_API_LLM_PROVIDER=openai
MEMORANEXUS_API_LLM_MODEL=gpt-4o-mini
MEMORANEXUS_API_LLM_API_KEY=sk-xxxxxxxxxxxx

# Daemon settings (macOS: force CPU to avoid MPS/XPC issues)
MEMORANEXUS_API_EMBEDDINGS_LOCAL_FORCE_CPU=1
MEMORANEXUS_API_RERANKER_LOCAL_FORCE_CPU=1
```

### 2. 使用记忆操作 {#2-use-memory-operations}

请先把 shell 变量 `MN_TEST_BANK_ID` 设置为你有权使用、唯一且可丢弃的测试库 ID，并确认该库的归属。ID 仅用于选择库，不能证明或授予权限。示例可能写入记忆或修改库设置，模型调用可能产生费用；`bank list` 还可能显示调用者有权看到的其他库。记忆和记忆库操作示例带有保护：变量为空时，这些代码块不会调用 CLI。其他配置和进程管理命令不受此变量保护。


```bash
if [ -n "${MN_TEST_BANK_ID:-}" ]; then
  # Store a memory
  memoranexus-embed memory retain "$MN_TEST_BANK_ID" "User prefers dark mode"

  # Query memories
  memoranexus-embed memory recall "$MN_TEST_BANK_ID" "user preferences"

  # Reasoning with memory
  memoranexus-embed memory reflect "$MN_TEST_BANK_ID" "What color scheme should I use?"
else
  printf '%s\n' 'Set MN_TEST_BANK_ID to an authorized disposable bank first.' >&2
fi
```

历史资料称首次使用会自动启动守护进程；不同命令和部署版本的实际行为请自行核对。

### 3. 打开控制中心（可选） {#3-open-the-control-center-optional}

需要通过浏览器配置或管理守护进程时，可以使用本地控制中心：

```bash
# Launch the control center and open the browser
memoranexus-embed control start

# Or use the browser wizard instead of terminal prompts during setup
memoranexus-embed configure --ui
```

控制中心只监听本机，默认地址为 `http://localhost:7878`，启动时会打印包含令牌的 URL。本地访问令牌保存在 `~/.memoranexus/control.token`，日志写入 `~/.memoranexus/control.log`。

```bash
# Pick a different control-center port for this launch
memoranexus-embed control start --port 7879

# Start without opening a browser automatically
memoranexus-embed control start --no-open

# Check, inspect, or stop the control center
memoranexus-embed control status
memoranexus-embed control logs -f
memoranexus-embed control stop
```

控制中心和记忆守护进程是两个独立进程。停止或重启控制中心不会停止已经运行的守护进程。

## 环境变量 {#environment-variables}

| 变量 | 说明 | 默认值 |
|----------|-------------|---------|
| `MEMORANEXUS_API_LLM_API_KEY` | 归档资料称必须提供模型供应商的 API 密钥；实际要求取决于所选供应商。 | - |
| `MEMORANEXUS_API_LLM_PROVIDER` | 模型供应商：`openai`、`anthropic`、`gemini`、`groq`、`minimax`、`ollama`。 | `openai` |
| `MEMORANEXUS_API_LLM_MODEL` | 模型名称。 | `gpt-5-nano` |
| `MEMORANEXUS_EMBED_DAEMON_LOG_MAX_BYTES` | 守护进程启动时，日志达到该大小则轮转；`0` 关闭轮转。 | `10485760`（10 MiB） |
| `MEMORANEXUS_EMBED_DAEMON_LOG_BACKUP_COUNT` | 保留的备份数；为 `0` 时，启动时会截断已满的日志。 | `3` |
| `MEMORANEXUS_EMBED_UI_STARTUP_TIMEOUT` | 历史资料记载的 `ui start` 等待界面响应的最长秒数；部署版本可能不同，组件可用性见上文。 | `600` |
| `MEMORANEXUS_EMBED_CONTROL_PORT` | `memoranexus-embed control start` 的默认端口。 | `7878` |

日志大小只在守护进程启动时检查，连续运行期间不会截断，因此可能超过 `MAX_BYTES`；下次启动时会把整份文件保留为第一个备份。只有定期重启时，总保留大小才大致为 `MAX_BYTES × (BACKUP_COUNT + 1)`，默认约 40 MiB。若守护进程连续运行数周，日志可继续增长；如需按该规则控制大小，应重新启动。

**供应商示例：**

```bash
# OpenAI
export MEMORANEXUS_API_LLM_PROVIDER=openai
export MEMORANEXUS_API_LLM_API_KEY=sk-xxxxxxxxxxxx
export MEMORANEXUS_API_LLM_MODEL=gpt-4o

# Groq (fast inference)
export MEMORANEXUS_API_LLM_PROVIDER=groq
export MEMORANEXUS_API_LLM_API_KEY=gsk_xxxxxxxxxxxx
export MEMORANEXUS_API_LLM_MODEL=llama-3.3-70b-versatile

# Anthropic
export MEMORANEXUS_API_LLM_PROVIDER=anthropic
export MEMORANEXUS_API_LLM_API_KEY=sk-ant-xxxxxxxxxxxx
export MEMORANEXUS_API_LLM_MODEL=claude-sonnet-4-20250514
```

## 守护进程管理 {#daemon-management}

归档资料在此处又称守护进程会一直运行到手动停止，与本页前文的 5 分钟说法矛盾。当前实现不会因空闲超时自行退出，但进程仍可能因故障终止；请结合日志和实际部署状态判断。

### 守护进程命令 {#daemon-commands}

```bash
# Check daemon status
memoranexus-embed daemon status

# View daemon logs in real-time
memoranexus-embed daemon logs -f

# Stop daemon manually
memoranexus-embed daemon stop
```

### 回收磁盘空间 {#reclaiming-disk-space}

归档资料称，通过 `uvx` 启动时每个版本会保留独立 Python 环境，示意约 1.5 GB，并建议先停止守护进程再清缓存；这个数字和历史行为尚未验证，实际占用会因环境而异。执行下方停止命令前，请确认所选 profile 和进程确实是你要停止的服务。`uv cache prune` 作用于共享的 uv 缓存，并不限于 MemoraNexus；操作前请检查其他 uv 使用方，谨慎确认清理范围。

```bash
memoranexus-embed daemon stop
uv cache prune
memoranexus-embed daemon status   # starts fresh on the current version
```

上方代码按归档原样保留；其中 status 会启动服务的注释不适用于当前实现。当前 `daemon status` 只检查状态，如需启动应显式使用 `daemon start`。

### 控制中心命令 {#control-center-commands}

```bash
# Start or reuse the local browser control center
memoranexus-embed control start

# Check whether it is running
memoranexus-embed control status

# View control-center logs
memoranexus-embed control logs -f

# Stop the control-center process
memoranexus-embed control stop
```

## 命令 {#commands}

记忆操作使用与 CLI 相同的接口。

### Retain（写入记忆） {#retain-store-memory}

```bash
if [ -n "${MN_TEST_BANK_ID:-}" ]; then
  memoranexus-embed memory retain "$MN_TEST_BANK_ID" "content"

  # With context
  memoranexus-embed memory retain "$MN_TEST_BANK_ID" "content" --context "source information"

  # Background processing
  memoranexus-embed memory retain "$MN_TEST_BANK_ID" "content" --async
else
  printf '%s\n' 'Set MN_TEST_BANK_ID to an authorized disposable bank first.' >&2
fi
```

### Recall（搜索） {#recall-search}

```bash
if [ -n "${MN_TEST_BANK_ID:-}" ]; then
  memoranexus-embed memory recall "$MN_TEST_BANK_ID" "query"

  # With budget control
  memoranexus-embed memory recall "$MN_TEST_BANK_ID" "query" --budget high

  # Show trace
  memoranexus-embed memory recall "$MN_TEST_BANK_ID" "query" --trace
else
  printf '%s\n' 'Set MN_TEST_BANK_ID to an authorized disposable bank first.' >&2
fi
```

### Reflect（生成回答） {#reflect-generate-response}

```bash
if [ -n "${MN_TEST_BANK_ID:-}" ]; then
  memoranexus-embed memory reflect "$MN_TEST_BANK_ID" "prompt"

  # With additional context
  memoranexus-embed memory reflect "$MN_TEST_BANK_ID" "prompt" --context "additional info"
else
  printf '%s\n' 'Set MN_TEST_BANK_ID to an authorized disposable bank first.' >&2
fi
```

### 记忆库管理 {#bank-management}

```bash
if [ -n "${MN_TEST_BANK_ID:-}" ]; then
  # List all banks
  memoranexus-embed bank list

  # View bank stats
  memoranexus-embed bank stats "$MN_TEST_BANK_ID"

  # Set bank name
  memoranexus-embed bank name "$MN_TEST_BANK_ID" "My Assistant"

  # Set bank mission
  memoranexus-embed bank mission "$MN_TEST_BANK_ID" "I am a helpful AI assistant"
else
  printf '%s\n' 'Set MN_TEST_BANK_ID to an authorized disposable bank first.' >&2
fi
```

## 排查问题 {#troubleshooting}

### 守护进程无法启动 {#daemon-wont-start}

查看日志：

```bash
memoranexus-embed daemon logs
# Or watch in real-time
memoranexus-embed daemon logs -f
```

常见原因：

- **缺少 API 密钥**：所选供应商需要密钥时，设置 `MEMORANEXUS_API_LLM_API_KEY`。
- **端口冲突**：其他服务占用了 8888 或当前 profile 配置的端口。
- **权限问题**：检查 `~/.memoranexus/` 目录权限。

### 守护进程立即退出 {#daemon-exits-immediately}

归档资料称守护进程不会自行停止，并建议在进程退出时查看状态和日志；实际退出也可能有其他原因：

```bash
memoranexus-embed daemon status
tail -n 100 ~/.memoranexus/daemon.log
```

### 重置配置 {#reset-configuration}

该操作会删除默认 profile 的配置，其中可能含有供应商凭据和连接设置；如有需要请先安全备份。命名 profile 使用独立配置文件。

```bash
# Remove config file and reconfigure
rm ~/.memoranexus/embed
memoranexus-embed configure
```

## 适用场景 {#when-to-use}

**适合：**

- 开发和原型验证。
- 单用户应用。
- 本地优先工具。
- 快速试验 MemoraNexus。

**不适合：**

- 生产环境的多用户部署。
- 需要从网络访问的服务。
- 高可用要求。
- 多租户应用。

生产部署请使用外部 PostgreSQL 和 [API 服务](/developer/services)。
