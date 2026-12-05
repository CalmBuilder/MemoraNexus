> **Package availability:** MemoraNexus-branded packages are not currently published. Package-manager installation commands on this page are historical examples and should not be run until a trusted release is configured. Use the source in this repository; on supported Linux systems, start the server from the repository root with `./app.sh start`. Individual integrations require separate validation.


# Quick Start

Get up and running with MemoraNexus in 60 seconds.

{/* Import raw source files */}

## Clients

<ClientsGrid />

## Start the API Server

### pip (API only)

```bash
pip install memoranexus-api
export OPENAI_API_KEY=sk-xxx
export MEMORANEXUS_API_LLM_API_KEY=$OPENAI_API_KEY

memoranexus-api
```

API available at [http://localhost:8888](http://localhost:8888/docs)

### Docker (Full Experience)

```bash

export OPENAI_API_KEY=sk-xxx

# Requires a locally built memoranexus:local image; no public image is configured.
docker run -it --pull never --name memoranexus --restart unless-stopped --shm-size=1g -p 8888:8888 -p 9999:9999 \
  -e MEMORANEXUS_API_LLM_API_KEY=$OPENAI_API_KEY \
  -v $HOME/.memoranexus-docker:/home/memoranexus/.pg0 \
  memoranexus:local
```

- **API**: http://localhost:8888
- **Control Plane** (Web UI): http://localhost:9999

> **💡 Set a stable `MEMORANEXUS_API_WORKER_ID` in production**
>
The worker uses the container hostname as its identity, which Docker sets to the container ID by default. That value changes on every restart, so any task that was being processed when the container went down stays parked under the old ID with no way for the new container to recognize it as its own.

Set `MEMORANEXUS_API_WORKER_ID` to a stable value (e.g., `-e MEMORANEXUS_API_WORKER_ID=memoranexus-prod`) so the worker keeps the same identity across restarts. This is recommended even for single-container deployments. For diagnosis and recovery commands, see [Admin CLI - Recovering stuck operations](../admin-cli.md#recovering-stuck-or-zombie-operations).
> **💡 LLM Provider**
>
MemoraNexus requires an LLM with structured output support. Recommended: **Groq** with `gpt-oss-20b` for fast, cost-effective inference.
See [LLM Providers](../models.md#llm) for more details.
---

## Use the Client

### Python

```bash
pip install memoranexus-sdk
```

```python
from memoranexus_client import MemoraNexus

client = MemoraNexus(base_url="http://localhost:8888")

# Retain: Store information
client.retain(bank_id="my-bank", content="Alice works at Google as a software engineer")

# Recall: Search memories
client.recall(bank_id="my-bank", query="What does Alice do?")

# Reflect: Generate disposition-aware response
client.reflect(bank_id="my-bank", query="Tell me about Alice")
```

### Node.js

```bash
npm install memoranexus-sdk
```

```javascript
import { MemoraNexusClient } from 'memoranexus-sdk';

const client = new MemoraNexusClient({ baseUrl: 'http://localhost:8888' });

// Retain: Store information
await client.retain('my-bank', 'Alice works at Google as a software engineer');

// Recall: Search memories
await client.recall('my-bank', 'What does Alice do?');

// Reflect: Generate response
await client.reflect('my-bank', 'Tell me about Alice');
```

### CLI

```bash
# Run from the repository root with the Rust toolchain installed.
cargo build --release --manifest-path memoranexus-cli/Cargo.toml
```

```bash
# Retain: Store information
memoranexus memory retain my-bank "Alice works at Google as a software engineer"

# Recall: Search memories
memoranexus memory recall my-bank "What does Alice do?"

# Reflect: Generate response
memoranexus memory reflect my-bank "Tell me about Alice"
```

### Go

```bash
go get github.com/CalmBuilder/MemoraNexus/memoranexus-clients/go
```

```go
cfg := memoranexus.NewConfiguration()
cfg.Servers = memoranexus.ServerConfigurations{
	{URL: "http://localhost:8888"},
}
client := memoranexus.NewAPIClient(cfg)
ctx := context.Background()

// Retain a memory
retainReq := memoranexus.RetainRequest{
	Items: []memoranexus.MemoryItem{
		{Content: memoranexus.TextContent("Alice works at Google")},
	},
}
client.MemoryAPI.RetainMemories(ctx, "my-bank").RetainRequest(retainReq).Execute()

// Recall memories
recallReq := memoranexus.RecallRequest{
	Query: "What does Alice do?",
}
resp, _, _ := client.MemoryAPI.RecallMemories(ctx, "my-bank").RecallRequest(recallReq).Execute()
for _, r := range resp.Results {
	fmt.Println(r.Text)
}

// Reflect - generate response
reflectReq := memoranexus.ReflectRequest{
	Query: "Tell me about Alice",
}
answer, _, _ := client.MemoryAPI.Reflect(ctx, "my-bank").ReflectRequest(reflectReq).Execute()
fmt.Println(answer.GetText())
```

---

## What's Happening

| Operation | What it does |
|-----------|--------------|
| **Retain** | Content is processed, facts are extracted, entities are identified and linked in a knowledge graph |
| **Recall** | Four search strategies (semantic, keyword, graph, temporal) run in parallel to find relevant memories |
| **Reflect** | Retrieved memories are used to generate a disposition-aware response |

---

## Integrations

Browse all supported integrations in the Integrations Hub.

## Next Steps

- [**Retain**](./retain.md) — Advanced options for storing memories
- [**Recall**](./recall.md) — Search and retrieval strategies
- [**Reflect**](./reflect.md) — Disposition-aware reasoning
- [**Memory Banks**](./memory-banks.md) — Configure disposition and mission
- [**Server Deployment**](../installation.md) — Docker Compose, Helm, and production setup
