---
sidebar_position: 8
---

# Go Memory-Augmented API


:::warning Historical example: application source unavailable
This repository does not contain this standalone application, and no external cookbook source is configured. The commands, output and claimed behavior below are historical reference, not a runnable application from this checkout; they have not been verified end to end. Some commands use fixed bank IDs or can overwrite files, and model calls may incur charges. Bank names and tags are not authentication or authorization. Historical Docker port mappings can expose services to the network; configure authentication and restrict access. Related adapter source may still be present in this repository.

For an API exercise using the current project, see [Business scenarios](/developer/business-scenarios) and the [API quickstart](/developer/api/quickstart).
:::


A Go HTTP microservice demonstrating per-user memory isolation with MemoraNexus. Remembers each user's tech stack, problems solved, and preferences to provide personalized assistance.

## Features

- 🔐 **Per-User Isolation**: Each user gets their own memory bank
- 🧠 **Context-Aware Responses**: Uses recall + reflect for personalized answers
- 🏃 **Fire-and-Forget Memory**: Background goroutines store interactions without blocking responses
- 🏷️ **Tag-Based Partitioning**: Organize memories by type (projects, debugging, preferences)

## Setup

### 1. Start MemoraNexus

```bash
export OPENAI_API_KEY=your-key

# Requires a locally built memoranexus:local image; no public image is configured.
docker run --rm -it --pull never -p 8888:8888 -p 9999:9999 \
  -e MEMORANEXUS_API_LLM_API_KEY=$OPENAI_API_KEY \
  -e MEMORANEXUS_API_LLM_MODEL=o3-mini \
  -v $HOME/.memoranexus-docker:/home/memoranexus/.pg0 \
  memoranexus:local
```

### 2. Run the service

```bash
go run main.go
```

### 3. Try it out

```bash
# Store memories
curl -s localhost:8080/learn -d '{
  "user_id": "alice",
  "content": "I am building a Go microservice with gRPC and PostgreSQL",
  "tags": ["project"]
}'

curl -s localhost:8080/learn -d '{
  "user_id": "alice",
  "content": "I prefer structured logging with slog over zerolog",
  "tags": ["preferences"]
}'

# Ask questions (uses recall + reflect)
curl -s localhost:8080/ask -d '{
  "user_id": "alice",
  "query": "What tech stack am I using?"
}' | jq .

# Raw memory recall
curl -s "localhost:8080/recall/alice?q=database" | jq .
```

## API Endpoints

- `POST /learn` - Store new information for a user
- `POST /ask` - Ask a question using the user's memories
- `GET /recall/{userID}?q=query` - Direct memory recall
- `GET /health` - Health check

## Key Patterns

**Per-User Banks**: Each user gets an isolated memory bank (`user-alice`, `user-bob`)

**Async Memory Storage**: Interactions are stored in background goroutines:

```go
go func() {
    bgCtx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
    defer cancel()

    retainReq := memoranexus.RetainRequest{
        Items: []memoranexus.MemoryItem{{
            Content: interaction,
            Context: *memoranexus.NewNullableString(memoranexus.PtrString("Q&A interaction")),
        }},
    }
    client.MemoryAPI.RetainMemories(bgCtx, bankID).RetainRequest(retainReq).Execute()
}()
```

**Tag-Based Filtering**: Partition memories within a bank by type for scoped retrieval

## Learn More

- [Go SDK Documentation](/sdks/go)
- [MemoraNexus repository](https://github.com/CalmBuilder/MemoraNexus)
