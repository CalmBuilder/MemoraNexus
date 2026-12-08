
> **Package availability:** The [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) includes Python wheels and source archives. This project has not configured a trusted public PyPI or npm registry. Package-manager examples may require a separately configured trusted index or locally built artifacts and their dependencies. On supported Linux systems, start the server from the source checkout with `./app.sh start`. Validate each integration separately.

# Quick Start

Get started with MemoraNexus using a running API server and a configured model.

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

The examples below create a uniquely named memory bank and print its ID. They
leave that bank available for inspection; none automatically deletes it. Set
`MEMORANEXUS_API_URL` to the server you intend to use and, when required, set
`MEMORANEXUS_API_KEY` for authentication. Retain and Reflect require a configured
LLM and may incur model charges. The CLI example also requires Python 3 to create
its random bank ID.

### Python

```bash
pip install memoranexus-sdk
```

```python
import os
import uuid

from memoranexus_client import MemoraNexus

api_url = os.getenv("MEMORANEXUS_API_URL", "http://localhost:8888")
bank_id = f"quickstart-python-{uuid.uuid4().hex}"
print(f"Example bank: {bank_id}")
client = MemoraNexus(base_url=api_url, api_key=os.getenv("MEMORANEXUS_API_KEY"))
client.create_bank(bank_id=bank_id, name="Quickstart example")

# Retain: Store information
client.retain(bank_id=bank_id, content="Alice works at Google as a software engineer")

# Recall: Search memories
client.recall(bank_id=bank_id, query="What does Alice do?")

# Reflect: Generate disposition-aware response
client.reflect(bank_id=bank_id, query="Tell me about Alice")
client.close()
```

### Node.js

```bash
npm install memoranexus-sdk
```

```javascript
import { randomUUID } from 'node:crypto';
import { MemoraNexusClient } from 'memoranexus-sdk';

const apiUrl = process.env.MEMORANEXUS_API_URL || 'http://localhost:8888';
const bankId = `quickstart-node-${randomUUID().replaceAll('-', '')}`;
console.log(`Example bank: ${bankId}`);
const client = new MemoraNexusClient({
    baseUrl: apiUrl,
    apiKey: process.env.MEMORANEXUS_API_KEY || undefined,
});
await client.createBank(bankId, { name: 'Quickstart example' });

// Retain: Store information
await client.retain(bankId, 'Alice works at Google as a software engineer');

// Recall: Search memories
await client.recall(bankId, 'What does Alice do?');

// Reflect: Generate response
await client.reflect(bankId, 'Tell me about Alice');
```

### CLI

```bash
# Run from the repository root with the Rust toolchain installed.
cargo build --release --manifest-path memoranexus-cli/Cargo.toml
```

```bash
export MEMORANEXUS_API_URL="${MEMORANEXUS_API_URL:-http://localhost:8888}"
BANK_ID="quickstart-cli-$(python3 -c 'import uuid; print(uuid.uuid4().hex)')"
echo "Example bank: $BANK_ID"
memoranexus bank create "$BANK_ID" --name "Quickstart example"

# Retain: Store information
memoranexus memory retain "$BANK_ID" "Alice works at Google as a software engineer"

# Recall: Search memories
memoranexus memory recall "$BANK_ID" "What does Alice do?"

# Reflect: Generate response
memoranexus memory reflect "$BANK_ID" "Tell me about Alice"
```

### Go

```bash
go get github.com/CalmBuilder/MemoraNexus/memoranexus-clients/go
```

```go
apiURL := os.Getenv("MEMORANEXUS_API_URL")
if apiURL == "" {
	apiURL = "http://localhost:8888"
}

var randomID [16]byte
if _, err := rand.Read(randomID[:]); err != nil {
	log.Fatalf("Create example bank ID: %v", err)
}
bankID := fmt.Sprintf("go-sdk-example-%x", randomID)
fmt.Println("Example bank:", bankID)
cfg := memoranexus.NewConfiguration()
cfg.Servers = memoranexus.ServerConfigurations{
	{URL: apiURL},
}
if key := os.Getenv("MEMORANEXUS_API_KEY"); key != "" {
	cfg.AddDefaultHeader("Authorization", "Bearer "+key)
}
client := memoranexus.NewAPIClient(cfg)
ctx := context.Background()

// Retain a memory
retainReq := memoranexus.RetainRequest{
	Items: []memoranexus.MemoryItem{
		{Content: memoranexus.TextContent("Alice works at Google")},
	},
}
_, _, err := client.MemoryAPI.RetainMemories(ctx, bankID).RetainRequest(retainReq).Execute()
if err != nil {
	log.Fatalf("Retain failed: %v", err)
}

// Recall memories
recallReq := memoranexus.RecallRequest{
	Query: "What does Alice do?",
}
resp, _, err := client.MemoryAPI.RecallMemories(ctx, bankID).RecallRequest(recallReq).Execute()
if err != nil {
	log.Fatalf("Recall failed: %v", err)
}
for _, r := range resp.Results {
	fmt.Println(r.Text)
}

// Reflect - generate response
reflectReq := memoranexus.ReflectRequest{
	Query: "Tell me about Alice",
}
answer, _, err := client.MemoryAPI.Reflect(ctx, bankID).ReflectRequest(reflectReq).Execute()
if err != nil {
	log.Fatalf("Reflect failed: %v", err)
}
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
