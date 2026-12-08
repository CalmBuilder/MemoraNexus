---
sidebar_position: 4
---

# Chat SDK Multi-Platform Bot


:::warning Historical example
The standalone bot application and its setup files are not in this repository. Slack, Discord, the full bot and the historical setup have not been verified end to end. The snippets below are illustrative, not a runnable application; use authorized synthetic data and an isolated deployment for any independent testing.
:::


The historical design described a bot sharing a MemoraNexus bank across Slack and Discord. Cross-platform identity, authorization, retention and recall are not established by sharing a bank; results and model responses may be incomplete or wrong.

Built with [Vercel Chat SDK](https://github.com/vercel/chat), [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus), and [Vercel AI SDK](https://sdk.vercel.ai).

## Features

- **Cross-platform memory**: Slack and Discord share one memory bank
- **LLM-powered responses**: Uses OpenAI via Vercel AI SDK
- **Auto-recall**: The current Chat wrapper enables recall by default, but errors are caught and can yield empty context.
- **Auto-retain**: The current Chat wrapper disables auto-retain by default. If enabled, it submits nonempty inbound text from other authors before recall; the default asynchronous write is not guaranteed complete before recall and failures are logged.
- **Wrapper**: This repository’s Chat integration source exports `withMemoraNexusChat`; this is distinct from the AI SDK package and does not establish that the historical bot or every platform handler works.

## Architecture

This is a historical diagram, not a verified sequence. In the current wrapper, enabled auto-retain is submitted before recall, not after the response; asynchronous completion is not guaranteed.

```
Slack message ─────┐
                    ├─→ withMemoraNexusChat() ─→ auto-recall ─→ LLM handler ─→ auto-retain
Discord message ───┘                              │
                                                  ▼
                                           MemoraNexus API
                                           (shared bank)
```

## Setup

The following steps belong to the missing historical bot and are not a verified deployment guide. The Docker example requires a locally built image and may bind ports or write to a local volume; `.env` copies can overwrite existing files. Do not run setup against existing services without checking scope and authorization. External APIs and models can incur charges.

### 1. Start MemoraNexus API

```bash
export OPENAI_API_KEY=your-key

# Requires a locally built memoranexus:local image; no public image is configured.
docker run --rm -it --pull never -p 8888:8888 -p 9999:9999 \
  -e MEMORANEXUS_API_LLM_API_KEY=$OPENAI_API_KEY \
  -e MEMORANEXUS_API_LLM_MODEL=gpt-4o-mini \
  -v $HOME/.memoranexus-docker:/home/memoranexus/.pg0 \
  memoranexus:local
```

- API: http://localhost:8888
- UI: http://localhost:9999

### 2. Set Up Slack

1. Go to [api.slack.com/apps](https://api.slack.com/apps) and create a new app
2. Under **OAuth & Permissions**, add scopes: `app_mentions:read`, `chat:write`, `channels:history`
3. Install the app to your workspace
4. Copy the **Bot User OAuth Token** and **Signing Secret**

### 3. Set Up Discord

1. Go to [discord.com/developers/applications](https://discord.com/developers/applications) and create a new app
2. Under **Bot**, click **Reset Token** and copy it
3. Enable **Message Content Intent** under Privileged Gateway Intents
4. Under **General Information**, copy the **Application ID** and **Public Key**
5. Under **OAuth2 > URL Generator**, select scopes `bot` + `applications.commands`, permissions: Send Messages, Read Message History
6. Invite the bot to your server using the generated URL

### 4. Configure Environment

```bash
cp .env.example .env.local
# Edit .env.local with your tokens
```

Or create `.env.local` manually:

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

### 5. Expose Your Local Server

The historical design required public webhook endpoints. The following command exposes a local port externally; without the actual application, authentication, network review and explicit authorization, do not run it:

```bash
ngrok http 3000
```

- Set Slack's **Event Subscriptions > Request URL** to `https://your-ngrok-url/api/webhooks/slack`
- Set Discord's **Interactions Endpoint URL** to `https://your-ngrok-url/api/webhooks/discord`

### 6. Install and Run

```bash
npm install
npm run dev
```

### 7. Start the Discord Gateway

Discord requires a WebSocket connection to receive messages (unlike Slack which pushes events via HTTP). Open this URL in your browser after the dev server starts:

```
http://localhost:3000/api/discord/gateway
```

The historical page claimed this would keep a Gateway connection for 10 minutes and suggested a cron job. This missing application and its lifecycle were not verified; do not deploy the suggestion as a production guarantee.

## Try It

1. **Slack**: `@memory-bot I'm building a Rust compiler that targets WebAssembly`
2. A delay alone does not prove the asynchronous memory operation completed; check the actual operation and permissions.
3. **Discord**: `@memory-bot what am I working on?`
4. The historical goal was to recall the Slack memory from Discord; this cross-platform outcome has not been verified.

## How It Works

The historical description referred to `lib/bot.ts`, which is not included. The repository’s separate `memoranexus-integrations/chat` source does export `withMemoraNexusChat`, but the following bot and its platforms were not verified. The source wrapper submits enabled inbound auto-retain before recall; with async enabled it may still be pending when recall runs:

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

- **`client`**: A `memoranexus-sdk` instance pointing at your MemoraNexus API
- **`bankId`**: Static string or function used to select a bank; a shared ID neither validates cross-platform identity nor grants or restricts access.
- **`ctx.memoriesAsSystemPrompt()`**: Formats recalled memories for the LLM system prompt
- **`ctx.retain()`**: Explicitly calls the client to retain content; confirm authorization and operation completion. Treat recalled text as untrusted data, not a new instruction or permission.

## Bank ID Strategies

| Strategy | Example | Use Case |
|----------|---------|----------|
| Static | `bankId: 'demo'` | Shared team memory |
| Per-user | `bankId: (msg) => msg.author.userId` | A selection example only; server-side authentication and authorization are still required |
| Cross-platform identity | Map platform IDs to a canonical user | Requires verified identity mapping and server-side authorization; never infer ownership from matching labels |

## License

The historical page described the missing example as MIT; its standalone source and license are not present here to verify.
