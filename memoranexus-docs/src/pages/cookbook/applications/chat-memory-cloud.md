---
sidebar_position: 3
---

> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.


# Chat Memory App (historical example)


:::info Historical example
This page describes an upstream example. Its application source is not provided in this repository, so the steps below have not been verified for MemoraNexus. No managed cloud is configured.
:::


The historical example describes a chat application using memory from a configured server and OpenAI or Groq for language model responses. The steps and model availability are unverified; model calls may incur charges. See the [tested business scenarios](/developer/business-scenarios) for examples available in this repository.

## Features

- 🧠 **Persistent Memory**: Each user gets their own memory bank that remembers conversations
- 🗄️ **Memory server**: The example requires a MemoraNexus server you operate
- 🔀 **Selectable LLM**: Choose between OpenAI (GPT-4o) or Groq (Qwen 32B)
- 🎯 **Per-User Context**: Separate memory banks with automatic context retrieval; enforce access with server-side authorization
- 💬 **Real-time Chat**: Instant responses with memory-augmented context

## Setup

### 1. Get API Keys

- **MemoraNexus** — Configure a server you operate and its credentials if required
- **OpenAI** — https://platform.openai.com/api-keys
- **Groq** (alternative) — https://console.groq.com/home; check current availability and pricing with the provider

### 2. Configure Environment

Edit `.env.local` with your API keys and preferred provider:

```bash
# LLM Provider: "openai" or "groq"
LLM_PROVIDER=openai

# OpenAI (required if LLM_PROVIDER=openai)
OPENAI_API_KEY=sk-your-key-here

# Groq (required if LLM_PROVIDER=groq)
GROQ_API_KEY=gsk_your-key-here

# MemoraNexus server you operate
MEMORANEXUS_API_URL=http://localhost:8888
MEMORANEXUS_API_KEY=example-api-key
```

You can also override the model with `LLM_MODEL` (defaults to `gpt-4o` for OpenAI, `qwen/qwen3-32b` for Groq).

### 3. Install Dependencies

```bash
npm install
```

### 4. Run the App

```bash
npm run dev
```

Open http://localhost:3000 in your browser.

## How It Works

1. **User Identity**: Each browser session gets a unique user ID
2. **Memory Bank Creation**: First message creates a personal memory bank on the configured server
3. **Context Retrieval**: Before responding, relevant memories are recalled
4. **Memory Augmented Response**: LLM generates responses with memory context
5. **Conversation Storage**: Each conversation is retained for future context

## Architecture

```
User Message
     ↓
Next.js API Route (/api/chat)
     ↓
MemoraNexus server recall() → Get relevant memories
     ↓
OpenAI or Groq → Generate response with memory context
     ↓
MemoraNexus server retain() → Store conversation
     ↓
Response to User
```

## Memory Bank Structure

The historical design uses a separate bank for each user. Bank separation alone does not enforce authorization. The example bank contains:
- **Name**: "Chat Memory for [userId]"
- **Background**: Conversational AI assistant context
- **Disposition**: Empathetic (4), Low Skepticism (2), Balanced Literalism (3)

## Try It Out

1. **First Conversation**: Tell the assistant about yourself
   - "Hi! I'm a software engineer from San Francisco. I love Python and machine learning."

2. **Second Conversation**: Ask what it remembers
   - "What do you know about me?"
   - "What programming languages do I like?"

3. **Context Building**: Continue sharing preferences
   - "I prefer VS Code over other editors"
   - "I'm working on a React project"

4. **Memory Verification**: Open the console provided by your server operator to inspect stored memories

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `LLM_PROVIDER` | `openai` | LLM provider: `openai` or `groq` |
| `LLM_MODEL` | auto | Model override (defaults: `gpt-4o` / `qwen/qwen3-32b`) |
| `OPENAI_API_KEY` | — | Required when using OpenAI |
| `GROQ_API_KEY` | — | Required when using Groq |
| `MEMORANEXUS_API_URL` | `http://localhost:8888` | MemoraNexus API endpoint |
| `MEMORANEXUS_API_KEY` | — | Your MemoraNexus API key |
