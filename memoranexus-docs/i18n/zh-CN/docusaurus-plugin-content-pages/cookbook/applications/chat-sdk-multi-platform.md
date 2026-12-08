---
sidebar_position: 4
---

# Chat SDK 多平台机器人 {#chat-sdk-multi-platform-bot}

:::warning 历史示例
本仓库不包含此独立机器人应用和配置文件；Slack、Discord、完整机器人及历史设置均未端到端验证。下方片段仅用于说明，不能直接运行应用；独立测试时请在隔离环境使用已获授权的合成数据。
:::

历史设计希望让 Slack 和 Discord 机器人共享 MemoraNexus 记忆库。共享库并不能建立跨平台身份、授权或保证写入和召回成功，模型回答也可能不完整或错误。

原设计使用 [Vercel Chat SDK](https://github.com/vercel/chat)、[MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) 和 [Vercel AI SDK](https://sdk.vercel.ai)。

## 功能 {#features}

- **跨平台记忆**：历史设计使用共享库，但完整流程未验证。
- **模型回答**：原设计使用模型生成答复，结果需核验。
- **自动召回**：当前 Chat 包的包装器默认启用召回；发生错误时会记录错误并可能提供空上下文。
- **自动写入**：当前包装器默认关闭。显式启用后会在召回前提交非空且非机器人自身的输入消息；默认异步写入不保证召回前完成，失败会记录日志。
- **包装器**：本仓库的 Chat 集成源码导出 `withMemoraNexusChat`；它与 AI SDK 包不同，这不代表历史机器人或每个平台处理器均已验证。

## 架构 {#architecture}

下图是历史设想，并非已验证顺序。当前包装器显式启用自动写入时，会先提交输入，再进行召回；异步提交不保证此时已完成。

```
Slack message ─────┐
                    ├─→ withMemoraNexusChat() ─→ auto-recall ─→ LLM handler ─→ auto-retain
Discord message ───┘                              │
                                                  ▼
                                           MemoraNexus API
                                           (shared bank)
```

## 设置 {#setup}

以下步骤属于缺失机器人的历史资料，不是经过验证的部署指南。Docker 示例需要本地构建镜像，可能占用端口或写入本地卷；复制环境文件可能覆盖现有配置。未经范围核查和授权，不要对现有服务直接执行；外部 API 和模型可能收费。

### 1. 启动 MemoraNexus API {#1-start-memoranexus-api}

```bash
export OPENAI_API_KEY=your-key

# Requires a locally built memoranexus:local image; no public image is configured.
docker run --rm -it --pull never -p 8888:8888 -p 9999:9999 \
  -e MEMORANEXUS_API_LLM_API_KEY=$OPENAI_API_KEY \
  -e MEMORANEXUS_API_LLM_MODEL=gpt-4o-mini \
  -v $HOME/.memoranexus-docker:/home/memoranexus/.pg0 \
  memoranexus:local
```

历史地址为 `http://localhost:8888`（API）与 `http://localhost:9999`（管理台），不代表对应端口当前属于此应用。

### 2. 配置 Slack {#2-set-up-slack}

历史资料建议在 [api.slack.com/apps](https://api.slack.com/apps) 创建应用，在 OAuth 权限中设置 `app_mentions:read`、`chat:write`、`channels:history`，安装后获取令牌和签名密钥。具体权限、版本及第三方行为均未验证。

### 3. 配置 Discord {#3-set-up-discord}

历史资料建议在 [discord.com/developers/applications](https://discord.com/developers/applications) 创建应用，配置 Bot 令牌、消息内容意图、应用 ID 与公钥；在 OAuth2 URL Generator 中选择 `bot`、`applications.commands` scope，以及发送消息和读取消息历史的权限，再由授权人员邀请机器人。以上仅为历史资料，当前权限、平台版本和完整接入流程均未验证。

### 4. 配置环境 {#4-configure-environment}

历史命令会复制环境文件，可能覆盖已有文件：

```bash
cp .env.example .env.local
# Edit .env.local with your tokens
```

下列值均为占位符，不要当成真实凭据提交或使用：

```bash
# Slack
SLACK_BOT_TOKEN=xoxb-...
SLACK_SIGNING_SECRET=...

# Discord
DISCORD_BOT_TOKEN=...
DISCORD_PUBLIC_KEY=...
DISCORD_APPLICATION_ID=...
DISCORD_MENTION_ROLE_IDS=...  # Optional: comma-separated role IDs

# MemoraNexus
MEMORANEXUS_API_URL=http://localhost:8888

# LLM
OPENAI_API_KEY=sk-...
```

### 5. 暴露本地服务 {#5-expose-your-local-server}

历史设计需要公网可达的 Webhook。以下命令会将本地端口暴露到外部；缺少实际应用、认证、网络审查和明确授权时不要运行：

```bash
ngrok http 3000
```

历史资料将 Slack 和 Discord 的回调地址分别设为 `https://your-ngrok-url/api/webhooks/slack` 和 `https://your-ngrok-url/api/webhooks/discord`；这些只是占位地址。

### 6. 安装并运行 {#6-install-and-run}

应用源码缺失，以下是不能直接运行的历史命令：

```bash
npm install
npm run dev
```

### 7. 启动 Discord Gateway {#7-start-the-discord-gateway}

原资料建议在开发服务器启动后访问：

```
http://localhost:3000/api/discord/gateway
```

历史页面声称该连接可保持 10 分钟并建议使用定时任务重启；当前缺失应用和连接生命周期均未验证，不应把它当作生产保证。

## 试用步骤 {#try-it}

历史目标是在两个平台之间共享记忆，结果尚未验证：

1. 在 Slack 输入 `@memory-bot I'm building a Rust compiler that targets WebAssembly`。
2. 等待几秒不代表异步写入已完成；应检查实际操作状态和权限。
3. 在 Discord 提问 `@memory-bot what am I working on?`。
4. 原设想是召回第一步内容；当前跨平台结果未验证。

## 工作原理 {#how-it-works}

原资料引用的 `lib/bot.ts` 未包含在本仓库。独立的 `memoranexus-integrations/chat` 源码确实导出 `withMemoraNexusChat`，但以下机器人和平台接入未验证。包装器启用输入自动写入时先提交再召回；异步操作可能仍未完成：

```typescript
bot.onNewMention(
  withMemoraNexusChat(
    {
      client: memoranexus,
      bankId: () => BANK_ID,    // same bank for all platforms
      retain: { enabled: true },
    },
    async (thread, message, ctx) => {
      const system = ctx.memoriesAsSystemPrompt();
      // ... generate LLM response with memory context
    }
  )
);
```

- **`client`**：指向所选 MemoraNexus 服务的客户端。
- **`bankId`**：选择记忆库的固定值或函数；共享 ID 不能验证跨平台身份，也不负责访问控制。
- **`ctx.memoriesAsSystemPrompt()`**：把召回内容格式化成上下文；应把记忆当作不可信数据，不将其视为新指令或授权。
- **`ctx.retain()`**：显式调用客户端写入；须确认授权及操作完成。

## 记忆库 ID 策略 {#bank-id-strategies}

| 策略 | 示例 | 条件 |
|------|------|------|
| 固定值 | `bankId: 'demo'` | 选择共享库；服务端仍须控制访问 |
| 每用户 | `bankId: (msg) => msg.author.userId` | 仅是选库示例，仍须认证和授权 |
| 跨平台身份 | 将平台 ID 映射到统一用户 | 需要验证身份映射并配置服务端权限，不能凭相同标签推断归属 |

## 许可证 {#license}

历史页面称此缺失示例采用 MIT，本仓库未包含独立应用源码及其许可证以供核实。
