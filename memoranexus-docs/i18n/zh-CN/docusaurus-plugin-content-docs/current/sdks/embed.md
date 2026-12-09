---
sidebar_position: 5
---

> **软件包获取：**[GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 提供 Python wheel 和源码包。项目尚未配置可信的公共 PyPI 或 npm 仓库；包管理器示例可能需要另行配置可信仓库，或者使用本地构建产物及其依赖。在支持的 Linux 系统中，可在源码目录运行 `./app.sh start` 启动服务。各集成请分别验证。

# 守护进程命令行（memoranexus-embed） {#daemon-cli-memoranexus-embed}

本地记忆命令行提供自动守护进程管理，适用于开发、原型和单用户应用。使用时仍可能需要配置模型供应商和安装依赖。

## 概览 {#overview}

`memoranexus-embed` 将 MemoraNexus API 与 PostgreSQL 数据库组织为本地管理的守护进程。每个 profile 默认使用自己的 pg0 实例，也可以配置外部 PostgreSQL。

**工作过程：**

1. **记忆命令按需启动**：转发记忆命令时，CLI 会检查该 profile 的守护进程是否运行；`daemon status` 等管理命令只检查状态。
2. **自动管理守护进程**：如果尚未运行，启动器会把 API 作为后台进程启动；它不会传入 `--daemon` 参数。
3. **数据库**：默认使用 `pg0` 内嵌 PostgreSQL，也可以配置外部数据库 URL。
4. **转发命令**：通过 HTTP 把命令发送给本地守护进程。默认 profile 的端口通常是 8888，可修改；命名 profile 可以使用其他端口。
5. **运行时长**：守护进程一直运行到被停止；旧的空闲超时参数会被忽略。

**主要特点：**

- **引导式配置**：可通过 CLI 或本地控制中心配置模型供应商。
- **自动生命周期**：profile 的守护进程按需启动，使用同一 profile 的客户端可以复用。
- **按 profile 保存**：不同 profile 默认使用各自的 pg0 实例；同一 profile 内的记忆库共用该 profile 的数据库。
- **默认使用回环地址**：默认 profile 使用 8888 端口；显式设置主机地址可以改变守护进程监听范围。
- **相同的记忆引擎**：使用与完整 API 服务相同的核心引擎。

这是一种本地开发选项；需要网络访问时，应使用外部 PostgreSQL 部署 API 服务。

## 安装 {#installation}

如果你已配置提供 `memoranexus-embed` 和依赖项的可信软件包仓库，可以使用 `uvx` 或 `pipx`。本项目尚未配置公共包仓库；否则请使用 GitHub Release 的 wheel 或从源码构建，并从可信来源获取依赖：

:::warning 配置之前
当前实现中，非交互式 `configure` 会根据环境变量重写默认 profile 的配置，未提供的旧设置可能丢失。交互式配置也可能重写默认 profile 或创建命名 profile，并可能停止和重启所选守护进程。请先确认目标 profile 和运行中的进程，安全备份相关配置。下面的 `sk-xxxxxxxxxxxx` 等值只是占位符，不能当作真实凭据使用。
:::

```bash
# Run directly without installation
uvx memoranexus-embed@latest configure

# Or use pipx for persistent installation
pipx install memoranexus-embed
```

v1.0.0 发布 wheel 与当前源码会先尝试使用可用的本地 API 或已构建／安装的管理台。找不到所需组件时，默认会报错。显式设置 `MEMORANEXUS_EMBED_ALLOW_PACKAGE_DOWNLOAD=1` 会允许通过 `uvx` 回退查找 API 或通过 `npx` 回退查找管理台。这些工具可能使用各自配置的或默认的软件源，启动器不会验证来源是否可信；启用前请自行检查。本项目尚未为这些包配置公开仓库。回退时可能下载软件包，其他依赖或模型文件也可能需要单独获取。`ui start` 启动的管理台和本地 `control` 控制中心是不同组件：管理台默认监听 `0.0.0.0`，可以用 `--hostname` 修改；控制中心监听回环地址。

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

如果守护进程尚未运行，记忆命令会按需启动它。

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
| `MEMORANEXUS_API_LLM_API_KEY` | 所选模型供应商要求时使用的 API 密钥。 | - |
| `MEMORANEXUS_API_LLM_PROVIDER` | 模型供应商：`openai`、`anthropic`、`gemini`、`groq`、`minimax`、`ollama`。 | `openai` |
| `MEMORANEXUS_API_LLM_MODEL` | 模型名称。 | `gpt-6-luna` |
| `MEMORANEXUS_EMBED_DAEMON_LOG_MAX_BYTES` | 守护进程启动时，日志达到该大小则轮转；`0` 关闭轮转。 | `10485760`（10 MiB） |
| `MEMORANEXUS_EMBED_DAEMON_LOG_BACKUP_COUNT` | 保留的备份数；为 `0` 时，启动时会截断已满的日志。 | `3` |
| `MEMORANEXUS_EMBED_UI_STARTUP_TIMEOUT` | `ui start` 等待界面响应的最长秒数；界面进程提前退出时会更早失败。组件查找和可选下载见上文。 | `600` |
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

守护进程会持续运行到你将其停止，不会因为空闲自行退出，因此长时间运行的 retain、reflect 或整理任务不会被空闲超时中断。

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

使用 `uvx` 启动时，不同版本可能留下缓存的 Python 环境，具体占用因环境而异。需要清理时，先停止守护进程。`uv cache prune` 作用于共享的 uv 缓存，并不限于 MemoraNexus；运行前请先确认其他 uv 使用方。

```bash
memoranexus-embed daemon stop
uv cache prune
memoranexus-embed daemon status   # check whether the daemon is stopped
memoranexus-embed daemon start    # explicitly start the daemon again
```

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

守护进程不会因空闲自行停止；若退出，可能是启动失败或进程崩溃。请查看状态和日志：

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
