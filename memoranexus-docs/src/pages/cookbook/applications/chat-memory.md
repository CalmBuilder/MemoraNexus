---
sidebar_position: 2
---

# Chat Memory App


:::warning Historical example: application source unavailable
This repository does not contain this standalone application, and no external cookbook source is configured. The commands, output and claimed behavior below are historical reference, not a runnable application from this checkout; they have not been verified end to end. Some commands use fixed bank IDs or can overwrite files, and model calls may incur charges. Bank names and tags are not authentication or authorization. Historical Docker port mappings can expose services to the network; configure authentication and restrict access. Related adapter source may still be present in this repository.

For an API exercise using the current project, see [Business scenarios](/developer/business-scenarios) and the [API quickstart](/developer/api/quickstart).
:::


A demo chat application that uses Groq's `qwen/qwen3-32b` model with MemoraNexus for persistent per-user memory.

## Features

- 🧠 **Persistent Memory**: Each user gets their own memory bank that remembers conversations
- 🚀 **Fast AI**: Powered by Groq's high-speed inference
- 🎯 **Per-User Context**: Isolated memory per user with automatic context retrieval
- 💬 **Real-time Chat**: Instant responses with memory-augmented context

## Setup

### 1. Start MemoraNexus API

First, start the MemoraNexus API server using Docker:

```bash
export GROQ_API_KEY=your_groq_api_key_here

# Start MemoraNexus with Groq as the LLM provider
# Requires a locally built memoranexus:local image; no public image is configured.
docker run --rm -it --pull never -p 8888:8888 -p 9999:9999 \
  -e MEMORANEXUS_API_LLM_PROVIDER=groq \
  -e MEMORANEXUS_API_LLM_API_KEY=$GROQ_API_KEY \
  -e MEMORANEXUS_API_LLM_MODEL="openai/gpt-oss-20b" \
  -v $HOME/.memoranexus-docker:/home/memoranexus/.pg0 \
  memoranexus:local
```

- **API**: http://localhost:8888
- **Control Plane UI**: http://localhost:9999

### 2. Configure Environment

> The historical command below overwrites `.env.local`. Do not run it over an existing file.

Copy your Groq API key to the environment file:

```bash
# Update .env.local with your Groq API key
echo "GROQ_API_KEY=your_groq_api_key_here" > .env.local
echo "MEMORANEXUS_API_URL=http://localhost:8888" >> .env.local
```

For Groq setup and current pricing, consult the provider: https://console.groq.com/home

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
2. **Memory Bank Creation**: First message creates a personal memory bank in MemoraNexus
3. **Context Retrieval**: Before responding, relevant memories are retrieved
4. **Memory Augmented Response**: Groq generates responses with memory context
5. **Conversation Storage**: Each conversation is stored for future context

## Architecture

```
User Message
     ↓
Next.js API Route (/api/chat)
     ↓
MemoraNexus.recall() → Get relevant memories
     ↓
Groq API → Generate response with memory context
     ↓
MemoraNexus.retain() → Store conversation
     ↓
Response to User
```

## Memory Bank Structure

Each user gets their own isolated memory bank with:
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

4. **Memory Verification**: Visit the MemoraNexus Control Plane at http://localhost:9999 to see stored memories

## Development

- **Groq Model**: Uses `qwen/qwen3-32b` for fast, high-quality responses
- **Memory Storage**: Automatic conversation retention with context categorization
- **Memory Retrieval**: Semantic search with 2048 token budget for relevant context
