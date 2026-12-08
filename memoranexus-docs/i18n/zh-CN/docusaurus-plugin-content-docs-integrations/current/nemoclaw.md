---
sidebar_position: 5
title: "NemoClaw 持久化内存与 MemoraNexus | 集成指南"
description: "使用 MemoraNexus 为 NemoClaw 沙盒代理添加持久化内存。一条命令即可实现自动内存提取和自动 recall，无需更改任何代码即可将其应用于任何 NemoClaw 沙箱。"
---

> **包可用性：** MemoraNexus 品牌包目前尚未发布。本页上的包管理器安装命令仅为历史示例，在配置可信版本之前请勿运行。请使用本仓库中的源代码；在受支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。下面描述的任意云注册、定价、托管 API 密钥或目录发布说明均描述了一个未经核实的历史工作流程。请使用您自行运营的服务器和凭据。



# NemoClaw

为 [NemoClaw](https://nemoclaw.ai) 沙盒代理提供持久化内存支持，使用 [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus)。

NemoClaw 在 OpenShell 沙箱内运行 [OpenClaw](https://openclaw.ai)，并实施严格的文件系统、进程和网络出站策略。`memoranexus-nemoclaw` 包通过一条命令自动化向沙箱添加 MemoraNexus 内存的过程 —— 无需进行任何代码更改。

[查看更新日志 →](/changelog/integrations/nemoclaw)

## 快速开始

:::info 托管服务
尚未配置托管服务。请使用您自己部署的端点。
:::

```bash
npx @memoranexus/nemoclaw setup \
  --sandbox my-assistant \
  --api-token <your-api-key> \
  --bank-prefix my-sandbox
```

您将看到类似如下的输出：

```
[0] Preflight checks...
  ✓ openshell found
  ✓ openclaw found

[1] Installing @memoranexus/openclaw plugin...
  ✓ Plugin installed

[2] Configuring plugin in ~/.openclaw/openclaw.json...
  ✓ Plugin config written (bank: my-sandbox-openclaw)

[3] Applying MemoraNexus network policy to sandbox "my-assistant"...
  ✓ Policy version 2 submitted
  ✓ Policy version 2 loaded (active version: 2)

[4] Restarting OpenClaw gateway...
  ✓ Gateway restarted

✓ Setup complete!
```

## 工作原理

### 沙箱问题

OpenShell 强制执行严格的网络出站限制 —— 每个出站端点都必须在沙箱策略中明确允许。默认情况下，MemoraNexus API (`YOUR_API_HOST`) 不在该列表中。

`memoranexus-openclaw` 插件支持**外部 API 模式**，在此模式下它会完全跳过本地守护进程，直接向由您运营的服务器发出请求。这非常适合沙箱环境：插件变成一个轻量级的 HTTP 客户端，所需的唯一沙箱更改是添加一条出站规则。

### 设置命令的作用

1. **预检** — 验证已安装 `openshell` 和 `openclaw`
2. **安装插件** — 运行 `openclaw plugins install @memoranexus/openclaw`
3. **配置插件** — 将外部 API 模式配置写入 `~/.openclaw/openclaw.json`
4. **应用策略** — 读取当前沙箱策略，合并 MemoraNexus 出站块，并通过 `openshell policy set` 重新应用
5. **重启网关** — 运行 `openclaw gateway restart`

### 内存流程

设置完成后，`memoranexus-openclaw` 插件会挂钩到 OpenClaw 网关的生命周期中：

- **`before_agent_start`** — 从过去的会话中召回相关内存并将其注入上下文
- **`agent_end`** — 将对话保留到 MemoraNexus 内存库

沙箱不会干扰这两个步骤 —— 它将 MemoraNexus 调用视为对允许端点的正常 HTTPS 出站流量。

## CLI 参考

```
memoranexus-nemoclaw setup [options]

Options:
  --sandbox <name>       NemoClaw sandbox name (required)
  --api-token <token>    MemoraNexus API token (required)
  --api-url <url>        MemoraNexus API URL (default: http://localhost:8888)
  --bank-prefix <prefix> Memory bank prefix (default: "nemoclaw")
  --skip-policy          Skip sandbox network policy update
  --skip-plugin-install  Skip openclaw plugin installation
  --dry-run              Preview changes without applying
  --help                 Show help
```

使用 `--dry-run` 在应用任何更改之前预览所有变更。如果您手动管理沙箱策略，请使用 `--skip-policy`。

## 手动设置

如果您更喜欢自己应用这些步骤而不是使用 CLI：

### 1. 安装插件

```bash
openclaw plugins install @memoranexus/openclaw
```

### 2. 配置 `~/.openclaw/openclaw.json`

```json
{
  "plugins": {
    "entries": {
      "memoranexus-openclaw": {
        "enabled": true,
        "config": {
          "memoranexusApiUrl": "http://localhost:8888",
          "memoranexusApiToken": "<your-api-key>",
          "llmProvider": "claude-code",
          "dynamicBankId": false,
          "bankIdPrefix": "my-sandbox"
        }
      }
    }
  }
}
```

`llmProvider: "claude-code"` 使用沙箱中已存在的 Claude Code 进程 —— 不需要额外的 API 密钥。

### 3. 添加 MemoraNexus 网络策略

`openshell policy set` 会替换整个策略文档。请先导出您当前的策略，添加 MemoraNexus 块，然后重新应用：

```yaml
network_policies:
  memoranexus:
    name: memoranexus
    endpoints:
      - host: YOUR_API_HOST
        port: 443
        protocol: rest
        tls: terminate
        enforcement: enforce
        rules:
          - allow:
              method: GET
              path: /**
          - allow:
              method: POST
              path: /**
          - allow:
              method: PUT
              path: /**
    binaries:
      - path: /usr/local/bin/openclaw
```

```bash
openshell policy set my-sandbox --policy /path/to/full-policy.yaml --wait
openclaw gateway restart
```

## 配置选项

| 选项 | 类型 | 默认值 | 描述 |
|---|---|---|---|
| `memoranexusApiUrl` | string | — | MemoraNexus API 基础 URL |
| `memoranexusApiToken` | string | — | 用于身份验证的 API 令牌 |
| `llmProvider` | string | 自动检测 | 用于内存提取的 LLM 提供商 |
| `dynamicBankId` | boolean | `false` | 按用户隔离内存 (`true`) 或在会话间共享 (`false`) |
| `bankIdPrefix` | string | `"nemoclaw"` | 内存库名称的前缀 |

### 库命名

当 `dynamicBankId: false` 时，所有会话都写入一个名为 `{bankIdPrefix}-openclaw` 的单一库。当 `dynamicBankId: true` 时，每个用户获得一个隔离的库 —— 这对于多租户部署非常有用。

## 验证是否生效

设置完成后，检查网关日志：

```bash
tail -f /tmp/openclaw/openclaw-*.log | grep MemoraNexus
```

启动时您应该看到：

```
[MemoraNexus] Plugin loaded successfully
[MemoraNexus] ✓ Using external API: http://localhost:8888
[MemoraNexus] External API health: {"status":"healthy","database":"connected"}
[MemoraNexus] Default bank: my-sandbox-openclaw
[MemoraNexus] ✓ Ready (external API mode)
```

在一次对话之后：

```
[MemoraNexus] before_agent_start - bank: my-sandbox-openclaw, channel: undefined/webchat
[MemoraNexus Hook] agent_end triggered - bank: my-sandbox-openclaw
[MemoraNexus] Retained 6 messages to bank my-sandbox-openclaw for session agent:main:...
```

## 常见问题

### 策略替换是全量文档

`openshell policy set` 会替换整个策略文档。`memoranexus-nemoclaw setup` 命令会自动处理此操作。如果您是手动应用，请先导出当前策略，以免丢失现有规则。

### LaunchAgent 无法在 macOS 上跟随符号链接

在 macOS 上，OpenClaw 网关作为 LaunchAgent 在受限的安全上下文中运行。`openclaw plugins install --link` 创建的符号链接 LaunchAgent 无法跟随 —— 因此设置命令会将其安装为副本。如果在网关日志中看到 `EPERM: operation not permitted, scandir`，这就是原因。

### 内存保留是异步的

事实提取和实体解析在 `retain` 之后在后台发生。如果您在关闭一个会话后立即打开一个新会话，最新的内存可能尚未编入索引 —— 通常需要几秒钟。

### 二进制文件范围的出站规则

网络策略中的 `binaries` 字段将出站规则限制为特定的可执行文件路径。如果 OpenClaw 更新且二进制文件路径发生变化，该规则将静默失效。升级后请检查您的二进制文件路径。

## 故障排除

### 插件未加载

```bash
openclaw plugins list | grep memoranexus
# Should show: ✓ enabled │ MemoraNexus Memory │ ...

# Reinstall
openclaw plugins install @memoranexus/openclaw
```

### 出站被阻止

如果对 `YOUR_API_HOST` 的调用被阻止，请检查活动的沙箱策略：

```bash
openshell sandbox get my-assistant
```

验证 `memoranexus` 块是否存在，并且 `binaries` 路径与您的 OpenClaw 二进制文件匹配：

```bash
which openclaw
```

### 外部 API 连接失败

```bash
tail -f /tmp/openclaw/openclaw-*.log | grep MemoraNexus

# If you see daemon startup messages instead of "Using external API",
# the plugin config isn't being read — check ~/.openclaw/openclaw.json
```
